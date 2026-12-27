"""The Hermes home folder: ``$HERMES_HOME``, else the platform default.

Hermes keeps its ``config.yaml``, skills, hooks and memories in one folder. The
adapter writes there, so it resolves the folder the way Hermes does
(``get_process_hermes_home`` in ``hermes_constants.py``): surrounding blanks are
dropped and a blank value counts as unset; variable references and then a
leading ``~`` in the value are expanded; the default is
``%LOCALAPPDATA%\\hermes`` on native Windows, with ``<home>/AppData/Local`` in
place of a blank ``LOCALAPPDATA``, and ``<home>/.hermes`` elsewhere. A relative
value, of ``LOCALAPPDATA`` too, names a folder under the current folder; it is
made absolute here so the install record names one folder.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from apothem.lib.tool_folder import (
    absolute_folder,
    relative_folder_note,
    whole_folder_problem,
)

#: The environment variable that moves the Hermes home.
HERMES_HOME_ENV = "HERMES_HOME"

#: The variable the default folder is built on, on native Windows.
_LOCAL_APP_DATA_ENV = "LOCALAPPDATA"


def _configured() -> str:
    """Return the ``HERMES_HOME`` value without surrounding blanks, or ``""``."""
    return os.environ.get(HERMES_HOME_ENV, "").strip()


def _expand(value: str, home: Path) -> str:
    """Expand variable references, then a leading ``~`` against *home*."""
    expanded = os.path.expandvars(value)
    if expanded == "~":
        return str(home)
    if expanded.startswith(("~/", "~\\")):
        return str(home / expanded[2:])
    return expanded


def _source(home: Path) -> tuple[str, str] | None:
    """Return the variable that decides the Hermes home, and its expanded value.

    ``None`` when no variable does: the default below *home* is used.
    """
    configured = _configured()
    if configured:
        return HERMES_HOME_ENV, _expand(configured, home)
    local = os.environ.get(_LOCAL_APP_DATA_ENV, "").strip()
    if sys.platform == "win32" and local:
        return _LOCAL_APP_DATA_ENV, local
    return None


def hermes_home(home: Path) -> Path:
    """Return the Hermes home for a user whose home folder is *home*.

    Args:
        home: The user's home folder, which holds the default folder.

    Returns:
        The folder a setting names, made absolute, or the platform's default:
        ``AppData/Local/hermes`` on Windows and ``.hermes`` elsewhere, under *home*.
    """
    source = _source(home)
    if source is not None:
        variable, value = source
        folder = absolute_folder(value)
        return folder if variable == HERMES_HOME_ENV else folder / "hermes"
    if sys.platform == "win32":
        return home / "AppData" / "Local" / "hermes"
    return home / ".hermes"


def hermes_home_note(home: Path) -> str | None:
    """Return the warning for a relative value that decides the Hermes home.

    Args:
        home: The user's home folder.

    Returns:
        The warning text, or None when the default applies or the value is a full path.
    """
    source = _source(home)
    return None if source is None else relative_folder_note(*source)


def hermes_home_problem(home: Path) -> str | None:
    """Say why the Hermes home is too wide to install into, else ``None``.

    Args:
        home: The user's home folder.

    Returns:
        The reason an install would claim a whole home or drive, or None.
    """
    source = _source(home)
    if source is None:
        return None
    return whole_folder_problem(source[0], hermes_home(home), home)


def hermes_home_source() -> str:
    """Return what decides :func:`hermes_home` right now, for a message.

    Returns:
        A phrase naming the variable that set the folder, or saying that the default
        applies.
    """
    if _configured():
        return f"set by {HERMES_HOME_ENV}"
    return f"the Hermes default; {HERMES_HOME_ENV} is not set"


def unread_hermes_home(home: Path) -> Path | None:
    """Return ``<home>/.hermes`` where Hermes never reads it, else ``None``.

    That is on native Windows with ``HERMES_HOME`` unset: Hermes reads only
    ``%LOCALAPPDATA%\\hermes`` there. With the variable set, or on another
    platform, the folder can be a home the user chose, so it is not returned.

    Args:
        home: The user's home folder.

    Returns:
        The folder's path, whether or not it exists, or None.
    """
    if sys.platform != "win32" or _configured():
        return None
    return home / ".hermes"
