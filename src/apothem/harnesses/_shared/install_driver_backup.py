"""Backup capture, atomic write, restore, and install-ledger projection."""

from __future__ import annotations

import contextlib
import hashlib
import os
import shutil
from pathlib import Path

from apothem.lib import atomic_io, home_write_guard, install_ledger
from apothem.lib.install_ledger import LedgerRecord
from apothem.lib.propagation import user_home

from .install_driver_digests import _LEDGER_OUTCOMES as _LEDGER_OUTCOMES
from .install_driver_digests import _NON_LEDGER_OPERATIONS as _NON_LEDGER_OPERATIONS
from .install_driver_digests import _ledger_targets as _ledger_targets
from .install_driver_digests import backup_ledger_targets as backup_ledger_targets
from .install_driver_digests import removed_targets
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
    """Rename *target* to a timestamped sibling backup when it is a file.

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

    A rollback or an uninstall copies each file into the backup root before it
    changes it, and appends a ledger record after the last change. While
    pytest runs, a backup root or ledger in a protected folder of the real
    home (see :mod:`apothem.lib.home_write_guard`) would stop the pass partway,
    with what it had changed unrecorded. Called before the first change, this
    refuses the pass while nothing has changed. *operation* names the pass for
    the message (``roll back``, ``uninstall``).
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
    """Copy an existing target into the Apothem backup root before mutation.

    The backup is keyed by *target*'s path relative to *allowed_root* (the
    allowed-write boundary; defaults to *install_root* for callers that share the
    two), so the backup tree mirrors the boundary-relative layout that
    :func:`restore_backup` reconstructs against. While a pytest test runs, a
    backup root in the account's real home is refused before any folder is made
    (see :mod:`apothem.lib.home_write_guard`).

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
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
    except home_write_guard.RealHomeWriteError:
        raise
    except OSError as exc:
        return _result(
            "error",
            operation,
            target,
            f"could not create target directory: {exc}",
            source=source,
        )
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
                f"could not back up existing target: {exc}",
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
            f"could not write target atomically: {exc}",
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
    """Append an install record for *run* to the per-harness ledger; return it.

    The record captures every file the pass wrote (including the materializer
    adapters' native configs, which are part of the adapter's combined run) so
    uninstall and rollback can reverse exactly what was installed rather than
    re-deriving intent from the live manifest. *missing_before* is the
    adapter's pre-install :func:`capture_missing_dirs` snapshot: the ones that
    exist now are the directories this pass created, recorded so rollback and
    uninstall can remove them once empty. A dry-run pass records nothing
    (returns ``None``); a pass that wrote nothing still records an empty-target
    install marker so the harness+root has a latest record.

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
    """Record *run* in the install ledger and return it unchanged.

    The pass-through an adapter's ``install``/``update`` wraps around its final
    :class:`MaterializationRun` so every supported install surface (the CLI, the
    plugin shim, a direct adapter call) writes the ledger record uniformly at the
    one layer that sees the complete run — manifest targets, the projected
    instruction anchor, and any materializer-rendered native config alike.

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
            f"the files were written, but the install could not be recorded ({exc})",
            detail={
                "fix": "Fix what stopped the record (a full disk or a missing "
                "permission, say), then run the command again. Until then an "
                "uninstall or a rollback does not know these files."
            },
        )
        raise MaterializationError(
            f"install not recorded: {exc}", run.extend([unrecorded])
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
    """Restore a harness's files from a ``~/.apothem/backups/<timestamp>`` set.

    The backup tree at ``BACKUP_ROOT/<timestamp>/<harness_name>/`` mirrors the
    layout captured before the matching install pass, keyed relative to the
    allowed-write boundary (the home/parent for user-scope, the project root for
    project-scope). Each backed-up file is copied back to
    ``<allowed_root>/<relative-path>``, recreating parents and backing up
    whatever currently occupies the destination (the restore is itself
    reversible). Because the key is boundary-relative, an out-of-root target
    (codex ``~/.config/apothem/…`` or ``~/.agents/skills/…``) restores to its
    true original path rather than collapsing under the harness root.

    When *only_refs* is supplied (a set of resolved backup-file paths — the
    ``backup_ref`` values recorded by one install pass), restoration is scoped
    to exactly those files. The timestamp slug is second-granular, so two
    install passes in the same second share a ``<timestamp>/<harness>/`` set;
    scoping to a single record's refs keeps a rollback from clobbering files a
    sibling pass backed up under the shared timestamp. ``None`` restores the
    whole set (the legacy contract).

    Only file contents are restored; an intentionally-empty directory the
    operator had created is not recreated (the backup walk keys on files). This
    is a deliberate scope limit — config trees Apothem backs up are file sets,
    not empty-directory structures.

    A file under the set's ``__home__/`` directory was taken from the user home
    by an install whose own boundary was not the home (a project-scope install
    writing ``~/.agents/skills/``). It is restored to the home, whatever
    *project_root* is: a project may hold a ``.agents/skills/`` of its own, and
    a restore must never write there. Nothing in the CLI calls this function
    today (rollback restores each recorded ``backup_ref`` directly); a caller
    that adds one must pass the root the original install used.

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
                    f"could not read backup file: {exc}",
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
