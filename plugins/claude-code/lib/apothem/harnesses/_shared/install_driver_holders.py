"""Which installs hold a user-level folder, read from the install ledger.

An install holds a folder while its current record lists the folder's path.
:func:`holder_index` reads those records across every harness and root, and
:class:`HolderIndex` answers which installs hold a path. The rules that act on
the answer are in :mod:`install_driver_shared`.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

from apothem.lib import install_ledger
from apothem.lib.harness_registry import (
    SUPPORTED_PACKAGE_KEYS,
    public_id_for_package_key,
)
from apothem.lib.install_ledger import LedgerTarget

from .install_driver_keys import path_key
from .install_driver_sharedlock import (
    writes_user_level,
)


@dataclass(frozen=True)
class Holder:
    """One install that currently lists a user-level path in its ledger record."""

    harness: str
    root: str
    stale: bool = False

    @property
    def label(self) -> str:
        """Return ``<harness id> (<root>)`` for messages."""
        try:
            name = public_id_for_package_key(self.harness)
        except KeyError:
            name = self.harness
        return f"{name} ({self.root})"


@dataclass(frozen=True)
class HolderIndex:
    """The active ledger records, indexed by the paths they list."""

    by_path: dict[str, tuple[Holder, ...]] = field(default_factory=dict)
    stale: tuple[Holder, ...] = ()
    #: The folders resolved while the index was built (see :func:`path_key`),
    #: reused by its lookups; it lives as long as this index.
    memo: dict[str, str] = field(default_factory=dict, compare=False, repr=False)
    #: What each live holder's record says stands at the path, with the time of
    #: that record; a rollback reads it to tell which version a holder has.
    recorded: dict[str, tuple[tuple[str, LedgerTarget], ...]] = field(
        default_factory=dict, repr=False
    )

    def lists(self, path: str | Path) -> bool:
        """Return True when any active record, stale roots included, lists *path*."""
        return path_key(path, self.memo) in self.by_path

    def holders_of(
        self, path: str | Path, *, live_only: bool = True
    ) -> tuple[Holder, ...]:
        """Return the installs listing *path*; a root that no longer exists is skipped.

        Returns:
            The holders; empty when no install lists the path.
        """
        found = self.by_path.get(path_key(path, self.memo), ())
        return tuple(h for h in found if not (live_only and h.stale))


def holder_index(
    *,
    exclude: tuple[str, str | Path] | None = None,
    also: Iterable[str] = (),
    memo: dict[str, str] | None = None,
) -> HolderIndex:
    """Index every active install record, across all harnesses and roots, by path.

    A ``(harness, root)`` pair holds a path while its *current* install record
    lists it (:func:`install_ledger.current_install_record`, which replays
    install, uninstall and rollback records). *exclude* names the pair doing the
    asking; only that pair is left out, so one harness installed in two
    projects counts as two holders. Its root is matched by exact text, as the
    ledger matches it: a case-sensitive folder can hold ``Proj`` and ``proj``
    as two installs, and a root spelled any other way stays a holder, which
    keeps a folder rather than removing it. *also* names more roots of that
    harness to leave out: an uninstall passes the other spellings of its
    folder (see :func:`same_folder_roots`). A holder whose root no longer
    exists is marked stale and ignored by :meth:`HolderIndex.holders_of`, so
    a deleted project does not pin a folder for good. *memo* is the caller's
    (see :func:`path_key`).

    Returns:
        The index, with the stale holders listed apart.

    Raises:
        apothem.lib.install_ledger.LedgerError: A ledger is corrupted.
        OSError: A ledger cannot be read. The callers keep a folder they cannot
            prove unheld.
    """
    by_path: dict[str, list[Holder]] = {}
    recorded: dict[str, list[tuple[str, LedgerTarget]]] = {}
    stale: list[Holder] = []
    memo = {} if memo is None else memo  # one pass: each folder resolved once
    left_out = set() if exclude is None else {str(exclude[1]), *also}
    for package_key in SUPPORTED_PACKAGE_KEYS:
        if not writes_user_level(package_key):
            # Only a harness that writes a user-level folder can hold one, so
            # an unreadable ledger of any other harness is none of its business.
            continue
        roots = dict.fromkeys(
            record.root for record in install_ledger.read_records(package_key)
        )
        for root in roots:
            if exclude is not None and package_key == exclude[0] and root in left_out:
                continue
            record = install_ledger.current_install_record(package_key, root=root)
            if record is None:
                continue
            holder = Holder(package_key, root, stale=not Path(root).is_dir())
            if holder.stale:
                stale.append(holder)
            for target in record.targets:
                key = path_key(target.path, memo)
                by_path.setdefault(key, []).append(holder)
                if not holder.stale:
                    recorded.setdefault(key, []).append((record.timestamp, target))
    return HolderIndex(
        by_path={key: tuple(found) for key, found in by_path.items()},
        stale=tuple(stale),
        memo=memo,
        recorded={key: tuple(found) for key, found in recorded.items()},
    )
