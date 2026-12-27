"""Tests for the usage pause (`hooks/usage_pause.py`) and its status-line feed.

The status line saves Claude Code's ``rate_limits`` windows; the PreToolUse
handler answers ``permissionDecision: "ask"`` once a window that has not reset
is at or above its pause point, on every call until one asked call has run (or
until asking ends by itself), and ``{}`` otherwise.
"""

from __future__ import annotations

import io
import json
import sys
import time
from pathlib import Path

import pytest

_SRC = Path(__file__).resolve().parents[2] / "src" / "apothem"
_HOOKS_DIR = _SRC / "hooks"
for _path in (_HOOKS_DIR, _HOOKS_DIR / "lib", _SRC / "statuslines"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import dispatch  # noqa: E402
import orchestration_settings as orch  # noqa: E402
import render  # noqa: E402
import state_dir  # noqa: E402
import usage_pause  # noqa: E402

_NOW = 1_800_000_000.0


@pytest.fixture(autouse=True)
def profile(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    monkeypatch.setenv(state_dir.OVERRIDE_ENV, str(tmp_path / "state"))
    profile = tmp_path / "profile.yaml"
    monkeypatch.setattr(orch, "profile_path", lambda: profile)
    return profile


def _status(five_hour: float, *, resets_at: float = _NOW + 3600) -> dict[str, object]:
    """Return the status-line payload with *five_hour* percent of the limit used."""
    return {
        "rate_limits": {
            "five_hour": {"used_percentage": five_hour, "resets_at": resets_at},
            "seven_day": {"used_percentage": 10, "resets_at": _NOW + 86400},
        }
    }


def test_no_usage_file_is_silent() -> None:
    assert usage_pause.evaluate({"session_id": "s"}, now=_NOW) == {}


def test_record_ignores_a_payload_without_rate_limits() -> None:
    assert usage_pause.record_rate_limits({"model": {}}) is False
    assert usage_pause.evaluate({"session_id": "s"}, now=_NOW) == {}


def test_below_the_pause_point_is_silent() -> None:
    assert usage_pause.record_rate_limits(_status(89.9))
    assert usage_pause.evaluate({"session_id": "s"}, now=_NOW) == {}


def test_without_a_call_id_the_window_is_asked_about_once() -> None:
    usage_pause.record_rate_limits(_status(92))
    envelope = usage_pause.evaluate({"session_id": "s"}, now=_NOW)
    output = envelope["hookSpecificOutput"]
    assert isinstance(output, dict)
    assert output["permissionDecision"] == "ask"
    assert "five-hour usage is at 92%" in output["permissionDecisionReason"]
    assert "pause_at_usage_percent" in output["permissionDecisionReason"]
    # Asked already for this window in this session: no second question.
    assert usage_pause.evaluate({"session_id": "s"}, now=_NOW) == {}
    # Another session is asked on its own.
    assert usage_pause.evaluate({"session_id": "t"}, now=_NOW) != {}


def _call(number: int, session: str = "s") -> dict[str, object]:
    return {"session_id": session, "tool_use_id": f"toolu_{number}"}


def _output(envelope: dict[str, object]) -> dict[str, str]:
    output = envelope["hookSpecificOutput"]
    assert isinstance(output, dict)
    return output


def test_every_call_asks_until_one_is_approved() -> None:
    usage_pause.record_rate_limits(_status(92))
    for number in (1, 2):
        envelope = usage_pause.evaluate(_call(number), now=_NOW)
        assert _output(envelope)["permissionDecision"] == "ask"
    # The finished call of another session, or one that never asked, is no answer.
    assert usage_pause.record_approval(_call(1, "t"), now=_NOW) is False
    assert usage_pause.record_approval(_call(9), now=_NOW) is False
    assert _output(usage_pause.evaluate(_call(1), now=_NOW))["permissionDecision"]
    assert usage_pause.record_approval(_call(1), now=_NOW) is True
    assert usage_pause.evaluate(_call(3), now=_NOW) == {}
    assert not Path(state_dir.shared_open_asks_text()).exists()


@pytest.mark.parametrize(
    ("event", "message"),
    [
        ("PostToolUse", "posttooluse-proactive-compaction"),
        ("PostToolUseFailure", "posttoolusefailure-execution-signals"),
    ],
)
def test_the_post_tool_hooks_report_the_approval(
    event: str,
    message: str,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    usage_pause.record_rate_limits(_status(92, resets_at=time.time() + 3600))
    assert usage_pause.evaluate(_call(1)) != {}
    finished = {**_call(1), "hook_event_name": event, "tool_name": "Read"}
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(finished)))
    dispatch.main([event, message])
    capsys.readouterr()
    assert usage_pause.evaluate(_call(2)) == {}


def test_unanswered_questions_end_with_advice() -> None:
    usage_pause.record_rate_limits(_status(92))
    for number in range(usage_pause._MAX_OPEN_ASKS):
        output = _output(usage_pause.evaluate(_call(number), now=_NOW + 5 * number))
        assert output["permissionDecision"] == "ask"
    output = _output(usage_pause.evaluate(_call(8), now=_NOW + 15))
    assert "permissionDecision" not in output
    assert "The question got no answer" in output["additionalContext"]
    assert usage_pause.evaluate(_call(9), now=_NOW + 16) == {}


def test_calls_made_together_all_ask() -> None:
    usage_pause.record_rate_limits(_status(92))
    for number in range(8):
        envelope = usage_pause.evaluate(_call(number), now=_NOW + number * 0.2)
        assert _output(envelope)["permissionDecision"] == "ask"


def test_refusals_in_quick_succession_still_end() -> None:
    usage_pause.record_rate_limits(_status(92))
    answers = [
        usage_pause.evaluate(_call(number), now=_NOW + number * 1.5)
        for number in range(8)
    ]
    assert "additionalContext" in _output(answers[6])
    assert answers[7] == {}


def test_a_subagent_report_is_neither_asked_about_nor_an_approval() -> None:
    usage_pause.record_rate_limits(_status(92))
    report = {**_call(1), "agent_id": "a", "tool_name": "SubagentHandback"}
    assert usage_pause.evaluate(report, now=_NOW) == {}
    assert usage_pause.record_approval(report, now=_NOW) is False
    assert usage_pause.evaluate(_call(2), now=_NOW) != {}


def test_each_subagent_waits_on_a_question_of_its_own() -> None:
    usage_pause.record_rate_limits(_status(92))
    for number in range(6):
        call = {**_call(number), "agent_id": f"agent-{number}"}
        envelope = usage_pause.evaluate(call, now=_NOW + 10 * number)
        assert _output(envelope)["permissionDecision"] == "ask"
    # The approval of one of them answers for the whole session.
    assert usage_pause.record_approval(_call(4), now=_NOW + 60) is True
    assert usage_pause.evaluate(_call(7), now=_NOW + 61) == {}
    assert not Path(state_dir.shared_open_asks_text()).exists()


def test_a_question_left_on_screen_keeps_holding_the_session() -> None:
    usage_pause.record_rate_limits(_status(92))
    assert usage_pause.evaluate(_call(1), now=_NOW) != {}
    other = {**_call(2), "agent_id": "agent-2"}
    output = _output(usage_pause.evaluate(other, now=_NOW + 3000))
    assert output["permissionDecision"] == "ask"


def test_two_hooks_for_one_call_count_as_one_question() -> None:
    usage_pause.record_rate_limits(_status(92))
    for _ in range(5):
        output = _output(usage_pause.evaluate(_call(1), now=_NOW))
        assert output["permissionDecision"] == "ask"


def test_settling_one_window_leaves_the_others_open() -> None:
    usage_pause.record_rate_limits(
        {
            "rate_limits": {
                "five_hour": {"used_percentage": 95, "resets_at": _NOW + 3600},
                "seven_day": {"used_percentage": 92, "resets_at": _NOW + 86400},
            }
        }
    )
    assert "five-hour" in json.dumps(usage_pause.evaluate(_call(1), now=_NOW))
    usage_pause.record_approval(_call(1), now=_NOW)
    assert "weekly" in json.dumps(usage_pause.evaluate(_call(2), now=_NOW))
    usage_pause.record_approval(_call(2), now=_NOW)
    assert usage_pause.evaluate(_call(3), now=_NOW) == {}


@pytest.mark.parametrize(
    ("limits", "asks"),
    [
        ("pause_at_five_hour_percent: 50", "pause_at_five_hour_percent"),
        (
            "pause_at_usage_percent: 50\n    pause_at_five_hour_percent: 70",
            None,
        ),
        ("pause_at_usage_percent: 50\n    pause_at_five_hour_percent: false", None),
        (
            "pause_at_usage_percent: 50\n    pause_at_five_hour_percent: null",
            "pause_at_usage_percent",
        ),
        (
            "pause_at_usage_percent: null\n    pause_at_five_hour_percent: 60",
            "pause_at_five_hour_percent",
        ),
    ],
)
def test_a_window_point_of_its_own_wins(
    profile: Path, limits: str, asks: str | None
) -> None:
    profile.write_text(f"orchestration:\n  limits:\n    {limits}\n", encoding="utf-8")
    usage_pause.record_rate_limits(_status(60))
    envelope = usage_pause.evaluate(_call(1), now=_NOW)
    if asks is None:
        assert envelope == {}
    else:
        assert f"limits.{asks} <percent>" in json.dumps(envelope)


def test_the_usage_file_goes_only_when_every_window_is_off(profile: Path) -> None:
    usage_file = Path(state_dir.shared_usage_file_text())
    usage_pause.record_rate_limits(_status(60))
    off = "orchestration:\n  limits:\n    pause_at_usage_percent: null\n"
    profile.write_text(off + "    pause_at_spend_percent: 80\n", encoding="utf-8")
    assert usage_pause.record_rate_limits(_status(60))
    assert usage_file.is_file()
    profile.write_text(off + "    pause_at_spend_percent: false\n", encoding="utf-8")
    assert not usage_pause.record_rate_limits(_status(60))
    assert not usage_file.exists()


def test_a_new_window_asks_again() -> None:
    usage_pause.record_rate_limits(_status(95))
    assert usage_pause.evaluate({"session_id": "s"}, now=_NOW) != {}
    usage_pause.record_rate_limits(_status(95, resets_at=_NOW + 9000))
    assert usage_pause.evaluate({"session_id": "s"}, now=_NOW) != {}


def test_a_reset_window_is_stale() -> None:
    usage_pause.record_rate_limits(_status(99, resets_at=_NOW - 1))
    assert usage_pause.evaluate({"session_id": "s"}, now=_NOW) == {}


def test_profile_sets_the_pause_point(profile: Path) -> None:
    profile.write_text(
        "orchestration:\n  limits:\n    pause_at_usage_percent: 50\n", encoding="utf-8"
    )
    usage_pause.record_rate_limits(_status(60))
    assert usage_pause.evaluate({"session_id": "s"}, now=_NOW) != {}


def test_null_turns_the_pause_off(profile: Path) -> None:
    profile.write_text(
        "orchestration:\n  limits:\n    pause_at_usage_percent: null\n",
        encoding="utf-8",
    )
    usage_pause.record_rate_limits(_status(100))
    assert usage_pause.evaluate({"session_id": "s"}, now=_NOW) == {}


def test_statusline_records_usage_and_still_renders(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    payload = {**_status(91, resets_at=time.time() + 3600)}
    payload["workspace"] = {"project_dir": str(tmp_path)}
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))
    assert render.main() == 0
    assert capsys.readouterr().out.strip() == "[no active suite]"
    saved = json.loads(
        (state_dir.hook_state_dir("usage") / "rate-limits.json").read_text("utf-8")
    )
    assert saved["windows"]["five_hour"]["used_percentage"] == 91


def test_dispatch_routes_the_usage_pause(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    usage_pause.record_rate_limits(_status(97, resets_at=time.time() + 3600))
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps({"session_id": "d"})))
    dispatch.main(["PreToolUse", "pretooluse-usage-pause"])
    envelope = json.loads(capsys.readouterr().out)
    assert envelope["hookSpecificOutput"]["permissionDecision"] == "ask"


def test_main_fails_open(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def boom(*_args: object, **_kwargs: object) -> dict[str, object]:
        raise RuntimeError("broken")

    monkeypatch.setattr(usage_pause, "evaluate", boom)
    monkeypatch.setattr(sys, "stdin", io.StringIO("{}"))
    usage_pause.main([])
    assert json.loads(capsys.readouterr().out) == {}


def test_dont_ask_mode_advises_instead_of_asking() -> None:
    # In dontAsk mode Claude Code turns an "ask" into a denial, so the pause
    # speaks to the model as context and lets the call run.
    usage_pause.record_rate_limits(_status(93))
    payload = {"session_id": "s", "permission_mode": "dontAsk"}
    envelope = usage_pause.evaluate(payload, now=_NOW)
    output = envelope["hookSpecificOutput"]
    assert isinstance(output, dict)
    assert "permissionDecision" not in output
    assert "five-hour usage is at 93%" in output["additionalContext"]
    assert "save state and stop" in output["additionalContext"]
    # Still once per window.
    assert usage_pause.evaluate(payload, now=_NOW) == {}


@pytest.mark.parametrize(
    "mode", ["default", "acceptEdits", "plan", "bypassPermissions"]
)
def test_other_modes_still_ask(mode: str) -> None:
    usage_pause.record_rate_limits(_status(93))
    envelope = usage_pause.evaluate(
        {"session_id": "s", "permission_mode": mode}, now=_NOW
    )
    output = envelope["hookSpecificOutput"]
    assert isinstance(output, dict)
    assert output["permissionDecision"] == "ask"
