"""What the install record says Apothem owned in a file before this pass.

The merges and removals of :mod:`install_driver_ownership` act only on the
entries an earlier install recorded. This module reads them from the install
ledger: the recorded entries, none when no record lists the file, or
:data:`LEGACY_OWNERSHIP` for a record from before entries were recorded.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from apothem.lib import install_ledger
from apothem.lib.install_ledger import LedgerTarget, OwnedEntry


@dataclass(frozen=True)
class _LegacyOwnership:
    """Marks an install record from before owned entries were recorded.

    Attributes:
        retired: Entries an earlier release wrote at a place the adapter does not use
            now, such as Hermes's ``auxiliary.mcp``. They are removed while they still
            hold the value that release wrote, before the older rule, which compares
            values, applies to the rest.
    """

    retired: tuple[OwnedEntry, ...] = ()


#: The ledger records an install for this target but no owned entries (an
#: older record): fall back to treating values equal to Apothem's as its own.
LEGACY_OWNERSHIP: Final[_LegacyOwnership] = _LegacyOwnership()


#: What Apothem owned in a target before this pass.
PriorOwnership = tuple[OwnedEntry, ...] | _LegacyOwnership


#: Returns, for the owned entries (none for a target with no install record
#: at this root yet) and the target's current text (``None`` when it has
#: none), the entries to strip where the operator moved Apothem's own (for
#: example to OpenCode 2's ``mcp.servers``) or where Apothem wrote them under
#: another spelling of the same folder.
RelocatedFn = Callable[[tuple[OwnedEntry, ...], str | None], tuple[OwnedEntry, ...]]


def adjust_prior(
    prior: PriorOwnership,
    *,
    retired: tuple[OwnedEntry, ...] = (),
    relocated: RelocatedFn | None = None,
    current: str | None = None,
) -> PriorOwnership:
    """Return what Apothem owned, with more entries to take out.

    *retired* attaches to a legacy (pre-ownership) record: an earlier release
    wrote those entries at a location the adapter no longer uses. *relocated*
    adds, to a recorded ownership or to a target with no record at this root
    yet, what it finds of Apothem's entries moved elsewhere in *current* (the
    target's text); they are stripped under the same exact-value rule.

    Args:
        prior: The recorded entries, or the marker of an older record.
        retired: Entries to add to that marker (see :class:`_LegacyOwnership`).
        relocated: Finds, in the file's text, Apothem's entries that were moved
            elsewhere. They are added to recorded entries, or to none for a file without
            a record at this root, and are taken out under the same rule: only while
            they hold the exact value.
        current: The file's text, or None.

    Returns:
        *prior* itself when there is nothing to add.
    """
    if isinstance(prior, _LegacyOwnership):
        return _LegacyOwnership(retired) if retired else prior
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


def prior_ownership(harness_name: str, root: Path, target: Path) -> PriorOwnership:
    """Return what Apothem owned in a file before this pass.

    Args:
        harness_name: The adapter's folder name.
        root: The folder the harness is installed in.
        target: The file.

    Returns:
        The recorded entries; empty when no record lists the file, and
        :data:`LEGACY_OWNERSHIP` for a record from before entries were recorded.
    """
    recorded = current_target(harness_name, root, target)
    if recorded is None:
        return ()
    if recorded.owned is None:
        return LEGACY_OWNERSHIP
    return recorded.owned
