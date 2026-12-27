"""Tests for ``apothem routing evaluate`` and ``apothem.lib.routing_eval``.

The fixture transcript at ``tests/fixtures/routing/session.jsonl`` holds one
message repeated over two lines (counted once, at its last line), a subagent
message, a locally made ``<synthetic>`` message (ignored), a model no tier
names, and one line that is not JSON.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.lib.routing_eval import (
    UNMAPPED,
    evaluate,
    expand_paths,
    read_execution_signals,
    read_tool_outcomes,
    read_usage_records,
    tier_for_model,
)

_FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "routing"
_SESSION = _FIXTURES / "session.jsonl"
_COST = {"fast": 1, "balanced": 5, "deep": 25, "peak": 50}


def test_records_are_read_once_per_message() -> None:
    records, skipped = read_usage_records(_SESSION)
    assert skipped == 1
    assert [record.model for record in records] == [
        "model-deep-2",
        "model-fast-1",
        "model-other",
    ]
    assert records[0].tokens["output_tokens"] == 50
    assert records[1].total == 300


def test_tier_matching_prefers_the_longest_id() -> None:
    tiers = {"fast": "model", "balanced": None, "deep": "model-deep"}
    assert tier_for_model("model-deep-2", tiers) == "deep"
    assert tier_for_model("model-fast-1", tiers) == "fast"
    assert tier_for_model("other", tiers) == UNMAPPED


def test_costs_against_the_baseline() -> None:
    report = evaluate(
        [_SESSION],
        tiers={"fast": "model-fast", "balanced": None, "deep": "model-deep"},
        relative_cost=_COST,
        baseline_tier="deep",
    )
    # fast 300 tokens x 1, deep 150 x 25, unmapped 40 x 25 (baseline price).
    assert report.routed_cost == 300 + 150 * 25 + 40 * 25
    assert report.baseline_cost == (300 + 150 + 40) * 25
    assert report.saving_percent is not None
    assert report.saving_percent > 0
    assert report.tiers[UNMAPPED].models == {"model-other"}


def test_a_message_repeated_across_files_counts_once(tmp_path: Path) -> None:
    """A resumed or forked transcript repeats earlier messages; a folder scan
    must not count them twice."""
    folder = tmp_path / "project"
    folder.mkdir()
    text = _SESSION.read_text(encoding="utf-8")
    (folder / "first.jsonl").write_text(text, encoding="utf-8")
    # The resumed copy carries the same messages, one of them cut short.
    resumed = text.replace('"output_tokens":50', '"output_tokens":5')
    (folder / "resumed.jsonl").write_text(resumed, encoding="utf-8")
    tiers = {"fast": "model-fast", "balanced": None, "deep": "model-deep"}
    single = evaluate(
        [_SESSION], tiers=tiers, relative_cost=_COST, baseline_tier="deep"
    )
    both = evaluate(
        expand_paths([folder]), tiers=tiers, relative_cost=_COST, baseline_tier="deep"
    )
    assert both.routed_cost == single.routed_cost
    assert both.baseline_cost == single.baseline_cost
    assert both.tiers["deep"].tokens["output_tokens"] == 50
    assert both.repeated_messages == 3
    assert single.repeated_messages == 0
    assert both.skipped_lines == 2


def test_folders_are_searched_for_transcripts() -> None:
    assert expand_paths([_FIXTURES]) == [_SESSION]


def test_cli_json(tmp_path: Path) -> None:
    result = CliRunner().invoke(
        main,
        [
            "routing",
            "evaluate",
            str(_SESSION),
            "--tier",
            "fast=model-fast",
            "--baseline",
            "balanced",
            "--profile",
            str(tmp_path / "absent.yaml"),
            "--json",
        ],
    )
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["schema_version"] == 1
    assert payload["status"] == "success"
    assert payload["command"] == "routing evaluate"
    assert payload["baseline_tier"] == "balanced"
    assert payload["tier_map"]["fast"] == "model-fast"
    assert payload["tiers"]["fast"]["total_tokens"] == 300
    assert payload["skipped_lines"] == 1
    assert payload["repeated_messages"] == 0


def test_cli_uses_the_profile_tiers(tmp_path: Path) -> None:
    profile = tmp_path / "profile.yaml"
    profile.write_text(
        "identity:\n  name: T\norchestration:\n  routing:\n    tiers:\n"
        "      deep: model-deep\n",
        encoding="utf-8",
    )
    result = CliRunner().invoke(
        main,
        ["routing", "evaluate", str(_SESSION), "--profile", str(profile), "--json"],
    )
    assert result.exit_code == 0, result.output
    assert json.loads(result.output)["tiers"]["deep"]["messages"] == 1


def test_cli_prices_a_peak_model_and_a_peak_baseline(tmp_path: Path) -> None:
    profile = tmp_path / "profile.yaml"
    profile.write_text(
        "identity:\n  name: T\norchestration:\n  routing:\n"
        "    tiers:\n      peak: model-deep\n"
        "    relative_cost: {fast: 1, balanced: 5, deep: 25}\n",
        encoding="utf-8",
    )
    result = CliRunner().invoke(
        main,
        [
            "routing",
            "evaluate",
            str(_SESSION),
            "--profile",
            str(profile),
            "--baseline",
            "peak",
            "--json",
        ],
    )
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["tiers"]["peak"]["messages"] == 1
    assert payload["relative_cost"]["peak"] == 50
    total = sum(tier["total_tokens"] for tier in payload["tiers"].values())
    assert payload["baseline_cost"] == 50 * total


def test_cli_plain_output(tmp_path: Path) -> None:
    result = CliRunner().invoke(
        main,
        [
            "routing",
            "evaluate",
            str(_SESSION),
            "--profile",
            str(tmp_path / "none.yaml"),
        ],
    )
    assert result.exit_code == 0, result.output
    assert "Baseline cost" in result.output
    assert "match no tier" in result.output


def test_cli_rejects_a_bad_tier(tmp_path: Path) -> None:
    result = CliRunner().invoke(
        main,
        [
            "routing",
            "evaluate",
            str(_SESSION),
            "--tier",
            "huge=x",
            "--profile",
            str(tmp_path / "none.yaml"),
        ],
    )
    assert result.exit_code == 1
    assert "TIER=MODEL" in result.output


def test_cli_without_transcripts_fails(tmp_path: Path) -> None:
    result = CliRunner().invoke(
        main,
        [
            "routing",
            "evaluate",
            str(tmp_path),
            "--profile",
            str(tmp_path / "none.yaml"),
        ],
    )
    assert result.exit_code == 1
    assert "no transcript file" in result.output


def _write_lines(path: Path, entries: list[object]) -> Path:
    path.write_text(
        "\n".join(json.dumps(entry) for entry in entries) + "\n", encoding="utf-8"
    )
    return path


def _tool_turn(model: str, call_id: str, *, error: bool) -> list[object]:
    """An assistant message that calls a tool, then the tool's result."""
    return [
        {
            "message": {
                "id": f"msg-{call_id}",
                "model": model,
                "usage": {"input_tokens": 10, "output_tokens": 10},
                "content": [{"type": "tool_use", "id": call_id, "name": "Bash"}],
            }
        },
        {
            "message": {
                "role": "user",
                "content": [
                    {"type": "tool_result", "tool_use_id": call_id, "is_error": error}
                ],
            }
        },
    ]


_ALIAS_TIERS = {"fast": "small", "balanced": None, "deep": "large"}


def test_a_family_alias_matches_whole_parts_of_the_model_id() -> None:
    assert tier_for_model("vendor-small-5-5", _ALIAS_TIERS) == "fast"
    assert tier_for_model("vendor-large-2", _ALIAS_TIERS) == "deep"
    assert tier_for_model("vendor-smaller-1", _ALIAS_TIERS) == UNMAPPED


def test_tool_results_count_as_outcomes_per_tier(tmp_path: Path) -> None:
    transcript = _write_lines(
        tmp_path / "run.jsonl",
        [
            *_tool_turn("vendor-small-1", "c1", error=False),
            *_tool_turn("vendor-small-1", "c2", error=True),
            *_tool_turn("vendor-large-1", "c3", error=False),
        ],
    )
    outcomes = read_tool_outcomes(transcript)
    assert [(item.model, item.succeeded) for item in outcomes] == [
        ("vendor-small-1", True),
        ("vendor-small-1", False),
        ("vendor-large-1", True),
    ]
    report = evaluate(
        [transcript], tiers=_ALIAS_TIERS, relative_cost=_COST, baseline_tier="deep"
    )
    assert (report.tiers["fast"].succeeded, report.tiers["fast"].failed) == (1, 1)
    assert report.tiers["fast"].success_rate == 0.5
    assert report.success_rate == pytest.approx(2 / 3)


def _signal(outcome: str, **extra: object) -> dict[str, object]:
    """One execution signal in the shape the tool-call hook writes."""
    entry: dict[str, object] = {
        "ts": "2026-12-21T10:00:00Z",
        "session": None,
        "tool": "Bash",
        "duration_ms": 12,
        "outcome": outcome,
        "model": None,
    }
    entry.update(extra)
    return entry


def test_execution_signals_read_the_hook_format(tmp_path: Path) -> None:
    signals = _write_lines(
        tmp_path / "signals.jsonl",
        [
            _signal("error", session="s1", model="vendor-small-9"),
            _signal("ok", session="s1", model="vendor-small-9"),
            _signal("interrupted", session="s1", model="vendor-small-9"),
            _signal("ok"),
            _signal("maybe", session="s1"),
            "not an object",
        ],
    )
    found, skipped = read_execution_signals(signals)
    assert [(item.succeeded, item.model, item.session) for item in found] == [
        (False, "vendor-small-9", "s1"),
        (True, "vendor-small-9", "s1"),
        (True, None, None),
    ]
    assert skipped == 2
    report = evaluate(
        [_write_lines(tmp_path / "empty.jsonl", [])],
        tiers=_ALIAS_TIERS,
        relative_cost=_COST,
        baseline_tier="deep",
        signals=[signals],
    )
    assert (report.tiers["fast"].succeeded, report.tiers["fast"].failed) == (1, 1)
    # A signal with no model counts in the unmapped bucket.
    assert report.tiers[UNMAPPED].succeeded == 1
    assert report.skipped_lines == 2
    assert report.overlapping_signals == 0
    assert report.to_dict()["signal_files"] == [str(signals)]


def test_a_step_in_a_transcript_and_a_signal_counts_once(tmp_path: Path) -> None:
    """The hook writes one signal per tool call, and the transcript holds the
    same call's result: the session's signals must not count it again."""
    turn = _tool_turn("vendor-large-1", "c1", error=False)
    for entry in turn:
        assert isinstance(entry, dict)
        entry["sessionId"] = "s1"
    transcript = _write_lines(tmp_path / "run.jsonl", turn)
    signals = _write_lines(
        tmp_path / "signals.jsonl",
        [
            _signal("ok", session="s1", model="vendor-large-1"),
            _signal("error", session="s2", model="vendor-small-1"),
            _signal("ok", model="vendor-small-1"),
        ],
    )
    report = evaluate(
        [transcript],
        tiers=_ALIAS_TIERS,
        relative_cost=_COST,
        baseline_tier="deep",
        signals=[signals],
    )
    assert (report.tiers["deep"].succeeded, report.tiers["deep"].failed) == (1, 0)
    # Session s2 has no transcript, so its signal counts; the signal with no
    # session cannot be matched while transcripts gave results, so it does not.
    assert (report.tiers["fast"].succeeded, report.tiers["fast"].failed) == (0, 1)
    assert report.overlapping_signals == 2


def test_signals_of_other_runs_do_not_count(tmp_path: Path) -> None:
    """The default file holds every session, the baseline run's included."""

    def transcript(name: str, session: str, *, error: bool) -> Path:
        turn = _tool_turn("vendor-large-1", f"c-{session}", error=error)
        for entry in turn:
            assert isinstance(entry, dict)
            entry["sessionId"] = session
        return _write_lines(tmp_path / name, turn)

    routed = transcript("routed.jsonl", "routed", error=False)
    single = transcript("single.jsonl", "base", error=True)
    # A session in the transcripts whose tool results are missing from them.
    bare = _write_lines(tmp_path / "bare.jsonl", [{"sessionId": "bare"}])
    signals = _write_lines(
        tmp_path / "signals.jsonl",
        [
            _signal("ok", session="routed", model="vendor-large-1"),
            _signal("error", session="base", model="vendor-large-1"),
            _signal("error", session="other", model="vendor-large-1"),
            _signal("error", model="vendor-large-1"),
            _signal("ok", session="bare", model="vendor-large-1"),
        ],
    )

    def run(*, only_transcript_sessions: bool) -> tuple[int, int, int, int]:
        report = evaluate(
            [routed, bare],
            tiers=_ALIAS_TIERS,
            relative_cost=_COST,
            baseline_tier="deep",
            signals=[signals],
            baseline_run=[single],
            only_transcript_sessions=only_transcript_sessions,
        )
        return (
            report.succeeded,
            report.failed,
            report.other_session_signals,
            report.overlapping_signals,
        )

    assert run(only_transcript_sessions=True) == (2, 0, 3, 1)
    # A file passed with --signals adds the other session, never the baseline's.
    assert run(only_transcript_sessions=False) == (2, 1, 1, 2)


def test_signals_with_the_same_id_count_once(tmp_path: Path) -> None:
    signals = _write_lines(
        tmp_path / "signals.jsonl",
        [
            _signal("error", id="e1", tier="fast"),
            _signal("error", id="e1", tier="fast"),
        ],
    )
    report = evaluate(
        [_write_lines(tmp_path / "empty.jsonl", [])],
        tiers=_ALIAS_TIERS,
        relative_cost=_COST,
        baseline_tier="deep",
        signals=[signals],
    )
    assert report.tiers["fast"].failed == 1


def test_baseline_run_reports_cost_and_success(tmp_path: Path) -> None:
    routed = _write_lines(
        tmp_path / "routed.jsonl", _tool_turn("vendor-small-1", "r1", error=False)
    )
    single = _write_lines(
        tmp_path / "single.jsonl",
        [
            *_tool_turn("vendor-large-1", "b1", error=False),
            *_tool_turn("vendor-large-1", "b2", error=True),
        ],
    )
    report = evaluate(
        [routed],
        tiers=_ALIAS_TIERS,
        relative_cost=_COST,
        baseline_tier="deep",
        baseline_run=[single],
    )
    run = report.baseline_run
    assert run is not None
    assert run.total_tokens == 40
    assert run.cost == 40 * 25
    assert (run.succeeded, run.failed) == (1, 1)
    assert report.to_dict()["baseline_run"]["success_rate"] == 0.5


def test_cli_reads_signals_only_while_the_blender_is_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    transcript = _write_lines(
        tmp_path / "run.jsonl",
        [
            *_tool_turn("vendor-small-1", "c1", error=False),
            {"sessionId": "s8"},
            {"sessionId": "s9"},
        ],
    )
    workspace_signals = tmp_path / ".apothem" / "routing" / "signals.jsonl"
    workspace_signals.parent.mkdir(parents=True)
    _write_lines(workspace_signals, [_signal("error", session="s9", tier="fast")])
    rotated = workspace_signals.with_name("signals.jsonl.1")
    _write_lines(rotated, [_signal("error", session="s8", tier="fast")])

    def run(profile_text: str, *extra: str) -> dict[str, object]:
        profile = tmp_path / "profile.yaml"
        profile.write_text(profile_text, encoding="utf-8")
        result = CliRunner().invoke(
            main,
            [
                "routing",
                "evaluate",
                str(transcript),
                "--tier",
                "fast=small",
                *extra,
                "--profile",
                str(profile),
                "--json",
            ],
        )
        assert result.exit_code == 0, result.output
        return json.loads(result.output)

    on = run("identity:\n  name: T\n")
    assert on["signal_files"] == [str(rotated), str(workspace_signals)]
    assert on["tiers"]["fast"]["failed"] == 2
    off = run(
        "identity:\n  name: T\norchestration:\n  blender: false\n",
        "--signals",
        str(workspace_signals),
    )
    assert off["signal_files"] == []
    assert off["signals_ignored"] is True
    assert off["tiers"]["fast"]["failed"] == 0


def test_cli_plain_output_shows_success_rates(tmp_path: Path) -> None:
    transcript = _write_lines(
        tmp_path / "run.jsonl", _tool_turn("vendor-small-1", "c1", error=True)
    )
    result = CliRunner().invoke(
        main,
        [
            "routing",
            "evaluate",
            str(transcript),
            "--baseline-run",
            str(transcript),
            "--tier",
            "fast=small",
            "--profile",
            str(tmp_path / "none.yaml"),
        ],
    )
    assert result.exit_code == 0, result.output
    assert "Routed success rate: 0.0% (0 of 1 steps)" in result.output
    assert "Baseline run:" in result.output
