"""What a file that lost Apothem's managed block means for ``verify`` and ``doctor``.

A file that must hold Apothem's managed block and holds none fails its tool's
verify (see
:func:`apothem.harnesses._shared.install_driver_blockfiles.blockless_files`).
An update writes the block back and keeps the operator's text, so a failed
``verify`` row and ``doctor``'s failed check name each such file and that
command. A file an update refuses to write (a link, text that is not UTF-8)
is named with what to do first. A file whose markers need a fix by hand is left to
:mod:`apothem.cli._stray_begin_report`. Everything here reads files and the
install ledger and writes nothing.
"""

from __future__ import annotations

from collections.abc import Collection, Sequence
from pathlib import Path

from apothem.cli._helpers import _Adapter, _harness_roots
from apothem.harnesses._shared.install_driver_blockfiles import (
    block_write_refusal_fix,
    blockless_files,
    current_block_files,
)
from apothem.harnesses._shared.install_driver_keys import path_key
from apothem.lib.harness_registry import HarnessRegistryEntry


def missing_block_paths(
    entry: HarnessRegistryEntry,
    adapter: _Adapter,
    project_root: Path | None,
    *,
    stray: Collection[Path] = (),
    installed: bool = True,
) -> list[Path]:
    """Find the files of an install that must hold an Apothem block and do not.

    The install's folders are the ones the install driver checks (see
    :func:`_harness_roots`).

    Args:
        entry: The harness's registry entry.
        adapter: Its adapter.
        project_root: The project folder, or None without one.
        stray: Files whose markers need a fix by hand; they are left out.
        installed: Whether the harness reads as installed. The block can be the only
            proof of that, so without it the existing files that the current install
            record lists still count.

    Returns:
        The files. Empty also when they cannot be listed, as in
        :func:`apothem.cli._stray_begin_report.stray_begin_paths`.
    """
    harness_root, scoped_project = _harness_roots(entry, adapter, project_root)
    root = harness_root if harness_root is not None else scoped_project
    if root is None:
        return []
    try:
        found = blockless_files(
            entry.package_key, harness_root=harness_root, project_root=scoped_project
        )
    except (OSError, RuntimeError, ValueError):
        return []
    if not installed:
        recorded = {
            path_key(path) for path in current_block_files(entry.package_key, root)
        }
        found = [p for p in found if p.exists() and path_key(p) in recorded]
    return [path for path in found if path not in stray]


def missing_block_text(
    files: Sequence[Path],
    entry: HarnessRegistryEntry,
    adapter: _Adapter,
    project_root: Path | None,
) -> str:
    """Name each file and what it lacks, in one phrase.

    A file the update would refuse to write also gets the step that comes first.

    Args:
        files: The files :func:`missing_block_paths` returned.
        entry: The harness's registry entry.
        adapter: Its adapter.
        project_root: The project folder, or None without one.
    """
    roots = _harness_roots(entry, adapter, project_root)
    return "; ".join(_missing_text(path, *roots) for path in files)


def _missing_text(
    path: Path, harness_root: Path | None, project_root: Path | None
) -> str:
    """Return what *path* lacks, and what to do before an update can write it."""
    text = (
        f"{path} holds no Apothem block"
        if path.exists()
        else f"{path}, which holds Apothem's block, is missing"
    )
    fix = block_write_refusal_fix(
        path, harness_root=harness_root, project_root=project_root
    )
    if not fix:
        return text
    fix = fix.removesuffix(".").removesuffix(", then run the command again")
    return f"{text}; before the update, {fix[:1].lower()}{fix[1:]}"
