"""Tests for `hooks/lib/orchestration_settings.py` and the session-start notice.

The reader is stdlib-only, so it parses the profile's ``orchestration`` block
itself. These tests pin its defaults to the profile schema's, check the parse of
block and inline forms, the fallback of a bad value to its default, and the
one-line notice the session-start hook shows.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

_HOOKS_DIR = Path(__file__).resolve().parents[2] / "src" / "apothem" / "hooks"
for _path in (_HOOKS_DIR, _HOOKS_DIR / "lib"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import orchestration_settings as orch  # noqa: E402
import session_start_bootstrap as ssb  # noqa: E402

from apothem.lib.profile import (  # noqa: E402
    ORCHESTRATION_COUNTS,
    OrchestrationConfig,
    validate_profile,
)

_EXAMPLE = (
    Path(__file__).resolve().parents[2]
    / "src"
    / "apothem"
    / "schemas"
    / "profile.example.yaml"
)


@pytest.fixture
def profile_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Point the reader at a per-test profile path (not yet written)."""
    path = tmp_path / "profile.yaml"
    monkeypatch.setattr(orch, "profile_path", lambda: path)
    return path


def test_defaults_equal_the_engine_defaults() -> None:
    assert OrchestrationConfig().to_dict() == orch.DEFAULTS


def test_example_profile_block_parses_to_the_engine_view() -> None:
    text = _EXAMPLE.read_text(encoding="utf-8")
    raw = orch.parse_orchestration_block(text)
    assert raw is not None
    import yaml

    engine = validate_profile(yaml.safe_load(text)).orchestration.to_dict()
    assert orch._merge(raw) == engine


def test_block_form_with_comments_and_flow_map() -> None:
    text = (
        "identity:\n  name: x\n"
        "orchestration:\n"
        "  blender: false   # off\n"
        "  max_parallel_agents: 4\n"
        "  routing:\n"
        "    strategy: task-class\n"
        "    tiers:\n"
        "      deep: 'model-x'\n"
        "    relative_cost: {fast: 2, balanced: 4.5, deep: 30}\n"
        "  limits:\n"
        "    pause_at_usage_percent: null\n"
        "rules:\n  - a\n"
    )
    merged = orch._merge(orch.parse_orchestration_block(text) or {})
    assert merged["blender"] is False
    assert merged["orchestrator"] is True
    assert merged["max_parallel_agents"] == 4
    assert merged["routing"]["strategy"] == "task-class"
    assert merged["routing"]["tiers"]["deep"] == "model-x"
    assert merged["routing"]["relative_cost"] == {
        "fast": 2,
        "balanced": 4.5,
        "deep": 30,
        "peak": 50,
    }
    assert merged["limits"]["pause_at_usage_percent"] is None
    assert merged["limits"]["compact_at_percent"] == 75


def test_inline_block() -> None:
    raw = orch.parse_orchestration_block(
        "orchestration: {notify_setup: false, limits: {compact_at_percent: 80}}\n"
    )
    merged = orch._merge(raw or {})
    assert merged["notify_setup"] is False
    assert merged["limits"]["compact_at_percent"] == 80


def test_bad_values_fall_back_to_defaults() -> None:
    raw = orch.parse_orchestration_block(
        "orchestration:\n"
        "  orchestrator: maybe\n"
        "  max_parallel_agents: 0\n"
        "  limits:\n"
        "    compact_at_percent: 250\n"
        "  routing:\n"
        "    strategy: guess\n"
        "  parallel_threshold: 1\n"
        "  retry_cap: -1\n"
        "  team_failure_threshold: true\n"
        "  failure_escalation: '3'\n"
        "  max_agent_depth: 0\n"
    )
    assert orch._merge(raw or {}) == orch.DEFAULTS


def test_whole_number_floors_equal_the_engine_floors() -> None:
    assert {
        key: floor for key, (_default, floor) in ORCHESTRATION_COUNTS.items()
    } == orch._COUNT_FLOORS


def test_whole_number_limits_are_read() -> None:
    raw = orch.parse_orchestration_block(
        "orchestration:\n"
        "  parallel_threshold: 2\n"
        "  retry_cap: 0\n"
        "  team_failure_threshold: 3\n"
        "  failure_escalation: 5\n"
    )
    merged = orch._merge(raw or {})
    assert merged["parallel_threshold"] == 2
    assert merged["retry_cap"] == 0
    assert merged["team_failure_threshold"] == 3
    assert merged["failure_escalation"] == 5


def test_depth_and_streak_are_read_and_a_bad_streak_keeps_the_default() -> None:
    merged = orch._merge({"max_agent_depth": 2, "routing": {"failure_streak": None}})
    assert merged["max_agent_depth"] == 2
    assert merged["routing"]["failure_streak"] is None
    merged = orch._merge({"routing": {"failure_streak": 0}})
    assert merged["routing"]["failure_streak"] == 3


def test_missing_profile_reads_as_not_found(profile_file: Path) -> None:
    settings = orch.load_settings()
    assert settings.profile_found is False
    assert settings.values == orch.DEFAULTS


def test_missing_profile_notice_names_the_defaults(profile_file: Path) -> None:
    notice = orch.setup_notice(orch.load_settings())
    assert notice.startswith("Apothem setup (defaults, no profile yet): ")
    assert "orchestrator on, blender on (composite, effort-first)" in notice
    assert "compact advice at 75%" in notice
    assert "pause at 90% usage" in notice
    assert "'apothem profile init'" in notice
    assert "\n" not in notice


def test_enforcement_flag_reads_the_enforcement_block(profile_file: Path) -> None:
    assert orch.enforcement_flag("learning_loop") is False
    profile_file.write_text(
        "orchestration:\n  blender: true\nenforcement:\n  learning_loop: true\n",
        encoding="utf-8",
    )
    assert orch.enforcement_flag("learning_loop") is True
    assert orch.enforcement_flag("sprints") is False
    profile_file.write_text("enforcement: {learning_loop: 'yes'}\n", encoding="utf-8")
    assert orch.enforcement_flag("learning_loop") is False


def test_unparseable_block_keeps_defaults(profile_file: Path) -> None:
    profile_file.write_text("orchestration:\n  - a list\n", encoding="utf-8")
    settings = orch.load_settings()
    assert settings.profile_found is True
    assert settings.values == orch.DEFAULTS


def test_notice_names_the_setup_and_how_to_change_it(profile_file: Path) -> None:
    profile_file.write_text("identity:\n  name: x\n", encoding="utf-8")
    notice = orch.setup_notice(orch.load_settings())
    assert notice.startswith("Apothem setup: orchestrator on, blender on")
    assert "pause at 90% usage" in notice
    assert "apothem profile set orchestration.<key> <value>" in notice
    assert "\n" not in notice


def test_notice_is_silent_when_turned_off(profile_file: Path) -> None:
    profile_file.write_text("orchestration:\n  notify_setup: false\n", encoding="utf-8")
    assert orch.setup_notice(orch.load_settings()) == ""


def test_session_start_shows_the_notice(
    profile_file: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    profile_file.write_text("identity:\n  name: x\n", encoding="utf-8")
    monkeypatch.setattr(ssb, "read_hook_stdin", lambda: {"source": "startup"})
    ssb.main([])
    envelope = json.loads(capsys.readouterr().out)
    assert envelope["systemMessage"].startswith("Apothem setup:")
    assert "Apothem setup:" in envelope["hookSpecificOutput"]["additionalContext"]


def test_session_start_without_profile_shows_the_defaults(
    profile_file: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(ssb, "read_hook_stdin", lambda: {"source": "startup"})
    ssb.main([])
    envelope = json.loads(capsys.readouterr().out)
    assert envelope["systemMessage"].startswith(
        "Apothem setup (defaults, no profile yet)"
    )
    context = envelope["hookSpecificOutput"]["additionalContext"]
    assert "Apothem setup (defaults, no profile yet)" in context
    assert ssb.RELAY_PREFIX not in context


def test_session_start_without_profile_respects_notify_setup_off(
    profile_file: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    profile_file.write_text("orchestration:\n  notify_setup: false\n", encoding="utf-8")
    monkeypatch.setattr(ssb, "read_hook_stdin", lambda: {"source": "startup"})
    ssb.main([])
    envelope = json.loads(capsys.readouterr().out)
    assert "systemMessage" not in envelope
    assert "Apothem setup" not in envelope["hookSpecificOutput"]["additionalContext"]


@pytest.mark.parametrize("contract", ["copilot", "grok-build", "kiro", "devin"])
def test_session_start_relays_the_notice_where_no_operator_channel_exists(
    contract: str,
    profile_file: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    payload = {"source": "startup", ssb.CONTRACT_PAYLOAD_KEY: contract}
    monkeypatch.setattr(ssb, "read_hook_stdin", lambda: payload)
    ssb.main([])
    envelope = json.loads(capsys.readouterr().out)
    assert "systemMessage" not in envelope
    context = envelope["hookSpecificOutput"]["additionalContext"]
    assert ssb.RELAY_PREFIX + "Apothem setup" in context


@pytest.mark.parametrize("contract", ["claude", "codebuddy"])
def test_session_start_uses_the_system_message_where_the_host_shows_it(
    contract: str,
    profile_file: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    payload = {"source": "startup", ssb.CONTRACT_PAYLOAD_KEY: contract}
    monkeypatch.setattr(ssb, "read_hook_stdin", lambda: payload)
    ssb.main([])
    envelope = json.loads(capsys.readouterr().out)
    assert envelope["systemMessage"].startswith("Apothem setup")
    assert ssb.RELAY_PREFIX not in envelope["hookSpecificOutput"]["additionalContext"]


@pytest.mark.parametrize("source", ["resume", "clear", "compact", "fork"])
def test_session_start_skips_the_notice_on_a_continued_session(
    source: str,
    profile_file: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    profile_file.write_text("identity:\n  name: x\n", encoding="utf-8")
    monkeypatch.setattr(ssb, "read_hook_stdin", lambda: {"source": source})
    ssb.main([])
    envelope = json.loads(capsys.readouterr().out)
    assert "systemMessage" not in envelope
    assert "Apothem setup:" not in envelope["hookSpecificOutput"]["additionalContext"]


def test_session_start_reads_the_profile_once(
    profile_file: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    profile_file.write_text("identity:\n  name: x\n", encoding="utf-8")
    calls: list[object] = []
    real = orch.load_settings

    def counted(path: Path | None = None) -> orch.OrchestrationSettings:
        calls.append(path)
        return real(path)

    monkeypatch.setattr(orch, "load_settings", counted)
    monkeypatch.setattr(ssb, "read_hook_stdin", lambda: {"source": "startup"})
    ssb.main([])
    envelope = json.loads(capsys.readouterr().out)
    assert envelope["systemMessage"].startswith("Apothem setup:")
    assert len(calls) == 1


def test_block_defaults_equal_the_engine_defaults() -> None:
    from apothem.lib.profile import setting_defaults

    for block, values in orch.BLOCK_DEFAULTS.items():
        engine = setting_defaults()[block]
        for key, default in values.items():
            assert engine[key] == default, f"{block}.{key}"


def test_block_settings_merge_the_profile_onto_the_defaults(
    profile_file: Path,
) -> None:
    assert orch.block_settings("context") == orch.BLOCK_DEFAULTS["context"]
    profile_file.write_text(
        "context:\n"
        "  advisory_limit: 1\n"
        "  open_items_shown: 0\n"
        "  advisory_tool_calls: many\n"
        "  unknown_window_tokens: {compact: 90000}\n"
        "memory:\n"
        "  consolidate_after_sessions: 4\n",
        encoding="utf-8",
    )
    context = orch.block_settings("context")
    assert context["advisory_limit"] == 1
    assert context["open_items_shown"] == 5
    assert context["advisory_tool_calls"] == 18
    assert context["unknown_window_tokens"] == {
        "save_state": 120_000,
        "compact": 90_000,
    }
    assert orch.block_settings("memory")["consolidate_after_sessions"] == 4


@pytest.mark.parametrize(
    ("limits", "points", "text"),
    [
        ({}, {"five_hour": 90, "seven_day": 90, "spend_limit": 90}, "pause at 90%"),
        (
            {"pause_at_five_hour_percent": 80, "pause_at_spend_percent": False},
            {"five_hour": 80, "seven_day": 90},
            "pause at 80% five-hour / 90% weekly",
        ),
        ({"pause_at_usage_percent": None}, {}, "usage pause off"),
        # A value the schema refuses counts as unset.
        (
            {"pause_at_seven_day_percent": True, "pause_at_spend_percent": 101},
            {"five_hour": 90, "seven_day": 90, "spend_limit": 90},
            "pause at 90% usage",
        ),
    ],
)
def test_usage_points_resolve_per_window(
    limits: dict[str, object], points: dict[str, int], text: str
) -> None:
    settings = orch.OrchestrationSettings(orch._merge({"limits": limits}), True)
    resolved = settings.usage_points()
    assert {window: percent for window, (percent, _key) in resolved.items()} == points
    assert text in orch.setup_notice(settings)
