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
    """Return the files of *entry*'s install that hold no Apothem block and must.

    The roots are the ones the install driver checks (see :func:`_harness_roots`).
    *stray* names the files whose markers need a fix by hand; they are left out.
    The block can be the only proof of an install, so a harness that does not
    read as *installed* still gets the files that are there and that its
    current install record lists.
    Empty when there is none, and when the files cannot be listed, as for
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
    """Return one phrase that names each of *files* and what it lacks.

    A file an update of *entry* would refuse to write also gets the step that
    comes before the update.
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
