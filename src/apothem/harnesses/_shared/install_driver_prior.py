"""What the install record says Apothem owned in a file before this pass.

The merges and removals of :mod:`install_driver_ownership` act only on the
entries an earlier install recorded. This module reads them from the install
ledger: the recorded entries, or none when no record lists the file.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from apothem.lib import install_ledger
from apothem.lib.install_ledger import LedgerTarget, OwnedEntry

#: Returns, for the owned entries (none for a target with no install record
#: at this root yet) and the target's current text (``None`` when it has
#: none), the entries to strip where the user moved Apothem's own (for
#: example to OpenCode 2's ``mcp.servers``) or where Apothem wrote them under
#: another spelling of the same folder.
RelocatedFn = Callable[[tuple[OwnedEntry, ...], str | None], tuple[OwnedEntry, ...]]


def adjust_prior(
    prior: tuple[OwnedEntry, ...],
    *,
    relocated: RelocatedFn | None = None,
    current: str | None = None,
) -> tuple[OwnedEntry, ...]:
    """Return what Apothem owned, with the entries that were moved elsewhere.

    Args:
        prior: The recorded entries.
        relocated: Finds, in the file's text, Apothem's entries that were moved
            elsewhere. They are added to recorded entries, or to none for a file without
            a record at this root, and are taken out under the same rule: only while
            they hold the exact value.
        current: The file's text, or None.

    Returns:
        *prior* itself when there is nothing to add.
    """
    if relocated is None:
        return prior
    moved = relocated(prior, current)
    return (*prior, *moved) if moved else prior


def current_target(harness_name: str, root: Path, target: Path) -> LedgerTarget | None:
    """Return a file's entry in the current install record.

    An unreadable ledger counts as no record. The caller then treats the file as
    newly installed, which never removes the user's content.

    Args:
        harness_name: The adapter's folder name.
        root: The folder the harness is installed in.
        target: The file.

    Returns:
        The entry, or None.
    """
    try:
        record = install_ledger.current_install_record(harness_name, root=root)
    except install_ledger.LedgerError:
        return None
    if record is None:
        return None
    wanted = str(target)
    return next((entry for entry in record.targets if entry.path == wanted), None)


def prior_ownership(
    harness_name: str, root: Path, target: Path
) -> tuple[OwnedEntry, ...]:
    """Return what Apothem owned in a file before this pass.

    Args:
        harness_name: The adapter's folder name.
        root: The folder the harness is installed in.
        target: The file.

    Returns:
        The recorded entries; empty when no record lists the file or it has none.
    """
    recorded = current_target(harness_name, root, target)
    return (recorded.owned or ()) if recorded is not None else ()
