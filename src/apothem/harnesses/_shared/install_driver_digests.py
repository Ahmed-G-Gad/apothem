"""Project a pass's results to ledger targets, with each written file's digest.

An install record lists every file the pass wrote. Each target that is a file
or a folder Apothem copies whole (a skill, an agent, a command, a rule) also
records the SHA-256 of what the pass left on disk: ``digest`` for a file,
``files`` for each file in a folder. Uninstall removes a file only while its
content still matches, so a file the operator wrote or changed is never
removed (see :func:`install_driver_removal.remove_written`).
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from apothem.lib.install_ledger import LedgerRecord, LedgerTarget

from .install_driver_pathsafety import _is_link, _walk_without_links
from .install_driver_types import (
    IgnoreFn,
    MaterializationResult,
    MaterializationRun,
)

#: Operations whose result is not a file the pass left in place: a stale
#: sweep records what it removed, so there is nothing to digest.
_EDITED_MODES: frozenset[str] = frozenset({"sweep_stale"})


def file_digest(path: Path) -> str | None:
    """Return the SHA-256 of *path*'s bytes, or ``None`` when it cannot be read.

    Returns:
        The digest in lowercase hexadecimal, or ``None``.
    """
    digest = hashlib.sha256()
    try:
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1 << 16), b""):
                digest.update(chunk)
    except OSError:
        return None
    return digest.hexdigest()


def folder_digests(folder: Path, ignore: IgnoreFn | None = None) -> dict[str, str]:
    """Return each file under *folder* mapped to its SHA-256, never entering a link.

    Keys are ``/``-separated paths relative to *folder*. A file that cannot be
    read is left out, so it is never treated as Apothem's, and so is a file
    *ignore* (the install's own copy filter) leaves out at any level: the
    install neither copies nor compares such a name (``README.md``,
    ``__pycache__``), so a file of that name is never one it wrote.

    Returns:
        Path to digest; empty when *folder* holds no readable file.
    """
    digests: dict[str, str] = {}
    for path in _walk_without_links(folder).files:
        relative = path.relative_to(folder)
        if ignore is not None and _ignored(folder, relative, ignore):
            continue
        digest = file_digest(path)
        if digest is not None:
            digests[relative.as_posix()] = digest
    return digests


def _ignored(folder: Path, relative: Path, ignore: IgnoreFn) -> bool:
    """Return True when *ignore* leaves out *relative* or a folder above it."""
    parent = folder
    for part in relative.parts:
        if part in ignore(str(parent), [part]):
            return True
        parent = parent / part
    return False


def _install_ignore(harness: str) -> IgnoreFn | None:
    """Return the copy filter *harness*'s install applies, or ``None`` when unknown."""
    from apothem.harnesses._shared import install_driver

    try:
        rules = install_driver.load_rules(harness)
    except RuntimeError:
        return None
    return install_driver.make_ignore(rules.exclude, rules.per_directory_filters)


def _written_digests(
    result: MaterializationResult, ignore: IgnoreFn | None
) -> tuple[str | None, dict[str, str] | None]:
    """Return the ``digest`` and ``files`` fields for one written target."""
    if result.operation in _EDITED_MODES:
        return None, None
    path = Path(result.path)
    if _is_link(path):
        return None, None
    if path.is_file():
        return file_digest(path), None
    if path.is_dir():
        return None, folder_digests(path, ignore)
    return None, None


# Result outcomes that represent a materialized on-disk file worth recording in
# the install ledger (a created/updated/unchanged target). A clean install yields
# only created/updated, so this set equals the run's ``files_written`` there while
# also capturing the full managed set on an idempotent re-install.
_LEDGER_OUTCOMES: frozenset[str] = frozenset({"created", "updated", "unchanged"})

# Result operations that are NOT standalone installed ledger targets: the
# per-surface data-home files (reversed wholesale by the data-home cleanup on
# uninstall, not file-by-file) and the advisory capability-projection note. A
# stale-sweep result is recorded only when it removed something (an ``updated``
# result carrying its backup), so rollback can put the swept path back; the
# ``unchanged`` result every absent legacy path emits is not a target. A
# ``retire_anchor`` result reports a managed block an update took out of a file
# an earlier install wrote (see ``strip_managed_anchor``): that file is no
# longer installed, so the new record must not list it. A
# ``retire_builtin_name`` result reports a command or skill an earlier install
# wrote under a name the harness uses for its own feature, a ``retire_entry``
# result a copy a manifest ``retired`` entry names, and a
# ``retire_unshipped_name`` result one an earlier install wrote for a member
# this release no longer ships, each removed or kept by the install (see
# ``install_driver_retire``), and a ``retire_statusline_copy`` result a status
# line file an earlier Claude Code install wrote: none of them is installed
# either. What such a result took out is recorded apart, as ``removed`` (see
# ``install_driver_removed``), so rollback can put it back.
_NON_LEDGER_OPERATIONS: frozenset[str] = frozenset(
    {
        "data_surface",
        "capability_projection",
        "retire_anchor",
        "retire_builtin_name",
        "retire_entry",
        "retire_statusline_copy",
        "retire_unshipped_name",
    }
)

# A ``claude_plugin`` result names either the plugin folder the Claude Code
# install writes (see ``harnesses/claude_code/plugin``) or ``settings.json``,
# where it turned the plugin on. The folder is a target, so rollback removes or
# restores it; ``settings.json`` is recorded once, by its own install entry,
# whose backup holds the file as it was before the whole pass.
_FOLDER_ONLY_OPERATIONS: frozenset[str] = frozenset({"claude_plugin"})


def _ledger_targets(
    run: MaterializationRun, *, prior: LedgerRecord | None = None
) -> tuple[LedgerTarget, ...]:
    """Project a materialization run's written files to typed ledger targets.

    One :class:`LedgerTarget` per created/updated/unchanged file result, carrying
    the path, the install mode (the result ``operation`` — ``sentinel_merge`` /
    ``write_text`` / a tree mode), the ownership class, the backup reference
    captured during the write, the pass outcome, the entries Apothem owns in a
    structured config, and whether Apothem created the file in this install
    cycle (carried forward from *prior*, the record that was current before this
    pass). Data-surface and advisory results are excluded; duplicate paths
    collapse to the first occurrence.
    """
    earlier = {target.path: target for target in prior.targets} if prior else {}
    ignore = _install_ignore(run.harness)
    targets: list[LedgerTarget] = []
    seen: set[str] = set()
    for result in run.results:
        if result.outcome not in _LEDGER_OUTCOMES:
            continue
        if result.operation in _NON_LEDGER_OPERATIONS:
            continue
        if result.operation == "sweep_stale" and result.outcome != "updated":
            continue
        if (
            result.operation in _FOLDER_ONLY_OPERATIONS
            and not Path(result.path).is_dir()
        ):
            continue
        if result.path in seen:
            continue
        seen.add(result.path)
        before = earlier.get(result.path)
        created: bool | None
        if result.outcome == "created":
            created = True
        elif before is not None:
            created = before.created
        else:
            created = False
        digest, files = _written_digests(result, ignore)
        targets.append(
            LedgerTarget(
                path=result.path,
                mode=result.operation,
                ownership_class=result.detail.get("ownership_class", "operator-owned"),
                backup_ref=result.backup_path,
                outcome=result.outcome,
                created=created,
                owned=result.owned,
                digest=digest,
                files=files,
            )
        )
    return tuple(targets)


#: The operations that take out, or take Apothem's block out of, a file an
#: earlier install wrote and this one does not.
_REMOVAL_OPERATIONS: frozenset[str] = frozenset(
    op for op in _NON_LEDGER_OPERATIONS if op.startswith("retire_")
)


def removed_targets(run: MaterializationRun) -> tuple[LedgerTarget, ...]:
    """Project what *run* removed to the ``removed`` list of its install record.

    One :class:`LedgerTarget` per removal that changed the path and backed it
    up, one that stopped partway included. ``digest`` or ``files`` is what the
    pass left at the path, when something is still there. Duplicate paths keep the first backup.

    Returns:
        The targets, in the order the pass removed them.
    """
    targets: dict[str, LedgerTarget] = {}
    for result in run.results:
        if (
            result.operation not in _REMOVAL_OPERATIONS
            or result.outcome not in {"updated", "error"}
            or result.backup_path is None
        ):
            continue
        path = Path(result.path)
        targets.setdefault(
            result.path,
            LedgerTarget(
                path=result.path,
                mode=result.operation,
                ownership_class=result.detail.get("ownership_class", "apothem-owned"),
                backup_ref=result.backup_path,
                outcome=result.outcome,
                digest=file_digest(path) if path.is_file() else None,
                files=folder_digests(path) if path.is_dir() else None,
            ),
        )
    return tuple(targets.values())


def backup_ledger_targets(
    results: list[MaterializationResult],
) -> tuple[LedgerTarget, ...]:
    """Project the backups an uninstall or rollback relied on to ledger targets.

    One :class:`LedgerTarget` per result that carries a backup, with the same
    path, mode (the result ``operation``), ownership class and outcome
    projection :func:`_ledger_targets` uses for install records. Recording them
    keeps those backup sets referenced, so retention never deletes them while
    the record itself is kept. Duplicate paths keep the first backup, the
    state before the operation.

    Args:
        results: The results of the uninstall or rollback.

    Returns:
        The targets, in the order their results came.
    """
    targets: list[LedgerTarget] = []
    seen: set[str] = set()
    for result in results:
        if result.backup_path is None or result.path in seen:
            continue
        seen.add(result.path)
        targets.append(
            LedgerTarget(
                path=result.path,
                mode=result.operation,
                ownership_class=result.detail.get("ownership_class", "operator-owned"),
                backup_ref=result.backup_path,
                outcome=result.outcome,
            )
        )
    return tuple(targets)
