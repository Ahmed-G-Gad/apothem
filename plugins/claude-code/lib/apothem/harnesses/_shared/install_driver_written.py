"""Remove a target only as far as its install record shows Apothem wrote it.

An install record carries the SHA-256 of each file the pass wrote (see
:mod:`install_driver_digests`). Uninstall removes a file only while it still
holds that content, so a file the user added to an Apothem folder, or one
that replaced an Apothem file of the same name, stays.
"""

from __future__ import annotations

import contextlib
import os
import re
from collections.abc import Callable, Mapping
from pathlib import Path

from apothem.lib.install_ledger import LedgerTarget

from .install_driver_backup import backup_existing
from .install_driver_blocks import whole_block_left
from .install_driver_digests import file_digest
from .install_driver_pathsafety import (
    _is_link,
    _unsafe_symlink,
    _validate_target_path,
    _walk_without_links,
    _write_boundary,
    kept_links_detail,
)
from .install_driver_types import (
    KEPT_REASON,
    MaterializationResult,
    _path_text,
    _result,
)

#: ``detail`` key of a removal: the files it kept because nothing shows Apothem
#: wrote them as they are now (newline-joined paths).
KEPT_FILES = "kept_files"

#: ``detail`` key of a failed removal: the files Apothem wrote that it could
#: not remove (newline-joined paths).
STUCK_FILES = "stuck_files"

#: The kept reason ``apothem update`` settles: a file that no install record
#: shows is Apothem's or not. The update records it, and a second uninstall then
#: finishes. A path kept after a finished uninstall (``no-active-install``) is
#: not one: no install is left to finish. It leaves the uninstall unfinished (see
#: :data:`install_driver_outcome.UNFINISHED_REASONS`); the ``detail`` key is
#: :data:`~install_driver_types.KEPT_REASON`.
NO_RECORD = "no-record"


def _proof(entry: LedgerTarget | None) -> dict[str, str] | None:
    """Return what the record shows Apothem wrote at *entry*, keyed by relative path.

    ``""`` keys a file target. ``None`` when the record holds no digests.
    """
    if entry is None:
        return None
    if entry.files is not None:
        return entry.files
    return {"": entry.digest} if entry.digest is not None else None


def _written_now(target: Path, proof: dict[str, str]) -> list[Path]:
    """Return the files at *target* that still hold what Apothem wrote.

    Reads through a link (nothing is removed here), never enters one below
    *target*.
    """
    if target.is_file():
        return [target] if _matches(target, proof.get("")) else []
    if not target.is_dir():
        return []
    return [
        path
        for path in _walk_without_links(target).files
        if _matches(path, proof.get(path.relative_to(target).as_posix()))
    ]


def _matches(path: Path, expected: str | None) -> bool:
    """Return True when *path* is readable and has the recorded SHA-256 *expected*.

    A path the record does not list, or one that cannot be read, never matches.
    """
    if expected is None:
        return False
    return file_digest(path) == expected


def _paths(text: str) -> list[str]:
    """Split a newline-joined ``detail`` value into paths.

    Only ``\\n`` separates them: a file name may hold other line breaks
    (``U+2028``, ``\\x85``), which :meth:`str.splitlines` would split on.
    """
    return [path for path in text.split("\n") if path]


def _files_in(target: Path) -> list[str] | None:
    """Return what the folder *target* holds (never through a link), or ``None``.

    Files, the links in it and the folders that cannot be read: a folder kept
    whole lists them all, so the report can name each one.
    """
    if not target.is_dir() or _is_link(target):
        return None
    walk = _walk_without_links(target)
    return [_path_text(path) for path in (*walk.files, *walk.links, *walk.unreadable)]


def _kept_whole(
    target: Path, reason: str, message: str, files: list[str] | None = None
) -> MaterializationResult:
    """Return the warning for a target an uninstall left in place.

    *files* names what is kept inside a folder target (``detail``
    ``kept_files``, present even when empty), so the report can list each one.
    """
    detail = {KEPT_REASON: reason}
    if files is not None:
        detail[KEPT_FILES] = "\n".join(files)
    return _result(
        "warning",
        "remove_existing",
        target,
        f"{target} was kept: {message}",
        detail=detail,
    )


def _through_link(
    target: Path, link: Path, proof: dict[str, str] | None
) -> MaterializationResult:
    """Return the warning for a target reached through *link*.

    It blocks the uninstall while files *proof* shows are Apothem's are behind
    the link: the tool still loads them. Otherwise the target stays and the
    uninstall completes.
    """
    detail = {"symlink": _path_text(link)}
    if proof is not None and _written_now(target, proof):
        detail["blocked"] = "1"
    return _result(
        "warning",
        "remove_existing",
        target,
        f"{target} is reached through the link {link}, so it was left in "
        "place: Apothem does not remove anything through a link",
        detail=detail,
    )


def _own_bytecode(source: Path) -> list[Path]:
    """Return the bytecode files Python compiled from the module *source*.

    These are ``__pycache__/<stem>.<tag>.pyc`` and
    ``__pycache__/<stem>.<tag>.opt-<n>.pyc`` beside *source*, for any
    interpreter tag. No other file in ``__pycache__`` counts as Apothem's, and
    nothing is read through a link.
    """
    if source.suffix != ".py":
        return []
    cache = source.parent / "__pycache__"
    if _is_link(cache) or not cache.is_dir():
        return []
    name = re.compile(
        re.escape(source.stem) + r"\.[A-Za-z0-9_-]+(?:\.opt-[0-9]+)?\.pyc"
    )
    try:
        entries = sorted(cache.iterdir())
    except OSError:
        return []
    return [
        path
        for path in entries
        if name.fullmatch(path.name) and not _is_link(path) and path.is_file()
    ]


def _remove_own_bytecode(removed: list[Path]) -> set[Path]:
    """Remove the bytecode of each module in *removed*; return its cache folders.

    A module that is still there (it could not be removed) keeps its bytecode.
    Where no pass over empty folders follows (the single-file path of
    :func:`remove_written`), the caller removes each returned ``__pycache__``
    folder once it is empty; :func:`_remove_matching` leaves that to
    :func:`_remove_empty_folders`.
    """
    caches: set[Path] = set()
    for source in removed:
        if os.path.lexists(source):
            continue
        for path in _own_bytecode(source):
            with contextlib.suppress(OSError):
                path.unlink()
            caches.add(path.parent)
    return caches


def _remove_matching(
    target: Path, written: list[Path]
) -> tuple[list[Path], list[Path]]:
    """Remove *written* under the folder *target*; return the files and links kept.

    The bytecode Python compiled from a removed module goes with it (see
    :func:`_own_bytecode`). Then each empty folder goes (see
    :func:`_remove_empty_folders`), an emptied ``__pycache__`` and a
    user's empty folder included: it holds nothing of anyone's, and it
    would keep *target* with nothing to report.
    """
    for path in written:
        if not _is_link(path):
            with contextlib.suppress(OSError):
                path.unlink()
    _remove_own_bytecode(written)
    _remove_empty_folders(target)
    if not target.exists():
        return [], []
    after = _walk_without_links(target)
    return after.files, [*after.links, *after.unreadable]


def _remove_empty_folders(target: Path) -> None:
    """Remove each empty folder in the folder *target*, deepest first, then *target*.

    Never through a link: the walk enters none, and none is removed. A folder
    that still holds something stays.
    """
    folders = [*_walk_without_links(target).folders, target]
    for folder in sorted(folders, key=lambda path: len(path.parts), reverse=True):
        if not _is_link(folder):
            with contextlib.suppress(OSError):
                folder.rmdir()


def _kept_detail(kept: list[Path]) -> dict[str, str]:
    """Return the ``detail`` that names the files in *kept*; empty for none."""
    return {KEPT_FILES: "\n".join(map(_path_text, kept))} if kept else {}


def _kept_folder(target: Path) -> MaterializationResult | None:
    """Return the result for a folder in which nothing is Apothem's as it is now.

    Nothing is removed. The result's ``detail`` names the folder's files as
    ``kept_files``, and its links and unreadable folders as ``kept_links``;
    :func:`kept_file_warnings` and the link warnings report them. A folder that
    holds no file goes, with the empty folders in it (it holds nothing of
    anyone's); one that stays is reported.
    """
    walk = _walk_without_links(target)
    if not walk.files and not walk.links and not walk.unreadable:
        _remove_empty_folders(target)
        if not target.exists():
            return None
        return _kept_whole(target, "not-removed", "it could not be removed")
    return _result(
        "unchanged",
        "remove_existing",
        target,
        f"{target} was kept",
        detail={
            **kept_links_detail([*walk.links, *walk.unreadable]),
            **_kept_detail(walk.files),
        },
    )


def remove_written(
    target: Path,
    *,
    recorded: Mapping[str, LedgerTarget] | None,
    install_root: Path,
    harness_name: str,
    allowed_root: Path | None = None,
    expected: Callable[[Path], dict[str, str] | None] | None = None,
    installs_ended: bool = False,
) -> MaterializationResult | None:
    """Remove a target only as far as Apothem wrote it.

    A file goes only while its SHA-256 matches the recorded ``digest``. In a
    folder only the recorded files whose content still matches go, then each
    folder left empty. Everything else stays and is named in the result: a file
    the user added or changed, a target the record does not list, and anything
    behind a link. The target is backed up first.

    The files kept in a folder are named in the result's ``detail`` as
    ``kept_files``, and :func:`kept_file_warnings` reports them.

    Args:
        target: The file or folder.
        recorded: Path -> its entry in the install record; None when no install is in
            place.
        install_root: The folder the harness is installed in.
        harness_name: The harness the backups are filed under.
        allowed_root: The folder no write may leave; None takes it from *install_root*.
        expected: Gives the digests an install writes at a path (see
            :func:`install_driver_expected.expected_digests`). It is asked only after a
            finished uninstall.
        installs_ended: Counts only when no install is in place. True when the latest
            record here is a finished uninstall. The target is then compared with
            *expected*, with no install-time token filled, so a file that names an
            interpreter never matches (see
            :func:`install_driver_expected.expected_lookup`). A file with those bytes
            goes, and so does a folder without files. The rest stays with a warning
            (``no-active-install``) that does not stop the uninstall, unless a file with
            those bytes is behind a link. False for any other history: nothing then
            shows whether Apothem wrote what is there, and the uninstall does not finish
            (``no-record``).

    Returns:
        What was removed or kept, or None when nothing is at *target*.
    """
    allowed = _write_boundary(allowed_root, install_root)
    entry = None if recorded is None else recorded.get(_path_text(target))
    proof = _proof(entry)
    ended = recorded is None and installs_ended
    # Before the link check, so Apothem's files behind a link are found.
    if ended and expected is not None and os.path.lexists(target):
        proof = expected(target)
    target_error = _validate_target_path(
        target, allowed_root=allowed, operation="remove_existing"
    )
    if target_error is not None:
        link = _unsafe_symlink(target, allowed)
        if link is None:
            return target_error
        return _through_link(target, link, proof)
    if not target.exists():
        return None
    written = [] if proof is None else _written_now(target, proof)
    if proof is None or (ended and not written):
        files = _files_in(target)
        if ended and files == []:
            # A folder that holds no file holds nothing of anyone's.
            return _kept_folder(target)
        return _kept_whole(
            target, *_why_kept(recorded, entry, ended=installs_ended), files=files
        )
    if not written and target.is_file():
        return _kept_whole(
            target, "changed", "it is not what Apothem wrote (changed or yours)"
        )
    if not written:
        return _kept_folder(target)
    backup = backup_existing(
        target,
        install_root=install_root,
        harness_name=harness_name,
        allowed_root=allowed,
    )
    if target.is_file():
        with contextlib.suppress(OSError):
            target.unlink()
        for cache in _remove_own_bytecode([target]):
            with contextlib.suppress(OSError):
                cache.rmdir()
        kept_files: list[Path] = []
        kept_links: list[Path] = []
    else:
        kept_files, kept_links = _remove_matching(target, written)
    stuck = [path for path in written if os.path.lexists(path)]
    # A file Apothem wrote that would not go is named as stuck, never as a
    # kept file of the user's.
    kept = _kept_detail([path for path in kept_files if path not in stuck])
    if stuck:
        return _result(
            "error",
            "remove_existing",
            target,
            f"could not remove {len(stuck)} file(s) Apothem wrote at {target}; "
            "close what holds them or make them writable, then run the command "
            "again",
            backup_path=backup,
            detail={STUCK_FILES: "\n".join(map(_path_text, stuck)), **kept},
        )
    return _result(
        "updated",
        "remove_existing",
        target,
        "removed the files Apothem wrote",
        backup_path=backup,
        detail={**kept_links_detail(kept_links), **kept},
    )


def _why_kept(
    recorded: Mapping[str, LedgerTarget] | None,
    entry: LedgerTarget | None,
    *,
    ended: bool,
) -> tuple[str, str]:
    """Return the ``kept_reason`` and message for a target nothing proves.

    See :func:`remove_written` for each case.
    """
    if recorded is None and ended:
        return "no-active-install", _NO_ACTIVE_INSTALL
    if recorded is None:
        return NO_RECORD, "no install record shows whether Apothem wrote it"
    if entry is None:
        return "unrecorded", "the install record does not list it"
    return "unrecorded", "the install record holds no checksum of it"


#: Why a path stays when no install is recorded here after a finished uninstall.
_NO_ACTIVE_INSTALL = (
    "no install record lists it, and it does not match what this release "
    "writes; remove it by hand if you no longer want it"
)


def kept_file_warnings(
    results: list[MaterializationResult],
) -> list[MaterializationResult]:
    """Return a warning for each folder in which a removal kept files.

    They are the user's or changed. Each warning names its files in ``detail``
    (``kept_files``). A result that is itself a warning already reports its
    target and is skipped, so nothing is reported twice.

    Args:
        results: The removal results to read.

    Returns:
        The warnings; empty when nothing was kept.
    """
    warnings = []
    for result in results:
        if result.outcome == "warning":
            continue
        kept = _paths(result.detail.get(KEPT_FILES, ""))
        if kept:
            warnings.append(
                _kept_whole(
                    Path(result.path),
                    "changed",
                    f"{len(kept)} file(s) in it are not what Apothem wrote "
                    "(changed or yours)",
                    files=kept,
                )
            )
    return warnings


def still_written(entry: LedgerTarget) -> bool:
    """Tell whether a recorded file still has the content Apothem wrote.

    After an unfinished uninstall it shows whether an install is still there. A
    path that merely exists, such as a settings file the tool made again, proves
    nothing. In a managed-block file the block is what Apothem wrote, not the
    whole file, so it counts while both markers are there. A BEGIN marker
    without END does not count, because the uninstall leaves that file as it is
    (see :func:`install_driver_blocks.whole_block_left`).

    Args:
        entry: The file, as the install record lists it.

    Returns:
        True also for a path that exists and has no checksum in the record.
    """
    if entry.mode == "sentinel_merge":
        return whole_block_left(entry)
    proof = _proof(entry)
    if proof is None:
        # A file that could not be read has no checksum: the path is then the
        # evidence.
        return os.path.lexists(entry.path)
    return bool(_written_now(Path(entry.path), proof))
