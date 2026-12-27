"""Per-user state directory for hook handlers that keep per-session counters.

Why this module exists. The session-end gate and the proactive-compaction
tracker keep a small JSON file per session. They used to write under a fixed
subdirectory of the OS temp dir, created with default permissions and shared by
every user on the host, which let another local user read a session's counters
or pre-create the directory. This helper gives every stateful handler one
per-user location, created with mode ``0700``.

Resolution order (first that applies wins):

1. ``APOTHEM_HOOK_STATE_DIR``: an explicit operator or test override.
2. ``CLAUDE_PLUGIN_DATA``: the plugin's own data directory, which Claude Code
   exports to plugin hooks; state then lives under ``<data>/state``. Skipped
   for shared state (below).
3. ``XDG_STATE_HOME``: ``<xdg>/apothem`` on hosts that set it.
4. The platform default: ``%LOCALAPPDATA%\\apothem\\state`` on Windows,
   ``~/.local/state/apothem`` elsewhere.

Shared state. Some state is written by one process and read by another that
runs under a different environment: Claude Code runs the user's ``statusLine``
command without ``CLAUDE_PLUGIN_DATA`` (it is not a plugin hook) but runs the
plugin's hooks with it. Such state (the usage windows and the context-window
size the status line records) uses ``shared=True``, which skips step 2, so the
writer and the reader name one folder in both environments.
``hooks/lib/bootstrap.sh`` mirrors the shared order for its usage-file check.

The helper is stdlib-only because the hook runtime ships without the
``apothem`` package on plugin-alone installs. It imports no ``pathlib`` at
module load: the dispatcher checks for the usage file through
:func:`shared_usage_file_text` before any heavier import.
"""

from __future__ import annotations

import os
import sys

# Neither ``typing`` nor ``pathlib`` loads here: the dispatcher calls this
# module before any other import on every usage-pause tool call, and each costs
# more than the check itself. With ``from __future__ import annotations`` the
# names below are needed only by type checkers, which read this constant as
# true.
TYPE_CHECKING = False
if TYPE_CHECKING:
    from pathlib import Path
    from typing import Final

__all__ = [
    "OPEN_ASKS_PARTS",
    "OVERRIDE_ENV",
    "SHARED_RECORD_TTL_SECONDS",
    "USAGE_FILE_PARTS",
    "hook_state_dir",
    "session_key",
    "shared_open_asks_text",
    "shared_state_root_text",
    "shared_usage_file_text",
]

#: Explicit override for the state root (operators and tests).
OVERRIDE_ENV: Final[str] = "APOTHEM_HOOK_STATE_DIR"
#: The usage file below the shared root: ``usage/rate-limits.json``.
USAGE_FILE_PARTS: Final[tuple[str, str]] = ("usage", "rate-limits.json")
#: The folder below the shared root that holds the usage pause's unanswered
#: questions; it exists only while one is open.
OPEN_ASKS_PARTS: Final[tuple[str, str]] = ("usage", "open")
#: Age past which a per-session record in the shared state is purged on the
#: next write: the usage pause's "already asked" files and the context-window
#: sizes the status line records. Eight days outlasts the weekly usage window,
#: so a record is never purged while the window it names can still be current.
SHARED_RECORD_TTL_SECONDS: Final[float] = 8 * 24 * 60 * 60
#: The plugin data folder Claude Code exports to plugin hooks only.
_PLUGIN_DATA_ENV: Final[str] = "CLAUDE_PLUGIN_DATA"

_ALLOWED_KEY_CHARS: Final[frozenset[str]] = frozenset(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-"
)
_MAX_KEY_LENGTH: Final[int] = 128


def _root_text(*, shared: bool) -> str:
    """Return the state root as text; ``shared`` skips the plugin data folder."""
    override = os.environ.get(OVERRIDE_ENV, "").strip()
    if override:
        return os.path.expanduser(override)  # noqa: PTH111 - no pathlib at load
    if not shared:
        plugin_data = os.environ.get(_PLUGIN_DATA_ENV, "").strip()
        if plugin_data:
            return os.path.join(os.path.expanduser(plugin_data), "state")  # noqa: PTH111, PTH118
    xdg = os.environ.get("XDG_STATE_HOME", "").strip()
    if xdg:
        return os.path.join(os.path.expanduser(xdg), "apothem")  # noqa: PTH111, PTH118
    if sys.platform == "win32":
        local = os.environ.get("LOCALAPPDATA", "").strip()
        base = local or os.path.join(os.path.expanduser("~"), "AppData", "Local")  # noqa: PTH111, PTH118
        return os.path.join(base, "apothem", "state")  # noqa: PTH118
    return os.path.join(os.path.expanduser("~"), ".local", "state", "apothem")  # noqa: PTH111, PTH118


def shared_state_root_text() -> str:
    """Return the shared state root (no ``CLAUDE_PLUGIN_DATA``) as text."""
    return _root_text(shared=True)


def shared_usage_file_text() -> str:
    """Return the usage file the status line writes, as text.

    ``hooks/usage_pause.py`` reads it and ``hooks/dispatch.py`` checks for it
    before any other import; ``hooks/lib/bootstrap.sh`` spells the same path.
    """
    return os.path.join(shared_state_root_text(), *USAGE_FILE_PARTS)  # noqa: PTH118


def shared_open_asks_text() -> str:
    """Return the folder of unanswered usage questions, as text.

    The post-tool hooks look for it on every call, so it is one existence
    check while no question is open.
    """
    return os.path.join(shared_state_root_text(), *OPEN_ASKS_PARTS)  # noqa: PTH118


def _state_root(*, shared: bool = False) -> Path:
    from pathlib import Path

    return Path(_root_text(shared=shared))


def hook_state_dir(name: str, *, shared: bool = False) -> Path:
    """Return the folder where a handler keeps its state, and create it.

    Folders this call creates get mode ``0700``, and an existing one that
    belongs to the current user is tightened to it. The caller handles errors,
    since a hook must go on without its state.

    Args:
        name: The handler's name, which names the folder.
        shared: True to skip the plugin's data folder, so that a status line and a
            plugin hook use the same one (see the module docstring).

    Returns:
        The folder, which now exists.

    Raises:
        OSError: The folder cannot be created or read.
    """
    path = _state_root(shared=shared) / name
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    if hasattr(os, "getuid"):
        info = path.stat()
        if info.st_uid == os.getuid() and info.st_mode & 0o077:
            path.chmod(0o700)
    return path


def session_key(session_id: object) -> str:
    """Turn a session's identifier into a safe file name.

    Only ``[A-Za-z0-9._-]`` is kept, and the length is limited. Without a usable
    identifier the parent process's number takes its place: the harness starts
    every hook of a session, so two sessions never share a counter.

    Args:
        session_id: The payload's ``session_id``, of any type.

    Returns:
        A name that is never empty.
    """
    if isinstance(session_id, str):
        cleaned = "".join(ch for ch in session_id if ch in _ALLOWED_KEY_CHARS)
        cleaned = cleaned.strip(".")[:_MAX_KEY_LENGTH]
        if cleaned:
            return cleaned
    return f"ppid-{os.getppid()}"
