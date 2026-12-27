"""Tests for what the status line records for the hooks, across environments.

Claude Code runs the user's ``statusLine`` command without
``CLAUDE_PLUGIN_DATA`` (it is not a plugin hook) and runs the plugin's hooks
with it. The usage windows and the context-window size the status line saves
must therefore land in one shared per-user folder that both environments name:

* the usage pause (PreToolUse) reads the windows the status line wrote;
* the compaction tracker (PostToolUse) reads the window size the status line
  wrote for the session, and uses the profile's percentages of it;
* the CLI install's hook (``dispatch.py PreToolUse pretooluse-usage-pause``)
  answers ``{}`` before loading the dispatcher or the handler when no usage
  file exists.
"""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

_SRC = Path(__file__).resolve().parents[2] / "src" / "apothem"
_HOOKS_DIR = _SRC / "hooks"
for _path in (_HOOKS_DIR, _HOOKS_DIR / "lib", _SRC / "statuslines"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import orchestration_settings as orch  # noqa: E402
import proactive_compaction_tracker as pct  # noqa: E402
import render  # noqa: E402
import state_dir  # noqa: E402
import usage_pause  # noqa: E402

_WINDOW_ENVS = (pct.CONTEXT_WINDOW_ENV, "CLAUDE_CODE_AUTO_COMPACT_WINDOW")


@pytest.fixture
def user_state(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Resolve the state root the way an install does: no override variable.

    ``XDG_STATE_HOME`` names a per-test folder so the shared root is known;
    the plugin data folder is set or cleared by each phase of a test.
    """
    monkeypatch.delenv(state_dir.OVERRIDE_ENV, raising=False)
    monkeypatch.delenv("CLAUDE_PLUGIN_DATA", raising=False)
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "xdg"))
    for name in _WINDOW_ENVS:
        monkeypatch.delenv(name, raising=False)
    profile = tmp_path / "profile.yaml"
    monkeypatch.setattr(orch, "profile_path", lambda: profile)
    return tmp_path / "xdg" / "apothem"


def _status_line(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    payload: dict[str, object],
) -> None:
    """Run the status line as Claude Code does: no plugin data folder."""
    monkeypatch.delenv("CLAUDE_PLUGIN_DATA", raising=False)
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))
    assert render.main() == 0
    capsys.readouterr()


def _as_plugin_hook(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Give the process the variable Claude Code exports to plugin hooks."""
    monkeypatch.setenv("CLAUDE_PLUGIN_DATA", str(tmp_path / "plugin-data"))


def test_usage_written_by_the_status_line_reaches_the_plugin_hook(
    user_state: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    resets = time.time() + 3600
    _status_line(
        monkeypatch,
        capsys,
        {
            "session_id": "s1",
            "workspace": {"project_dir": str(tmp_path)},
            "rate_limits": {"five_hour": {"used_percentage": 95, "resets_at": resets}},
        },
    )
    assert (user_state / "usage" / "rate-limits.json").is_file()

    _as_plugin_hook(monkeypatch, tmp_path)
    # Plugin-scoped state still goes to the plugin data folder...
    assert state_dir.hook_state_dir("x") == tmp_path / "plugin-data" / "state" / "x"
    # ...but the usage file is the shared one, so the pause fires.
    assert Path(usage_pause.usage_file_text()) == (
        user_state / "usage" / "rate-limits.json"
    )
    envelope = usage_pause.evaluate({"session_id": "s1"})
    output = envelope["hookSpecificOutput"]
    assert isinstance(output, dict)
    assert output["permissionDecision"] == "ask"


def test_the_override_still_wins_for_shared_state(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv(state_dir.OVERRIDE_ENV, str(tmp_path / "override"))
    monkeypatch.setenv("CLAUDE_PLUGIN_DATA", str(tmp_path / "plugin-data"))
    assert Path(usage_pause.usage_file_text()) == (
        tmp_path / "override" / "usage" / "rate-limits.json"
    )


def test_window_size_written_by_the_status_line_reaches_the_tracker(
    user_state: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _status_line(
        monkeypatch,
        capsys,
        {
            "session_id": "s2",
            "workspace": {"project_dir": str(tmp_path)},
            "context_window": {"context_window_size": 100_000},
        },
    )
    _as_plugin_hook(monkeypatch, tmp_path)
    assert pct.context_window("s2") == 100_000
    assert pct.context_window("another-session") is None

    # 60,000 tokens is under the fixed 120,000 mark but past 50% of the
    # recorded 100,000 window: the first advisory fires from the percentage.
    transcript = tmp_path / "session.jsonl"
    usage = {"input_tokens": 60_000}
    transcript.write_text(
        json.dumps({"message": {"usage": usage}}) + "\n", encoding="utf-8"
    )
    envelope = pct.evaluate({"session_id": "s2", "transcript_path": str(transcript)})
    context = envelope["hookSpecificOutput"]
    assert isinstance(context, dict)
    assert "60% of the window" in str(context["additionalContext"])


def test_without_a_known_size_the_fixed_marks_apply(
    user_state: Path, tmp_path: Path
) -> None:
    transcript = tmp_path / "session.jsonl"
    transcript.write_text(
        json.dumps({"message": {"usage": {"input_tokens": 60_000}}}) + "\n",
        encoding="utf-8",
    )
    assert pct.evaluate({"session_id": "s3", "transcript_path": str(transcript)}) == {}


def test_an_environment_window_wins_over_the_recorded_size(
    user_state: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert pct.record_context_window(
        {"session_id": "s4", "context_window": {"context_window_size": 200_000}}
    )
    assert pct.context_window("s4") == 200_000
    monkeypatch.setenv(pct.CONTEXT_WINDOW_ENV, "50000")
    assert pct.context_window("s4") == 50_000


@pytest.mark.parametrize(
    "payload",
    [
        {"context_window": {"context_window_size": 200_000}},
        {"session_id": "", "context_window": {"context_window_size": 200_000}},
        {"session_id": "s5", "context_window": {"context_window_size": 0}},
        {"session_id": "s5", "context_window": {"context_window_size": True}},
        {"session_id": "s5", "context_window": {}},
        {"session_id": "s5"},
    ],
)
def test_a_payload_without_a_size_or_session_records_nothing(
    user_state: Path, payload: dict[str, object]
) -> None:
    assert pct.record_context_window(payload) is False


def test_an_unchanged_size_is_not_written_again(user_state: Path) -> None:
    payload = {"session_id": "s6", "context_window": {"context_window_size": 1000}}
    assert pct.record_context_window(payload) is True
    assert pct.record_context_window(payload) is False


def test_a_1m_model_records_the_auto_compact_window_claude_code_measures(
    user_state: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """On a 1M-token model the advice must come before the session compacts.

    Claude Code's ``used_percentage`` is ``total_input_tokens`` over its
    auto-compact window, which on a 1,000,000-token model is about 400,000 by
    default. Recording ``context_window_size`` would put the 50% and 75% marks
    at 500,000 and 750,000 tokens, past the point where the session compacts.
    """
    _status_line(
        monkeypatch,
        capsys,
        {
            "session_id": "s7",
            "workspace": {"project_dir": str(tmp_path)},
            "context_window": {
                "context_window_size": 1_000_000,
                "total_input_tokens": 100_000,
                "used_percentage": 25,
            },
        },
    )
    _as_plugin_hook(monkeypatch, tmp_path)
    assert pct.context_window("s7") == 400_000

    # 220,000 tokens is 22% of the full million (no advice) but 55% of the
    # window Claude Code measures against: the save-state advice fires.
    transcript = tmp_path / "session.jsonl"
    transcript.write_text(
        json.dumps({"message": {"usage": {"input_tokens": 220_000}}}) + "\n",
        encoding="utf-8",
    )
    envelope = pct.evaluate({"session_id": "s7", "transcript_path": str(transcript)})
    context = envelope["hookSpecificOutput"]
    assert isinstance(context, dict)
    assert "55% of the window" in str(context["additionalContext"])


@pytest.mark.parametrize(
    ("context", "expected"),
    [
        # A percentage of the full window, rounded to a whole percent (15,500 of
        # 200,000 is 7.75%): the full size, not 15,500 * 100 / 8.
        (
            {
                "context_window_size": 200_000,
                "total_input_tokens": 15_500,
                "used_percentage": 8,
            },
            200_000,
        ),
        # Auto-compact window smaller than the full one.
        (
            {
                "context_window_size": 1_000_000,
                "total_input_tokens": 200_000,
                "used_percentage": 50,
            },
            400_000,
        ),
        # No percentage yet (null early in a session), or zero: the full size.
        (
            {
                "context_window_size": 1_000_000,
                "total_input_tokens": 0,
                "used_percentage": None,
            },
            1_000_000,
        ),
        (
            {
                "context_window_size": 1_000_000,
                "total_input_tokens": 1_000,
                "used_percentage": 0,
            },
            1_000_000,
        ),
        ({"context_window_size": 1_000_000}, 1_000_000),
        # Never more than the full window, whatever the percentage implies.
        (
            {
                "context_window_size": 200_000,
                "total_input_tokens": 100_000,
                "used_percentage": 10,
            },
            200_000,
        ),
        # A percentage without the full size still names the window.
        ({"total_input_tokens": 90_000, "used_percentage": 45}, 200_000),
        ({}, None),
        ({"context_window_size": True}, None),
    ],
)
def test_measured_window(context: dict[str, object], expected: int | None) -> None:
    assert pct.measured_window(context) == expected


def test_a_changed_window_is_written_again(user_state: Path) -> None:
    early = {
        "session_id": "s8",
        "context_window": {"context_window_size": 1_000_000, "used_percentage": None},
    }
    later = {
        "session_id": "s8",
        "context_window": {
            "context_window_size": 1_000_000,
            "total_input_tokens": 40_000,
            "used_percentage": 10,
        },
    }
    assert pct.record_context_window(early) is True
    assert pct.context_window("s8") == 1_000_000
    assert pct.record_context_window(later) is True
    assert pct.context_window("s8") == 400_000


def test_a_null_pause_point_keeps_no_usage_file(
    user_state: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """With the pause off, the status line leaves the CLI hook's shortcut open.

    The CLI install's hook answers before loading its handler only while no
    usage file exists; a status line that kept writing the file would make
    every tool call load the whole dispatcher for a pause that is off.
    """
    resets = time.time() + 3600
    payload = {
        "session_id": "s9",
        "workspace": {"project_dir": str(tmp_path)},
        "rate_limits": {"five_hour": {"used_percentage": 95, "resets_at": resets}},
    }
    usage = user_state / "usage" / "rate-limits.json"
    _status_line(monkeypatch, capsys, payload)
    assert usage.is_file()

    (tmp_path / "profile.yaml").write_text(
        "orchestration:\n  limits:\n    pause_at_usage_percent: null\n",
        encoding="utf-8",
    )
    _status_line(monkeypatch, capsys, payload)
    assert not usage.exists(), "the status line kept the usage file with the pause off"
    assert usage_pause.record_rate_limits(payload) is False
    assert not usage.exists()

    result = _run_cli_install_hook(tmp_path, user_state, "-X", "importtime")
    assert result.returncode == 0, result.stderr[-2000:]
    assert json.loads(result.stdout) == {}
    imported = {
        line.rsplit("|", 1)[-1].strip()
        for line in result.stderr.splitlines()
        if line.startswith("import time:")
    }
    assert "usage_pause" not in imported

    # Turning the pause back on records the windows again.
    (tmp_path / "profile.yaml").write_text(
        "orchestration:\n  limits:\n    pause_at_usage_percent: 90\n",
        encoding="utf-8",
    )
    _status_line(monkeypatch, capsys, payload)
    assert usage.is_file()


def _run_cli_install_hook(
    tmp_path: Path, state: Path, *extra: str
) -> subprocess.CompletedProcess[str]:
    """Run the hook as an install registers it, without a plugin's data folder."""
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {state_dir.OVERRIDE_ENV, "CLAUDE_PLUGIN_DATA"}
    }
    env[state_dir.OVERRIDE_ENV] = str(state)
    env["HOME"] = env["USERPROFILE"] = str(tmp_path / "home")
    return subprocess.run(
        [
            sys.executable,
            "-E",
            "-s",
            *extra,
            str(_HOOKS_DIR / "dispatch.py"),
            "PreToolUse",
            "pretooluse-usage-pause",
        ],
        input=json.dumps({"session_id": "cli"}),
        capture_output=True,
        text=True,
        env=env,
        cwd=tmp_path,
        check=False,
    )


def test_cli_install_hook_answers_without_its_handler_when_no_usage_file(
    tmp_path: Path,
) -> None:
    result = _run_cli_install_hook(tmp_path, tmp_path / "state", "-X", "importtime")
    assert result.returncode == 0, result.stderr[-2000:]
    assert json.loads(result.stdout) == {}
    imported = {
        line.rsplit("|", 1)[-1].strip()
        for line in result.stderr.splitlines()
        if line.startswith("import time:")
    }
    assert "usage_pause" not in imported
    assert "events" not in imported
    assert "pathlib" not in imported


def test_cli_install_hook_asks_when_usage_is_high(tmp_path: Path) -> None:
    state = tmp_path / "state"
    usage = state / "usage" / "rate-limits.json"
    usage.parent.mkdir(parents=True)
    windows = {"five_hour": {"used_percentage": 96, "resets_at": time.time() + 3600}}
    usage.write_text(json.dumps({"windows": windows}), encoding="utf-8")
    result = _run_cli_install_hook(tmp_path, state)
    assert result.returncode == 0, result.stderr[-2000:]
    envelope = json.loads(result.stdout)
    assert envelope["hookSpecificOutput"]["permissionDecision"] == "ask"


def test_cli_install_hook_honors_the_kill_switch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("APOTHEM_HOOKS_DISABLE", "1")
    result = _run_cli_install_hook(tmp_path, tmp_path / "state")
    assert result.returncode == 0, result.stderr[-2000:]
    assert result.stdout == ""


@pytest.mark.parametrize(
    ("encoding", "shown"),
    [
        ("utf-8", "[Phase 1 - Überblick | نشر الإصدار | 0 inquiries]"),
        ("cp1252", "[Phase 1 - berblick |   | 0 inquiries]"),
    ],
)
def test_the_line_keeps_letters_only_on_a_utf8_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, encoding: str, shown: str
) -> None:
    parts = render.StatuslineParts("Phase 1 — Überblick", "نشر\x1b الإصدار", 0)
    monkeypatch.setattr(render, "gather", lambda plans_dir: parts)
    monkeypatch.setattr(render, "_read_payload", dict)
    raw = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(raw, encoding=encoding))
    assert render.main() == 0
    sys.stdout.flush()
    line = raw.getvalue().decode(encoding).rstrip("\r\n")
    assert line.replace("\x1b", "") == shown
