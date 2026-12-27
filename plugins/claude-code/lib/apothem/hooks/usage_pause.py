"""PreToolUse handler that asks the user before the next step once usage is high.

Why this handler exists. A long session can run a subscription's five-hour or
weekly usage allowance to its end in the middle of a task. The profile setting
``orchestration.limits.pause_at_usage_percent`` (default 90; null turns it off)
names the point at which the session should stop and ask the user before it
spends more. ``pause_at_five_hour_percent``, ``pause_at_seven_day_percent`` and
``pause_at_spend_percent`` give one window a point of its own (null: the general
point; false: never ask for that window).

How it works. Claude Code gives usage only to the status line: its input JSON
carries ``rate_limits.five_hour``, ``rate_limits.seven_day`` and, behind a
gateway, ``rate_limits.spend_limit``, each with ``used_percentage`` (0 to 100)
and ``resets_at`` (Unix seconds). Apothem's status line script calls
:func:`record_rate_limits` to save those windows in the shared per-user state
directory (``hook_state_dir(..., shared=True)``): the status line runs without
``CLAUDE_PLUGIN_DATA`` and a plugin hook runs with it, so both must skip it to
name one file. This PreToolUse handler reads that file; when a window that has
not yet reset is at or above the pause point, it answers
``permissionDecision: "ask"`` with a plain reason, so Claude Code shows the user
a confirmation before the tool runs.

What it guarantees.

* **Asks, never denies.** The user approves the step to keep going. In a
  ``dontAsk`` session, where Claude Code would turn the question into a
  denial, the same text goes to the model as context instead.
* **Holds until answered.** Each question leaves an ``open`` marker named after
  its tool call, and every other call of the session, a subagent's included,
  asks too. The approval is seen when the asked call has run: the post-tool
  hooks hand their payload to :func:`record_approval`, which settles the window
  (its kind and reset time) for the session. A settled window is not asked
  about again.
* **Never loops.** The session waits for as long as a question is on screen. A
  conversation or subagent waits on its own question too, so one that asks
  again was refused. When one of them has asked :data:`_MAX_OPEN_ASKS` times,
  the window settles by itself and its next call goes ahead with advice for
  the model. Calls made together count as one time. So a
  ``-p`` run with no one to answer, where Claude Code denies each call that
  asks, is held up that many times at most. A payload with no ``tool_use_id``
  could never be matched to its approval, so there the window settles on the
  question.
* **Fail-open.** No usage file, no profile, an unreadable file or any error
  gives the bare ``{}`` (no decision), and the tool call goes ahead.
* **Cheap when idle.** The CLI install's hook command runs
  ``hooks/dispatch.py PreToolUse pretooluse-usage-pause``; the dispatcher checks
  for the usage file before any other import and answers ``{}`` at once when
  there is none, so the common case costs only the interpreter start. The
  plugin's bash bootstrap makes the same check before Python starts. With the
  pause off for every window the status line deletes the file and writes no new
  one, so a status line that keeps running does not undo the shortcut. The
  post-tool hooks check for the folder of open questions, which exists only
  while one is open.
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import sys
import tempfile
import time
from collections.abc import Mapping
from pathlib import Path
from typing import Final

_LIB_DIR: Final[Path] = Path(__file__).resolve().parent / "lib"
if str(_LIB_DIR) not in sys.path:
    sys.path.insert(0, str(_LIB_DIR))

from orchestration_settings import USAGE_KEY, load_settings  # noqa: E402
from orchestration_settings import (  # noqa: E402
    USAGE_WINDOW_LABELS as WINDOW_LABELS,
)
from state_dir import (  # noqa: E402
    OPEN_ASKS_PARTS,
    SHARED_RECORD_TTL_SECONDS,
    USAGE_FILE_PARTS,
    hook_state_dir,
    session_key,
    shared_open_asks_text,
    shared_usage_file_text,
)

#: Hook state directory name (shared with the status line).
_STATE_DIRNAME: Final[str] = USAGE_FILE_PARTS[0]
_USAGE_FILE: Final[str] = USAGE_FILE_PARTS[1]


def usage_file_text() -> str:
    """Return the usage file's path as text."""
    return shared_usage_file_text()


__all__ = [
    "WINDOW_LABELS",
    "build_envelope",
    "evaluate",
    "high_windows",
    "main",
    "record_approval",
    "record_rate_limits",
    "usage_file_text",
]

#: Times one conversation or subagent asks about a window before it settles.
_MAX_OPEN_ASKS: Final[int] = 3
#: Calls of one asker within this time of the first count as made together.
_TOGETHER_SECONDS: Final[float] = 2.0


def _usage_path() -> Path:
    return hook_state_dir(_STATE_DIRNAME, shared=True) / _USAGE_FILE


def _write_json(path: Path, payload: object) -> None:
    """Write *payload* to *path* atomically (temp file, then rename)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(payload, separators=(",", ":")) + "\n").encode("utf-8")
    handle, tmp_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(handle, "wb") as tmp_file:
            tmp_file.write(data)
        os.replace(tmp_path, path)  # noqa: PTH105 - same-filesystem atomic rename
    finally:
        with contextlib.suppress(FileNotFoundError):
            tmp_path.unlink()


def _number(value: object) -> float | None:
    if isinstance(value, int | float) and not isinstance(value, bool):
        return float(value)
    return None


def record_rate_limits(payload: object) -> bool:
    """Save how much of each usage window is spent, for the hook to read.

    Apothem's status line calls this with its JSON input. Only windows with a
    numeric ``used_percentage`` and ``resets_at`` are kept. A payload without
    ``rate_limits``, as before the first reply or without a subscription, leaves
    the saved file alone. Never raises.

    With the pause off for every window the saved file is deleted instead.
    Without that file ``dispatch.py`` and ``lib/bootstrap.sh`` answer every tool
    call without loading this handler.

    Args:
        payload: The status line's JSON input.

    Returns:
        False when nothing was written, whatever the reason.
    """
    try:
        rate_limits = payload.get("rate_limits") if isinstance(payload, dict) else None
        if not isinstance(rate_limits, dict):
            return False
        if not load_settings().usage_points():
            with contextlib.suppress(FileNotFoundError):
                Path(usage_file_text()).unlink()
            return False
        windows: dict[str, dict[str, float]] = {}
        for name in WINDOW_LABELS:
            window = rate_limits.get(name)
            if not isinstance(window, dict):
                continue
            used = _number(window.get("used_percentage"))
            resets = _number(window.get("resets_at"))
            if used is None or resets is None:
                continue
            windows[name] = {"used_percentage": used, "resets_at": resets}
        if not windows:
            return False
        _write_json(_usage_path(), {"windows": windows, "written_at": time.time()})
        return True
    except Exception:  # noqa: BLE001, RUF100 - the status line must never break
        return False


def high_windows(
    points: Mapping[str, tuple[int, str]],
    *,
    now: float | None = None,
    path: Path | None = None,
) -> list[tuple[str, float, float]]:
    """List the usage windows that have reached their pause point.

    A window whose reset time has passed is left out, since its figure is old.

    Args:
        points: What ``OrchestrationSettings.usage_points()`` returned. A window it does
            not name never pauses.
        now: The current time, for tests; None reads the clock.
        path: The file with the saved figures; None means the user's own.

    Returns:
        The name, the used percentage and the reset time of each window, highest use
        first; empty when nothing is saved.
    """
    current = time.time() if now is None else now
    try:
        data = json.loads((path or _usage_path()).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    windows = data.get("windows") if isinstance(data, dict) else None
    if not isinstance(windows, dict):
        return []
    found: list[tuple[str, float, float]] = []
    for name, window in windows.items():
        if name not in points or not isinstance(window, dict):
            continue
        used = _number(window.get("used_percentage"))
        resets = _number(window.get("resets_at"))
        if used is None or resets is None or resets <= current:
            continue
        if used >= points[name][0]:
            found.append((name, used, resets))
    return sorted(found, key=lambda item: -item[1])


def _reset_text(resets_at: float) -> str:
    """Return the local reset time as a short phrase."""
    stamp = time.localtime(resets_at)
    if time.strftime("%Y-%m-%d", stamp) == time.strftime("%Y-%m-%d"):
        return time.strftime("%H:%M", stamp)
    return time.strftime("%a %d %b %H:%M", stamp)


#: Permission modes in which nobody answers a prompt: Claude Code denies every
#: call that would ask, so the pause speaks to the model instead of asking.
NO_PROMPT_MODES: Final[frozenset[str]] = frozenset({"dontAsk"})


#: Tools Claude Code runs without showing the question; the finished call would
#: read as an approval nobody gave (a subagent handing in its report).
_NEVER_PROMPTED: Final[frozenset[str]] = frozenset({"SubagentHandback"})

#: What the advice adds when Claude Code would deny every question.
_NO_PROMPT_TEXT: Final[str] = " No one can answer a question in this session, so"
#: What the advice adds when the questions asked so far got no answer.
_UNANSWERED_TEXT: Final[str] = " The question got no answer, so"


def build_envelope(
    window: str,
    used: float,
    resets_at: float,
    point: tuple[int, str],
    *,
    advise: str = "",
) -> dict[str, object]:
    """Return the envelope for one window: ``ask``, or advice for the model.

    Args:
        window: The window's name in Claude Code's payload.
        used: The share used, in percent.
        resets_at: When the window resets, in Unix seconds.
        point: The pause point and the ``limits`` key that set it.
        advise: Why nobody answers; when given, the envelope carries the text as
            context, the tool call runs, and the model is told to stop at a safe point.

    Returns:
        The JSON object to print.
    """
    threshold, key = point
    label = WINDOW_LABELS.get(window, window)
    off = "null" if key == USAGE_KEY else "false"
    reason = (
        f"Apothem usage pause: your {label} usage is at {used:.0f}% "
        f"(the pause point is {threshold}%). Approve to continue, or stop here "
        f"and pick up after it resets at {_reset_text(resets_at)}. Change the "
        f"pause point with 'apothem profile set orchestration.limits.{key} "
        f"<percent>', or set it to {off} to turn the question off."
    )
    if advise:
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "additionalContext": f"{reason}{advise} finish the current step, "
                "save state and stop.",
            }
        }
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": reason,
        }
    }


def _create_marker(path: Path, now: float) -> bool:
    """Create *path*, dated *now*; return False when it is already there."""
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        return False
    os.close(descriptor)
    os.utime(path, (now, now))
    return True


def _digest(identifier: object) -> str:
    """Return a short file-name part for a call or agent id, or ``""`` without one."""
    if not isinstance(identifier, str) or not identifier:
        return ""
    return hashlib.sha256(identifier.encode("utf-8")).hexdigest()[:16]


def _open_markers(key: str) -> list[Path]:
    """Return the unanswered questions whose marker name starts with *key*."""
    return list(Path(shared_open_asks_text()).glob(f"open-{key}-*.json"))


def _settle(key: str, now: float) -> bool:
    """Settle the window named *key*; return False when it already was.

    Settling ends the questions about the window in this session. The marker
    is created exclusively, so of two calls at the same moment one settles.
    Markers of long-past sessions are deleted then.

    Raises:
        OSError: The marker cannot be written; :func:`main` turns that into no
            decision.
    """
    directory = hook_state_dir(_STATE_DIRNAME, shared=True)
    name = f"asked-{key}.json"
    settled = _create_marker(directory / name, now)
    for marker in _open_markers(key):
        with contextlib.suppress(OSError):
            marker.unlink()
    if settled:
        _purge_markers(directory, now, keep=name)
    # The folder's existence is what the post-tool hooks check, so an empty
    # one goes; one that still holds another window's question stays.
    with contextlib.suppress(OSError):
        Path(shared_open_asks_text()).rmdir()
    return settled


def _purge_markers(directory: Path, now: float, *, keep: str) -> None:
    """Delete the markers of old questions, except the one named *keep*."""
    for pattern in ("asked-*.json", f"{OPEN_ASKS_PARTS[1]}/open-*.json"):
        with contextlib.suppress(OSError):
            for entry in directory.glob(pattern):
                if entry.name == keep:
                    continue
                with contextlib.suppress(OSError):
                    if entry.stat().st_mtime < now - SHARED_RECORD_TTL_SECONDS:
                        entry.unlink()


def _open_question(key: str, asker: str, call: str, now: float) -> bool:
    """Note that *call* asks about the window *key*; False when asking must end.

    *asker* is the conversation or subagent the call belongs to. A second hook
    that runs for the same call (the plugin beside a CLI install) finds the
    marker and asks too, without counting twice.
    """
    name = f"open-{key}-{asker}-{call}.json"
    # One round is the calls made together; a refused asker comes back in another.
    asked: dict[str, float] = {}
    for marker in _open_markers(f"{key}-{asker}"):
        with contextlib.suppress(OSError):
            asked[marker.name] = marker.stat().st_mtime
    if name in asked:
        return True
    rounds, start = 0, float("-inf")
    for asked_at in [*sorted(asked.values()), now]:
        if asked_at - start > _TOGETHER_SECONDS:
            rounds, start = rounds + 1, asked_at
    if rounds > _MAX_OPEN_ASKS:
        return False
    folder = Path(shared_open_asks_text())
    for _ in range(3):
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        # Another call may remove the empty folder in between: try again.
        with contextlib.suppress(FileNotFoundError):
            _create_marker(folder / name, now)
            return True
    return False


def record_approval(
    payload: dict[str, object] | None, *, now: float | None = None
) -> bool:
    """Settle the window whose question the finished call in *payload* answered.

    A call that asked and then ran was approved, whether it succeeded or
    failed; a refused call never reaches the post-tool events. With no open
    question this is one existence check.

    Args:
        payload: The post-tool hook's stdin object, or None.
        now: The current time in seconds since the epoch; None reads the clock.

    Returns:
        True when the call had an open question.
    """
    folder = Path(shared_open_asks_text())
    if not folder.is_dir() or not isinstance(payload, dict):
        return False
    call = _digest(payload.get("tool_use_id"))
    if not call:
        return False
    prefix, suffix = f"open-{session_key(payload.get('session_id'))}-", f"-{call}.json"
    found = False
    for marker in folder.glob(f"open-*{suffix}"):
        if marker.name.startswith(prefix):
            key, _asker = marker.name[len("open-") : -len(suffix)].rsplit("-", 1)
            _settle(key, time.time() if now is None else now)
            found = True
    return found


def evaluate(
    payload: dict[str, object] | None, *, now: float | None = None
) -> dict[str, object]:
    """Return the ``ask`` envelope when usage is at the pause point, else ``{}``.

    Args:
        payload: The hook's stdin object, or None.
        now: The current time in seconds since the epoch; None reads the clock.

    Returns:
        The JSON object to print. A window is asked about until one question is
        approved, or until asking ends by itself, and then not again before it resets.
    """
    current = time.time() if now is None else now
    if not Path(usage_file_text()).is_file():
        return {}
    points = load_settings().usage_points()
    windows = high_windows(points, now=current) if points else []
    if not windows:
        return {}
    data = payload if isinstance(payload, dict) else {}
    if data.get("tool_name") in _NEVER_PROMPTED:
        return {}
    session = session_key(data.get("session_id"))
    call = _digest(data.get("tool_use_id"))
    asker = _digest(data.get("agent_id")) or "main"
    directory = hook_state_dir(_STATE_DIRNAME, shared=True)
    for window, used, resets_at in windows:
        key = f"{session}-{window}-{int(resets_at)}"
        if (directory / f"asked-{key}.json").exists():
            continue
        advise = ""
        if data.get("permission_mode") in NO_PROMPT_MODES:
            advise = _NO_PROMPT_TEXT
        elif call and not _open_question(key, asker, call, current):
            advise = _UNANSWERED_TEXT
        if (advise or not call) and not _settle(key, current):
            continue
        return build_envelope(window, used, resets_at, points[window], advise=advise)
    return {}


def _read_payload() -> dict[str, object] | None:
    """Return the JSON object on stdin, or None when there is none."""
    try:
        if sys.stdin.isatty():
            return None
        raw = sys.stdin.read()
    except (OSError, ValueError):
        return None
    if not raw.strip():
        return None
    try:
        parsed = json.loads(raw)
    except ValueError:
        return None
    return parsed if isinstance(parsed, dict) else None


def main(argv: list[str] | None = None) -> None:
    """Print one JSON object. Never raises, so a fault here never blocks a tool.

    ``argv`` is accepted for parity with the sibling handlers and unused.

    Args:
        argv: Not used; every handler the dispatcher starts takes it.
    """
    del argv
    try:
        envelope = evaluate(_read_payload())
    except Exception:  # noqa: BLE001, RUF100 - fail-open: a pause bug never blocks a tool
        envelope = {}
    sys.stdout.write(json.dumps(envelope, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
