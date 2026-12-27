"""What an install pass removed because its release no longer writes it there.

An install or update takes out a file an earlier release wrote and this one
does not (see :mod:`~.install_driver_retire`), after a backup. That path is no
longer installed, so the install record leaves it out of ``targets`` and lists
it in ``removed`` with its backup. Rollback reads that list to put each path
back.

A record written by release 2.0.0 or earlier has no such list. :func:`removed_by`
then works it out from the install before it and the backup set of the pass.
:func:`still_missing` names what the restored install wrote and is still gone.
"""

from __future__ import annotations

import contextlib
import os
import shutil
from collections.abc import Iterable
from pathlib import Path
from typing import Final

from apothem.lib import home_write_guard, install_ledger
from apothem.lib.error_text import error_text
from apothem.lib.harness_materializer import whole_blocks
from apothem.lib.install_ledger import LedgerRecord, LedgerTarget

from .install_driver_backup import (
    _backup_relative_path,
    write_bytes_safely,
)
from .install_driver_blockfiles import without_block
from .install_driver_digests import file_digest, folder_digests
from .install_driver_pathsafety import (
    _is_link,
    _validate_target_path,
)
from .install_driver_shared import UserLevelGate
from .install_driver_types import RESTORE_REMOVED, MaterializationResult, _result
from .install_driver_written import _proof

#: Detail key on a ``restore_backup`` row that restored nothing because the
#: path is in the way or its backup is gone; the CLI reports it as a warning.
LEFT_IN_PLACE = "left_in_place"


#: The mode of a target that is a managed block in a file.
_BLOCK_MODE: Final[str] = "sentinel_merge"


def _restore_missing(
    recorded: LedgerTarget, *, root: Path, harness_name: str, allowed_root: Path
) -> list[MaterializationResult]:
    """Copy back each file of a swept path's backup that is missing now.

    Releases 1.0.1 to 1.5.0 swept folders that held a user's own files
    (``~/.claude/commands``, ``~/.codex/rules``). Rolling such an install back
    writes every file the sweep took that is not there now, atomically, and
    keeps every file that is, so nothing on disk is replaced. Each file written
    is its own ``created`` row, so a partly failed restore counts as a partial
    rollback and names what it wrote. A file that cannot be written (the path
    is unsafe, a file stands where a folder was, no permission) is listed in a
    closing ``error`` row; the others are still restored. Every row names the
    backup, so the rollback record keeps it referenced.
    """
    target = Path(recorded.path)
    backup = Path(str(recorded.backup_ref)) if recorded.backup_ref else None
    if backup is None or not backup.exists():
        return [
            _result(
                "skipped",
                "restore_backup",
                target,
                "left in place: Apothem no longer sweeps this path and its "
                "backup is gone, so nothing was restored there",
                detail={LEFT_IN_PLACE: "backup-gone"},
            )
        ]
    in_the_way = _in_the_way(target, backup)
    if in_the_way is not None:
        return [
            _result(
                "skipped",
                "restore_backup",
                target,
                f"left in place: {target} is now {in_the_way}, so nothing was "
                f"restored there; copy what you need from {backup}",
                backup_path=backup,
                detail={LEFT_IN_PLACE: in_the_way},
            )
        ]
    files = (
        [backup]
        if backup.is_file()
        else sorted(path for path in backup.rglob("*") if path.is_file())
    )
    rows: list[MaterializationResult] = []
    failed: list[str] = []
    for source in files:
        destination = (
            target if source == backup else target / source.relative_to(backup)
        )
        if destination.exists() or _is_link(destination):
            continue
        try:
            written = write_bytes_safely(
                destination,
                source.read_bytes(),
                install_root=root,
                harness_name=harness_name,
                operation="restore_backup",
                source=source,
                allowed_root=allowed_root,
            )
            if written.outcome == "created":
                shutil.copymode(source, destination)
        except home_write_guard.RealHomeWriteError:
            raise  # a refusal is not a file that could not be written
        except OSError:
            failed.append(str(destination))
            continue
        if written.outcome == "error":
            failed.append(str(destination))
        else:
            rows.append(
                _result(
                    "created",
                    "restore_backup",
                    destination,
                    f"restored from {source}",
                    source=source,
                    backup_path=backup,
                )
            )
    restored = len(rows)
    if failed:
        rows.append(
            _result(
                "error",
                "restore_backup",
                target,
                f"restored {restored} missing file(s) from {backup}; could not "
                f"write {', '.join(failed)}; copy them from the backup by hand",
                source=backup,
                backup_path=backup,
                detail={"failed": ", ".join(failed)},
            )
        )
        return rows
    message = (
        f"restored {restored} missing file(s) from {backup}; kept what is there now"
        if restored
        else f"left in place: everything in {backup} is still there"
    )
    rows.append(
        _result(
            "unchanged",
            "restore_backup",
            target,
            message,
            source=backup,
            backup_path=backup,
        )
    )
    return rows


def _in_the_way(target: Path, backup: Path) -> str | None:
    """Name what now stands at *target* that a restore of *backup* must not touch.

    A link (symlink or junction) is never written through. A folder backup
    cannot land on a file, nor a file backup on a folder.
    """
    if _is_link(target):
        return "a link"
    if backup.is_dir() and target.is_file():
        return "a file"
    if backup.is_file() and target.is_dir():
        return "a folder"
    return None


def restore_removed(
    removed: Iterable[LedgerTarget],
    *,
    gate: UserLevelGate,
    root: Path,
    harness_name: str,
    allowed_root: Path,
) -> list[MaterializationResult]:
    """Put back what an install pass removed, newest removal first.

    A path with nothing at it gets its whole backup. A folder the pass left
    there, because it held files of the user's, gets only the files it lacks;
    one made since stays as it is, with a warning. A file that is there is
    replaced only while it still has the content the pass left, which is the
    user's text around a managed block it took out. One changed since stays,
    with a warning that names the backup. A path that cannot be restored is an
    error, and the rest still go back.

    Args:
        removed: The removed paths, with their backups.
        gate: The harness's user-level folders, which are restored within the home.
        root: The folder the harness is installed in.
        harness_name: The harness the backups are filed under.
        allowed_root: The folder no other write may leave.

    Returns:
        The results, in the order the paths were handled.

    Raises:
        apothem.lib.home_write_guard.RealHomeWriteError: A write to the real home
            folder is refused under test.
    """
    results: list[MaterializationResult] = []
    for recorded in reversed(tuple(removed)):
        target_root = gate.boundary if gate.covers(recorded.path) else allowed_root
        with gate.scope_for(recorded.path):
            try:
                results.extend(
                    _restore_one(
                        recorded,
                        root=root,
                        harness_name=harness_name,
                        allowed_root=target_root,
                    )
                )
            except home_write_guard.RealHomeWriteError:
                raise  # a refusal is not a file that could not be written
            except (OSError, shutil.Error) as exc:
                results.append(
                    _result(
                        "error",
                        RESTORE_REMOVED,
                        Path(recorded.path),
                        f"could not restore it from {recorded.backup_ref} ({error_text(exc)}); "
                        "copy it from the backup by hand",
                        backup_path=Path(str(recorded.backup_ref)),
                    )
                )
    return results


def _restore_one(
    recorded: LedgerTarget, *, root: Path, harness_name: str, allowed_root: Path
) -> list[MaterializationResult]:
    """Put back one removed path (see :func:`restore_removed`)."""
    target = Path(recorded.path)
    backup = Path(str(recorded.backup_ref))
    if not backup.exists():
        return [
            _result(
                "error",
                RESTORE_REMOVED,
                target,
                f"the backup this install captured is gone: {backup}",
            )
        ]
    if backup.is_dir() and not os.path.lexists(target):
        refused = _validate_target_path(
            target, allowed_root=allowed_root, operation=RESTORE_REMOVED
        )
        if refused is not None:
            return [refused]
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(backup, target)
        return [
            _result(
                "created",
                RESTORE_REMOVED,
                target,
                "restored the folder the install removed",
                source=backup,
                backup_path=backup,
            )
        ]
    if backup.is_dir() and target.is_dir() and recorded.files is None:
        # The pass left no folder here, so this one is the user's.
        there = folder_digests(target)
        if folder_digests(backup).items() <= there.items():
            return []
        return [_kept(target, backup)]
    if backup.is_dir() or _in_the_way(target, backup) is not None:
        return _restore_missing(
            recorded, root=root, harness_name=harness_name, allowed_root=allowed_root
        )
    now = file_digest(target) if target.exists() else None
    if now is not None and now == file_digest(backup):
        return []
    if now != recorded.digest:
        return [_kept(target, backup)]
    written = write_bytes_safely(
        target,
        backup.read_bytes(),
        install_root=root,
        harness_name=harness_name,
        operation=RESTORE_REMOVED,
        source=backup,
        allowed_root=allowed_root,
    )
    if written.outcome == "error":
        return [written]
    # A new file gets owner-only permissions; the one that was here had its own.
    shutil.copymode(backup, target)
    return [
        _result(
            "created" if now is None else "updated",
            RESTORE_REMOVED,
            target,
            "restored the file the install removed or took its block out of",
            source=backup,
            backup_path=Path(written.backup_path) if written.backup_path else backup,
        )
    ]


def _kept(target: Path, backup: Path) -> MaterializationResult:
    """Return the warning for a path that is not as the pass left it."""
    return _result(
        "skipped",
        RESTORE_REMOVED,
        target,
        f"left in place: {target} is not what the install left there, so "
        f"nothing was restored; copy what you need from {backup}",
        backup_path=backup,
        detail={LEFT_IN_PLACE: "changed"},
    )


def removed_by(
    record: LedgerRecord,
    prior: LedgerRecord | None,
    *,
    gate: UserLevelGate,
    allowed_root: Path,
) -> tuple[LedgerTarget, ...]:
    """Return what a recorded install pass removed, each with its backup.

    A record that lists its removals is taken at its word. One from before that
    list existed is compared with the install it replaced: a path that only that
    one lists was removed by this pass when the pass's backups hold it as that
    install wrote it, or, for a managed block, with a block.

    Args:
        record: The pass.
        prior: The install it replaced, or None.
        gate: The harness's user-level folders.
        allowed_root: The folder no other write may leave.

    Returns:
        The removed paths, in the order *prior* lists them.
    """
    if record.removed is not None:
        return record.removed
    if prior is None:
        return ()
    sets = _backup_sets(record)
    listed = {target.path for target in record.targets}
    found: list[LedgerTarget] = []
    for target in prior.targets:
        if target.path in listed:
            continue
        boundary = gate.boundary if gate.covers(target.path) else allowed_root
        with gate.scope_for(target.path):
            relative = _backup_relative_path(Path(target.path), boundary)
        backup = next(
            (base / relative for base in sets if _holds(base / relative, target)), None
        )
        if backup is not None:
            found.append(_as_left(target, backup))
    return tuple(found)


def _as_left(target: LedgerTarget, backup: Path) -> LedgerTarget:
    """Return the removal of *target*, as a pass that recorded it would list it."""
    path = Path(target.path)
    digest: str | None = None
    left: dict[str, str] | None = None
    if backup.is_dir():
        # Only a file Apothem did not write kept the folder in place.
        if folder_digests(backup) != _proof(target):
            left = {}
    elif path.is_file() and target.mode == _BLOCK_MODE:
        with contextlib.suppress(OSError, UnicodeDecodeError):
            before = backup.read_text(encoding="utf-8")
            if path.read_text(encoding="utf-8") == without_block(path, before):
                digest = file_digest(path)
    return LedgerTarget(
        path=target.path,
        mode=target.mode,
        ownership_class=target.ownership_class,
        backup_ref=str(backup),
        digest=digest,
        files=left,
    )


def still_missing(
    record: LedgerRecord,
    prior: LedgerRecord | None,
    results: Iterable[MaterializationResult],
) -> list[MaterializationResult]:
    """Warn about each file of the earlier install that a rollback left absent.

    Rolling a pass back puts the install before it in place again, so its files
    should be there. One can be gone without a backup of the pass: a release
    that took none removed it, another install's update removed a folder both
    used, or the user did.

    Args:
        record: The pass that is rolled back, whose own paths are left out.
        prior: The install before it, or None.
        results: What the rollback did, whose paths are left out.

    Returns:
        The warnings, in the order *prior* lists the paths.
    """
    if prior is None:
        return []
    handled = {target.path for target in record.targets}
    handled.update(result.path for result in results)
    return [
        _result(
            "skipped",
            RESTORE_REMOVED,
            Path(target.path),
            "not restored: the install now in place wrote it, but it is gone and "
            "this rollback has no backup of it. If another tool's update removed "
            "it, roll that tool back too",
            detail={LEFT_IN_PLACE: "no-backup"},
        )
        for target in prior.targets
        if target.path not in handled
        and target.mode != "sweep_stale"
        and not os.path.lexists(target.path)
    ]


def install_before(record: LedgerRecord) -> LedgerRecord | None:
    """Return the install in place before a recorded one, at the same root.

    Args:
        record: The install.

    Returns:
        That install, or None when *record* is the first or no longer in place, or the
        ledger cannot be read.
    """
    try:
        active = install_ledger.active_install_records(record.harness, root=record.root)
    except (OSError, install_ledger.LedgerError):
        return None
    ids = [install.install_id for install in active]
    if record.install_id not in ids:
        return None
    position = ids.index(record.install_id)
    return active[position - 1] if position else None


def _backup_sets(record: LedgerRecord) -> list[Path]:
    """Return the backup folders the pass *record* describes may have written.

    A pass writes one set, so a folder its targets name is the answer. A pass
    that only removed files names none: then it is a folder stamped between the
    end of the pass recorded before it, at any root, and its own end, that no
    other record names. A set stamped in the very second that earlier pass
    ended counts, since the two cannot be told apart; what is taken from it is
    still checked against the record (see :func:`_holds`).
    """
    from apothem.harnesses._shared import install_driver

    backup_root = install_driver.BACKUP_ROOT
    named = _named_sets(record)
    if named:
        return named
    try:
        others = [
            other
            for other in install_ledger.read_records(record.harness)
            if other.install_id != record.install_id
        ]
    except (OSError, install_ledger.LedgerError):
        return []
    taken = {folder for other in others for folder in _named_sets(other)}
    first = max(
        (o.timestamp for o in others if o.timestamp < record.timestamp), default=""
    )
    return [
        folder
        for stamp in install_driver.list_backup_timestamps(record.harness)
        if _stamp(first) <= stamp[:15] <= _stamp(record.timestamp)
        and (folder := backup_root / stamp / record.harness) not in taken
    ]


def _named_sets(record: LedgerRecord) -> list[Path]:
    """Return the backup folders the targets of *record* name, without repeats."""
    from apothem.harnesses._shared import install_driver

    backup_root = install_driver.BACKUP_ROOT
    sets: dict[Path, None] = {}
    for target in (*record.targets, *(record.removed or ())):
        if target.backup_ref:
            try:
                parts = Path(target.backup_ref).relative_to(backup_root).parts
            except ValueError:
                continue
            sets.setdefault(backup_root.joinpath(*parts[:2]))
    return list(sets)


def _stamp(timestamp: str) -> str:
    """Return a record's ISO timestamp as a backup folder spells it, to the second."""
    return timestamp[:19].replace("-", "").replace(":", "")


def _holds(backup: Path, target: LedgerTarget) -> bool:
    """Return True when *backup* is a copy of what an install wrote as *target*.

    One recorded file must match. A file with a managed block may also hold the
    user's text or other line endings, so a block in the backup is enough where
    the restore can compare the text around it with the file still there, or
    where the backup holds no other text.
    """
    if any(
        file_digest(backup / name if name else backup) == digest
        for name, digest in (_proof(target) or {}).items()
    ):
        return True
    if target.mode != _BLOCK_MODE:
        return False
    try:
        text = backup.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    return bool(whole_blocks(text)) and (
        Path(target.path).is_file()
        or not without_block(Path(target.path), text).strip()
    )


__all__ = [
    "LEFT_IN_PLACE",
    "install_before",
    "removed_by",
    "restore_removed",
    "still_missing",
]
