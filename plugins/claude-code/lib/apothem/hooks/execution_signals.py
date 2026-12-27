"""Per-tool-call execution signals and the opt-in learning capture.

Why this module exists. Model routing by execution (``orchestration.routing``
strategy ``execution`` or ``composite``) needs to know how tool calls went: which
tool ran, how long it took, whether it failed, and on which model. The harness
hands exactly that to a ``PostToolUse`` hook, so the compaction tracker, which
already runs on every tool call, passes each payload here. Claude Code sends a
failed call to a separate ``PostToolUseFailure`` event instead of
``PostToolUse``; that event runs this module directly (:func:`main`), so a
failure is recorded on Claude Code too.

Two outputs, each behind its own profile switch:

* **Execution signal** (``orchestration.blender``, default on). One JSON object
  per tool call is appended to ``<workspace>/routing/signals.jsonl``, where the
  workspace is the folder the profile's ``workspace`` block names
  (``<project>/.apothem`` by default)::

      {"ts": "2026-12-21T10:00:00Z", "session": "...", "tool": "Bash",
       "duration_ms": 1520, "outcome": "ok", "model": "claude-..."}

  ``duration_ms`` and ``model`` are ``null`` when the harness does not give
  them, or when a subagent made the call and the harness does not name its
  model. ``outcome`` is ``ok``, ``error`` or ``interrupted``. ``apothem
  routing`` reads the file. Nothing is written unless the project already has
  a ``.apothem/`` folder or the named workspace exists, so a repository that
  never used Apothem gets no new folder. The file is rotated to ``signals.jsonl.1`` past
  :data:`MAX_SIGNAL_BYTES`.
* **Learning capture** (``enforcement.learning_loop``, default off). A failed
  tool call is recorded as one ``observation`` signal (tags
  ``<tool>-failure`` and ``tool-failure``, plus the subagent that made the
  call) through ``apothem.lib.learning.capture_event``, into the workspace's
  ``learning/`` store, so the recurring failures of one tool become a pattern
  the learning loop can promote. An interrupted call is not captured. The
  capture needs the ``apothem``
  package; where it cannot be imported the capture is skipped. Loading that
  package can take seconds, longer than some harnesses allow a hook, so the
  hook starts the capture as a separate background process
  (:func:`start_capture`) and returns at once.

Both are best effort: every error is swallowed, and neither ever changes the
hook's answer.

Three lines for the session start come from here too: :func:`record_notice`
names the command that records a correction on this install,
:func:`lessons_notice` names the lessons file to read, and
:func:`review_notice` says that captured lessons wait for a review.

One hook answer comes from this module: :func:`failure_advice`. When one tool fails
``orchestration.routing.failure_streak`` times in a row in a session, it gives
one line that says to find the cause and names the next step up, effort or
model tier. The routing strategy must be ``execution`` or ``composite``.
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import sys
import time
from pathlib import Path
from types import ModuleType
from typing import Final

_HOOKS_DIR: Final[Path] = Path(__file__).resolve().parent
_LIB_DIR: Final[Path] = _HOOKS_DIR / "lib"
if str(_LIB_DIR) not in sys.path:
    sys.path.insert(0, str(_LIB_DIR))

from orchestration_settings import (  # noqa: E402
    block_settings,
    enforcement_flag,
    load_settings,
    workspace_dir,
)
from state_dir import shared_open_asks_text  # noqa: E402

__all__ = [
    "FAILURE_EVENT",
    "MAX_SIGNAL_BYTES",
    "SIGNALS_RELATIVE",
    "capture_learning",
    "classify_outcome",
    "failure_advice",
    "latest_model",
    "lessons_notice",
    "main",
    "observe",
    "project_workspace",
    "record_notice",
    "record_signal",
    "review_notice",
    "start_capture",
]

#: The Claude Code event that reports a failed tool call (``PostToolUse`` fires
#: only after a call that succeeded).
FAILURE_EVENT: Final[str] = "PostToolUseFailure"
#: Where the execution signals land, relative to the workspace folder.
SIGNALS_RELATIVE: Final[tuple[str, ...]] = ("routing", "signals.jsonl")
#: Size past which the signals file is moved to ``signals.jsonl.1`` (the one
#: older copy kept) and a new file is started.
MAX_SIGNAL_BYTES: Final[int] = 5 * 1024 * 1024
#: How much of the transcript's end is read to find the model of the turn.
_MODEL_TAIL_BYTES: Final[int] = 64 * 1024
_DAY_SECONDS: Final[int] = 24 * 60 * 60
#: Words that open the error text a harness returns for a failed tool call.
_ERROR_TEXT = re.compile(r"^\s*(?:<tool_use_error>|error\b|failed\b)", re.IGNORECASE)
_NON_KEBAB = re.compile(r"[^a-z0-9]+")
_KEBAB = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def classify_outcome(payload: dict[str, object] | None) -> str:
    """Say how a tool call ended, from the payload sent after it.

    ``PostToolUseFailure`` names a failure outright, with ``is_interrupt: true``
    for a call that was aborted. Other harnesses send a failed call to their
    normal event. There the response is the error's text, or an object with
    ``is_error``, ``success: false``, ``interrupted`` or an exit code other than
    0.

    Args:
        payload: The hook's JSON input, or None when there was none to read.

    Returns:
        ``ok``, ``error`` or ``interrupted``. A missing payload and anything unknown
        count as ``ok``.

    Example:
        >>> classify_outcome({"tool_response": {"exit_code": 2}})
        'error'
    """
    if not isinstance(payload, dict):
        return "ok"
    if payload.get("hook_event_name") == FAILURE_EVENT or payload.get("error"):
        return "interrupted" if payload.get("is_interrupt") is True else "error"
    response = payload.get("tool_response")
    if isinstance(response, str):
        return "error" if _ERROR_TEXT.match(response) else "ok"
    if isinstance(response, dict):
        if response.get("interrupted") is True:
            return "interrupted"
        if response.get("is_error") is True or response.get("success") is False:
            return "error"
        for key in ("exit_code", "exitCode", "returnCode"):
            code = response.get(key)
            if isinstance(code, int) and not isinstance(code, bool) and code != 0:
                return "error"
    return "ok"


def latest_model(payload: dict[str, object] | None) -> str | None:
    """Return the model that made the call.

    The payload's own ``model`` wins, because inside a subagent it names the
    subagent's. A subagent's call without it stays unknown: the transcript names
    the main thread's model. Otherwise the newest assistant record of the main
    thread decides, read from the last :data:`_MODEL_TAIL_BYTES` bytes of the
    payload's ``transcript_path``.

    Args:
        payload: The hook's JSON input, or None when there was none to read.

    Returns:
        The model id as the harness spells it, or None when it is not known.
    """
    if isinstance(payload, dict):
        named = payload.get("model")
        if isinstance(named, str) and named.strip():
            return named.strip()
        if payload.get("agent_id"):
            return None
    path = payload.get("transcript_path") if isinstance(payload, dict) else None
    if not isinstance(path, str) or not path:
        return None
    try:
        with open(path, "rb") as handle:  # noqa: PTH123 - binary tail read
            handle.seek(0, os.SEEK_END)
            size = handle.tell()
            handle.seek(max(0, size - _MODEL_TAIL_BYTES))
            tail = handle.read()
    except OSError:
        return None
    for line in reversed(tail.splitlines()):
        if b'"model"' not in line or b'"isSidechain":true' in line:
            continue
        try:
            record = json.loads(line)
        except ValueError:
            continue
        message = record.get("message") if isinstance(record, dict) else None
        model = message.get("model") if isinstance(message, dict) else None
        if isinstance(model, str) and model.strip() and model != "<synthetic>":
            return model.strip()
    return None


def project_workspace(payload: dict[str, object] | None) -> Path | None:
    """Return the workspace folder to record in.

    The project is ``CLAUDE_PROJECT_DIR`` when that is set, else the payload's
    ``cwd`` or the nearest folder above it with a workspace or ``.git``. It
    counts when it holds the folder that the profile's ``workspace`` block
    names, or ``.apothem/``, where plans live under every setting.

    Args:
        payload: The hook's JSON input, or None when there was none to read.

    Returns:
        The folder the profile names, which may not exist yet, or None to record
        nothing.
    """
    candidates: list[Path] = []
    env = os.environ.get("CLAUDE_PROJECT_DIR", "").strip()
    if env:
        candidates.append(Path(env))
    cwd = payload.get("cwd") if isinstance(payload, dict) else None
    if isinstance(cwd, str) and cwd.strip():
        start = Path(cwd)
        candidates.extend((start, *start.parents))
    for candidate in candidates:
        workspace = workspace_dir(candidate)
        if workspace.is_dir() or (candidate / ".apothem").is_dir():
            return workspace
        if (candidate / ".git").exists():
            return None
    return None


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _duration(payload: dict[str, object]) -> int | None:
    value = payload.get("duration_ms")
    if isinstance(value, int | float) and not isinstance(value, bool) and value >= 0:
        return int(value)
    return None


def _append_line(path: Path, line: str) -> None:
    """Append *line* to *path*, rotating the file past :data:`MAX_SIGNAL_BYTES`."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with contextlib.suppress(OSError):
        if path.stat().st_size >= MAX_SIGNAL_BYTES:
            os.replace(path, path.with_name(path.name + ".1"))  # noqa: PTH105
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")


def record_signal(
    payload: dict[str, object] | None,
    workspace: Path,
    outcome: str,
    model: str | None,
) -> dict[str, object] | None:
    """Append one record of a tool call to the workspace's signals file.

    Args:
        payload: The hook's JSON input, or None when there was none to read.
        workspace: The folder :func:`project_workspace` returned.
        outcome: What :func:`classify_outcome` returned.
        model: What :func:`latest_model` returned.

    Returns:
        The record, or None when the payload names no tool and nothing was written.
    """
    if not isinstance(payload, dict):
        return None
    tool = payload.get("tool_name")
    if not isinstance(tool, str) or not tool.strip():
        return None
    session = payload.get("session_id")
    entry: dict[str, object] = {
        "ts": _now_iso(),
        "session": session if isinstance(session, str) else None,
        "tool": tool.strip(),
        "duration_ms": _duration(payload),
        "outcome": outcome,
        "model": model,
    }
    target = workspace.joinpath(*SIGNALS_RELATIVE)
    _append_line(target, json.dumps(entry, separators=(",", ":"), ensure_ascii=False))
    return entry


def _bundled_package() -> Path | None:
    """Return the ``apothem`` package folder this hook ships in, or ``None``."""
    package = _HOOKS_DIR.parent
    if package.name == "apothem" and (package / "lib" / "learning.py").is_file():
        return package
    return None


def _import_learning() -> ModuleType | None:
    """Return the ``apothem.lib.learning`` module, or ``None`` when unavailable.

    The Apothem tree this hook ships in comes first (a plugin carries the
    package and its vendored dependencies beside the hooks), so the hook and
    the module are of one version; without one, the interpreter's own packages
    are used. The project folder is never searched.
    """
    package = _bundled_package()
    if package is not None:
        if str(package.parent) not in sys.path:
            sys.path.insert(0, str(package.parent))
        if str(package / "_vendor") not in sys.path:
            sys.path.append(str(package / "_vendor"))
    try:
        import apothem.lib.learning as learning

        return learning
    except ImportError:
        return None


def _agent_name(payload: dict[str, object]) -> str | None:
    """Return the subagent that made the call as a kebab-case name, or ``None``.

    A plugin's agent arrives as ``<plugin>:<agent>``; the agent's own name is
    kept. A name in any other form is dropped, because it names a lessons file.
    """
    value = payload.get("agent_type")
    name = value.rpartition(":")[2].strip() if isinstance(value, str) else ""
    return name if _KEBAB.fullmatch(name) else None


def capture_learning(
    payload: dict[str, object] | None, workspace: Path, outcome: str
) -> bool:
    """Capture a failed tool call into the learning store; return True when written.

    Runs only when ``enforcement.learning_loop`` is on and the call failed (an
    interrupted call says nothing about the tool). The call goes through
    ``apothem.lib.learning.capture_event``, which validates the signal and
    checks the opt-in once more against the full profile. The first tag names
    the tool, because the learning loop groups signals by it.

    Args:
        payload: The post-tool stdin object, or None.
        workspace: The project's workspace folder.
        outcome: What :func:`classify_outcome` returned.

    Returns:
        True when a signal was stored.
    """
    if outcome != "error" or not isinstance(payload, dict):
        return False
    if not enforcement_flag("learning_loop"):
        return False
    tool = payload.get("tool_name")
    if not isinstance(tool, str) or not tool.strip():
        return False
    learning = _import_learning()
    if learning is None:
        return False
    from orchestration_settings import profile_path

    from apothem.lib.data_home import (
        resolve_shared_data_home,
        resolve_workspace_base,
    )
    from apothem.lib.profile import load_profile_file

    profile = load_profile_file(profile_path())
    data_home = resolve_shared_data_home(
        base=resolve_workspace_base(
            workspace=profile.workspace,
            project_root=workspace.parent,
            home=Path.home(),
        ),
        directory_name=profile.workspace.directory_name,
    ).ensure()
    tool_name = tool.strip()
    tag = _NON_KEBAB.sub("-", tool_name.casefold()).strip("-") or "tool"
    use_id = payload.get("tool_use_id")
    stamp = _now_iso()
    unique = use_id if isinstance(use_id, str) and use_id else f"{stamp}-{os.getpid()}"
    event: dict[str, object] = {
        "id": f"tool-{unique}",
        "kind": "observation",
        "summary": f"A {tool_name} call ended with outcome {outcome}.",
        "captured": stamp,
        "tags": [f"{tag}-failure", "tool-failure"],
        "payload": {"tool": tool_name, "outcome": outcome},
        "agent": _agent_name(payload),
    }
    captured = learning.capture_event(event, profile=profile, data_home=data_home)
    return captured is not None


#: The flag that makes :func:`main` run one learning capture from its argv.
_CAPTURE_FLAG: Final[str] = "--capture"


def start_capture(
    payload: dict[str, object] | None, workspace: Path, outcome: str
) -> bool:
    """Start the learning capture for a failed call in the background.

    Returns True when a process was started. The cheap checks run here (a
    failed call, ``enforcement.learning_loop`` on, a tool name), so the
    background process starts only when there is something to capture. It runs
    this file with the same interpreter and isolation flags, is cut off from
    the hook's input and output, and is not waited for.

    Args:
        payload: The post-tool stdin object, or None.
        workspace: The project's workspace folder.
        outcome: What :func:`classify_outcome` returned.

    Returns:
        True when the process was started; it does not say that the capture succeeded.
    """
    if outcome != "error" or not isinstance(payload, dict):
        return False
    if not enforcement_flag("learning_loop"):
        return False
    tool = payload.get("tool_name")
    if not isinstance(tool, str) or not tool.strip():
        return False
    # Imported here: this module loads on every tool call, and only an opted-in
    # capture of a failed call needs it.
    import subprocess

    use_id = payload.get("tool_use_id")
    flags = [
        flag
        for flag, on in (
            ("-E", sys.flags.ignore_environment),
            ("-s", sys.flags.no_user_site),
        )
        if on
    ]
    command = [
        sys.executable,
        *flags,
        str(Path(__file__).resolve()),
        _CAPTURE_FLAG,
        str(workspace),
        outcome,
        tool.strip(),
        use_id if isinstance(use_id, str) else "",
        _agent_name(payload) or "",
    ]
    creationflags = 0
    if os.name == "nt":
        creationflags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) | getattr(
            subprocess, "CREATE_NO_WINDOW", 0
        )
    subprocess.Popen(  # noqa: S603 - fixed argv: this interpreter and this file
        command,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        close_fds=True,
        creationflags=creationflags,
        start_new_session=os.name != "nt",
    )
    return True


def _run_capture(args: list[str]) -> None:
    """Run one learning capture from :func:`start_capture`'s argv."""
    if len(args) != 5:
        return
    workspace, outcome, tool, use_id, agent = args
    payload: dict[str, object] = {"tool_name": tool}
    if use_id:
        payload["tool_use_id"] = use_id
    if agent:
        payload["agent_type"] = agent
    with contextlib.suppress(Exception):
        capture_learning(payload, Path(workspace), outcome)


def _vendor_entry_records(payload: dict[str, object] | None) -> bool:
    """Return True when the host's own Apothem entry also records this call.

    Devin Local imports ``~/.claude/settings.json`` and runs Apothem's own
    registration beside it, so one call reaches this module twice. The own
    registration passes ``--contract``, which marks the payload; the imported
    copy, unmarked, steps aside. A host whose contract does not carry
    PostToolUse (Grok Build) has no second entry, so the imported copy records.
    """
    from vendor_contract import (
        CONTRACT_PAYLOAD_KEY,
        get_contract,
        host_contract_id,
    )

    if isinstance(payload, dict) and payload.get(CONTRACT_PAYLOAD_KEY):
        return False
    host = host_contract_id()
    return bool(host) and "PostToolUse" in get_contract(host).delivers


def _note_usage_approval(payload: dict[str, object] | None) -> None:
    """Hand a finished call to the usage pause when a question is open.

    One existence check while none is, on every tool call.
    """
    if not os.path.isdir(shared_open_asks_text()):  # noqa: PTH112
        return
    import usage_pause

    usage_pause.record_approval(payload)


def observe(payload: dict[str, object] | None) -> None:
    """Record the execution signal and start the learning capture for one call.

    A call the usage pause asked about is reported to it first
    (:func:`usage_pause.record_approval`).

    Never raises. Nothing is written without a workspace
    (:func:`project_workspace`), or when the host's own Apothem entry records
    the same call.

    Args:
        payload: The post-tool stdin object, or None.
    """
    with contextlib.suppress(Exception):
        _note_usage_approval(payload)
    try:
        if _vendor_entry_records(payload):
            return
        workspace = project_workspace(payload)
        if workspace is None:
            return
        outcome = classify_outcome(payload)
        if load_settings().values.get("blender"):
            with contextlib.suppress(Exception):
                record_signal(payload, workspace, outcome, latest_model(payload))
        with contextlib.suppress(Exception):
            start_capture(payload, workspace, outcome)
    except Exception:  # noqa: BLE001, RUF100 - best effort: a signal never breaks a hook
        return


#: Hook state folder with one file per session: failures in a row by tool.
_STREAK_DIRNAME: Final[str] = "failure-streaks"
#: Age past which a session's streak file is removed.
_STREAK_TTL_SECONDS: Final[float] = _DAY_SECONDS

_NEXT_STEP: Final[dict[str, str]] = {
    "effort-first": "raise the effort first, then move up a model tier",
    "tier-first": "move up a model tier first, then raise the effort",
}


def failure_advice(payload: dict[str, object] | None) -> str:
    """Return one line when a tool has now failed too often in a row, else ``""``.

    Counts failures in a row per session, agent and tool; a success starts the
    count again and an interrupted call changes nothing. The line comes on the
    failure that reaches ``orchestration.routing.failure_streak``, so once per
    streak. Silent when that setting is null, ``orchestration.blender`` is off
    or the routing strategy is ``task-class``. Never raises.

    Args:
        payload: The post-tool stdin object, or None.

    Returns:
        The advice for the model, or ``""``.
    """
    try:
        tool = payload.get("tool_name") if isinstance(payload, dict) else None
        session = payload.get("session_id") if isinstance(payload, dict) else None
        if not isinstance(tool, str) or not isinstance(session, str) or not session:
            return ""
        outcome = classify_outcome(payload)
        if outcome == "interrupted":
            return ""
        values = load_settings().values
        routing = values["routing"]
        limit = routing["failure_streak"]
        if (
            limit is None
            or not values["blender"]
            or routing["strategy"] == "task-class"
            or _vendor_entry_records(payload)
        ):
            return ""
        from state_dir import hook_state_dir, session_key

        folder = hook_state_dir(_STREAK_DIRNAME)
        path = folder / f"{session_key(session)}.json"
        try:
            counts = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            counts = {}
        if not isinstance(counts, dict):
            counts = {}
        agent = payload.get("agent_id") if isinstance(payload, dict) else None
        key = f"{agent if isinstance(agent, str) else ''}:{tool.strip()}"
        if outcome == "ok":
            if counts.pop(key, None) is not None:
                path.write_text(json.dumps(counts), encoding="utf-8")
            return ""
        before = counts.get(key)
        streak = (before if isinstance(before, int) else 0) + 1
        counts[key] = streak
        if not path.exists():
            _purge_streaks(folder)
        path.write_text(json.dumps(counts), encoding="utf-8")
        if streak != limit:
            return ""
        return (
            f"{tool.strip()} has failed {streak} times in a row. Read the errors "
            "and find the cause before the next try. If the step is harder than "
            f"it looked, {_NEXT_STEP[routing['escalation']]}, inside the setup "
            "the user chose (rules/model-routing.md)."
        )
    except Exception:  # noqa: BLE001, RUF100 - advice never breaks a hook
        return ""


def _purge_streaks(folder: Path) -> None:
    """Remove the streak files of ended sessions; best effort."""
    cutoff = time.time() - _STREAK_TTL_SECONDS
    for item in folder.glob("*.json"):
        with contextlib.suppress(OSError):
            if item.stat().st_mtime < cutoff:
                item.unlink()


#: The flag that runs one learning cycle for a project, as :func:`review_notice`
#: names it where ``python -m apothem`` cannot run.
_REVIEW_FLAG: Final[str] = "--review"
#: The flag that records one signal, as :func:`record_notice` names it where
#: the package is bundled beside this file.
_RECORD_FLAG: Final[str] = "--record"
#: Hook state folder with one marker per project whose notice was shown.
_NOTICE_DIRNAME: Final[str] = "learning-notice"
#: How much of the learning store's end is read to count new signals.
_STORE_TAIL_BYTES: Final[int] = 256 * 1024


def _unreviewed_signals(learning: Path) -> int:
    """Count the signals captured since the lessons files were last written."""
    path = learning / "signals.jsonl"
    try:
        with path.open("rb") as handle:
            size = handle.seek(0, os.SEEK_END)
            handle.seek(max(0, size - _STORE_TAIL_BYTES))
            lines = handle.read().splitlines()
    except OSError:
        return 0
    if size > _STORE_TAIL_BYTES:
        lines = lines[1:]  # the first line of a mid-file read is cut off
    reviewed = max(
        (item.stat().st_mtime for item in (learning / "lessons").glob("*.md")),
        default=0.0,
    )
    mark = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(reviewed))
    count = 0
    for line in lines:
        try:
            record = json.loads(line)
        except ValueError:
            continue
        captured = record.get("captured") if isinstance(record, dict) else None
        if isinstance(captured, str) and captured[: len(mark)] > mark:
            count += 1
    return count


def _shell_path(path: Path | str) -> str:
    """Return *path* for a command line: forward slashes, quoted if it has spaces.

    A POSIX shell, Git Bash included, drops the backslashes of an unquoted
    Windows path.
    """
    value = Path(path).as_posix()
    return f'"{value}"' if " " in value else value


def _module_command(module: str, *needs: str) -> str | None:
    """Return the command that runs *module* with this interpreter, or ``None``.

    ``None`` when the interpreter lacks the package or a library in *needs*.
    """
    from importlib.util import find_spec

    if not all(find_spec(name) for name in ("apothem", *needs)):
        return None
    return f"{_shell_path(sys.executable)} -m {module}"


def _script_command(flag: str) -> str | None:
    """Return the command that runs this file with *flag*, or ``None``.

    ``None`` when no package is bundled beside it: the file could do nothing.
    """
    if _bundled_package() is None:
        return None
    script = _shell_path(Path(__file__).resolve())
    return f"{_shell_path(sys.executable)} {script} {flag}"


def _review_command(project: Path) -> str | None:
    """Return the command that runs one learning cycle here, or ``None``.

    ``apothem learning review`` is used when the interpreter has the package
    and the two libraries the CLI needs; otherwise this file is named.
    """
    command = _module_command("apothem learning review", "click", "rich")
    if command:
        return command
    command = _script_command(_REVIEW_FLAG)
    return f"{command} {_shell_path(project)}" if command else None


def _record_command(project: Path) -> str | None:
    """Return the command that records one signal here, or ``None``.

    This file is named first where it has the package beside it: a separately
    installed package may be an older one that cannot record.
    """
    command = _script_command(_RECORD_FLAG) or _module_command(
        "apothem.lib.learning record", "yaml", "jsonschema"
    )
    return f"{command} --project {_shell_path(project)}" if command else None


def record_notice(project: Path) -> str:
    """Return the line that names the recording command, else ``""``.

    Silent while ``enforcement.learning_loop`` is off or when no command could
    record. It is given at every session start, since a compaction or a cleared
    session loses it. Never raises.

    Args:
        project: The project's root folder.

    Returns:
        One sentence with the full command, or ``""``.
    """
    try:
        if not enforcement_flag("learning_loop"):
            return ""
        command = _record_command(project)
    except Exception:  # noqa: BLE001, RUF100 - a notice never breaks session start
        return ""
    if not command:
        return ""
    return (
        "Learning capture: when the user corrects you or confirms an approach, "
        f"record it with `{command} --kind <correction|confirmation> "
        '--topic <short-name> --summary "<one sentence>"`; add `--agent <name>` '
        "when it concerns one subagent."
    )


def lessons_notice(project: Path) -> str:
    """Return the line that names the lessons files to read, else ``""``.

    ``main.md`` in the workspace's ``learning/lessons/`` is for the main
    conversation, every other file for the agent it is named after; the line names
    the parts that exist. Silent while ``enforcement.learning_loop`` is off or no
    file has text. It is given at every session start, a compaction included.
    Never raises.

    Args:
        project: The project's root folder.

    Returns:
        One sentence with the path of the file or folder, or ``""``.
    """
    try:
        if not enforcement_flag("learning_loop"):
            return ""
        folder = workspace_dir(project) / "learning" / "lessons"
        names = {file.name for file in folder.glob("*.md") if file.read_bytes().strip()}
        inside = folder.is_relative_to(project)
        shown = (folder.relative_to(project) if inside else folder).as_posix()
    except Exception:  # noqa: BLE001, RUF100 - a notice never breaks session start
        return ""
    parts = []
    if "main.md" in names:
        parts.append(f"read {shown}/main.md before starting")
    if names - {"main.md"}:
        parts.append(
            f"an agent reads {shown}/<its-name>.md when it exists, so name that "
            "file in its brief"
        )
    return f"Lessons: {'; '.join(parts)}." if parts else ""


def review_notice(project: Path) -> str:
    """Return one line when captured lessons wait for the user.

    It counts signals that are newer than the lessons files, and the drafts
    under ``learning/skills/``. It runs nothing and puts no text from the store
    into the line. Never raises.

    Args:
        project: The project's root.

    Returns:
        The line. It is ``""`` when nothing waits, no command could run the review,
        ``enforcement.learning_loop`` is off, or the line was shown for *project* within
        the last ``memory.review_notice_days`` days (default 7).
    """
    try:
        if not enforcement_flag("learning_loop"):
            return ""
        learning = workspace_dir(project) / "learning"
        if not learning.is_dir():
            return ""
        signals = _unreviewed_signals(learning)
        drafts = sum(1 for _ in (learning / "skills").glob("*/SKILL.md"))
        command = _review_command(project) if signals else None
        parts: list[str] = []
        if command:
            parts.append(
                f"{signals} captured signal(s) not yet reviewed; ask the user "
                f"whether to run `{command}` from the project folder, which "
                "groups them into lessons and drafts a skill from each strong one"
            )
        if drafts:
            parts.append(
                f"{drafts} drafted skill(s) in {learning / 'skills'} wait for the "
                "user to move into the tool's skills folder or delete"
            )
        if not parts or not _notice_is_due(project):
            return ""
        return "Learning loop: " + "; ".join(parts) + ". Do neither unasked."
    except Exception:  # noqa: BLE001, RUF100 - a notice never breaks session start
        return ""


def _notice_is_due(project: Path) -> bool:
    """Return True, and start the interval, when *project*'s notice may show.

    A state folder that cannot be written gives False: without the marker the
    line would repeat at every session.
    """
    import hashlib

    from state_dir import hook_state_dir

    key = hashlib.sha256(str(project.resolve()).encode("utf-8")).hexdigest()[:32]
    marker = hook_state_dir(_NOTICE_DIRNAME) / f"{key}.seen"
    interval = block_settings("memory")["review_notice_days"] * _DAY_SECONDS
    with contextlib.suppress(FileNotFoundError):
        if time.time() - marker.stat().st_mtime < interval:
            return False
    marker.touch()
    return True


def _run_learning(args: list[str]) -> int:
    """Run ``apothem.lib.learning`` with *args*; return its exit code."""
    learning = _import_learning()
    if learning is None:
        sys.stdout.write("The apothem package could not be loaded: nothing ran.\n")
        return 1
    result: int = learning.main(args)
    return result


def _read_payload() -> dict[str, object] | None:
    """Read the hook's stdin JSON payload; ``None`` on any problem."""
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
    """Answer ``PostToolUseFailure``, then record the call.

    The answer is empty, or :func:`failure_advice` as context when a tool keeps
    failing. It never blocks a tool, and nothing here raises. Three flags use
    the module for other work instead: ``--capture`` is the background capture
    :func:`start_capture` starts, which prints nothing; ``--review`` runs the
    learning cycle the session-start notice names; ``--record`` writes one
    signal from the arguments after it.

    Args:
        argv: The arguments; the dispatcher passes an empty list.

    Raises:
        SystemExit: Only with ``--review`` or ``--record``, with the command's exit
            code.
    """
    args = list(argv or [])
    if args[:1] == [_CAPTURE_FLAG]:
        _run_capture(args[1:])
        return
    if args[:1] == [_REVIEW_FLAG]:
        raise SystemExit(_run_learning(["--project", *(args[1:2] or ["."])]))
    if args[:1] == [_RECORD_FLAG]:
        raise SystemExit(_run_learning(["record", *args[1:]]))
    payload = _read_payload()
    advice = failure_advice(payload)
    envelope: dict[str, object] = {}
    if advice:
        envelope["hookSpecificOutput"] = {
            "hookEventName": FAILURE_EVENT,
            "additionalContext": advice,
        }
    sys.stdout.write(json.dumps(envelope, separators=(",", ":")) + "\n")
    sys.stdout.flush()
    with contextlib.suppress(Exception):
        observe(payload)


if __name__ == "__main__":
    main(sys.argv[1:])
