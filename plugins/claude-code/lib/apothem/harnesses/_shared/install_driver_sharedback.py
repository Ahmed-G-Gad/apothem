"""Which version of a shared path a rollback leaves in the user home.

Several installs write one user-level folder (``~/.agents/skills``). An update
of two of them changes a path there once: the first writes the new version and
backs up the old one, and the second finds the path current and has no backup.
So the record of the install being reversed does not say, on its own, what
belongs at the path. :class:`SharedReversal` answers that from the records of
every install that lists it:

* while another install records the version that is there, it stays;
* once none does, the version the remaining installs record comes back, from
  the backup of whichever install replaced it;
* when no backup holds that version, the path stays and the rollback says so.

A record without digests (release 1.5.0 or earlier) proves no version, so its
install keeps the path as it is.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Final

from apothem.lib.install_ledger import LedgerRecord, LedgerTarget

from .install_driver_backup import _backup_relative_path
from .install_driver_digests import _install_ignore, file_digest, folder_digests
from .install_driver_keys import path_key
from .install_driver_pathsafety import _is_link
from .install_driver_removed import LEFT_IN_PLACE, _kept
from .install_driver_shared import HOME_BACKUP_SEGMENT, UserLevelGate
from .install_driver_types import (
    RESTORE_SHARED,
    MaterializationResult,
    _path_text,
    _result,
)
from .install_driver_written import _proof

#: ``detail`` key of a :data:`LEFT_IN_PLACE` row that stands for several shared
#: paths: each of them (newline-joined). A later rollback in the same run can
#: put them back, so the command reports the row last.
SHARED_PATHS: Final[str] = "shared_paths"

#: ``detail`` key of the same row: the installs that use the version there.
SHARED_USERS: Final[str] = "shared_users"

#: The files of one version of a path, each mapped to its SHA-256.
_Version = dict[str, str]


def kept_version_warning(
    paths: Iterable[str], users: str | None
) -> MaterializationResult | None:
    """Return the warning for shared *paths* that keep the version an update wrote.

    *users* names the installs that use that version; ``None`` when none does
    and no backup of an earlier version was found.

    Returns:
        One row for all the paths, or ``None`` when there are none.
    """
    listed = list(paths)
    if not listed:
        return None
    more = len(listed) - 1
    one = more == 0
    also = "" if one else f"and {more} more shared path{'s' if more > 1 else ''} "
    keeps = f"{also}{'keeps' if one else 'keep'} the version the update wrote"
    earlier = "the earlier version" if one else "the earlier versions"
    message = (
        f"{keeps}, because {users} uses it. Roll that install back too to get "
        f"{earlier} back"
        if users
        else f"{keeps}: no backup of {earlier} was found. Install the earlier "
        f"release again to get {'it' if one else 'them'} back"
    )
    detail = {
        LEFT_IN_PLACE: "in-use" if users else "no-backup",
        SHARED_PATHS: "\n".join(listed),
    }
    if users:
        detail[SHARED_USERS] = users
    return _result(
        "skipped", "shared_retained", Path(listed[0]), message, detail=detail
    )


@dataclass
class SharedReversal:
    """Decides what the rollback of one install does at each shared path."""

    gate: UserLevelGate
    prior: LedgerRecord | None
    _in_use: list[str] = field(default_factory=list)
    _users: dict[str, None] = field(default_factory=dict)
    _lost: list[str] = field(default_factory=list)
    _before: dict[str, LedgerTarget] | None = None
    _memo: dict[str, str] = field(default_factory=dict)  # see path_key
    _sets: tuple[Path, ...] | None = None

    def settle(
        self, recorded: LedgerTarget
    ) -> tuple[MaterializationResult | None, LedgerTarget]:
        """Return the row that ends the work on *recorded*, or what to reverse there.

        Returns:
            The row and *recorded* when the path stays as it is; otherwise
            ``None`` and the target to reverse, with the backup to restore
            when another install took it.
        """
        path = recorded.path
        held = self.gate.retained(path)
        others = self.gate.recorded_elsewhere(path)
        left = _proof(recorded)
        now = self._on_disk(Path(path))
        earlier = self._earlier(path, others, left)
        if held is not None and _needed(others, left, now):
            if earlier:
                self._in_use.append(path)
                self._users.setdefault(held.message.partition("used by ")[2])
            return held, recorded
        if recorded.backup_ref is not None or not earlier or now in earlier:
            # Its own backup is the state before it. With no earlier version to
            # put back, the path stays for a holder, or goes as the record says.
            return (None if recorded.backup_ref is not None else held), recorded
        if held is None and recorded.outcome == "created":
            return None, recorded
        backup = self._backup_of(Path(path), earlier)
        if backup is None:
            self._lost.append(path)
            return held or _stays(Path(path)), recorded
        if now is not None and now != left:
            return _kept(Path(path), backup), recorded
        return None, replace(recorded, backup_ref=_path_text(backup))

    def named(self, result: MaterializationResult) -> MaterializationResult:
        """Return the row of a restore, named for what it put at the shared path.

        A version an install wrote is Apothem's own again, so the last install
        that uses the path removes it. Anything else the backup held (a folder
        of the user's that the install replaced) is not.

        Returns:
            *result*, with the operation :data:`RESTORE_SHARED` for such a version.
        """
        path = Path(result.path)
        if result.outcome not in {"created", "updated"}:
            return result
        others = self.gate.recorded_elsewhere(path)
        if self._on_disk(path) not in self._earlier(str(path), others, {}):
            return result
        return replace(result, operation=RESTORE_SHARED)

    def warnings(self) -> list[MaterializationResult]:
        """Return a warning for the paths that keep the version the install wrote.

        Returns:
            At most two rows: the paths another install uses, and the paths no
            backup was found for.
        """
        rows = (
            kept_version_warning(self._in_use, " and ".join(self._users)),
            kept_version_warning(self._lost, None),
        )
        return [row for row in rows if row is not None]

    def _earlier(
        self,
        path: str,
        others: Iterable[tuple[str, LedgerTarget]],
        left: _Version | None,
    ) -> list[_Version]:
        """Return the versions the remaining installs record, newest first.

        Those are the installs that hold *path* and the install in place once
        this one is reversed. The version this install *left* is not one.
        """
        if self._before is None:
            targets = self.prior.targets if self.prior is not None else ()
            self._before = {path_key(t.path, self._memo): t for t in targets}
        dated = list(others)
        own = self._before.get(path_key(path, self._memo))
        if own is not None and self.prior is not None:
            dated.append((self.prior.timestamp, own))
        dated.sort(key=lambda entry: entry[0], reverse=True)
        found: list[_Version] = []
        for _, target in dated:
            version = _proof(target)
            if version and version != left and version not in found:
                found.append(version)
        return found if left is not None else []

    def _on_disk(self, path: Path) -> _Version | None:
        """Return the version at *path* now, or ``None`` when there is none to read."""
        if _is_link(path):
            return None
        if path.is_dir():
            return folder_digests(path, _install_ignore(self.gate.harness_name))
        digest = file_digest(path) if path.is_file() else None
        return {"": digest} if digest is not None else None

    def _backup_of(self, path: Path, versions: list[_Version]) -> Path | None:
        """Return a backup of *path* that holds one of *versions*, the first that has one."""
        found = [
            (backup, version)
            for backup in self._backups(path)
            if (version := self._on_disk(backup)) is not None
        ]
        return next(
            (backup for wanted in versions for backup, v in found if v == wanted), None
        )

    def _backups(self, path: Path) -> Iterator[Path]:
        """Yield each backup any install took of *path*, the newest set first."""
        from apothem.harnesses._shared import install_driver

        if self._sets is None:
            self._sets = tuple(
                folder
                for stamp in reversed(install_driver.list_backup_timestamps())
                for folder in sorted((install_driver.BACKUP_ROOT / stamp).iterdir())
                if folder.is_dir()
            )
        relative = _backup_relative_path(path, self.gate.boundary)
        for folder in self._sets:
            for backup in (folder / relative, folder / HOME_BACKUP_SEGMENT / relative):
                if backup.exists():
                    yield backup


def _needed(
    others: Iterable[tuple[str, LedgerTarget]],
    left: _Version | None,
    now: _Version | None,
) -> bool:
    """Return True when an install in *others* may use the version at a path.

    One does when it records what the reversed install *left* there or what is
    there *now*, and may when its record or the reversed one has no digests.
    An unreadable ledger lists no install, so it counts as one that may.
    """
    versions = [_proof(target) for _, target in others]
    return (
        not versions
        or left is None
        or any(version is None or version in (left, now) for version in versions)
    )


def _stays(path: Path) -> MaterializationResult:
    """Return the row for a path that keeps its version for want of a backup."""
    return _result(
        "unchanged",
        "shared_retained",
        path,
        "kept: no backup of the earlier version was found",
    )


__all__ = [
    "SHARED_PATHS",
    "SHARED_USERS",
    "SharedReversal",
    "kept_version_warning",
]
