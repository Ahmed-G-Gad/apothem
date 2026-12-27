"""No-write previews for the writes an install makes outside the manifest list.

``run_install(dry_run=True)`` classifies every manifest entry. An install also
writes the shared data stores, and the adapters write a native config, an
instruction anchor (Claude Code ``CLAUDE.md``) or a profile document; the
helpers here classify those the same way — ``created`` / ``updated`` /
``unchanged`` against the current file — so ``install --dry-run`` and ``diff``
list every path the real install then writes.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Final

from apothem.lib.data_home import resolve_install_data_home

from .install_driver_folders import blocked_folder
from .install_driver_types import (
    MaterializationOutcome,
    MaterializationResult,
    _result,
    _with_detail,
)

#: The uniform message every dry-run result carries. A dry run writes nothing,
#: so the message states only that; the prospective ``outcome`` word
#: (``created`` / ``updated`` / ``unchanged``) carries the would-this-change
#: distinction, exactly as the stale-sweep dry-run results already do.
DRY_RUN_MESSAGE: Final[str] = "dry run: no filesystem changes made"


def prospective_result(
    target: Path,
    *,
    before: str | None,
    after: str,
    operation: str,
    detail: dict[str, str] | None = None,
) -> MaterializationResult:
    """Return what a preview reports for writing a text.

    *before* is the current text (``None`` when the file does not exist).

    Args:
        target: The file.
        before: The file's text now, or None when there is no file.
        after: The text to write.
        operation: The step's name, for the result.
        detail: Details to attach.

    Returns:
        ``created``, ``updated`` or ``unchanged``, or the write's error when a file is
        in the way of the target's folder.
    """
    blocked = blocked_folder(target.parent, operation=operation)
    if blocked is not None:
        return blocked
    outcome: MaterializationOutcome
    if before is None:
        outcome = "created"
    elif before == after:
        outcome = "unchanged"
    else:
        outcome = "updated"
    return _with_detail(
        _result(outcome, operation, target, DRY_RUN_MESSAGE), dict(detail or {})
    )


def prospective_file_outcome(target: Path, content: bytes) -> MaterializationOutcome:
    """Return the outcome that writing some bytes would have.

    It follows the decision :func:`install_driver_backup.write_bytes_safely`
    makes when it writes.

    Args:
        target: The file.
        content: The bytes.

    Returns:
        ``created`` without a file, ``unchanged`` when it holds these bytes, otherwise
        ``updated``, also when it cannot be read.
    """
    if not target.exists():
        return "created"
    try:
        return "unchanged" if target.read_bytes() == content else "updated"
    except OSError:
        # An unreadable existing target would be backed up and overwritten.
        return "updated"


def aggregate_dir_outcome(
    child_outcomes: list[MaterializationOutcome], *, target_dir: Path
) -> MaterializationOutcome:
    """Fold a directory entry's per-child outcomes into one entry outcome.

    Every child unchanged (or an empty source directory) → the whole entry is
    ``unchanged``. Otherwise the entry reports ``created`` when its target
    directory does not yet exist (a fresh install) and ``updated`` when it
    exists but its contents would change.

    Args:
        child_outcomes: The outcome of each child the entry writes.
        target_dir: The folder the entry writes into.

    Returns:
        ``unchanged``, ``created`` or ``updated``.
    """
    if not child_outcomes or all(outcome == "unchanged" for outcome in child_outcomes):
        return "unchanged"
    return "created" if not target_dir.exists() else "updated"


def preview_data_surfaces(
    root: Path, *, profile: dict[str, Any] | None
) -> list[MaterializationResult]:
    """Return the dry-run results for the shared data stores an install seeds.

    Mirrors ``_materialize_data_surfaces``: every store reports ``created`` when
    the shared home does not exist yet and ``unchanged`` when it does (seeding
    never overwrites a store). The store directories stand for the files the
    install writes inside them.

    Args:
        root: The install root the data home is worked out from.
        profile: The shared profile, which may place the data home.

    Returns:
        One result each for the memory, contexts and learning stores.
    """
    home = resolve_install_data_home(root, profile=profile)
    outcome: MaterializationOutcome = "unchanged" if home.root.exists() else "created"
    return [
        _result(outcome, "data_surface", store, DRY_RUN_MESSAGE)
        for store in (home.memory, home.contexts, home.learning)
    ]
