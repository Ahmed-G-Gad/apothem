"""Tests for the step trace writer, reader and OTLP exporter (lib/tracing.py)."""

from __future__ import annotations

import contextlib
import json
import re
import socket
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import jsonschema
import pytest

from apothem.lib import tracing
from apothem.lib.tracing import TraceError, TraceRecord


def _record(**overrides: object) -> TraceRecord:
    """Return a valid trace record with *overrides* applied."""
    fields: dict[str, object] = {
        "run_id": "2026-12-22-auth",
        "stage": "plan",
        "action": "wrote MASTER-PLAN.md",
        "inputs_digest": tracing.digest_text("spec"),
        "outcome": "ok",
        "ts": "2026-12-22T10:00:00Z",
    }
    fields.update(overrides)
    return TraceRecord(**fields)


def test_append_writes_one_valid_json_line_per_step(tmp_path: Path) -> None:
    path = tracing.trace_path(tmp_path, "2026-12-22-auth")

    tracing.append_record(path, _record())
    tracing.append_record(path, _record(stage="check", outcome="failed", check="t"))

    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    for line in lines:
        tracing.validate_record(json.loads(line))
    assert path == tmp_path / ".apothem" / "traces" / "2026-12-22-auth.jsonl"


def test_a_record_outside_the_schema_is_refused_and_not_written(
    tmp_path: Path,
) -> None:
    path = tmp_path / "t.jsonl"

    with pytest.raises(TraceError):
        tracing.append_record(path, _record(outcome="great"))
    with pytest.raises(TraceError):
        tracing.append_record(path, _record(run_id="Has Spaces"))

    assert not path.exists()


def test_optional_fields_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "t.jsonl"
    tracing.append_record(
        path,
        _record(model="m-1", tokens={"input": 10, "output": 3}, duration_ms=42),
    )

    (record,) = tracing.read_records(path)
    assert record["model"] == "m-1"
    assert record["tokens"] == {"input": 10, "output": 3}
    assert record["duration_ms"] == 42


def test_summary_names_the_first_problem() -> None:
    records = [
        _record().to_dict(),
        _record(stage="action", outcome="blocked", detail="no access").to_dict(),
        _record(stage="check", outcome="failed").to_dict(),
    ]

    summary = tracing.summarize(records)

    assert summary["steps"] == 3
    assert summary["outcomes"] == {"ok": 1, "blocked": 1, "failed": 1}
    assert summary["first_problem"]["detail"] == "no access"
    assert tracing.summarize([])["first_problem"] is None


def test_digest_is_stable_and_input_sensitive(tmp_path: Path) -> None:
    source = tmp_path / "spec.md"
    source.write_text("a", encoding="utf-8")
    first = tracing.digest_inputs([source], text="x")

    assert tracing.digest_inputs([source], text="x") == first
    source.write_text("b", encoding="utf-8")
    assert tracing.digest_inputs([source], text="x") != first
    assert tracing.digest_inputs([tmp_path / "missing"]) != tracing.digest_text("")


def test_utc_timestamp_reads_naive_time_as_utc() -> None:
    assert tracing.utc_timestamp(datetime(2026, 1, 2, 3, 4, 5)) == (
        "2026-01-02T03:04:05Z"
    )
    aware = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
    assert tracing.utc_timestamp(aware) == "2026-01-02T03:04:05Z"


@pytest.mark.parametrize(
    ("profile", "expected"),
    [
        (None, "none"),
        ({}, "none"),
        ({"orchestration": {"trace_exporter": "otlp"}}, "otlp"),
        ({"orchestration": {"trace_exporter": "zipkin"}}, "none"),
        ({"orchestration": "bad"}, "none"),
    ],
)
def test_exporter_setting_defaults_to_none(
    profile: dict[str, Any] | None, expected: str
) -> None:
    assert tracing.exporter_from_profile(profile) == expected


def test_otlp_endpoint_follows_the_opentelemetry_variables() -> None:
    assert tracing.otlp_endpoint({}) == "http://localhost:4318/v1/traces"
    assert (
        tracing.otlp_endpoint({"OTEL_EXPORTER_OTLP_ENDPOINT": "https://c:4318/"})
        == "https://c:4318/v1/traces"
    )
    assert (
        tracing.otlp_endpoint(
            {
                "OTEL_EXPORTER_OTLP_ENDPOINT": "https://c:4318",
                "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": "https://t/x",
            }
        )
        == "https://t/x"
    )


def test_otlp_payload_maps_one_run_to_one_trace() -> None:
    first = tracing.otlp_payload(_record().to_dict())
    second = tracing.otlp_payload(_record(stage="check", outcome="failed").to_dict())

    def span(body: dict[str, Any]) -> dict[str, Any]:
        return body["resourceSpans"][0]["scopeSpans"][0]["spans"][0]

    assert span(first)["traceId"] == span(second)["traceId"]
    assert span(first)["spanId"] != span(second)["spanId"]
    assert span(first)["status"] == {"code": 1}
    assert span(second)["status"] == {"code": 2}
    assert len(span(first)["traceId"]) == 32
    assert len(span(first)["spanId"]) == 16


def test_export_refuses_a_non_http_endpoint() -> None:
    error = tracing.export_otlp(
        _record().to_dict(),
        environ={"OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": "file:///etc/passwd"},
    )
    assert error is not None
    assert "http" in error


def test_export_failure_is_returned_not_raised() -> None:
    # Port 9 on localhost (discard) is closed in test environments.
    error = tracing.export_otlp(
        _record().to_dict(),
        environ={
            "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": "http://127.0.0.1:9/v1/traces",
            "OTEL_EXPORTER_OTLP_TIMEOUT": "500",
        },
    )
    assert error is not None


@pytest.mark.parametrize(
    "endpoint",
    [
        "http://h:abc/v1",
        "http://a host/v1",
        "http://[::1/v1",
        "http://127.0.0.1:4318/v 1?key=s3cret",
    ],
)
def test_a_malformed_endpoint_is_returned_not_raised(endpoint: str) -> None:
    error = tracing.export_otlp(
        _record().to_dict(), environ={"OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": endpoint}
    )
    assert error is not None
    assert "not a valid address" in error
    assert "s3cret" not in error


def test_credentials_in_the_endpoint_are_refused_and_never_shown() -> None:
    error = tracing.export_otlp(
        _record().to_dict(),
        environ={
            "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": "http://user:s3cret@h/v1?t=s3cret"
        },
    )
    assert error is not None
    assert "s3cret" not in error
    assert "http://h/v1" in error


@contextmanager
def _collector(respond: Callable[[socket.socket], None]) -> Iterator[tuple[str, Any]]:
    """Serve raw answers on a loopback port; yield the address and request lines."""
    server = socket.create_server(("127.0.0.1", 0))
    server.settimeout(0.2)
    seen: list[bytes] = []
    stop = threading.Event()

    def serve() -> None:
        while not stop.is_set():
            try:
                connection, _ = server.accept()
            except TimeoutError:
                continue
            with connection:
                connection.settimeout(2)
                with contextlib.suppress(OSError):
                    data = connection.recv(65536)
                    while not data.endswith(b"}"):  # the JSON body's last byte
                        data += connection.recv(65536)
                    seen.append(data.split(b"\r\n", 1)[0])
                    respond(connection)

    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.getsockname()[1]}/v1/traces", seen
    finally:
        stop.set()
        thread.join(5)
        server.close()


def test_a_garbage_answer_is_returned_not_raised() -> None:
    with _collector(lambda c: c.sendall(b"garbage\r\n\r\n")) as (address, _seen):
        error = tracing.export_otlp(
            _record().to_dict(),
            environ={"OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": address},
        )
    assert error is not None
    assert "failed" in error


def test_a_redirect_is_a_failure_and_is_not_followed() -> None:
    def redirect(connection: socket.socket) -> None:
        connection.sendall(
            b"HTTP/1.1 302 Found\r\nLocation: /elsewhere\r\nContent-Length: 0\r\n\r\n"
        )

    with _collector(redirect) as (address, seen):
        error = tracing.export_otlp(
            _record().to_dict(),
            environ={"OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": address},
        )
    assert error is not None
    assert "HTTP 302" in error
    assert [line.split()[0] for line in seen] == [b"POST"]


def test_the_timeout_covers_the_whole_export() -> None:
    def drip(connection: socket.socket) -> None:
        for byte in b"HTTP/1.1 200 OK\r\n":
            connection.sendall(bytes([byte]))
            time.sleep(0.15)

    with _collector(drip) as (address, _seen):
        started = time.monotonic()
        error = tracing.export_otlp(
            _record().to_dict(),
            environ={
                "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": address,
                "OTEL_EXPORTER_OTLP_TIMEOUT": "500",
            },
        )
        elapsed = time.monotonic() - started
    assert error is not None
    assert "no answer within 0.5 s" in error
    assert elapsed < 2


@pytest.mark.parametrize(
    ("text", "masked"),
    [
        ("sent Bearer ghp_abcdefghijklmnop123456", "sent Bearer ***"),
        ("used ghp_" + "a1" * 18, "used ***"),
        ("key sk-proj-abc123def456ghi", "key ***"),
        ("GET https://me:pw12@host/x", "GET https://***@host/x"),
        ("password=hunter22, retried", "password=***, retried"),
        ("-----BEGIN RSA PRIVATE KEY-----\nabc", "***"),
        ("used npm_" + "a1" * 18, "used ***"),
        ("used glpat-" + "a1" * 10, "used ***"),
        ("AWS_SECRET_ACCESS_KEY=abc/def+123", "AWS_SECRET_ACCESS_KEY=***"),
        ('password="my long pass", retried', "password=***, retried"),
        # Ordinary step notes stay as written.
        ("set npm_config_cache for the build", None),
        ("wrote MASTER-PLAN.md; 3 tasks-remaining", None),
        ("bearer authentication added to the client", None),
        ("counted tokens: 3000 in, 200 out", None),
    ],
)
def test_credential_shapes_are_masked(text: str, masked: str | None) -> None:
    assert tracing.mask_secrets(text) == (text if masked is None else masked)


def test_a_credential_never_reaches_the_file(tmp_path: Path) -> None:
    path = tmp_path / "t.jsonl"
    secret = "ghp_" + "a1" * 18
    data = tracing.append_record(
        path, _record(action=f"curl {secret}", detail=secret, check=secret)
    )
    assert secret not in path.read_text(encoding="utf-8")
    assert secret not in json.dumps(tracing.otlp_payload(data))


@pytest.mark.parametrize("run_id", ["../../x", "r1\n", "", "a/b", "Upper"])
def test_a_run_id_never_leaves_the_traces_folder(
    run_id: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(TraceError):
        tracing.trace_path(tmp_path, run_id)
    with pytest.raises(TraceError):
        tracing.append_record(tmp_path / "t.jsonl", _record(run_id=run_id))
    argv = ["summarize", "--run-id", run_id, "--project", str(tmp_path)]
    assert tracing.main(argv) == 2
    assert len(capsys.readouterr().err.splitlines()) == 1


def test_a_harness_setting_wins_over_the_shared_one() -> None:
    profile = {
        "orchestration": {"trace_exporter": "otlp"},
        "harnesses": {
            "claude-code": {"orchestration": {"trace_exporter": "none"}},
            "codex": {"orchestration": {"blender": False}},
        },
    }
    assert tracing.exporter_from_profile(profile) == "otlp"
    assert tracing.exporter_from_profile(profile, "claude-code") == "none"
    assert tracing.exporter_from_profile(profile, "claude_code") == "none"
    assert tracing.exporter_from_profile(profile, "codex") == "otlp"
    assert tracing.exporter_from_profile(profile, "no-such-tool") == "otlp"


def test_cli_reports_file_problems_with_code_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    append = ["append", "--stage", "goal", "--action", "a", "--outcome", "ok"]
    blocked = tmp_path / "blocked"
    blocked.mkdir()
    (blocked / ".apothem").write_text("a file, not a folder", encoding="utf-8")
    argv = [*append, "--run-id", "r1", "--project", str(blocked)]
    assert tracing.main(argv) == 2
    assert "not written" in capsys.readouterr().err

    torn = tracing.trace_path(tmp_path, "torn")
    tracing.append_record(torn, _record(run_id="torn"))
    with torn.open("a", encoding="utf-8") as handle:
        handle.write('{"run_id": "to')
    summary = ["summarize", "--run-id", "torn", "--project", str(tmp_path)]
    assert tracing.main(summary) == 2
    assert "not JSON" in capsys.readouterr().err


def test_cli_ignores_a_profile_that_is_not_utf8(tmp_path: Path) -> None:
    profile = tmp_path / "profile.yaml"
    profile.write_bytes(b"identity:\n  name: \xff\xfe\n")
    argv = ["append", "--stage", "goal", "--action", "a", "--outcome", "ok"]
    argv += ["--run-id", "r1", "--project", str(tmp_path), "--profile", str(profile)]
    assert tracing.main(argv) == 0


def test_cli_append_then_summarize(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    spec = tmp_path / "spec.md"
    spec.write_text("R1", encoding="utf-8")
    common = ["--run-id", "r1", "--project", str(tmp_path)]

    code = tracing.main(
        [
            "append",
            *common,
            "--stage",
            "goal",
            "--action",
            "read spec",
            "--outcome",
            "ok",
            "--input",
            str(spec),
            "--exporter",
            "none",
        ]
    )
    assert code == 0
    assert tracing.main(["summarize", *common]) == 0
    summary = json.loads(capsys.readouterr().out)
    assert summary["steps"] == 1


def test_cli_rejects_a_bad_run_id(tmp_path: Path) -> None:
    code = tracing.main(
        [
            "append",
            "--run-id",
            "Bad Id",
            "--project",
            str(tmp_path),
            "--stage",
            "goal",
            "--action",
            "a",
            "--outcome",
            "ok",
            "--exporter",
            "none",
        ]
    )
    assert code == 2
    assert not (tmp_path / ".apothem" / "traces").exists() or not list(
        (tmp_path / ".apothem" / "traces").glob("*.jsonl")
    )


def test_profile_mapping_tolerates_a_missing_file(tmp_path: Path) -> None:
    assert tracing.load_profile_mapping(tmp_path / "absent.yaml") is None
    good = tmp_path / "p.yaml"
    good.write_text("orchestration:\n  trace_exporter: otlp\n", encoding="utf-8")
    assert tracing.exporter_from_profile(tracing.load_profile_mapping(good)) == "otlp"


def test_a_record_without_a_digest_is_valid_and_exports() -> None:
    """A harness without a shell writes the same record with a null digest."""
    record = tracing.TraceRecord(
        "goal-x", "action", "item 1", None, "ok", ts="2026-12-22T10:00:00Z"
    ).to_dict()
    tracing.validate_record(record)
    assert record["inputs_digest"] is None
    span = tracing.otlp_payload(record)["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
    assert "apothem.inputs_digest" not in {a["key"] for a in span["attributes"]}


@pytest.mark.parametrize(
    "relative",
    [
        "src/apothem/rules/goal-plan-action.md",
        "src/apothem/rules/canonical-layout.md",
        "src/apothem/rules/stage-files.md",
        "src/apothem/commands/plan.md",
        "src/apothem/commands/goal.md",
        "site/content/docs/pipeline/goal.mdx",
        "site/content/docs/reference/plans-discipline.mdx",
        "site/content/docs/reference/tracing.mdx",
    ],
)
def test_every_description_names_the_one_trace_folder(relative: str) -> None:
    """No page keeps a trace in a plan or goal folder."""
    text = (Path(__file__).resolve().parents[2] / relative).read_text(encoding="utf-8")
    assert ".apothem/" in text
    assert "traces/" in text
    assert "trace.jsonl" not in text


def test_the_line_the_rule_shows_is_a_valid_record() -> None:
    root = Path(__file__).resolve().parents[2] / "src" / "apothem"
    rule = (root / "rules" / "goal-plan-action.md").read_text(encoding="utf-8")
    lines = re.findall(r'`(\{"schema_version".*?\})`', rule)
    assert len(lines) == 1
    schema = json.loads(
        (root / "schemas" / "trace.schema.json").read_text(encoding="utf-8")
    )
    jsonschema.validate(json.loads(lines[0]), schema)
