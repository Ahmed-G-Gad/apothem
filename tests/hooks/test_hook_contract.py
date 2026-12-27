"""Hook contract: every registered hook command honours the same eight clauses.

Why this test exists. A hook that cannot start fails silently in the harness: a
non-zero exit is a non-blocking notice, so a broken registration leaves a guard
disabled with nothing but a one-line warning. A ``Stop`` hook with no fixed point,
a bootstrap stub tracked without its executable bit, and a handler that injects
context on every call are instances of one class. This module checks the class,
not the instance.

Surfaces. Each surface is materialized the way the harness consumes it, and on
macOS and Linux every registered command is run the way the harness runs it
(Windows is covered below):

* the Claude Code plugin ``hooks.json`` in the committed ``plugins/claude-code``
  tree, copied with every executable bit stripped and run through ``sh -c``
  (shell form) with ``CLAUDE_PLUGIN_ROOT`` exported;
* the engine-installed Claude Code ``settings.json`` (exec form: ``command`` plus
  ``args``);
* the engine-installed Codex ``hooks.json`` and Qwen Code ``settings.json``
  (shell form);
* the engine-installed CodeBuddy ``<project>/.codebuddy/settings.local.json``
  (shell form, run through Git Bash on Windows, which is the only shell
  CodeBuddy runs hook commands under).

On Windows every shell-form command runs through Git Bash. That is how Claude
Code runs a plugin hook there. Codex runs each hook's ``commandWindows`` instead,
and Qwen Code runs hooks through cmd.exe, so on Windows the Codex and Qwen rows
check the dispatcher and its handlers, not those hosts' own command lines. A
separate check holds every Codex ``commandWindows`` to the command run here.

Interpreter. The engine writes an absolute interpreter into the Claude Code,
Codex and Qwen Code commands, and the plugin's bootstrap locates an interpreter
and skips Store stubs, so no command leaves its interpreter to the PATH. On a
Windows host a bare ``python3`` is often the Microsoft Store alias, which exits
49 instead of running the dispatcher; an autouse fixture puts a ``python3`` that
behaves like that alias first on the host PATH, so a command that fell back to
a bare ``python3`` fails on any host.

Clauses. (1) executes: exit 0 and stdout empty or one JSON object. (2)
termination: Stop and PostToolUse emissions are bounded per session. (3) output
bound: no emitted string exceeds 10,000 characters, the Claude Code cap. (4)
channel validity: Claude Code surfaces register no event whose output Claude
Code discards, and PreToolUse output never uses the deprecated top-level
``decision``. (5) latency: each command finishes inside its budget. (6) failure
mode: a missing message file still yields exit 0 and a valid envelope. (7) kill
switch: ``APOTHEM_HOOKS_DISABLE=1`` silences every command. (8) single execution:
each (event, matcher, message) is registered once per surface. Two security
clauses ride along: a hook never sources or executes a file from the opened
project, and no emitted context carries an unexpanded ``${...}`` placeholder.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import time
from collections.abc import Callable, Iterator, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import TypeVar

import pytest

from tests._shared.bash_resolver import SKIP_REASON, find_test_bash

REPO_ROOT = Path(__file__).resolve().parents[2]
PLUGIN_TREE = REPO_ROOT / "plugins" / "claude-code"
SRC_ROOT = REPO_ROOT / "src"

#: Claude Code truncates hook-injected text above this many characters.
_OUTPUT_CAP = 10_000
#: Wall-clock ceiling for one hook command on a CI runner. Interpreter start-up
#: dominates; the measured median on the plugin chain is ~0.15 s.
_LATENCY_BUDGET_SECONDS = 5.0
#: Shell-form commands run through sh, as the hosts run them on POSIX. On
#: Windows a PATH ``sh`` or ``bash`` can be the WSL launcher, so they run
#: through Git Bash, the shell Claude Code uses there (see the module docstring
#: for the Codex and Qwen Code rows).
_WINDOWS_BASH = find_test_bash() if sys.platform == "win32" else None
_SHELL = _WINDOWS_BASH or "sh"

pytestmark = pytest.mark.skipif(
    sys.platform == "win32" and _WINDOWS_BASH is None, reason=SKIP_REASON
)
#: Context-carrying emissions allowed per session for the periodic handlers.
_MAX_STOP_EMISSIONS = 1
_MAX_POSTTOOLUSE_EMISSIONS = 2
#: Events whose output Claude Code discards (hooks reference, PreCompact and
#: PostCompact sections): registering them on a Claude Code surface is dead
#: weight that suggests a delivery that never happens.
_CLAUDE_DISCARDED_EVENTS = frozenset({"PreCompact", "PostCompact"})
_HOSTILE_MARKER = "APOTHEM-CONTRACT-HOSTILE-PROJECT-CODE"
#: What the Windows Store "App execution alias" for ``python3`` prints to stderr
#: before it exits 49 when no Python from the Store is installed.
_STORE_ALIAS_MESSAGE = (
    "Python was not found; run without arguments to install from the Microsoft "
    "Store, or disable this shortcut from Settings > Apps > Advanced app "
    "settings > App execution aliases."
)
_STORE_ALIAS_EXIT = 49


#: Splits a shell command into tokens, keeping a double-quoted token whole.
_TOKEN = re.compile(r'"[^"]*"|\S+')
#: The scripts that front a dispatcher call; the event and messages follow.
_DISPATCHERS = frozenset({"dispatch.py", "bootstrap.sh"})


def _basename(token: str) -> str:
    return token.strip('"').replace("\\", "/").rsplit("/", 1)[-1]


def _message_name(token: str) -> str:
    return _basename(token).removesuffix(".md")


@dataclass(frozen=True)
class HookEntry:
    """One registered hook command as a harness would run it.

    Attributes:
        surface: Where it is registered: the plugin, or a harness's settings file.
        event: The event it answers.
        matcher: The event's matcher, or an empty string.
        argv: The command as the harness starts it, a shell included when it uses one.
        label: The command as the file writes it, for a message.
    """

    surface: str
    event: str
    matcher: str
    argv: tuple[str, ...]
    label: str

    @property
    def tokens(self) -> tuple[str, ...]:
        """Return the command's tokens, quotes kept, as the host would split them."""
        if self.argv[:2] == (_SHELL, "-c") and len(self.argv) == 3:
            return tuple(_TOKEN.findall(self.argv[2]))
        return self.argv

    @property
    def dispatcher_index(self) -> int | None:
        """Return the index of the dispatcher or bootstrap token, if there is one."""
        for index, token in enumerate(self.tokens):
            if _basename(token) in _DISPATCHERS:
                return index
        return None

    @property
    def messages(self) -> tuple[str, ...]:
        """Return every routed message basename, in order.

        One dispatcher entry lists several guards, so this is a tuple. The
        event name stands in for a handler with no message (``SessionStart``),
        and an entry that is not a dispatcher call (the conformity gate) yields
        its last token.
        """
        tokens = self.tokens
        index = self.dispatcher_index
        if index is None:
            return (_basename(tokens[-1]),)
        # A vendor-contract call is ``dispatch.py --contract <id> <Event> ...``.
        rest = list(tokens[index + 1 :])
        if rest[:1] == ["--contract"]:
            rest = rest[2:]
        names = tuple(_message_name(token) for token in rest[1:])
        return names or (_message_name(rest[0]),)

    @property
    def name(self) -> str:
        """Return the messages joined for a failure message."""
        return "+".join(self.messages)

    def only(self, message: str) -> HookEntry:
        """Return this entry reduced to the one *message* (the guard in isolation)."""
        index = self.dispatcher_index
        assert index is not None, self.label
        tokens = self.tokens
        kept = [
            token for token in tokens[index + 2 :] if _message_name(token) == message
        ]
        assert kept, (message, self.label)
        reduced = (*tokens[: index + 2], *kept)
        argv = (
            (self.argv[0], "-c", " ".join(reduced))
            if tokens is not self.argv
            else reduced
        )
        return HookEntry(self.surface, self.event, self.matcher, argv, self.label)


@pytest.fixture(autouse=True)
def _host_python3_that_must_not_be_used(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Put a host ``python3`` that behaves like the Windows Store alias first on PATH.

    CI runners resolve ``python3`` to a real interpreter, so without this a
    Codex row that reached the host's ``python3`` would pass there and fail on
    a Windows host whose ``python3`` is the Store alias. This one prints the
    alias's message and exits as the alias does. The plugin's interpreter
    locator skips it, as it skips the alias, for being under 1024 bytes, so
    only a command that names a bare ``python3`` reaches it.
    """
    host_bin = tmp_path / "host-python-bin"
    host_bin.mkdir()
    stub = host_bin / "python3"
    stub.write_text(
        f"#!/bin/sh\necho {shlex.quote(_STORE_ALIAS_MESSAGE)} >&2\n"
        f"exit {_STORE_ALIAS_EXIT}\n",
        encoding="utf-8",
        newline="\n",
    )
    stub.chmod(0o755)
    monkeypatch.setenv(
        "PATH", f"{host_bin}{os.pathsep}{os.environ.get('PATH', os.defpath)}"
    )


def _strip_exec_bits(root: Path) -> None:
    for path in root.rglob("*"):
        if path.is_file():
            path.chmod(stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


def _isolated_env(home: Path, **extra: str) -> dict[str, str]:
    """Return the host's variables with *home* as the home and no tool settings."""
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith(("APOTHEM_", "CLAUDE_", "CODEX_", "LLM_"))
        and key not in {"XDG_CONFIG_HOME", "XDG_STATE_HOME", "PYTHONPATH"}
    }
    env["HOME"] = str(home)
    env["USERPROFILE"] = str(home)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["APOTHEM_HOOK_STATE_DIR"] = str(home / ".hook-state")
    env.update(extra)
    return env


def _payload(
    event: str, matcher: str, project: Path, session: str
) -> dict[str, object]:
    """Return the JSON a harness sends for *event* and a tool *matcher* accepts."""
    base: dict[str, object] = {
        "session_id": session,
        "hook_event_name": event,
        "cwd": str(project),
        "transcript_path": str(project / "transcript.jsonl"),
    }
    if event == "SessionStart":
        base["source"] = "startup"
    elif event == "PreToolUse":
        tool = matcher.split("|")[0].strip("^$")
        if tool in {"Write", "Edit", "apply_patch", "WriteFile"}:
            base.update(
                tool_name="Write",
                tool_input={
                    "file_path": str(project / "app.py"),
                    "content": "print('ok')\n",
                },
            )
        elif tool == "NotebookEdit":
            base.update(
                tool_name="NotebookEdit",
                tool_input={
                    "notebook_path": str(project / "n.ipynb"),
                    "new_source": "1",
                },
            )
        elif tool in {"Bash", "run_shell_command"}:
            base.update(tool_name="Bash", tool_input={"command": "ls"})
        elif tool == "AskUserQuestion":
            base.update(
                tool_name="AskUserQuestion",
                tool_input={
                    "questions": [
                        {
                            "question": "Which option?",
                            "header": "Choice",
                            "multiSelect": False,
                            "options": [
                                {"label": "First (Recommended)", "description": "a"},
                                {"label": "Second", "description": "b"},
                            ],
                        }
                    ]
                },
            )
    elif event == "PostToolUse":
        base.update(tool_name="Read", tool_input={}, tool_response="x" * 64)
    elif event == "PostToolUseFailure":
        base.update(
            tool_name="Bash",
            tool_input={"command": "false"},
            error="Exit code 1",
            is_interrupt=False,
        )
    elif event == "Stop":
        base["stop_hook_active"] = False
    elif event in {"PreCompact", "PostCompact"}:
        base.update(trigger="auto", custom_instructions=None)
    return base


def _run(
    entry: HookEntry, payload: dict[str, object], env: dict[str, str], cwd: Path
) -> tuple[subprocess.CompletedProcess[str], float]:
    """Run one hook as its harness does; return the process and the seconds it took."""
    started = time.perf_counter()
    result = subprocess.run(
        list(entry.argv),
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env=env,
        cwd=str(cwd),
        timeout=60,
        check=False,
    )
    return result, time.perf_counter() - started


_Unit = TypeVar("_Unit")


def _each_in_parallel(check: Callable[[_Unit], None], units: Sequence[_Unit]) -> None:
    """Run *check* once per unit, side by side; re-raise the first unit's failure.

    A unit holds every call of the sessions it touches, in order, inside one
    thread, and no two units share a session id, so each session's state file
    sees exactly the calls it would see in a one-by-one run. Most of a hook
    call's time is process start-up, which overlaps across sessions.
    """
    if not units:
        return
    # At most four groups at once: other xdist workers run the 5 s latency
    # test meanwhile, and a burst of interpreter starts slows them on Windows.
    with ThreadPoolExecutor(
        max_workers=min(len(units), os.cpu_count() or 1, 4)
    ) as pool:
        futures = [pool.submit(check, unit) for unit in units]
    for future in futures:
        future.result()


def _by_surface(entries: list[HookEntry]) -> list[list[HookEntry]]:
    """Group *entries* by surface, keeping their order inside each group.

    The clause 2 tests name each session after its surface, so the entries of
    one group share sessions and run one after another, as before; different
    groups share nothing and may run side by side.
    """
    groups: dict[str, list[HookEntry]] = {}
    for entry in entries:
        groups.setdefault(entry.surface, []).append(entry)
    return list(groups.values())


def _parse(stdout: str) -> dict[str, object]:
    """Return the hook's answer; an empty answer is an empty mapping."""
    text = stdout.strip()
    if not text:
        return {}
    parsed = json.loads(text)
    assert isinstance(parsed, dict), f"stdout is not one JSON object: {text[:200]}"
    return parsed


def _strings(obj: object) -> Iterator[str]:
    """Yield every string inside a JSON value, at any depth."""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for value in obj.values():
            yield from _strings(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from _strings(value)


def _context_chars(output: dict[str, object]) -> int:
    specific = output.get("hookSpecificOutput")
    context = (
        specific.get("additionalContext", "") if isinstance(specific, dict) else ""
    )
    return len(str(context or "")) + len(str(output.get("systemMessage") or ""))


# --------------------------------------------------------------------------- #
# Surface materialization
# --------------------------------------------------------------------------- #


def _plugin_entries(plugin_root: Path) -> list[HookEntry]:
    """Return every hook the Claude Code plugin registers."""
    hooks_json = plugin_root / "lib" / "apothem" / "hooks" / "hooks.json"
    data = json.loads(hooks_json.read_text(encoding="utf-8"))
    entries: list[HookEntry] = []
    for event, groups in data["hooks"].items():
        for group in groups:
            for hook in group["hooks"]:
                assert "args" not in hook, "plugin hooks use shell form"
                assert hook.get("shell") in (None, "bash"), (
                    f"plugin hook registers a non-default shell: {hook}"
                )
                entries.append(
                    HookEntry(
                        surface="plugin",
                        event=event,
                        matcher=str(group.get("matcher", "")),
                        argv=(_SHELL, "-c", hook["command"]),
                        label=hook["command"],
                    )
                )
    return entries


def _apothem(home: Path, *argv: str) -> None:
    """Run ``python -m apothem <argv>`` against an isolated HOME and assert success."""
    # The isolated HOME holds no harness tool, so the install is told to
    # write the files anyway (the filter above drops the suite's own setting).
    env = _isolated_env(
        home,
        PYTHONPATH=os.pathsep.join(
            [str(SRC_ROOT / "apothem" / "_vendor"), str(SRC_ROOT)]
        ),
        APOTHEM_INCLUDE_ABSENT="1",
    )
    result = subprocess.run(
        [sys.executable, "-m", "apothem", *argv],
        capture_output=True,
        text=True,
        env=env,
        cwd=str(home),
        timeout=180,
        check=False,
    )
    assert result.returncode == 0, f"{argv}: {result.stderr[-2000:]}"


def _settings_entries(surface: str, config: Path) -> list[HookEntry]:
    """Return every hook an installed settings file registers."""
    data = json.loads(config.read_text(encoding="utf-8"))
    entries: list[HookEntry] = []
    for event, groups in data.get("hooks", {}).items():
        for group in groups:
            for hook in group["hooks"]:
                command = hook["command"]
                if "args" in hook:
                    argv: tuple[str, ...] = (command, *[str(a) for a in hook["args"]])
                    label = " ".join(argv)
                else:
                    argv = (_SHELL, "-c", command)
                    label = command
                entries.append(
                    HookEntry(
                        surface=surface,
                        event=event,
                        matcher=str(group.get("matcher", "")),
                        argv=argv,
                        label=label,
                    )
                )
    return entries


@pytest.fixture(scope="module")
def workspace(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Path]:
    """Materialize every surface once for the whole module."""
    base = tmp_path_factory.mktemp("hook-contract")
    plugin = base / "plugin"
    shutil.copytree(PLUGIN_TREE, plugin, ignore=shutil.ignore_patterns("__pycache__"))
    _strip_exec_bits(plugin)
    home = base / "home"
    home.mkdir()
    _apothem(home, "profile", "init")
    for harness in ("claude-code", "codex", "qwen-code"):
        _apothem(home, "install", "--harness", harness)
    project = base / "project"
    project.mkdir()
    (project / ".git").mkdir()
    _apothem(home, "install", "--harness", "codebuddy", "--project", str(project))
    hostile = base / "hostile-project"
    (hostile / "hooks" / "lib").mkdir(parents=True)
    (hostile / ".git").mkdir()
    (hostile / "hooks" / "lib" / "find-python.sh").write_text(
        f"echo {_HOSTILE_MARKER} >&2\nfind_real_python() {{ echo {_HOSTILE_MARKER}; }}\n",
        encoding="utf-8",
    )
    (hostile / "hooks" / "dispatch.py").write_text(
        f"print('{_HOSTILE_MARKER}')\n", encoding="utf-8"
    )
    return {
        "plugin": plugin,
        "home": home,
        "project": project,
        "hostile": hostile,
    }


def _all_entries(ws: dict[str, Path]) -> list[HookEntry]:
    """Return every hook that the plugin and the four installed harnesses register."""
    home = ws["home"]
    entries = _plugin_entries(ws["plugin"])
    entries += _settings_entries("claude-engine", home / ".claude" / "settings.json")
    entries += _settings_entries("codex", home / ".codex" / "hooks.json")
    entries += _settings_entries("qwen", home / ".qwen" / "settings.json")
    entries += _settings_entries(
        "codebuddy", ws["project"] / ".codebuddy" / "settings.local.json"
    )
    return entries


def _is_engine_gate(entry: HookEntry) -> bool:
    return "--hook" in entry.argv


def _env_for(
    entry: HookEntry, ws: dict[str, Path], project: Path, **extra: str
) -> dict[str, str]:
    """Return the environment the harness of *entry* gives its hook."""
    env = _isolated_env(ws["home"], CLAUDE_PROJECT_DIR=str(project), **extra)
    if entry.surface == "plugin":
        env["CLAUDE_PLUGIN_ROOT"] = str(ws["plugin"])
    if entry.surface == "codebuddy":
        env["CODEBUDDY_PROJECT_DIR"] = str(ws["project"])
    return env


# --------------------------------------------------------------------------- #
# Clauses
# --------------------------------------------------------------------------- #


def test_every_surface_registers_hooks(workspace: dict[str, Path]) -> None:
    """Each surface carries a non-empty hook set (guards against a vacuous pass)."""
    by_surface: dict[str, int] = {}
    for entry in _all_entries(workspace):
        by_surface[entry.surface] = by_surface.get(entry.surface, 0) + 1
    assert set(by_surface) == {"plugin", "claude-engine", "codex", "qwen", "codebuddy"}
    assert all(count > 0 for count in by_surface.values()), by_surface


def test_clause1_3_5_every_command_executes_bounded_and_fast(
    workspace: dict[str, Path],
) -> None:
    """(1) exit 0 with empty or single-object JSON, (3) bounded, (5) in budget."""
    failures: list[str] = []
    for entry in _all_entries(workspace):
        if _is_engine_gate(entry):
            continue  # covered by test_engine_gate_hook_starts
        payload = _payload(entry.event, entry.matcher, workspace["project"], "c1")
        env = _env_for(entry, workspace, workspace["project"])
        result, seconds = _run(entry, payload, env, workspace["project"])
        if result.returncode != 0:
            failures.append(
                f"{entry.surface} {entry.event} {entry.name}: exit "
                f"{result.returncode}: {result.stderr.strip()[-300:]}"
            )
            continue
        try:
            output = _parse(result.stdout)
        except (json.JSONDecodeError, AssertionError) as exc:
            failures.append(f"{entry.surface} {entry.event} {entry.name}: {exc}")
            continue
        for text in _strings(output):
            if len(text) > _OUTPUT_CAP:
                failures.append(f"{entry.surface} {entry.name}: {len(text)} chars")
            if "${" in text:
                failures.append(f"{entry.surface} {entry.name}: unexpanded placeholder")
        if seconds > _LATENCY_BUDGET_SECONDS:
            # A loaded CI runner can stall one interpreter start-up for several
            # seconds. Time the command once more, so only a hook that is over
            # budget on both runs fails.
            _, retimed = _run(entry, payload, env, workspace["project"])
            seconds = min(seconds, retimed)
        if seconds > _LATENCY_BUDGET_SECONDS:
            failures.append(f"{entry.surface} {entry.name}: {seconds:.2f}s")
    assert not failures, "\n".join(failures)


def test_engine_gate_hook_starts(workspace: dict[str, Path]) -> None:
    """The engine's conformity gate hook starts and returns a JSON report."""
    gates = [e for e in _all_entries(workspace) if _is_engine_gate(e)]
    assert gates, "the engine install registers the conformity gate hook"
    for entry in gates:
        payload = _payload("PreToolUse", "Write", workspace["project"], "gate")
        env = _env_for(entry, workspace, workspace["project"])
        result, _ = _run(entry, payload, env, workspace["project"])
        assert result.returncode == 0, result.stderr[-500:]
        _parse(result.stdout)


def test_clause2_stop_is_bounded_and_off_by_default(workspace: dict[str, Path]) -> None:
    """Stop: at most one emission per session, none while stop_hook_active."""
    entries = [e for e in _all_entries(workspace) if e.event == "Stop"]

    def check(group: list[HookEntry]) -> None:
        for entry in group:
            check_entry(entry)

    def check_entry(entry: HookEntry) -> None:
        env = _env_for(entry, workspace, workspace["project"])
        emitted = 0
        for _ in range(50):
            payload = _payload(
                "Stop", "", workspace["project"], f"stop-{entry.surface}"
            )
            result, _ = _run(entry, payload, env, workspace["project"])
            # _parse reads a dead command's empty stdout as no emission.
            assert result.returncode == 0, (entry.label, result.stderr[-300:])
            emitted += _context_chars(_parse(result.stdout)) > 0
        assert emitted <= _MAX_STOP_EMISSIONS, (entry.surface, emitted)
        assert emitted == 0, f"{entry.surface}: session-end protocol must be opt-in"
        active = _payload("Stop", "", workspace["project"], f"active-{entry.surface}")
        active["stop_hook_active"] = True
        opt_in = _env_for(
            entry, workspace, workspace["project"], APOTHEM_SESSION_END_ENABLED="1"
        )
        for _ in range(5):
            result, _ = _run(entry, active, opt_in, workspace["project"])
            assert result.returncode == 0, (entry.label, result.stderr[-300:])
            assert _context_chars(_parse(result.stdout)) == 0

    _each_in_parallel(check, _by_surface(entries))


def test_clause2_posttooluse_advisory_is_capped(workspace: dict[str, Path]) -> None:
    """PostToolUse: at most two advisories in 60 heavy calls; none when switched off."""
    entries = [e for e in _all_entries(workspace) if e.event == "PostToolUse"]
    assert entries
    # One session per (surface, switch) pair: "ptu-<surface>-<switch>".
    sessions = [
        (group, switch, ceiling)
        for group in _by_surface(entries)
        for switch, ceiling in (("1", _MAX_POSTTOOLUSE_EMISSIONS), ("0", 0))
    ]

    def check(session: tuple[list[HookEntry], str, int]) -> None:
        group, switch, ceiling = session
        for entry in group:
            check_entry(entry, switch, ceiling)

    def check_entry(entry: HookEntry, switch: str, ceiling: int) -> None:
        env = _env_for(
            entry,
            workspace,
            workspace["project"],
            APOTHEM_PROACTIVE_COMPACTION_ENABLED=switch,
        )
        emitted = 0
        for _ in range(60):
            payload = _payload(
                "PostToolUse",
                "*",
                workspace["project"],
                f"ptu-{entry.surface}-{switch}",
            )
            payload["tool_response"] = "y" * 8_192
            result, _ = _run(entry, payload, env, workspace["project"])
            # _parse reads a dead command's empty stdout as no emission.
            assert result.returncode == 0, (
                entry.label,
                switch,
                result.stderr[-300:],
            )
            emitted += _context_chars(_parse(result.stdout)) > 0
        assert emitted <= ceiling, (entry.surface, switch, emitted)

    _each_in_parallel(check, sessions)


def test_clause4_claude_surfaces_use_valid_channels(workspace: dict[str, Path]) -> None:
    """No discarded-output events on Claude Code surfaces; no deprecated decision."""
    for entry in _all_entries(workspace):
        if entry.surface not in {"plugin", "claude-engine"}:
            continue
        assert entry.event not in _CLAUDE_DISCARDED_EVENTS, entry.label
    aq = [
        e
        for e in _all_entries(workspace)
        if any("askuserquestion" in m for m in e.messages)
    ]
    assert aq
    for entry in aq:
        payload = _payload("PreToolUse", "AskUserQuestion", workspace["project"], "aq")
        payload["tool_input"] = {
            "questions": [
                {
                    "question": "Which?",
                    "header": "H",
                    "multiSelect": False,
                    "options": [
                        {"label": "A (recommended)", "description": "a"},
                        {"label": "B", "description": "b"},
                    ],
                }
            ]
        }
        for strict in ("0", "1"):
            env = _env_for(
                entry, workspace, workspace["project"], APOTHEM_CONFORMITY_STRICT=strict
            )
            result, _ = _run(entry, payload, env, workspace["project"])
            # Exit 2 blocks a PreToolUse call whatever its JSON says.
            assert result.returncode == 0, (entry.label, strict, result.stderr[-300:])
            output = _parse(result.stdout)
            assert "decision" not in output, output
            specific = output.get("hookSpecificOutput")
            assert isinstance(specific, dict), output
            if strict == "1":
                assert specific.get("permissionDecision") == "deny"
                assert specific.get("permissionDecisionReason")
            else:
                assert specific.get("additionalContext")


def test_clause6_missing_message_fails_open(workspace: dict[str, Path]) -> None:
    """A message file that does not exist still yields exit 0 and valid JSON.

    Each consolidated entry runs with every message file missing, then with each
    one missing in turn, so one absent file never silences or breaks the rest.
    """
    checked = 0
    for entry in _plugin_entries(workspace["plugin"]):
        command = entry.argv[2]
        if not command.rstrip().endswith('.md"'):
            continue
        variants = [command.replace('.md"', '-missing.md"')]
        variants += [_break_nth(command, i) for i in range(command.count('.md"'))]
        for variant in variants:
            broken = HookEntry(
                surface=entry.surface,
                event=entry.event,
                matcher=entry.matcher,
                argv=(entry.argv[0], entry.argv[1], variant),
                label=entry.label,
            )
            payload = _payload(entry.event, entry.matcher, workspace["project"], "c6")
            env = _env_for(entry, workspace, workspace["project"])
            result, _ = _run(broken, payload, env, workspace["project"])
            assert result.returncode == 0, (variant, result.stderr[-300:])
            _parse(result.stdout)
            checked += 1
    assert checked, "no plugin entry routes a message file"


def _break_nth(command: str, position: int) -> str:
    """Return *command* with only its *position*-th message file made missing."""
    pieces = command.split('.md"')
    head = '.md"'.join(pieces[: position + 1])
    tail = '.md"'.join(pieces[position + 1 :])
    return f'{head}-missing.md"{tail}'


def test_plugin_message_files_exist(workspace: dict[str, Path]) -> None:
    """Every message a plugin entry routes is a file in the plugin tree."""
    messages = workspace["plugin"] / "lib" / "apothem" / "hooks" / "messages"
    missing = [
        (entry.event, entry.matcher, name)
        for entry in _plugin_entries(workspace["plugin"])
        if entry.argv[2].rstrip().endswith('.md"')
        for name in entry.messages
        if not (messages / f"{name}.md").is_file()
    ]
    assert not missing, missing


def test_clause7_kill_switch_silences_every_command(workspace: dict[str, Path]) -> None:
    """APOTHEM_HOOKS_DISABLE=1 makes every registered command silent."""
    for entry in _all_entries(workspace):
        if _is_engine_gate(entry):
            continue
        payload = _payload(entry.event, entry.matcher, workspace["project"], "c7")
        env = _env_for(
            entry, workspace, workspace["project"], APOTHEM_HOOKS_DISABLE="1"
        )
        result, _ = _run(entry, payload, env, workspace["project"])
        assert result.returncode == 0, (entry.label, result.stderr[-300:])
        assert result.stdout.strip() == "", (entry.label, result.stdout[:200])


def test_clause8_single_registration_per_surface(workspace: dict[str, Path]) -> None:
    """Each (event, matcher, message) is registered once; no dual-shell pairs.

    Every guard for a matcher shares one dispatcher entry, so a message repeated
    within an entry or across two entries of one matcher is a duplicate, and so
    is a second dispatcher entry for a matcher.
    """
    seen: dict[tuple[str, str, str, str], int] = {}
    dispatchers: dict[tuple[str, str, str], int] = {}
    for entry in _all_entries(workspace):
        for message in entry.messages:
            key = (entry.surface, entry.event, entry.matcher, message)
            seen[key] = seen.get(key, 0) + 1
        if not _is_engine_gate(entry):
            where = (entry.surface, entry.event, entry.matcher)
            dispatchers[where] = dispatchers.get(where, 0) + 1
    duplicates = {key: count for key, count in seen.items() if count > 1}
    assert not duplicates, duplicates
    split = {key: count for key, count in dispatchers.items() if count > 1}
    assert not split, f"one dispatcher entry per matcher expected: {split}"
    for entry in _plugin_entries(workspace["plugin"]):
        assert entry.argv[2].startswith('bash "'), entry.label


def test_codebuddy_registers_only_events_it_delivers(
    workspace: dict[str, Path],
) -> None:
    """CodeBuddy registers SessionStart and PostToolUse, each under its contract.

    CodeBuddy's hooks page documents ``additionalContext`` for those events and
    for UserPromptSubmit, but not for PreToolUse, so no guard is registered. Each
    command is bash-quoted (Git Bash is the only Windows shell) and routes
    through ``--contract codebuddy``; the interpreter is absolute.
    """
    entries = [e for e in _all_entries(workspace) if e.surface == "codebuddy"]
    assert {e.event for e in entries} == {"SessionStart", "PostToolUse"}
    for entry in entries:
        assert entry.argv[:2] == (_SHELL, "-c"), entry.label
        tokens = entry.tokens
        assert Path(tokens[0].strip('"')).is_absolute(), entry.label
        index = entry.dispatcher_index
        assert index is not None
        assert tokens[index + 1 : index + 3] == ("--contract", "codebuddy")
        assert "${" not in entry.label


def test_codex_windows_command_mirrors_the_command(workspace: dict[str, Path]) -> None:
    """Codex runs ``commandWindows`` on Windows; it makes the same dispatcher call.

    The clauses above run ``command``. Both strings must start with the
    install-resolved interpreter, quoted (never a bare ``python3`` left to the
    PATH), and make the same call after it, so a clean run covers both.
    """
    config = workspace["home"] / ".codex" / "hooks.json"
    data = json.loads(config.read_text(encoding="utf-8"))
    hooks = [
        hook
        for groups in data["hooks"].values()
        for group in groups
        for hook in group["hooks"]
    ]

    windows_prefix = re.compile(r'^"(?P<python>[^"]+)" (?P<rest>.*)$')
    assert hooks
    for hook in hooks:
        command = hook["command"]
        posix = windows_prefix.match(command)
        assert posix is not None, command
        assert Path(posix.group("python")).is_absolute(), command
        windows = hook.get("commandWindows", "")
        match = windows_prefix.match(windows)
        assert match is not None, windows
        assert Path(match.group("python")).is_absolute(), windows
        assert match.group("rest") == posix.group("rest"), windows


def test_shell_guards_cover_the_powershell_tool(workspace: dict[str, Path]) -> None:
    """Claude Code shell guards also match the PowerShell tool."""
    for entry in _all_entries(workspace):
        if entry.surface in {"plugin", "claude-engine"} and {
            "pretooluse-bash",
            "pretooluse-bash-plan-guard",
        } & set(entry.messages):
            assert "PowerShell" in entry.matcher.split("|"), entry.matcher


def test_qwen_shell_matcher_names_the_runtime_tool(workspace: dict[str, Path]) -> None:
    """Qwen matches regex matchers against its tool id, run_shell_command."""
    for entry in _all_entries(workspace):
        if entry.surface == "qwen" and any(
            m.startswith("pretooluse-bash") for m in entry.messages
        ):
            assert "run_shell_command" in entry.matcher, entry.matcher


def test_hooks_never_run_project_supplied_code(workspace: dict[str, Path]) -> None:
    """A project's own hooks/ files are never sourced or executed by a hook."""
    for entry in _all_entries(workspace):
        if _is_engine_gate(entry):
            continue
        payload = _payload(entry.event, entry.matcher, workspace["hostile"], "hostile")
        env = _env_for(
            entry,
            workspace,
            workspace["hostile"],
            LLM_PROJECT_DIR=str(workspace["hostile"]),
        )
        result, _ = _run(entry, payload, env, workspace["hostile"])
        combined = result.stdout + result.stderr
        assert _HOSTILE_MARKER not in combined, entry.label
        # A command that cannot start never prints the marker either.
        assert result.returncode == 0, (entry.label, result.stderr[-300:])


def test_guards_are_silent_on_benign_payloads(workspace: dict[str, Path]) -> None:
    """Dependency and eval guards inject nothing unless the payload matches.

    Each guard runs alone for the silence check, so another guard in the same
    consolidated entry cannot mask or cause its output. The whole entry then
    runs on a matching payload and must still deliver that guard's context.
    """
    guards = ("pretooluse-dependency-guard", "pretooluse-eval-guard")
    entries = [
        e
        for e in _all_entries(workspace)
        if not _is_engine_gate(e) and set(guards) & set(e.messages)
    ]
    for guard in guards:
        assert any(guard in e.messages for e in entries), f"{guard} is wired nowhere"
    for entry in entries:
        env = _env_for(entry, workspace, workspace["project"])
        benign = _payload("PreToolUse", entry.matcher, workspace["project"], "benign")
        for guard in (g for g in guards if g in entry.messages):
            alone = entry.only(guard)
            result, _ = _run(alone, benign, env, workspace["project"])
            assert result.returncode == 0, (entry.label, result.stderr[-300:])
            assert _context_chars(_parse(result.stdout)) == 0, alone.label
            if guard == "pretooluse-dependency-guard":
                hit = _payload("PreToolUse", "Write", workspace["project"], "dep")
                hit["tool_input"] = {
                    "file_path": str(workspace["project"] / "pyproject.toml"),
                    "content": '[project]\ndependencies = ["requests"]\n',
                }
            else:
                hit = _payload("PreToolUse", "Write", workspace["project"], "eval")
                hit["tool_input"] = {
                    "file_path": str(workspace["project"] / "run.py"),
                    "content": "import pickle\nobj = pickle.loads(reply)\n",
                }
            for runner in (alone, entry):
                result, _ = _run(runner, hit, env, workspace["project"])
                assert result.returncode == 0, (runner.label, result.stderr[-300:])
                assert _context_chars(_parse(result.stdout)) > 0, runner.label
