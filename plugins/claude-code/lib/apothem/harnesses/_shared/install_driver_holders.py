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
    """One install whose current ledger record lists a user-level path.

    Attributes:
        harness: The adapter's folder name.
        root: The folder it is installed in, as recorded.
        stale: Whether that folder no longer exists.
    """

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
    """The active ledger records, by the paths they list."""

    #: Path key (:func:`path_key`) -> the installs that list the path.
    by_path: dict[str, tuple[Holder, ...]] = field(default_factory=dict)
    #: The installs whose folder no longer exists.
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
        """Return the installs that list a path.

        Args:
            path: The path, in any spelling.
            live_only: Whether to skip an install whose folder no longer exists.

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
    """Index every active install record by path, across harnesses and roots.

    An install, which is one harness at one root, holds a path while its current
    record lists it (:func:`install_ledger.current_install_record`, which
    replays install, uninstall and rollback records). A harness installed in two
    projects therefore counts as two holders. One whose root no longer exists is
    marked stale and ignored by :meth:`HolderIndex.holders_of`, so a deleted
    project does not hold a folder for good.

    Args:
        exclude: The harness and root that ask, which are left out. The root is matched
            by its exact text, as the ledger does: a case-sensitive folder can hold
            ``Proj`` and ``proj`` as two installs. A root spelled any other way stays a
            holder, which keeps a folder rather than removing it.
        also: More roots of that harness to leave out. An uninstall passes the other
            spellings of its folder (see :func:`same_folder_roots`).
        memo: The caller's store of resolved folders (see :func:`path_key`).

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
