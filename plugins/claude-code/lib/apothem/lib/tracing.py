"""Step traces for goal, plan and pipeline runs, one JSON object per line.

Each step of a run (a goal, a plan, a pipeline stage) appends one record to
``<project-root>/.apothem/traces/<run_id>.jsonl``. The record shape is
``schemas/trace.schema.json``: when the step ended, the run and stage it
belongs to, the action taken, a SHA-256 digest of the inputs it read, how it
ended, and the model and token counts when the harness reports them. A reader
finds where a run went wrong by reading the file top to bottom, or with
``summarize``, which names the first failed or blocked step.

An optional exporter sends each record to an OpenTelemetry collector as one
span over OTLP/HTTP with a JSON body. It is chosen by the profile setting
``orchestration.trace_exporter`` (``none``, the default, or ``otlp``) and can
be overridden per call. The collector address follows the OpenTelemetry
environment variables (``OTEL_EXPORTER_OTLP_TRACES_ENDPOINT``, then
``OTEL_EXPORTER_OTLP_ENDPOINT`` plus ``/v1/traces``, then the specification's
default ``http://localhost:4318/v1/traces``). An export that fails never fails
the step: the record is already on disk, and the failure is returned. A
redirect counts as a failure, because following one would drop the record.

Common credential shapes in the free-text fields are masked before a record is
written or exported (:func:`mask_secrets`). That is a safety net for a slip, not
a reason to put a secret in a trace.

The run id follows the run's folder (``rules/goal-plan-action.md`` §3), so a
resumed run finds its trace. Commands call this module through its command
line; a harness without a shell appends the same record by hand, with a null
digest::

    python -m apothem.lib.tracing append --run-id 2026-12-22-auth --stage plan \\
        --action "wrote MASTER-PLAN.md" --outcome ok --input spec.md

The contract the records serve (check points, what each stage writes) is
``rules/goal-plan-action.md``.
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import os
import re
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Final, cast

from jsonschema import Draft202012Validator

from apothem.lib import home_write_guard
from apothem.lib.atomic_io import advisory_lock, append_line_durably
from apothem.lib.profile import DEFAULT_PROFILE_PATH, normalize_harness_id
from apothem.lib.schema_errors import format_schema_errors
from apothem.schemas import resource_path

#: Folder under the workspace that holds one trace file per run.
TRACES_DIR: Final[str] = "traces"

#: Exporter names the ``orchestration.trace_exporter`` setting accepts.
EXPORTERS: Final[tuple[str, ...]] = ("none", "otlp")

#: Step outcomes, as in ``trace.schema.json``.
OUTCOMES: Final[tuple[str, ...]] = ("ok", "failed", "retried", "skipped", "blocked")

#: Outcomes a reader looks for first.
PROBLEM_OUTCOMES: Final[frozenset[str]] = frozenset({"failed", "blocked"})

#: The OTLP/HTTP traces address the OpenTelemetry specification defaults to.
_OTLP_DEFAULT_ENDPOINT: Final[str] = "http://localhost:4318/v1/traces"

#: The OTLP export timeout the OpenTelemetry specification defaults to, in ms.
_OTLP_DEFAULT_TIMEOUT_MS: Final[int] = 10_000

_SCHEMA_NAME: Final[str] = "trace.schema.json"

#: The run-id form in ``trace.schema.json``, matched against the whole string:
#: a pattern's ``$`` also accepts a trailing newline.
_RUN_ID: Final[re.Pattern[str]] = re.compile(r"[a-z0-9][a-z0-9._-]{0,127}")

#: What a masked credential is replaced with; shorter than anything it replaces.
_MASK: Final[str] = "***"

#: Free-text fields a caller could paste a credential into.
_MASKED_FIELDS: Final[tuple[str, ...]] = ("action", "detail", "check")

#: Credential shapes, each with what replaces a match.
_SECRET_SHAPES: Final[tuple[tuple[re.Pattern[str], str], ...]] = (
    (
        re.compile(
            r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*-----|\Z)", re.S
        ),
        _MASK,
    ),
    (re.compile(r"\b(?:gh[oprsu]_|github_pat_)[A-Za-z0-9_]{8,}"), _MASK),
    (re.compile(r"\bnpm_[A-Za-z0-9]{30,}"), _MASK),
    (re.compile(r"\bglpat-[\w-]{8,}"), _MASK),
    (re.compile(r"\bsk-(?=[\w-]*\d)[\w-]{12,}"), _MASK),
    (re.compile(r"\bxox[abeprs]-[A-Za-z0-9-]{8,}"), _MASK),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), _MASK),
    (re.compile(r"\bAIza[\w-]{30,}"), _MASK),
    (re.compile(r"\beyJ[\w-]{8,}\.[\w-]{8,}(?:\.[\w-]*)?"), _MASK),
    (re.compile(r"(?i)\b(bearer\s+)(?=\S*\d)[\w.~+/=-]{8,}"), rf"\1{_MASK}"),
    (re.compile(r"(://)[^\s/@]+@"), rf"\1{_MASK}@"),
    (
        re.compile(
            r"(?i)((?:password|passwd|secret|secret[_-]?access[_-]?key|token"
            r"|api[_-]?key)[\"']?\s*[=:]\s*)(?!\*\*\*)"
            r"(?:\"[^\"]{4,}\"|'[^']{4,}'|[^\s,;]{4,})"
        ),
        rf"\1{_MASK}",
    ),
)


class TraceError(ValueError):
    """Raised when a trace record does not match ``trace.schema.json``."""


@dataclass(frozen=True)
class TraceRecord:
    """One step of a run, as written to its trace file.

    Attributes:
        run_id: Identifier shared by every record of one run; lowercase
            letters, digits, ``.``, ``_`` and ``-``, at most 128 characters.
        stage: The stage the step belongs to (``goal``, ``plan``, ``action``,
            ``check`` or a pipeline stage name).
        action: What the step did, in a few words.
        inputs_digest: ``sha256:<hex>`` digest of the inputs the step read,
            or ``None`` when the writer has no way to compute it.
        outcome: One of :data:`OUTCOMES`.
        ts: RFC 3339 UTC end time ending in ``Z``.
        detail: Optional short note (the failed check, the error, the reason).
        check: Optional name of the runtime check point evaluated.
        model: The model that ran the step, or ``None`` when unknown.
        tokens: ``{"input": n, "output": n}`` when known, else ``None``.
        duration_ms: Optional wall time of the step in milliseconds.
    """

    run_id: str
    stage: str
    action: str
    inputs_digest: str | None
    outcome: str
    ts: str = field(default_factory=lambda: utc_timestamp())
    detail: str | None = None
    check: str | None = None
    model: str | None = None
    tokens: Mapping[str, int] | None = None
    duration_ms: int | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return the record as the JSON object the schema describes.

        Returns:
            A dict with ``schema_version`` and the required keys; optional
            keys appear only when set (``model`` always, ``null`` when unknown).

        Example:
            >>> TraceRecord("r1", "plan", "wrote plan", digest_text(""), "ok",
            ...             ts="2026-12-22T10:00:00Z").to_dict()["outcome"]
            'ok'
        """
        data: dict[str, Any] = {
            "schema_version": 1,
            "ts": self.ts,
            "run_id": self.run_id,
            "stage": self.stage,
            "action": self.action,
            "inputs_digest": self.inputs_digest,
            "outcome": self.outcome,
            "model": self.model,
        }
        if self.detail is not None:
            data["detail"] = self.detail
        if self.check is not None:
            data["check"] = self.check
        if self.tokens is not None:
            data["tokens"] = dict(self.tokens)
        if self.duration_ms is not None:
            data["duration_ms"] = self.duration_ms
        return data


def utc_timestamp(now: datetime | None = None) -> str:
    """Return *now* (default: the current time) as an RFC 3339 UTC string.

    Args:
        now: The moment to format; a naive value is read as UTC. Default
            ``None`` means the current time.

    Returns:
        A string such as ``2026-12-22T10:00:00Z`` (seconds precision).

    Example:
        >>> utc_timestamp(datetime(2026, 12, 22, 10, 0, tzinfo=timezone.utc))
        '2026-12-22T10:00:00Z'
    """
    moment = now or datetime.now(timezone.utc)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def digest_text(text: str) -> str:
    """Return the ``sha256:<hex>`` digest of *text* encoded as UTF-8.

    Example:
        >>> digest_text("")[:15]
        'sha256:e3b0c442'
    """
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def digest_inputs(paths: Iterable[Path], *, text: str = "") -> str:
    """Return one digest over the files in *paths* and the extra *text*.

    Each file contributes its name and bytes in the order given, so the same
    inputs always give the same digest. A missing file contributes its name
    and the marker ``<missing>``, so a step that read nothing is still
    distinguishable from one that read an empty file.

    Args:
        paths: Files the step read, in a stable order.
        text: Extra input, such as the request text. Default empty.

    Returns:
        ``sha256:<hex>``.

    Example:
        >>> digest_inputs([], text="") == digest_text("")
        True
    """
    hasher = hashlib.sha256()
    for path in paths:
        hasher.update(str(path).encode("utf-8") + b"\0")
        try:
            hasher.update(path.read_bytes())
        except OSError:
            hasher.update(b"<missing>")
        hasher.update(b"\0")
    hasher.update(text.encode("utf-8"))
    return "sha256:" + hasher.hexdigest()


def _validator() -> Draft202012Validator:
    schema = json.loads(resource_path(_SCHEMA_NAME).read_text(encoding="utf-8"))
    return Draft202012Validator(schema)


def validate_record(data: Mapping[str, Any]) -> None:
    """Check *data* against ``trace.schema.json``.

    Args:
        data: One trace record.

    Raises:
        TraceError: When the record does not match the schema; the message
            lists every problem.

    Example:
        >>> validate_record({"schema_version": 1})  # doctest: +ELLIPSIS
        Traceback (most recent call last):
        ...
        apothem.lib.tracing.TraceError: ...
    """
    message = format_schema_errors(_validator(), dict(data))
    if message:
        raise TraceError(message)
    _require_run_id(str(data["run_id"]))


def _require_run_id(run_id: str) -> None:
    """Raise :class:`TraceError` unless *run_id* is safe as a file name."""
    if not _RUN_ID.fullmatch(run_id):
        raise TraceError(
            f"run_id {run_id!r} must be 1 to 128 lowercase letters, digits, "
            "'.', '_' or '-', starting with a letter or digit"
        )


def mask_secrets(text: str) -> str:
    """Return *text* with common credential shapes replaced by ``***``.

    Covers GitHub, GitLab, npm, Slack, AWS and Google tokens, ``sk-`` keys, JSON Web Tokens,
    private-key blocks, ``Bearer`` values, user info in an address, and values
    given to a name such as ``password=`` or ``token:``. A credential in any
    other form is not recognized.

    Args:
        text: Any text on its way into a trace.

    Returns:
        The masked text; *text* unchanged when it holds none of these shapes.

    Example:
        >>> mask_secrets("called the API with Bearer abc123def456")
        'called the API with Bearer ***'
    """
    for pattern, replacement in _SECRET_SHAPES:
        text = pattern.sub(replacement, text)
    return text


def trace_path(project_root: Path, run_id: str) -> Path:
    """Return the trace file of *run_id* under *project_root*.

    Args:
        project_root: The project folder that holds ``.apothem/``.
        run_id: The run's id, which names the file.

    Returns:
        The file's path, whether or not it exists.

    Raises:
        TraceError: When *run_id* is not a valid run id, so a path can never
            leave the traces folder.

    Example:
        >>> trace_path(Path("p"), "r1").as_posix()
        'p/.apothem/traces/r1.jsonl'
    """
    _require_run_id(run_id)
    return project_root / ".apothem" / TRACES_DIR / f"{run_id}.jsonl"


def append_record(path: Path, record: TraceRecord) -> dict[str, Any]:
    """Validate *record* and append it to the trace file at *path*.

    The append holds an advisory lock beside the file, so parallel steps of
    one run never interleave partial lines. Credential shapes in the free-text
    fields are masked first (:func:`mask_secrets`).

    Args:
        path: The trace file; its folder is created when missing.
        record: The step to record.

    Returns:
        The JSON object written.

    Raises:
        TraceError: When the record does not match the schema; nothing is
            written.
        RealHomeWriteError: While a pytest test runs, when *path* is in a
            protected folder of the real home.
    """
    data = record.to_dict()
    for name in _MASKED_FIELDS:
        if isinstance(data.get(name), str):
            data[name] = mask_secrets(data[name])
    validate_record(data)
    home_write_guard.refuse_real_home_write(path, operation="append to")
    path.parent.mkdir(parents=True, exist_ok=True)
    with advisory_lock(path.with_name(path.name + ".lock")):
        append_line_durably(path, json.dumps(data, sort_keys=True))
    return data


def read_records(path: Path) -> list[dict[str, Any]]:
    """Return every record in the trace file at *path*, oldest first.

    Blank lines are skipped. A line that is not a JSON object raises.

    Raises:
        TraceError: When a line is not a JSON object, or the file is not
            UTF-8 text.

    Args:
        path: The trace file.

    Returns:
        The records as dicts, in file order.
    """
    records: list[dict[str, Any]] = []
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise TraceError(f"{path}: not UTF-8 text: {exc}") from exc
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError as exc:
            raise TraceError(f"{path}:{number}: not JSON: {exc}") from exc
        if not isinstance(value, dict):
            raise TraceError(f"{path}:{number}: not a JSON object")
        records.append(cast("dict[str, Any]", value))
    return records


def summarize(records: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Return counts per outcome and the first failed or blocked step.

    Returns:
        ``{"steps": n, "outcomes": {outcome: count}, "first_problem": record
        or None}``.

    Example:
        >>> summarize([{"outcome": "ok"}, {"outcome": "failed", "stage": "x"}])
        ... # doctest: +NORMALIZE_WHITESPACE
        {'steps': 2, 'outcomes': {'ok': 1, 'failed': 1},
         'first_problem': {'outcome': 'failed', 'stage': 'x'}}

    Args:
        records: Trace records in run order.
    """
    outcomes: dict[str, int] = {}
    first: Mapping[str, Any] | None = None
    for record in records:
        outcome = str(record.get("outcome"))
        outcomes[outcome] = outcomes.get(outcome, 0) + 1
        if first is None and outcome in PROBLEM_OUTCOMES:
            first = record
    return {
        "steps": len(records),
        "outcomes": outcomes,
        "first_problem": dict(first) if first is not None else None,
    }


def exporter_from_profile(
    profile: Mapping[str, Any] | None, harness: str | None = None
) -> str:
    """Return the ``orchestration.trace_exporter`` value of *profile*.

    Args:
        profile: The shared profile as a mapping, or ``None``.
        harness: The harness the step runs in. Its own
            ``harnesses.<id>.orchestration.trace_exporter``, when set, wins
            over the shared value. Default ``None`` reads the shared value.

    Returns:
        ``"none"`` or ``"otlp"``; ``"none"`` when the key is absent, the
        profile is ``None``, or the value is not one of :data:`EXPORTERS`.

    Example:
        >>> exporter_from_profile({"orchestration": {"trace_exporter": "otlp"}})
        'otlp'
    """
    root = profile or {}
    blocks: list[object] = [root.get("orchestration")]
    overrides = root.get("harnesses")
    if harness is not None and isinstance(overrides, Mapping):
        wanted = normalize_harness_id(harness).replace("_", "-")
        blocks[:0] = [
            block.get("orchestration")
            for name, block in overrides.items()
            if isinstance(block, Mapping)
            and normalize_harness_id(str(name)).replace("_", "-") == wanted
        ]
    for block in blocks:
        if isinstance(block, Mapping) and block.get("trace_exporter") is not None:
            value = block["trace_exporter"]
            return value if value in EXPORTERS else "none"
    return "none"


def load_profile_mapping(path: Path) -> dict[str, Any] | None:
    """Read the shared profile at *path* as a plain mapping, or ``None``.

    A missing or unreadable profile, or one that is not a mapping, gives
    ``None``: tracing never fails because the profile cannot be read.

    Args:
        path: The profile file; ``~`` is expanded.

    Returns:
        The profile as a dict, or ``None``.
    """
    import yaml

    try:
        data = yaml.safe_load(path.expanduser().read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return None
    return cast("dict[str, Any]", data) if isinstance(data, dict) else None


def otlp_endpoint(environ: Mapping[str, str] | None = None) -> str:
    """Return the OTLP/HTTP traces address from the OpenTelemetry variables.

    Example:
        >>> otlp_endpoint({"OTEL_EXPORTER_OTLP_ENDPOINT": "http://c:4318/"})
        'http://c:4318/v1/traces'

    Args:
        environ: Environment to read. Default ``None`` means
            :data:`os.environ`.

    Returns:
        The full traces address, such as ``http://localhost:4318/v1/traces``.
    """
    env = os.environ if environ is None else environ
    specific = env.get("OTEL_EXPORTER_OTLP_TRACES_ENDPOINT", "").strip()
    if specific:
        return specific
    base = env.get("OTEL_EXPORTER_OTLP_ENDPOINT", "").strip()
    if base:
        return base.rstrip("/") + "/v1/traces"
    return _OTLP_DEFAULT_ENDPOINT


def _otlp_timeout_seconds(environ: Mapping[str, str]) -> float:
    """Return the OTLP export timeout in seconds; the variable gives milliseconds.

    A missing or unreadable value uses the default, and none is below one
    millisecond.
    """
    raw = environ.get("OTEL_EXPORTER_OTLP_TIMEOUT", "").strip()
    try:
        millis = int(raw) if raw else _OTLP_DEFAULT_TIMEOUT_MS
    except ValueError:
        millis = _OTLP_DEFAULT_TIMEOUT_MS
    return max(millis, 1) / 1000


def _nanos(ts: str) -> int:
    moment = datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S").replace(
        tzinfo=timezone.utc
    )
    return int(moment.timestamp()) * 1_000_000_000


def _attribute(key: str, value: object) -> dict[str, Any]:
    if isinstance(value, bool):
        return {"key": key, "value": {"boolValue": value}}
    if isinstance(value, int):
        return {"key": key, "value": {"intValue": str(value)}}
    return {"key": key, "value": {"stringValue": str(value)}}


def otlp_payload(record: Mapping[str, Any]) -> dict[str, Any]:
    """Return the OTLP/JSON body that carries *record* as one span.

    The trace id is derived from ``run_id``, so every step of a run lands in
    one trace; the span id from the record's own fields. Model and token
    counts use the OpenTelemetry generative-AI attribute names.

    Example:
        >>> body = otlp_payload({"run_id": "r1", "stage": "plan", "action": "a",
        ...     "outcome": "ok", "ts": "2026-12-22T10:00:00Z",
        ...     "inputs_digest": digest_text("")})
        >>> body["resourceSpans"][0]["scopeSpans"][0]["spans"][0]["name"]
        'plan: a'

    Args:
        record: A trace record as written to the file.

    Returns:
        The ``resourceSpans`` body for one span.
    """
    run_id = str(record["run_id"])
    seed = "|".join(
        str(record.get(key, "")) for key in ("run_id", "ts", "stage", "action")
    )
    end = _nanos(str(record["ts"]))
    duration = int(record.get("duration_ms") or 0) * 1_000_000
    outcome = str(record["outcome"])
    status = 1 if outcome == "ok" else 2 if outcome in PROBLEM_OUTCOMES else 0
    attributes = [
        _attribute("apothem.run_id", run_id),
        _attribute("apothem.stage", record["stage"]),
        _attribute("apothem.outcome", outcome),
    ]
    for key, name in (
        ("inputs_digest", "apothem.inputs_digest"),
        ("check", "apothem.check"),
        ("detail", "apothem.detail"),
    ):
        if record.get(key):
            attributes.append(_attribute(name, record[key]))
    if record.get("model"):
        attributes.append(_attribute("gen_ai.request.model", record["model"]))
    tokens = record.get("tokens") or {}
    for key, name in (
        ("input", "gen_ai.usage.input_tokens"),
        ("output", "gen_ai.usage.output_tokens"),
    ):
        if isinstance(tokens, Mapping) and key in tokens:
            attributes.append(_attribute(name, int(tokens[key])))
    span = {
        "traceId": hashlib.sha256(run_id.encode("utf-8")).hexdigest()[:32],
        "spanId": hashlib.sha256(seed.encode("utf-8")).hexdigest()[:16],
        "name": f"{record['stage']}: {record['action']}",
        "kind": 1,
        "startTimeUnixNano": str(end - duration),
        "endTimeUnixNano": str(end),
        "attributes": attributes,
        "status": {"code": status},
    }
    return {
        "resourceSpans": [
            {
                "resource": {"attributes": [_attribute("service.name", "apothem")]},
                "scopeSpans": [{"scope": {"name": "apothem.tracing"}, "spans": [span]}],
            }
        ]
    }


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Refuse redirects: following one turns the POST into a GET with no record."""

    def redirect_request(self, *_args: object, **_kwargs: object) -> None:
        """Return ``None``, so the opener raises the redirect as an error."""


def _shown_endpoint(endpoint: str) -> str:
    """Return *endpoint* without user info, query or fragment, for messages."""
    try:
        parts = urllib.parse.urlsplit(endpoint)
    except ValueError:
        return "the configured address"
    host = parts.netloc.rpartition("@")[2]
    return urllib.parse.urlunsplit((parts.scheme, host, parts.path, "", ""))


def _send(endpoint: str, body: bytes, timeout: float) -> str | None:
    """POST *body* to *endpoint*; return a failure description or ``None``."""
    shown = _shown_endpoint(endpoint)
    try:
        request = urllib.request.Request(  # noqa: S310 - scheme checked by the caller
            endpoint,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        opener = urllib.request.build_opener(_NoRedirect)
        with opener.open(request, timeout=timeout) as response:
            status = int(getattr(response, "status", 200))
    except urllib.error.HTTPError as exc:
        exc.close()
        return f"OTLP export to {shown} returned HTTP {exc.code}"
    except (http.client.InvalidURL, ValueError):
        # The error text repeats parts of the address, so it is not shown.
        return f"OTLP export to {shown} failed: not a valid address"
    except (OSError, http.client.HTTPException) as exc:
        return f"OTLP export to {shown} failed: {type(exc).__name__}: {exc}"
    if status >= 300:
        return f"OTLP export to {shown} returned HTTP {status}"
    return None


def export_otlp(
    record: Mapping[str, Any], *, environ: Mapping[str, str] | None = None
) -> str | None:
    """Send *record* to the OTLP/HTTP collector; return an error or ``None``.

    Only ``http`` and ``https`` addresses without a user name or password are
    used, and a redirect is not followed. Any network, HTTP or address error is
    returned as text, never raised: the record is already on disk. The timeout
    covers the whole export, so a collector that answers slowly, byte by byte,
    cannot hold the step.

    Args:
        record: A trace record as written to the file.
        environ: Environment for the OpenTelemetry variables. Default
            ``None`` means :data:`os.environ`.

    Returns:
        ``None`` on success, else a one-line description of the failure.
    """
    env = os.environ if environ is None else environ
    endpoint = otlp_endpoint(env)
    if not endpoint.startswith(("http://", "https://")):
        return f"OTLP endpoint must be http or https: {_shown_endpoint(endpoint)}"
    if "@" in endpoint.split("://", 1)[1].partition("/")[0]:
        return (
            f"OTLP endpoint {_shown_endpoint(endpoint)} must not carry a user "
            "name or password"
        )
    body = json.dumps(otlp_payload(record)).encode("utf-8")
    timeout = _otlp_timeout_seconds(env)
    results: list[str | None] = []
    # The socket timeout applies to each read, so the export runs in a thread
    # that is given the whole timeout and then left behind.
    worker = threading.Thread(
        target=lambda: results.append(_send(endpoint, body, timeout)), daemon=True
    )
    worker.start()
    worker.join(timeout)
    if not results:
        return (
            f"OTLP export to {_shown_endpoint(endpoint)} failed: no answer "
            f"within {timeout:g} s"
        )
    return results[0]


def _parser() -> argparse.ArgumentParser:
    """Return the parser of ``append`` and ``summarize``."""
    parser = argparse.ArgumentParser(
        prog="python -m apothem.lib.tracing",
        description="Append to or summarize a run's step trace.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("append", help="Append one step to a run's trace.")
    add.add_argument("--run-id", required=True)
    add.add_argument("--stage", required=True)
    add.add_argument("--action", required=True)
    add.add_argument("--outcome", required=True, choices=OUTCOMES)
    add.add_argument("--input", action="append", default=[], type=Path)
    add.add_argument("--input-text", default="")
    add.add_argument("--detail")
    add.add_argument("--check")
    add.add_argument("--model")
    add.add_argument("--tokens-in", type=int)
    add.add_argument("--tokens-out", type=int)
    add.add_argument("--duration-ms", type=int)
    add.add_argument("--project", type=Path, default=Path.cwd())
    add.add_argument("--exporter", choices=EXPORTERS)
    add.add_argument(
        "--harness", help="Tool the step runs in; its own exporter setting wins."
    )
    add.add_argument("--profile", type=Path, default=DEFAULT_PROFILE_PATH)
    show = sub.add_parser("summarize", help="Count outcomes; name the first problem.")
    show.add_argument("--run-id", required=True)
    show.add_argument("--project", type=Path, default=Path.cwd())
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line.

    Args:
        argv: Arguments without the program name. Default ``None`` reads
            :data:`sys.argv`.

    Returns:
        0 written (or summarized); 1 an export failed (the record is on disk); 2 a usage
        or schema error, or a trace file that cannot be written or read.
    """
    args = _parser().parse_args(argv)
    if args.command == "summarize":
        try:
            path = trace_path(args.project, args.run_id)
            if not path.is_file():
                print(f"no trace for run {args.run_id} at {path}", file=sys.stderr)
                return 2
            summary = summarize(read_records(path))
        except (TraceError, OSError) as exc:
            print(f"trace could not be read: {exc}", file=sys.stderr)
            return 2
        print(json.dumps(summary, indent=2, sort_keys=True))
        return 0
    tokens = None
    if args.tokens_in is not None or args.tokens_out is not None:
        tokens = {
            key: value
            for key, value in (("input", args.tokens_in), ("output", args.tokens_out))
            if value is not None
        }
    record = TraceRecord(
        run_id=args.run_id,
        stage=args.stage,
        action=args.action,
        inputs_digest=digest_inputs(args.input, text=args.input_text),
        outcome=args.outcome,
        detail=args.detail,
        check=args.check,
        model=args.model,
        tokens=tokens,
        duration_ms=args.duration_ms,
    )
    try:
        data = append_record(trace_path(args.project, args.run_id), record)
    except TraceError as exc:
        print(f"trace record rejected: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"trace record not written: {exc}", file=sys.stderr)
        return 2
    exporter = args.exporter or exporter_from_profile(
        load_profile_mapping(args.profile), args.harness
    )
    if exporter == "otlp":
        error = export_otlp(data)
        if error is not None:
            print(error, file=sys.stderr)
            return 1
    return 0


__all__ = [
    "EXPORTERS",
    "OUTCOMES",
    "TRACES_DIR",
    "TraceError",
    "TraceRecord",
    "append_record",
    "digest_inputs",
    "digest_text",
    "export_otlp",
    "exporter_from_profile",
    "load_profile_mapping",
    "main",
    "mask_secrets",
    "otlp_endpoint",
    "otlp_payload",
    "read_records",
    "summarize",
    "trace_path",
    "utc_timestamp",
    "validate_record",
]


if __name__ == "__main__":
    raise SystemExit(main())
