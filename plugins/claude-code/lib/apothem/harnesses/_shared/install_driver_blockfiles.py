"""Which files an install keeps Apothem's managed block in, and which lost it.

The manifest's ``sentinel_merge`` targets are such files, and so are the ones
an adapter writes outside the manifest: the :data:`BOLT_ON_ANCHORS` and the
rules file of each OpenClaw workspace. Only an install record shows that
Apothem wrote one of those, since a project's own ``CLAUDE.md`` is not
Apothem's. Everything here reads files and the install ledger and writes
nothing.
"""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
from typing import Final

from apothem.lib import install_ledger
from apothem.lib.harness_materializer import (
    complete_managed_block,
    remove_managed_block,
)
from apothem.lib.install_ledger import LedgerRecord
from apothem.lib.propagation import resolve_target

from .install_driver_homelink import link_refusal_reason_and_fix
from .install_driver_jsonmerge import _LossyRewriteError, _read_existing
from .install_driver_keys import path_key
from .install_driver_layout import _load_rules
from .install_driver_pathsafety import (
    _allowed_write_root,
    _root_for,
    _validate_target_path,
)

#: Where the single-file-config adapters keep the profile document
#: (``PROFILE_DOCUMENT_RELATIVE``; importing it from
#: :mod:`install_driver_merge` would close an import cycle).
_PROFILE_DOCUMENT: Final[str] = "apothem/rules/00-apothem-profile.md"

#: The file each adapter that writes one of the :data:`BOLT_ON_ANCHORS` writes
#: on every install, by package name.
REQUIRED_ANCHORS: Final[dict[str, str]] = {
    "claude_code": "CLAUDE.md",
    "hermes": _PROFILE_DOCUMENT,
    "open_claw": _PROFILE_DOCUMENT,
    "opencode": _PROFILE_DOCUMENT,
    "qwen_code": _PROFILE_DOCUMENT,
}

#: The instruction files an install folds its managed block into outside its
#: manifest, relative to the install root: claude-code's ``CLAUDE.md`` and the
#: single-file-config adapters' profile document.
BOLT_ON_ANCHORS: Final[tuple[str, ...]] = ("CLAUDE.md", _PROFILE_DOCUMENT)


#: The name, without its ending, of each rules file Apothem writes whole. Only
#: such a file gets frontmatter from Apothem.
_RULES_FILE_STEM: Final[str] = "apothem-rules"


def without_block(path: Path, text: str) -> str:
    """Return *text*, the content of *path*, without Apothem's managed block.

    Frontmatter right above the block goes with it only in a rules file of
    Apothem's own; in a file shared with the operator, such as ``CLAUDE.md``, it is
    theirs (see :func:`apothem.lib.harness_materializer.remove_managed_block`).
    """
    return remove_managed_block(text, own_head=path.stem == _RULES_FILE_STEM)


def text_at(path: Path) -> str:
    """Return a file's text, or ``""`` when it cannot be read.

    Args:
        path: The file.

    Returns:
        The text, with replacement characters for bytes that are not UTF-8.
    """
    try:
        return path.read_bytes().decode("utf-8", errors="replace")
    except OSError:
        return ""


def manifest_block_files(
    harness_name: str, *, harness_root: Path | None, project_root: Path | None
) -> list[Path]:
    """Return the manifest's managed-block targets, resolved against the root.

    Returns:
        The files in manifest order; they may not exist.
    """
    return [
        resolve_target(
            entry.target, harness_root=harness_root, project_root=project_root
        )
        for entry in _load_rules(harness_name).install
        if entry.mode == "sentinel_merge"
    ]


def recorded_block_files(records: Iterable[LedgerRecord]) -> list[Path]:
    """Return the managed-block files *records* list, in their order."""
    return [
        Path(target.path)
        for record in records
        for target in record.targets
        if target.mode == "sentinel_merge"
    ]


def current_block_files(harness_name: str, root: Path) -> list[Path]:
    """List the files the current install must have written a managed block into.

    They are the ones its record lists, then the one the harness writes on every
    install (:data:`REQUIRED_ANCHORS`). A record can lack that one when the
    install ended before writing it.

    Args:
        harness_name: The adapter's folder name.
        root: The folder the harness is installed in.

    Returns:
        The files, each once; empty without a readable record.
    """
    try:
        record = install_ledger.current_install_record(harness_name, root=root)
    except (OSError, install_ledger.LedgerError):
        return []
    if record is None:
        return []
    required = REQUIRED_ANCHORS.get(harness_name)
    return without_repeats(
        [
            *recorded_block_files([record]),
            *([root / required] if required is not None else []),
        ]
    )


def without_repeats(paths: Iterable[Path]) -> list[Path]:
    """Return *paths* with each file once, however it is spelled.

    Args:
        paths: The files, in the order to keep.

    Returns:
        The first spelling of each file, in the order given.
    """
    unique: dict[str, Path] = {}
    for path in paths:
        unique.setdefault(path_key(path), path)
    return list(unique.values())


def blockless_files(
    harness_name: str, *, harness_root: Path | None, project_root: Path | None
) -> list[Path]:
    """Return the files that must hold Apothem's managed block and hold none.

    The files looked at are the manifest's managed-block targets and those of
    the current install (see :func:`current_block_files`). An earlier record
    does not count: it can list a file the current install no longer writes.
    Without a readable record only the manifest's count. A recorded file whose
    folder is gone, such as the rules file of an OpenClaw workspace that was
    deleted, does not count either, unless it is one of the :data:`BOLT_ON_ANCHORS`, which every
    install of its tool writes.

    A file counts as holding the block only while both markers are there (see
    :func:`apothem.lib.harness_materializer.complete_managed_block`). A file
    that is missing or cannot be read holds none.

    Args:
        harness_name: The tool's registered name.
        harness_root: The tool's own folder, or ``None`` for the default.
        project_root: The project folder of a project install, or ``None``.

    Returns:
        The files, manifest targets first, without repeats; empty when every one
        holds its block.
    """
    root = _root_for(harness_root, project_root)
    always = {path_key(root / relative) for relative in BOLT_ON_ANCHORS}
    recorded = [
        path
        for path in current_block_files(harness_name, root)
        if path.parent.is_dir() or path_key(path) in always
    ]
    candidates = [
        *manifest_block_files(
            harness_name, harness_root=harness_root, project_root=project_root
        ),
        *recorded,
    ]
    return [
        path
        for path in without_repeats(candidates)
        if complete_managed_block(text_at(path)) is None
    ]


def block_write_refusal_fix(
    path: Path, *, harness_root: Path | None, project_root: Path | None
) -> str:
    """Return how to fix the refusal an update would give at *path*, or ``""``.

    An update refuses a link that leads out of the install's root and a file
    whose text it cannot write back unchanged.

    Args:
        path: The file the update would write the managed block into.
        harness_root: The tool's own folder, or ``None`` for a project install.
        project_root: The project folder of a project install, or ``None``.

    Returns:
        The fix, or the refusal's own message when a refused path has no fix of
        its own; empty when the update would not refuse the file.
    """
    refused = _validate_target_path(
        path,
        allowed_root=_allowed_write_root(harness_root, project_root),
        operation="sentinel_merge",
        mutating=False,
    )
    if refused is not None:
        named = link_refusal_reason_and_fix(refused)
        return named[1] if named is not None else refused.message
    try:
        _read_existing(path)
    except _LossyRewriteError as refusal:
        return refusal.fix
    return ""
