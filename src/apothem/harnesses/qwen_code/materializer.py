"""Materializer for the qwen-code harness — renders JSON settings config.

Qwen Code's canonical user configuration surface is ``~/.qwen/settings.json``.
Apothem also installs ``~/.qwen/QWEN.md`` as the user-scope context anchor and
places commands, skills, and subagents in Qwen Code's native discovery
directories. Non-native support cohorts stay under ``~/.qwen/.apothem/support/``. This
materializer renders only documented settings keys and lifecycle hook entries.

Each hook command leads with an absolute CPython >= 3.10 path resolved by
:func:`apothem.lib.python_resolver.resolve_python_bin` at materialize time,
never a bare ``python`` name: a bare ``python`` fails to spawn on a python3-only
POSIX host, which silently disables every installed guard.
"""

from __future__ import annotations

import json
import re
import shlex
from collections.abc import Collection
from typing import Any, Final

from apothem.lib.install_ledger import OwnedEntry
from apothem.lib.profile import coerce_profile
from apothem.lib.profile_projection import mcp_servers_for, render_mcp_standard
from apothem.lib.python_resolver import resolve_python_bin

# Per-event hook timeouts (seconds): PreToolUse = 30s, SessionStart = 30s,
# Stop = 60s. The PreToolUse handler's runtime
# budget stays 10s (rules/performance-discipline.md §1); the 30s timeout is the
# kill bound, wide enough for a slow first interpreter start, and matches the
# Claude Code and Codex templates. Qwen Code documents command-hook ``timeout``
# in seconds and reads a value of 1000 or more only as legacy milliseconds, so
# the values are emitted in seconds
# (https://qwenlm.github.io/qwen-code-docs/en/users/features/hooks/).
_PRETOOLUSE_TIMEOUT_S = 30
_SESSION_TIMEOUT_S = 30
_STOP_TIMEOUT_S = 60

#: Interpreter flags every hook command passes before the dispatcher path:
#: ``-E`` ignores the ``PYTHON*`` environment variables (``PYTHONPATH`` among
#: them) and ``-s`` leaves out the user's site-packages.
HOOK_PYTHON_FLAGS: Final[tuple[str, ...]] = ("-E", "-s")

#: Where Qwen Code keeps its co-author switches in ``settings.json``.
CO_AUTHOR_PATH: Final[tuple[str, str]] = ("general", "gitCoAuthor")

#: The switches: the co-author trailer and attribution git note on commits, and
#: the attribution line on pull requests. Both default to true (settings page,
#: read 2026-12-22).
CO_AUTHOR_SWITCHES: Final[tuple[str, ...]] = ("commit", "pr")

# Characters that never need shell quoting in the interpreter token. A path made
# only of these renders bare; any other path (a space in ``C:/Program Files/``
# or a macOS user directory) renders as one quoted token so the shell-form
# ``command`` string cannot split it.
_SHELL_SAFE_TOKEN = re.compile(r"[A-Za-z0-9_./:@+=,-]+")


def _hook(command: str, timeout: int, description: str) -> dict[str, object]:
    """Return one qwen-native hook entry: a ``command``-type handler.

    Wraps *command* with its *timeout* budget (seconds) and a
    plain-language *description*, in the shape qwen's ``settings.json`` hook
    reader expects. Called once per handler by :func:`_qwen_hooks`.
    """
    return {
        "type": "command",
        "command": command,
        "timeout": timeout,
        "description": description,
    }


def _dispatch(python_bin: str, event_name: str, *message_names: str) -> str:
    """Render a hook command that invokes the installed dispatcher by path.

    *python_bin* is the absolute path to a real CPython >= 3.10 resolved by
    :func:`resolve_python_bin`, emitted as the command's leading token instead
    of a bare ``python`` name. A bare ``python`` fails to spawn on a python3-only
    POSIX host (where only ``python3`` exists), silently disabling every installed
    guard; an absolute interpreter path resolves on such hosts and on
    py-launcher-less hosts alike. The ``${HARNESS_ROOT}`` token in the script
    path resolves at install time (the adapter's install step renders content
    tokens before writing), so the command points at the dispatcher materialized
    under ``~/.qwen/.apothem/support/hooks/`` without requiring an importable
    ``apothem`` package on the host.

    Each name in *message_names* is a guard message the dispatcher evaluates
    against the one stdin payload; several names yield one merged envelope.

    The interpreter runs with ``-E -s`` (:data:`HOOK_PYTHON_FLAGS`): it reads
    no ``PYTHON*`` environment variable and no user site-packages, so an empty
    ``PYTHONPATH`` entry, which stands for the folder Qwen opened, cannot load a
    ``sitecustomize.py`` or ``json.py`` from that folder into the hook.

    Qwen runs ``command`` as a shell command, and Apothem sets no ``shell``
    field, so an interpreter path that contains a space is wrapped in double
    quotes, the same quoting the script path already uses. A path that also
    carries a character double quotes do not protect in a POSIX shell (``"``,
    ``$``, a backtick or a backslash) falls back to :func:`shlex.quote`.
    """
    interpreter = python_bin
    if not _SHELL_SAFE_TOKEN.fullmatch(interpreter):
        if any(char in interpreter for char in '"$`\\'):
            interpreter = shlex.quote(interpreter)
        else:
            interpreter = f'"{interpreter}"'
    parts = [
        interpreter,
        *HOOK_PYTHON_FLAGS,
        '"${HARNESS_ROOT}/.apothem/support/hooks/dispatch.py"',
        event_name,
    ]
    parts.extend(message_names)
    return " ".join(parts)


def _qwen_hooks(python_bin: str) -> dict[str, list[dict[str, object]]]:
    """Return qwen's native hook-event wiring — the static event → matcher →
    timeout table for the installed dispatcher. Each event's timeout uses its
    budget-class constant (``_SESSION_TIMEOUT_S`` / ``_PRETOOLUSE_TIMEOUT_S`` /
    ``_STOP_TIMEOUT_S``) per ``rules/performance-discipline.md`` §1.

    The two compaction events are left out: Qwen Code passes neither one's
    text to the model. After a compaction it fires ``SessionStart`` with the
    source ``compact``, and that handler delivers the recovery text.
    """
    return {
        "SessionStart": [
            {
                "hooks": [
                    _hook(
                        _dispatch(python_bin, "SessionStart"),
                        _SESSION_TIMEOUT_S,
                        "Initialize Apothem session posture.",
                    ),
                ],
            },
        ],
        "PreToolUse": [
            {
                # Qwen matches a matcher that starts with ``^`` purely as a
                # regex against the runtime tool id: ``run_shell_command`` in
                # the published CLI, ``Bash`` in the next one, which refuses to
                # start on a matcher that names only the older tool
                # (https://github.com/QwenLM/qwen-code/pull/18971).
                "matcher": "^(run_shell_command|Bash)$",
                "hooks": [
                    _hook(
                        _dispatch(
                            python_bin,
                            "PreToolUse",
                            "pretooluse-bash",
                            "pretooluse-bash-plan-guard",
                            "pretooluse-eval-guard",
                        ),
                        _PRETOOLUSE_TIMEOUT_S,
                        "Check the shell command.",
                    ),
                ],
                "sequential": True,
            },
            {
                # ``WriteFile`` is the published CLI's name, ``Write`` the next
                # one's; ``Edit`` is the same in both.
                "matcher": "WriteFile|Write|Edit",
                "hooks": [
                    _hook(
                        _dispatch(
                            python_bin,
                            "PreToolUse",
                            "pretooluse-write",
                            "pretooluse-write-plan-guard",
                            "pretooluse-dependency-guard",
                            "pretooluse-eval-guard",
                        ),
                        _PRETOOLUSE_TIMEOUT_S,
                        "Check the write target and content.",
                    ),
                ],
                "sequential": True,
            },
        ],
        "Stop": [
            {
                "hooks": [
                    _hook(
                        _dispatch(python_bin, "Stop", "stop"),
                        _STOP_TIMEOUT_S,
                        "Finalize the session and externalize state.",
                    ),
                ],
            },
        ],
    }


def materialize_native_config(profile: dict[str, Any]) -> str:
    """Render the Qwen Code configuration.

    It turns the co-author switches off and holds the hooks and the profile's
    MCP servers in Qwen Code's ``mcpServers`` form. It has no
    ``context.fileName``: Qwen Code reads ``QWEN.md`` and ``AGENTS.md`` by
    default, and a value there replaces that list.

    Args:
        profile: The shared profile.

    Returns:
        The JSON text, ending with a newline.
    """
    for_harness = coerce_profile(profile).for_harness("qwen-code")
    python_bin = resolve_python_bin().as_posix()
    config: dict[str, Any] = {
        # Human-only authorship: Qwen Code credits itself on commits and pull
        # requests unless these switches are off. They are defaults, not
        # enforced values: the install (install.py render_config) leaves out a
        # switch the operator already set, so a user who wants the credit
        # keeps it, and uninstall leaves that value in place.
        CO_AUTHOR_PATH[0]: {
            CO_AUTHOR_PATH[1]: dict.fromkeys(CO_AUTHOR_SWITCHES, False),
        },
        "hooks": _qwen_hooks(python_bin),
    }
    # Qwen Code's settings.json reader uses the gemini-family key set (httpUrl
    # for the streamable endpoint), so render with that variant to keep the
    # native surface intact.
    mcp = render_mcp_standard(mcp_servers_for(for_harness), variant="gemini")
    if mcp:
        config["mcpServers"] = mcp
    return json.dumps(config, indent=2, ensure_ascii=False) + "\n"


def retired_entries(profile: dict[str, Any]) -> tuple[OwnedEntry, ...]:
    """Return the context setting that earlier releases wrote.

    Qwen Code reads ``QWEN.md`` and ``AGENTS.md`` by default. The
    ``context.fileName`` value replaced that list, so no project's ``AGENTS.md``
    was loaded.

    Args:
        profile: Not used; the setting was the same for every profile.

    Returns:
        The setting, and the mapping that held it.
    """
    del profile
    return (
        OwnedEntry(("context", "fileName"), "key", "QWEN.md"),
        OwnedEntry(("context",), "container"),
    )


def drop_co_author_switches(config: dict[str, Any], names: Collection[str]) -> None:
    """Take co-author switches out of a rendered configuration.

    A mapping this leaves empty goes too, so that the merge never writes one.

    Args:
        config: The configuration, which is changed.
        names: The switches.
    """
    section, key = CO_AUTHOR_PATH
    switches = config[section][key]
    for name in names:
        del switches[name]
    if not switches:
        del config[section][key]
    if not config[section]:
        del config[section]
