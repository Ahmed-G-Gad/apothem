"""Every hook finishes inside its time limit and none can loop.

Runs the dispatcher the way the CLI install and the vendor contracts run it:
the interpreter names ``dispatch.py`` directly, with a ``PATH`` that holds no
shell, so the run also covers a Windows machine without bash. Each run must
finish well inside the smallest limit any harness gives that event, answer
with one JSON object, and, run again with the same payload, never escalate to
a block or a "keep going" decision.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

_HOOKS = Path(__file__).resolve().parents[2] / "src" / "apothem" / "hooks"
_DISPATCH = _HOOKS / "dispatch.py"

#: The smallest time limit any template gives each event, in seconds.
_LIMITS = {
    "SessionStart": 30,
    "PreToolUse": 30,
    "PostToolUse": 30,
    "PostToolUseFailure": 30,
    "Stop": 60,
}


@pytest.fixture
def env(tmp_path: Path) -> dict[str, str]:
    """Return variables for a project and a home of its own, with none of the host's."""
    project = tmp_path / "project"
    (project / ".apothem").mkdir(parents=True)
    home = tmp_path / "home"
    home.mkdir()
    keep = {
        k: v
        for k, v in os.environ.items()
        if k.upper() in {"SYSTEMROOT", "TEMP", "TMP"}
    }
    return {
        **keep,
        # Only the interpreter's folder: no bash, no git.
        "PATH": str(Path(sys.executable).parent),
        "HOME": str(home),
        "USERPROFILE": str(home),
        "CLAUDE_CONFIG_DIR": str(home / ".claude"),
        "CLAUDE_PROJECT_DIR": str(project),
        "APOTHEM_HOOK_STATE_DIR": str(tmp_path / "state"),
        "PYTHONIOENCODING": "utf-8",
    }


def _run(
    env: dict[str, str],
    args: list[str],
    payload: dict[str, object],
    *,
    contract: str | None = None,
) -> dict[str, object]:
    """Run a hook as a harness does, within the time limit it is registered with."""
    prefix = ["--contract", contract] if contract else []
    limit = _LIMITS[args[0]]
    started = time.monotonic()
    proc = subprocess.run(
        [sys.executable, "-E", "-s", str(_DISPATCH), *prefix, *args],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        timeout=limit,
        check=False,
    )
    elapsed = time.monotonic() - started
    assert proc.returncode == 0, proc.stderr
    assert elapsed < limit, elapsed
    out = proc.stdout.strip()
    if contract == "kiro":
        # Kiro reads plain text, not JSON.
        return {}
    answer = json.loads(out) if out else {}
    assert isinstance(answer, dict)
    return answer


def _never_blocks_or_continues(answer: dict[str, object]) -> None:
    assert answer.get("decision") != "block"
    assert answer.get("continue") is not False
    specific = answer.get("hookSpecificOutput")
    if isinstance(specific, dict):
        assert specific.get("permissionDecision") != "deny"


def test_session_start_without_bash(env: dict[str, str], tmp_path: Path) -> None:
    payload = {"session_id": "s", "source": "startup", "cwd": str(tmp_path / "project")}
    answer = _run(env, ["SessionStart"], payload)
    _never_blocks_or_continues(answer)
    specific = answer["hookSpecificOutput"]
    assert isinstance(specific, dict)
    assert specific["hookEventName"] == "SessionStart"


def test_post_tool_use_repeats_without_escalating(
    env: dict[str, str], tmp_path: Path
) -> None:
    project = tmp_path / "project"
    payload = {
        "session_id": "s",
        "hook_event_name": "PostToolUse",
        "tool_name": "Read",
        "cwd": str(project),
        "tool_response": "x",
        "duration_ms": 5,
    }
    message = "posttooluse-proactive-compaction"
    for _ in range(3):
        _never_blocks_or_continues(_run(env, ["PostToolUse", message], payload))
    signals = project / ".apothem" / "routing" / "signals.jsonl"
    assert len(signals.read_text(encoding="utf-8").splitlines()) == 3


def test_failed_tool_call_is_recorded_within_the_limit(
    env: dict[str, str], tmp_path: Path
) -> None:
    project = tmp_path / "project"
    payload = {
        "session_id": "s",
        "hook_event_name": "PostToolUseFailure",
        "tool_name": "Bash",
        "tool_input": {"command": "npm test"},
        "tool_use_id": "toolu_1",
        "cwd": str(project),
        "error": "Exit code 1",
        "is_interrupt": False,
        "duration_ms": 5,
    }
    message = "posttoolusefailure-execution-signals"
    assert _run(env, ["PostToolUseFailure", message], payload) == {}
    signals = project / ".apothem" / "routing" / "signals.jsonl"
    [line] = signals.read_text(encoding="utf-8").splitlines()
    assert json.loads(line)["outcome"] == "error"


def test_usage_pause_without_a_usage_file_is_silent(env: dict[str, str]) -> None:
    message = "pretooluse-usage-pause"
    payload = {"session_id": "s", "tool_name": "Read", "tool_input": {}}
    assert _run(env, ["PreToolUse", message], payload) == {}


def test_stop_reentry_never_continues(env: dict[str, str]) -> None:
    env = {
        **env,
        "APOTHEM_SESSION_END_ENABLED": "1",
        "APOTHEM_SESSION_END_MIN_STOPS": "1",
    }
    message = "stop"
    payload = {"session_id": "s", "stop_hook_active": True}
    for _ in range(3):
        assert _run(env, ["Stop", message], payload) == {}


@pytest.mark.parametrize("contract", ["copilot", "grok-build", "kiro", "codebuddy"])
def test_contract_session_start_without_bash(
    env: dict[str, str], tmp_path: Path, contract: str
) -> None:
    payload = {"session_id": "s", "source": "startup", "cwd": str(tmp_path / "project")}
    _never_blocks_or_continues(_run(env, ["SessionStart"], payload, contract=contract))
