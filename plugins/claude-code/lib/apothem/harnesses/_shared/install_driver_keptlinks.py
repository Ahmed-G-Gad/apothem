"""Warnings for the links and unreadable folders a removal left in place.

A removal never walks into, deletes through, or backs up through a link. A
symbolic link or a Windows junction is the user's: Apothem writes no links. Such
a link is left in place and reported as a warning that names it.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from .install_driver_pathsafety import _is_link, kept_paths
from .install_driver_types import MaterializationResult, _path_text, _result

#: The operation these warnings carry.
KEPT: Final[str] = "keep"


def link_kept(link: Path) -> MaterializationResult:
    """Return the warning for a link that a removal left in place."""
    return _result(
        "warning",
        KEPT,
        link,
        f"{link} is a link (a symbolic link or a junction), so it was left in "
        "place; nothing it points to was changed",
    )


def _unreadable_kept(folder: Path) -> MaterializationResult:
    """Return the warning for a folder that a removal could not read."""
    return _result(
        "warning",
        KEPT,
        folder,
        f"could not read {folder}, so it and what it holds were left in place",
    )


def kept_link_warnings(
    results: list[MaterializationResult],
) -> list[MaterializationResult]:
    """Return one warning per path a removal in *results* left in place.

    A path is a link the removal kept, a folder it could not read, or a file it
    could not remove.
    """
    return [_kept_note(kept) for result in results for kept in kept_paths(result)]


def links_left_in(
    folders: set[Path], *, known: list[MaterializationResult]
) -> list[MaterializationResult]:
    """Warn about each link in a folder an install created.

    An uninstall keeps the folder because the link is in it, and the link may
    point to a folder that is gone.

    Args:
        folders: The folders.
        known: Results whose links are not named again.

    Returns:
        The warnings, in path order.
    """
    seen = {result.path for result in known}
    notes = []
    for folder in sorted(folders):
        if not folder.is_dir() or _is_link(folder):
            continue
        try:
            children = sorted(folder.iterdir())
        except OSError:
            continue
        for child in children:
            if _is_link(child) and _path_text(child) not in seen:
                seen.add(_path_text(child))
                notes.append(link_kept(child))
    return notes


def _kept_note(path: Path) -> MaterializationResult:
    """Return the warning for a path that a removal left in place."""
    if _is_link(path):
        return link_kept(path)
    if path.is_dir():
        return _unreadable_kept(path)
    return _result(
        "warning",
        KEPT,
        path,
        f"could not remove {path}, so it was left in place",
    )
