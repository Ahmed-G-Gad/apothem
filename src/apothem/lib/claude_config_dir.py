"""The Claude Code configuration folder: ``$CLAUDE_CONFIG_DIR``, else ``~/.claude``.

Claude Code keeps its settings, ``CLAUDE.md``, rules, plugins and session
history in one folder, which ``CLAUDE_CONFIG_DIR`` moves
(https://code.claude.com/docs/en/env-vars). The Claude Code adapter writes
there. Surrounding blanks are dropped, a blank value counts as unset and a
leading ``~`` is expanded, as ``hooks/session_start_bootstrap.py`` reads the
variable. That hook, the conformity gate and ``hooks/lib/resolve_root.py`` keep
their own copies of the lookup: they also run from an installed support folder,
without the engine to import. A relative value is made absolute against the
current folder, so the install record names one folder.
"""

from __future__ import annotations

import os
from pathlib import Path

from apothem.lib.tool_folder import (
    absolute_folder,
    relative_folder_note,
    whole_folder_problem,
)

#: The environment variable that moves the Claude Code folder.
CLAUDE_CONFIG_DIR_ENV = "CLAUDE_CONFIG_DIR"


def _configured() -> str:
    """Return the ``CLAUDE_CONFIG_DIR`` value without surrounding blanks, or ``""``."""
    return os.environ.get(CLAUDE_CONFIG_DIR_ENV, "").strip()


def default_claude_dir(home: Path) -> Path:
    """Return the folder Claude Code uses for *home* with the variable unset."""
    return home / ".claude"


def _expanded(home: Path) -> str:
    """Return the ``CLAUDE_CONFIG_DIR`` value with a leading ``~`` expanded, or ``""``."""
    configured = _configured()
    if configured == "~":
        return str(home)
    if configured.startswith(("~/", "~\\")):
        return str(home / configured[2:])
    return configured


def claude_config_dir(home: Path) -> Path:
    """Return the Claude Code folder for a user whose home folder is *home*.

    Args:
        home: The user's home folder. It holds the default folder, and a ``~`` in the
            variable stands for it.

    Returns:
        The folder ``CLAUDE_CONFIG_DIR`` names, made absolute, or the default under
        *home* when the variable is unset or empty.
    """
    value = _expanded(home)
    return absolute_folder(value) if value else default_claude_dir(home)


def claude_config_dir_note(home: Path) -> str | None:
    """Return the warning for a relative ``CLAUDE_CONFIG_DIR``, else ``None``.

    Args:
        home: The user's home folder, used to expand the variable.

    Returns:
        The warning text, or None when the variable is unset or holds a full path.
    """
    value = _expanded(home)
    return relative_folder_note(CLAUDE_CONFIG_DIR_ENV, value) if value else None


def claude_config_dir_problem(home: Path) -> str | None:
    """Say why the Claude Code folder is too wide to install into, else ``None``.

    Args:
        home: The user's home folder.

    Returns:
        The reason an install would claim a whole home or drive, or None when the folder
        is safe or is the default one.
    """
    if not _configured():
        return None
    return whole_folder_problem(CLAUDE_CONFIG_DIR_ENV, claude_config_dir(home), home)


def claude_config_dir_source() -> str:
    """Return what decides :func:`claude_config_dir` right now, for a message.

    Returns:
        A phrase naming the variable that set the folder, or saying that the default
        applies.
    """
    if _configured():
        return f"set by {CLAUDE_CONFIG_DIR_ENV}"
    return f"the Claude Code default; {CLAUDE_CONFIG_DIR_ENV} is not set"
