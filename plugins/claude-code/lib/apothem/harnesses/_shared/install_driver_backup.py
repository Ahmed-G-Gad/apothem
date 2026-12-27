"""Backup capture, atomic write, restore, and install-ledger projection."""

from __future__ import annotations

import contextlib
import hashlib
import os
import shutil
from pathlib import Path

from apothem.lib import atomic_io, home_write_guard, install_ledger
from apothem.lib.error_text import error_text
from apothem.lib.install_ledger import LedgerRecord
from apothem.lib.propagation import user_home

from .install_driver_digests import _LEDGER_OUTCOMES as _LEDGER_OUTCOMES
from .install_driver_digests import _NON_LEDGER_OPERATIONS as _NON_LEDGER_OPERATIONS
from .install_driver_digests import _ledger_targets as _ledger_targets
from .install_driver_digests import backup_ledger_targets as backup_ledger_targets
from .install_driver_digests import removed_targets
from .install_driver_folders import ensure_directory
from .install_driver_pathsafety import (
    _allowed_write_root,
    _is_link,
    _normalized,
    _remove_tree_keeping_links,
    _root_for,
    _validate_target_path,
    _write_boundary,
    kept_links_detail,
)
from .install_driver_retention import apply_retention
from .install_driver_shared import HOME_BACKUP_SEGMENT, home_backup_relative
from .install_driver_types import (
    MaterializationError,
    MaterializationResult,
    MaterializationRun,
    _result,
    note_write,
)


def _unique_path(path: Path) -> Path:
    """Return *path* or a suffixed sibling when the path already exists."""
    if not path.exists():
        return path
    for index in range(1, 1000):
        candidate = path.with_name(f"{path.name}.{index}")
        if not candidate.exists():
            return candidate
    raise RuntimeError(f"cannot allocate backup path for {path}")


def _reserve_unique_backup(base: Path, *, is_dir: bool) -> Path:
    """Atomically reserve a unique backup destination, suffixing on collision.

    Closes the check-then-act race that lets two concurrent install passes
    resolve the same ``base`` within a single timestamp second (the granularity
    of ``_timestamp_slug``). The first reserver gets ``base``; subsequent
    reservers get ``base.1``, ``base.2`` ... . The reservation is the
    filesystem object itself — an empty directory for tree backups, an
    exclusively-created placeholder file for single-file backups — so the win
    is atomic across processes rather than a non-atomic existence check that
    races into ``FileExistsError`` (Windows ``WinError 183``).

    The uncontended path returns ``base`` unchanged, preserving the documented
    ``~/.apothem/backups/<timestamp>/<harness>/<relative-path>`` layout for the
    common case; the suffix appears only on a genuine same-second collision.

    Args:
        base: The desired destination path under the backup root.
        is_dir: ``True`` when *base* names a directory backup (reserved via
            ``mkdir``), ``False`` when it names a file backup (reserved via an
            exclusive ``touch``).

    Returns:
        The reserved destination path. Callers populate it: a directory backup
        copies into it with ``dirs_exist_ok=True``; a file backup overwrites
        the placeholder via ``copy2``.

    Raises:
        RuntimeError: When 1000 suffixed candidates are all taken.
    """
    base.parent.mkdir(parents=True, exist_ok=True)
    for index in range(1000):
        candidate = base if index == 0 else base.with_name(f"{base.name}.{index}")
        try:
            if is_dir:
                candidate.mkdir()
            else:
                candidate.touch(exist_ok=False)
        except FileExistsError:
            continue
        return candidate
    raise RuntimeError(f"cannot allocate backup path for {base}")


def _sibling_backup_path(target: Path) -> Path:
    """Return a timestamped sibling backup path for a file target."""
    from apothem.harnesses._shared import install_driver

    timestamp = install_driver._timestamp_slug()
    return _unique_path(target.parent / f"{target.name}.{timestamp}.bak")


def _replace_path(
    target: Path,
    *,
    install_root: Path,
    harness_name: str,
    allowed_root: Path | None = None,
) -> MaterializationResult | None:
    """Backup and remove one existing target before writing its replacement.

    A link inside a folder target stays (see
    :func:`_remove_tree_keeping_links`); the result's ``detail`` names it.
    """
    target_error = _validate_target_path(
        target,
        allowed_root=_write_boundary(allowed_root, install_root),
        operation="remove_existing",
    )
    if target_error is not None:
        return target_error
    if not target.exists():
        return None
    backup = backup_existing(
        target,
        install_root=install_root,
        harness_name=harness_name,
        allowed_root=_write_boundary(allowed_root, install_root),
    )
    kept: list[Path] = []
    if target.is_dir():
        kept = _remove_tree_keeping_links(target)
    else:
        with contextlib.suppress(OSError):  # pragma: no cover
            target.unlink()
    return _result(
        "updated",
        "remove_existing",
        target,
        "removed existing target before replacement",
        backup_path=backup,
        detail=kept_links_detail(kept),
    )


def backup_file_to_sibling(target: Path) -> Path | None:
    """Rename a file to a backup next to it, with the time in its name.

    Args:
        target: The file.

    Returns:
        The backup's path, or ``None`` when *target* is not a file.
    """
    if not target.is_file():
        return None
    home_write_guard.refuse_real_home_write(target, operation="rename")
    backup = _sibling_backup_path(target)
    target.rename(backup)
    return backup


def _backup_relative_path(target: Path, boundary_root: Path) -> Path:
    """Return *target* relative to the allowed-write boundary root.

    The boundary is ``_allowed_write_root`` (the home/parent for user-scope, the
    project root for project-scope) — NOT the narrower harness install root. A
    harness whose targets reach outside its own root (codex writes
    ``~/.config/apothem/…`` and ``~/.agents/skills/…`` alongside ``~/.codex/…``)
    therefore keeps each target's full relative path under the backup tree, so two
    distinct out-of-root files never collapse to one basename and
    :func:`restore_backup` can rebuild the original absolute path from the same
    boundary. The basename fallback only fires for a target genuinely outside the
    boundary (a defect the write path already refuses).

    A user-level target backed up while the install's own boundary is not the
    home is keyed ``__home__/<home-relative path>`` (see
    :func:`install_driver_shared.home_namespace`), so it never shares a key with
    a project file of the same relative path.
    """
    home_relative = home_backup_relative(target, boundary_root)
    if home_relative is not None:
        return home_relative
    try:
        return target.resolve().relative_to(boundary_root.resolve())
    except ValueError:
        return Path(target.name)


def _skip_links(folder: str, names: list[str]) -> set[str]:
    """``copytree`` ignore hook: leave out links, which point outside the backup.

    Copying through a link (a junction on Windows) would copy files that are
    not the target's, and a rollback would bring them back as a real folder.
    """
    return {
        name
        for name in names
        if _is_link(Path(folder) / name) or _unreadable(Path(folder) / name)
    }


def _unreadable(path: Path) -> bool:
    """Return True when *path* is a folder that cannot be listed.

    The backup leaves it out rather than failing; the sweep keeps such a
    folder in place with a warning, so nothing in it is lost.
    """
    if not path.is_dir():
        return False
    try:
        with os.scandir(path):
            return False
    except OSError:
        return True


def refuse_bookkeeping_in_real_home(harness_name: str, *, operation: str) -> None:
    """Refuse a pass whose backups or ledger record would land in the real home.

    A rollback or an uninstall backs up each file before it changes it, and
    writes its ledger record last. Under pytest a backup root or ledger in a
    protected folder of the real home (see :mod:`apothem.lib.home_write_guard`)
    would stop the pass partway, with its changes unrecorded. Called first, this
    stops it while nothing has changed.

    Args:
        harness_name: The harness the pass is for.
        operation: The pass, for the message: ``roll back`` or ``uninstall``.

    Raises:
        RealHomeWriteError: A test would write to the real home.
    """
    from apothem.harnesses._shared import install_driver

    home_write_guard.refuse_real_home_write(
        install_driver.BACKUP_ROOT,
        install_ledger.ledger_path(harness_name),
        operation=f"{operation} with its backups or ledger record in",
    )


def backup_existing(
    target: Path,
    *,
    install_root: Path,
    harness_name: str,
    allowed_root: Path | None = None,
) -> Path | None:
    """Copy a file or folder into the backup root before it is changed.

    The copy keeps the path it had below *allowed_root*, which is what
    :func:`restore_backup` puts it back by. Under pytest a backup root in the
    real home is refused before any folder is made (see
    :mod:`apothem.lib.home_write_guard`).

    Args:
        target: What is about to change.
        install_root: The folder the install writes into.
        harness_name: The harness the backup is filed under.
        allowed_root: The folder no write may leave; None means *install_root*.

    Returns:
        The backup's path, or ``None`` when there is nothing at *target*.
    """
    from apothem.harnesses._shared import install_driver

    if not target.exists():
        return None
    rel = _backup_relative_path(target, _write_boundary(allowed_root, install_root))
    base = (
        install_driver.BACKUP_ROOT
        / install_driver._timestamp_slug()
        / harness_name
        / rel
    )
    home_write_guard.refuse_real_home_write(base, operation="write a backup copy into")
    if target.is_dir():
        backup = _reserve_unique_backup(base, is_dir=True)
        shutil.copytree(target, backup, dirs_exist_ok=True, ignore=_skip_links)
    else:
        backup = _reserve_unique_backup(base, is_dir=False)
        shutil.copy2(target, backup)
    note_write(target, backup=backup)
    return backup


def _write_file_atomically(target: Path, data: bytes) -> None:
    """Write *data* through a sibling temp file and atomic replace.

    Delegates to :func:`apothem.lib.atomic_io.write_bytes_atomically` so the
    engine has a single atomic-write implementation shared with the state
    stores and the append-only ledger.
    """
    atomic_io.write_bytes_atomically(target, data)


def write_bytes_safely(
    target: Path,
    content: bytes,
    *,
    install_root: Path,
    harness_name: str,
    operation: str = "write_bytes",
    source: Path | None = None,
    allowed_root: Path | None = None,
) -> MaterializationResult:
    """Write bytes with no-op detection, backup-before-replace, and atomic swap.

    Args:
        target: The file to write.
        content: Its new bytes.
        install_root: The folder being installed into.
        harness_name: The harness the backup is filed under.
        operation: The operation name the result carries.
        source: The file the bytes came from, for the result.
        allowed_root: The folder writes must stay in, *install_root* by default.

    Returns:
        ``created``, ``updated``, or ``unchanged`` when the file already holds
        *content*; ``error`` when the target is refused or the system refuses the write.

    Raises:
        RealHomeWriteError: When a test would write into the real home.
    """
    from apothem.harnesses._shared import install_driver

    target_error = _validate_target_path(
        target,
        allowed_root=_write_boundary(allowed_root, install_root),
        operation=operation,
    )
    if target_error is not None:
        return target_error
    not_made = ensure_directory(target.parent, operation=operation)
    if not_made is not None:
        return not_made
    existed = target.exists()
    backup: Path | None = None
    if existed:
        try:
            if target.read_bytes() == content:
                return _result(
                    "unchanged",
                    operation,
                    target,
                    "content already matches",
                    source=source,
                )
        except OSError:
            # Best-effort read: backup and replacement still report any write error.
            pass
        try:
            backup = backup_existing(
                target,
                install_root=install_root,
                harness_name=harness_name,
                allowed_root=_write_boundary(allowed_root, install_root),
            )
        except home_write_guard.RealHomeWriteError:
            raise
        except OSError as exc:
            return _result(
                "error",
                operation,
                target,
                f"could not back up existing target: {error_text(exc)}",
                source=source,
            )
    try:
        install_driver._write_file_atomically(target, content)
    except home_write_guard.RealHomeWriteError:
        raise
    except OSError as exc:
        return _result(
            "error",
            operation,
            target,
            f"could not write target atomically: {error_text(exc)}",
            source=source,
            backup_path=backup,
        )
    if not existed:
        note_write(target)
    return _result(
        "updated" if existed else "created",
        operation,
        target,
        "wrote file",
        source=source,
        backup_path=backup,
    )


#: The message of a result that deleted an Apothem-only file outright.
REMOVED_APOTHEM_ONLY_FILE = "removed Apothem-only file"


def _guarded_unlink(
    target: Path,
    *,
    allowed_root: Path,
    operation: str,
) -> MaterializationResult:
    """Delete *target* after confirming it stays inside *allowed_root*.

    The deletion path for an Apothem-only file the surgical uninstall reduced to
    empty. Guards the unlink with the same path-escape / symlink check the write
    paths use, so an uninstall can never delete outside the materialization root.
    A file that cannot be deleted (another program holds it open, say) is an
    error, so the uninstall is unfinished and keeps the install recorded.
    """
    target_error = _validate_target_path(
        target, allowed_root=allowed_root, operation=operation
    )
    if target_error is not None:
        return target_error
    try:
        target.unlink()
    except FileNotFoundError:
        return _result("unchanged", operation, target, "Apothem-only file already gone")
    except OSError as exc:
        return _result(
            "error",
            operation,
            target,
            f"could not remove {target}, an Apothem-only file "
            f"({exc.strerror or exc}); close any program that holds it, then "
            "run the uninstall again",
        )
    return _result("updated", operation, target, REMOVED_APOTHEM_ONLY_FILE)


def _install_lock_path(harness_name: str, root: Path) -> Path:
    """Return the per-(harness, root) advisory install-lock path.

    Keyed by harness AND a digest of the resolved root so two installs into the
    same root serialize behind one lock while installs into different roots run
    concurrently. The lock lives under the (test-isolatable) ledger state root,
    not inside the install tree.
    """
    digest = hashlib.sha256(str(root.resolve()).encode("utf-8")).hexdigest()[:16]
    return install_ledger.STATE_ROOT / harness_name / f"{digest}.install.lock"


def _written_data_home(run: MaterializationRun) -> str | None:
    """Return the shared data home *run* wrote its data stores under, if any.

    The data-surface results carry the home they resolved and materialized (see
    ``_materialize_data_surfaces``). Data-surface results are excluded from the
    ledger targets, so the home travels on the record as its own field. Returns
    ``None`` when the pass wrote no data surface (an error or warning pass).
    """
    for result in run.results:
        if result.operation == "data_surface" and "data_home" in result.detail:
            return result.detail["data_home"]
    return None


def _rendered_python_bin() -> str | None:
    """Return the interpreter this pass wrote into hook commands, or ``None``.

    The ``${PYTHON_BIN}`` an enclosing ``content_tokens`` block set; rendering
    leaves an unset token as written. Doctor trusts this interpreter for the
    hooks of the install root.
    """
    from apothem.harnesses._shared import install_driver

    placeholder = "${PYTHON_BIN}"
    rendered = install_driver.render_content_tokens(placeholder, harness_root=None)
    return None if rendered == placeholder else rendered


def record_install(
    run: MaterializationRun,
    *,
    root: Path,
    missing_before: frozenset[Path] = frozenset(),
) -> LedgerRecord | None:
    """Append the record of an install to the harness's ledger.

    The record lists every file the pass wrote, a rendered configuration
    included. Uninstall and rollback then undo what was done, instead of
    guessing it from today's manifest. A pass that wrote nothing gets a record
    without targets, so that the ledger's newest record is still the newest
    pass.

    Args:
        run: What the pass did.
        root: The folder it installed into.
        missing_before: What :func:`capture_missing_dirs` found before the pass. The
            folders of it that exist now were created by the pass, and are removed again
            once they are empty.

    Returns:
        The record appended, or ``None`` for a dry run.
    """
    if run.dry_run:
        return None
    try:
        prior = install_ledger.current_install_record(run.harness, root=root)
    except install_ledger.LedgerError:
        prior = None
    record = LedgerRecord.create(
        harness=run.harness,
        root=root,
        kind="install",
        targets=_ledger_targets(run, prior=prior),
        created_dirs=tuple(
            sorted(str(path) for path in missing_before if path.is_dir())
        ),
        data_home=_written_data_home(run),
        python_bin=_rendered_python_bin(),
        removed=removed_targets(run),
    )
    install_ledger.append_record(record)
    apply_retention(run.harness)
    return record


def finalize_install(
    run: MaterializationRun,
    *,
    root: Path,
    missing_before: frozenset[Path] = frozenset(),
) -> MaterializationRun:
    """Record an install in the ledger and return it unchanged.

    An adapter wraps this around the end of its ``install`` and ``update``. That
    is the one place that sees everything the pass wrote, whether the command
    line, the plugin or a direct call started it.

    Args:
        run: What the pass did.
        root: The folder it installed into.
        missing_before: What :func:`capture_missing_dirs` found before the pass.

    Returns:
        *run* itself.

    Raises:
        MaterializationError: When the record cannot be written, though the
            install found the ledger ready before its first write (a full disk,
            say). Its run lists the files, which stay as they were written.
        RealHomeWriteError: When a test would write the ledger in the real home.
    """
    try:
        record_install(run, root=root, missing_before=missing_before)
    except home_write_guard.RealHomeWriteError:
        raise
    except (OSError, install_ledger.LedgerError) as exc:
        unrecorded = _result(
            "error",
            "record_install",
            install_ledger.ledger_path(run.harness),
            f"the files were written, but the install could not be recorded ({error_text(exc)})",
            detail={
                "fix": "Fix what stopped the record (a full disk or a missing "
                "permission, say), then run the command again. Until then an "
                "uninstall or a rollback does not know these files."
            },
        )
        raise MaterializationError(
            f"install not recorded: {error_text(exc)}", run.extend([unrecorded])
        ) from exc
    return run


def restore_backup(
    harness_name: str,
    timestamp: str,
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    only_refs: frozenset[str] | None = None,
) -> list[MaterializationResult]:
    """Put a harness's files back from one set of backups.

    The set at ``BACKUP_ROOT/<timestamp>/<harness_name>/`` keeps each file under
    the path it had below the folder the install was allowed to write to: the
    one above the harness folder, or the project. A target outside the harness
    folder, such as ``~/.agents/skills/…``, therefore returns to its true place.
    What stands there now is backed up first, so a restore can be undone too.

    Only files return. An empty folder of the user's is not made again.

    A file under ``__home__/`` came from the user's home, through an install
    into a project. It returns to the home whatever *project_root* is, because
    the project may hold an ``.agents/skills/`` of its own. A caller must pass
    the root the install used; the command line does not call this, since
    rollback restores each recorded ``backup_ref`` by itself.

    Args:
        harness_name: The harness the backups are filed under.
        timestamp: The set's folder name.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.
        only_refs: The backups to restore, as resolved paths, or None for the whole set.
            Two installs in the same second share a set, and this keeps a rollback from
            touching the other one's files.

    Returns:
        One result per file restored; one ``skipped`` result when there is no such
        backup set.

    Raises:
        ValueError: When neither *harness_root* nor *project_root* is supplied.
    """
    from apothem.harnesses._shared import install_driver

    root = _root_for(harness_root, project_root)
    allowed_root = _allowed_write_root(harness_root, project_root)
    backup_set = install_driver.BACKUP_ROOT / timestamp / harness_name
    if not backup_set.is_dir():
        return [
            _result(
                "skipped",
                "restore_backup",
                backup_set,
                "no backup set for this harness and timestamp",
            )
        ]
    results: list[MaterializationResult] = []
    for backup_file in sorted(p for p in backup_set.rglob("*") if p.is_file()):
        if only_refs is not None and str(backup_file.resolve()) not in only_refs:
            # Scoped restore: this file belongs to a sibling pass that shared
            # the second-granular timestamp slug, not the record being rolled
            # back. Skip it so the rollback restores only its own targets.
            continue
        relative = backup_file.relative_to(backup_set)
        dest_root = allowed_root
        if relative.parts[0] == HOME_BACKUP_SEGMENT:
            # A file taken from the user home while the install's boundary was
            # not the home: it goes back to the home, never into the project.
            dest_root = _normalized(user_home())
            relative = Path(*relative.parts[1:])
        dest = dest_root / relative
        try:
            data = backup_file.read_bytes()
        except OSError as exc:  # pragma: no cover - defensive
            results.append(
                _result(
                    "error",
                    "restore_backup",
                    dest,
                    f"could not read backup file: {error_text(exc)}",
                    source=backup_file,
                )
            )
            continue
        results.append(
            write_bytes_safely(
                dest,
                data,
                install_root=root,
                harness_name=harness_name,
                operation="restore_backup",
                source=backup_file,
                allowed_root=dest_root,
            )
        )
    if not results:
        results.append(
            _result(
                "unchanged",
                "restore_backup",
                backup_set,
                "backup set contained no files",
            )
        )
    return results
