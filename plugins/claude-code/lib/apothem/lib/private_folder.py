"""Say whether a folder is the user's own or part of a project.

What is private to the user may be written only in a folder of their own. A
variable such as ``CODEX_HOME`` can put a tool's folder in a project, where a
file may be committed and read by others.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Final

from apothem.lib import install_ledger
from apothem.lib.harness_registry import iter_harness_entries
from apothem.lib.propagation import user_home

__all__ = ["active_roots", "project_around"]

#: What a version control tool keeps at the top of a project.
_VERSION_CONTROL: Final[tuple[str, ...]] = (".git", ".hg", ".jj", ".svn")


def active_roots(harness: str) -> list[Path]:
    """Return the folders that still exist and have *harness* installed.

    Args:
        harness: The harness's package key.

    Returns:
        The folders, the one installed or updated last at the end; none when the
        ledger cannot be read.
    """
    try:
        records = install_ledger.read_records(harness)
    except (OSError, install_ledger.LedgerError):
        return []
    by_root: dict[str, list[install_ledger.LedgerRecord]] = {}
    for record in records:
        by_root[record.root] = [*by_root.pop(record.root, []), record]
    return [
        Path(root)
        for root, own in by_root.items()
        if install_ledger.active_install_ids(own) and Path(root).exists()
    ]


def project_around(folder: Path) -> Path | None:
    """Return the project that *folder* is in, links resolved.

    A project is a folder under version control, or one that a tool was installed
    in with ``--project``. The home itself does not count: the user's own files
    may be under version control there.

    Args:
        folder: The folder; it need not exist.

    Returns:
        The project's folder, or ``None``.
    """
    real = Path(os.path.realpath(folder))
    home = Path(os.path.realpath(user_home()))
    for parent in (real, *real.parents):
        if parent == home:
            break
        if any(os.path.lexists(parent / name) for name in _VERSION_CONTROL):
            return parent
    for entry in iter_harness_entries():
        if entry.scope != "project":
            continue
        for root in active_roots(entry.package_key):
            project = Path(os.path.realpath(root))
            if project != home and real.is_relative_to(project):
                return root
    return None
