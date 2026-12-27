"""Undo of the writes a failed install pass made."""

from __future__ import annotations

import os
import shutil
from dataclasses import replace
from pathlib import Path

from apothem.lib import home_write_guard

from .install_driver_pathsafety import (
    _is_link,
    _normalized,
    _remove_tree_keeping_links,
    _skip_links_into,
    _validate_target_path,
    _within_allowed_root,
)
from .install_driver_shared import UserLevelGate
from .install_driver_types import MaterializationResult


def _may_undo(
    result: MaterializationResult,
    *,
    allowed_root: Path,
    user_level: UserLevelGate | None,
) -> bool:
    """Return True when a failed pass may undo the write *result* records.

    That is a target inside *allowed_root*, or a direct child of a user-level
    folder *user_level* covers (``~/.agents/skills/``), which a project install
    or one whose folder is outside the home writes outside *allowed_root*. The
    second passes the check every write there passes, so a folder a link now
    leads out of the home is left alone. A user-level target this pass found
    absent and another install's record lists stays too.
    """
    target = Path(result.path)
    if _is_link(target) or home_write_guard.would_refuse(target):
        return False
    if _within_allowed_root(_normalized(target), _normalized(allowed_root)):
        return True
    if user_level is None or not user_level.covers(target):
        return False
    refused = _validate_target_path(
        target, allowed_root=user_level.boundary, operation="undo"
    )
    if refused is not None:
        return False
    if result.backup_path:
        return True
    return result.outcome == "created" and user_level.retained(target) is None


def unlisted_added(
    results: list[MaterializationResult], pending: list[MaterializationResult]
) -> list[MaterializationResult]:
    """Return the results of a pass, with the writes that none of them lists.

    *pending* comes from :func:`.install_driver_types.recording_writes`: the
    writes of a step that raised or returned an error partway.

    Args:
        results: What the pass reported.
        pending: What :func:`.install_driver_types.recording_writes` noted, which covers
            a step that raised or returned an error partway.

    Returns:
        The writes to undo, oldest first.
    """
    listed = {
        (result.path, result.backup_path)
        for result in results
        if result.outcome in {"created", "updated"}
    }
    return [
        *results,
        *(item for item in pending if (item.path, item.backup_path) not in listed),
    ]


def _put_back(result: MaterializationResult) -> bool:
    """Undo the write *result* records; return whether nothing of it is left.

    A link inside a folder being put back is the operator's: it stays, and the
    copy goes around it rather than through it.

    Raises:
        OSError: When a file cannot be removed, read or written.
    """
    target = Path(result.path)
    kept = _remove_tree_keeping_links(target) if _replaced_as_tree(result) else []
    stuck = [path for path in kept if not _is_link(path)]
    if not result.backup_path:
        if target.is_dir():
            return bool(kept) and not stuck
        target.unlink(missing_ok=True)
        return True
    backup = Path(result.backup_path)
    if backup.is_dir():
        shutil.copytree(
            backup,
            target,
            dirs_exist_ok=True,
            ignore=_skip_links_into(backup, target, kept),
        )
        return all((backup / path.relative_to(target)).exists() for path in stuck)
    if not backup.is_file():
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(backup, target)
    return True


def _replaced_as_tree(result: MaterializationResult) -> bool:
    """Return True when *result*'s target is a folder the undo removes first."""
    if not Path(result.path).is_dir():
        return False
    return not result.backup_path or Path(result.backup_path).is_dir()


#: Ends the message of a write the undo of a failed install left in place.
STILL_THERE = "still there after the failed run was undone"


def _compensating_rollback(
    results: list[MaterializationResult],
    *,
    allowed_root: Path,
    user_level: UserLevelGate | None = None,
) -> list[MaterializationResult]:
    """Undo the on-disk writes recorded in *results* (newest first).

    Reverses a partially-applied install pass: a target with a captured backup is
    restored from it (the operator's prior bytes or tree); a target written fresh
    (no backup) is removed (its pre-install state was absence). A target outside
    *allowed_root* is undone only in a user-level folder *user_level* covers (see
    :func:`_may_undo`); any other, and one the real-home guard refuses during a
    test (see :func:`apothem.lib.home_write_guard.would_refuse`), is skipped.
    Best-effort and exception-safe — it
    runs from an ``except`` handler that re-raises the original failure, so it must
    not raise itself.

    Returns:
        The writes that are still on disk, oldest first, each path once: the
        ones skipped above and the ones a file error stopped, with
        :data:`STILL_THERE` in the message. Empty when everything was undone.
    """
    left: list[MaterializationResult] = []
    for result in reversed(results):
        if result.outcome not in {"created", "updated"}:
            continue
        target = Path(result.path)
        try:
            undone = _may_undo(
                result, allowed_root=allowed_root, user_level=user_level
            ) and _put_back(result)
        except OSError:
            undone = False
        # An undone write takes what a later step wrote at or under it along.
        left = [
            item
            for item in left
            if not (undone and Path(item.path).is_relative_to(target))
            and item.path != result.path
        ]
        # A new file that is gone needs no undo; a replaced one that is gone
        # still lacks the operator's copy.
        if not undone and (result.backup_path or os.path.lexists(target)):
            message = "; ".join(filter(None, [result.message, STILL_THERE]))
            left.insert(0, replace(result, message=message))
    return left
