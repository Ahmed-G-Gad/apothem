"""Make the folders an install writes into, and name a file that is in the way.

A file can stand where Apothem needs a folder (``~/.agents`` left as a file,
say). The install then stops with the path to move, and a dry run says the same
before anything is written.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Final

from apothem.lib.error_text import error_text

from .install_driver_pathsafety import _validate_target_path
from .install_driver_types import MaterializationResult, _path_text, _result

#: What the system raises when a file stands where a folder is needed. Windows
#: reports a path below a file as not found.
FILE_IN_THE_WAY: Final[tuple[type[OSError], ...]] = (
    FileExistsError,
    FileNotFoundError,
    NotADirectoryError,
)


def blocking_file(path: Path) -> Path | None:
    """Return the file that keeps a folder from being made.

    A path the system does not let Apothem look at is passed over.

    Args:
        path: The folder to make.

    Returns:
        The nearest of *path* and its parents that exists and is no folder, or None when
        a folder can stand there.
    """
    for item in (path, *path.parents):
        # Path.is_dir raises for a missing permission before Python 3.14.
        if os.path.lexists(item) and not os.path.isdir(item):  # noqa: PTH112
            return item
    return None


def blocked_folder(path: Path, *, operation: str) -> MaterializationResult | None:
    """Return the error for a folder that a file is in the way of.

    Args:
        path: The folder to make.
        operation: The step's name, for the result.

    Returns:
        The error, which names the file to move, or None when none is.
    """
    blocker = blocking_file(path)
    if blocker is None:
        return None
    return _result(
        "error",
        operation,
        path,
        f"could not create {path}: {blocker} exists and is not a folder",
        detail={
            "blocking_path": _path_text(blocker),
            "fix": f"Move {blocker} to another place, then run the command again.",
        },
    )


def ensure_directory(path: Path, *, operation: str) -> MaterializationResult | None:
    """Create a folder and its parents.

    Args:
        path: The folder.
        operation: The step's name, for the result.

    Returns:
        None, or the error when that is impossible (see :func:`blocked_folder`).
    """
    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        blocked = (
            blocked_folder(path, operation=operation)
            if isinstance(exc, FILE_IN_THE_WAY)
            else None
        )
        return blocked or _result(
            "error", operation, path, f"could not create {path}: {error_text(exc)}"
        )
    return None


def prepare_target_directory(
    path: Path, *, allowed_root: Path, operation: str
) -> MaterializationResult | None:
    """Validate *path* against *allowed_root*, then create it.

    Returns:
        ``None``, or the error of the step that failed.
    """
    return _validate_target_path(
        path, allowed_root=allowed_root, operation=operation
    ) or ensure_directory(path, operation=operation)


__all__ = [
    "FILE_IN_THE_WAY",
    "blocked_folder",
    "blocking_file",
    "ensure_directory",
    "prepare_target_directory",
]
