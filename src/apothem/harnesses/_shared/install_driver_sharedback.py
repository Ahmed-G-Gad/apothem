"""Which version of a shared path a rollback leaves in the user home.

Several installs write one user-level folder (``~/.agents/skills``). An update
of two of them changes a path there once: the first writes the new version and
backs up the old one, and the second finds the path current and has no backup.
So the record of the install being reversed does not say, on its own, what
belongs at the path. :class:`SharedReversal` answers that from the records of
every install that lists it:

* while another install records the version that is there, it stays;
* once none does, what stood there before that version comes back, from the
  backup of the install that wrote it: the user's own content, or a version a
  remaining install records;
* a version whose installs are all reversed too is passed over, for what stood
  there before it, and a path that nothing stood at goes;
* when no backup holds that, the path stays and the rollback says so.

A record without digests (release 1.5.0 or earlier) proves no version, so its
install keeps the path as it is.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Final

from apothem.lib.install_ledger import (
    LedgerError,
    LedgerRecord,
    LedgerTarget,
    created_here,
    reversal_changed,
)

from .install_driver_backup import _backup_relative_path
from .install_driver_digests import _install_ignore, file_digest, folder_digests
from .install_driver_keys import path_key, user_level_ledgers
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

#: ``detail`` key of the same row: the installs that use the version there
#: (newline-joined).
SHARED_USERS: Final[str] = "shared_users"

#: The files of one version of a path, each mapped to its SHA-256.
_Version = dict[str, str]

#: How many installs a warning names; it counts the rest.
_NAMED_USERS: Final[int] = 3


def _used_by(users: list[str]) -> str:
    """Return ``<installs> use it``, naming the first few of *users*."""
    names = users[:_NAMED_USERS]
    if len(users) > _NAMED_USERS:
        names.append(f"{len(users) - _NAMED_USERS} more")
    shown = " and ".join(filter(None, (", ".join(names[:-1]), names[-1])))
    return f"{shown} {'uses' if len(users) == 1 else 'use'} it"


def kept_version_warning(
    paths: Iterable[str], users: Iterable[str]
) -> MaterializationResult | None:
    """Warn about shared paths that keep the version an update wrote.

    *users* names the installs that use that version; empty when none does and
    no backup of an earlier version was found.

    Args:
        paths: The paths.
        users: The installs that use that version; empty when none does and no backup of
            an earlier version was found.

    Returns:
        One warning for all the paths, or None without paths.
    """
    listed = list(paths)
    if not listed:
        return None
    using = list(users)
    more = len(listed) - 1
    one = more == 0
    also = "" if one else f"and {more} more shared path{'s' if more > 1 else ''} "
    keeps = f"{also}{'keeps' if one else 'keep'} the version the update wrote"
    earlier = "the earlier version" if one else "the earlier versions"
    which = "that install" if len(using) == 1 else "those installs"
    message = (
        f"{keeps}, because {_used_by(using)}. Roll {which} back too to get "
        f"{earlier} back"
        if using
        else f"{keeps}: no backup of {earlier} was found. Install the earlier "
        f"release again to get {'it' if one else 'them'} back"
    )
    detail = {
        LEFT_IN_PLACE: "in-use" if using else "no-backup",
        SHARED_PATHS: "\n".join(listed),
    }
    if using:
        detail[SHARED_USERS] = "\n".join(using)
    return _result(
        "skipped", "shared_retained", Path(listed[0]), message, detail=detail
    )


def _unused_warning(paths: list[str]) -> MaterializationResult | None:
    """Return the warning for shared *paths* that stay though no install uses them."""
    if not paths:
        return None
    more = len(paths) - 1
    also = f"and {more} more shared path{'s' if more > 1 else ''} " if more else ""
    one = more == 0
    message = (
        f"{also}{'stays' if one else 'stay'}, though no install uses "
        f"{'it' if one else 'them'} now: Apothem did not create "
        f"{'it' if one else 'them'}, or has no record of what was there before. "
        f"Delete {'it' if one else 'them'} if you do not want "
        f"{'it' if one else 'them'}"
    )
    detail = {LEFT_IN_PLACE: "unused", SHARED_PATHS: "\n".join(paths)}
    return _result("skipped", "shared_retained", Path(paths[0]), message, detail=detail)


@dataclass
class SharedReversal:
    """Decides what the rollback of one install does at each shared path."""

    # The harness's user-level folders, and who else uses them.
    gate: UserLevelGate
    # The install that is rolled back.
    record: LedgerRecord
    # The install in place before it, or None.
    prior: LedgerRecord | None
    _in_use: list[str] = field(default_factory=list)
    _users: dict[str, None] = field(default_factory=dict)
    _lost: list[str] = field(default_factory=list)
    _unused: list[str] = field(default_factory=list)
    _before: dict[str, LedgerTarget] | None = None
    _memo: dict[str, str] = field(default_factory=dict)  # see path_key
    _past: dict[str, list[tuple[LedgerRecord, LedgerTarget]]] | None = None
    _sets: tuple[Path, ...] | None = None

    def settle(
        self, recorded: LedgerTarget
    ) -> tuple[MaterializationResult | None, LedgerTarget]:
        """Return what the rollback does at one recorded path.

        Args:
            recorded: The path's entry in the record that is rolled back.

        Returns:
            A result and *recorded* when the path stays as it is. Otherwise None and the
            entry to undo, with the backup to restore when another install took it.
        """
        path = recorded.path
        held = self.gate.retained(path)
        others = self.gate.recorded_elsewhere(path)
        left = _proof(recorded)
        now = self._on_disk(Path(path))
        earlier = self._earlier(path, others, left)
        if held is not None and _needed(others, left, now):
            theirs = [left, *(_proof(target) for _, target in others)]
            if earlier and now is not None and now in theirs:
                self._in_use.append(path)
                self._users.update(dict.fromkeys(self.gate.users(path)))
            return held, recorded
        if left is None:
            return None, recorded  # no digests: its own backup, if it has one
        own = self._prior_target(path)
        if recorded.backup_ref is None and (
            now in earlier
            or (held is None and recorded.outcome == "created")
            or (own is not None and _proof(own) in (None, left))
        ):
            # What belongs there is there already, for a holder or the install
            # before this one, or it goes as the record says.
            return held, recorded
        kept = own is not None and _proof(own) == left
        wanted = [left, *earlier] if kept else earlier
        backup, certain = self._before_version(recorded, left, wanted)
        if kept and backup is not None and now == left == self._on_disk(backup):
            # Another tool's version came and went in between, reversed since.
            return _already_back(Path(path)), recorded
        if certain and backup is None and not earlier and own is None:
            # No install that wrote the path is left, and nothing stood there
            # before them. Without a backup of its own to pass over, the record
            # says enough for the caller to decide (see UserLevelGate.inherited).
            if recorded.backup_ref is not None:
                recorded = replace(recorded, backup_ref=None, outcome="created")
            return held, recorded
        if not certain or backup is None:
            backup = self._backup_of(Path(path), earlier)
        if backup is None and recorded.backup_ref is not None:
            return None, recorded  # the state before it, which is all there is
        if backup is None:
            if earlier and now == left:
                self._lost.append(path)
            return held or (_stays(Path(path)) if earlier else None), recorded
        if recorded.backup_ref is None and now is not None and now != left:
            return _kept(Path(path), backup), recorded
        return None, replace(recorded, backup_ref=_path_text(backup))

    def named(self, result: MaterializationResult) -> MaterializationResult:
        """Name a restore after what it put at the shared path.

        A version that an install wrote is Apothem's again, so the last install
        that uses the path removes it. Anything else the backup held, such as a
        folder of the user's that the install replaced, is not.

        Args:
            result: The restore's result.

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

    def note_unused(
        self, recorded: LedgerTarget, result: MaterializationResult | None
    ) -> None:
        """Note a path that is left with a version no install uses.

        That is a version Apothem found there and left, or one of an undone
        install that came back because the records no longer say what stood
        there before.

        Args:
            recorded: The path's entry in the record that is rolled back.
            result: What the rollback did there, or None when it did nothing.
        """
        path = recorded.path
        if self.gate.users(path) or self._prior_target(path) is not None:
            return
        if result is not None and result.operation != "restore_backup":
            return
        now = self._on_disk(Path(path))
        versions = [_proof(t) for _, t in self._history(path)]
        if now is not None and now in versions:
            self._unused.append(path)

    def warnings(self) -> list[MaterializationResult]:
        """Return a warning for the shared paths that stay.

        Returns:
            At most three rows: the paths another install uses, the paths no
            backup was found for, and the paths no install uses any more.
        """
        rows = (
            kept_version_warning(self._in_use, self._users),
            kept_version_warning(self._lost, ()),
            _unused_warning(self._unused),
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
        dated = list(others)
        own = self._prior_target(path)
        if own is not None and self.prior is not None:
            dated.append((self.prior.timestamp, own))
        dated.sort(key=lambda entry: entry[0], reverse=True)
        found: list[_Version] = []
        for _, target in dated:
            version = _proof(target)
            if version and version != left and version not in found:
                found.append(version)
        return found if left is not None else []

    def _prior_target(self, path: str) -> LedgerTarget | None:
        """Return what the install in place once this one is reversed lists at *path*."""
        if self._before is None:
            targets = self.prior.targets if self.prior is not None else ()
            self._before = {path_key(t.path, self._memo): t for t in targets}
        return self._before.get(path_key(path, self._memo))

    def _before_version(
        self, recorded: LedgerTarget, left: _Version, wanted: list[_Version]
    ) -> tuple[Path | None, bool]:
        """Return the backup of what stood at the path before the version *left*.

        The install that wrote *left* holds it, whichever tool's it is. A backup
        that holds a version none of the remaining installs records (it is not
        one of *wanted*) is one a reversed install wrote, so the search goes on
        with the install that wrote that. A version no record knows is the
        user's own content.

        Returns:
            The backup and True, or ``None`` and True when nothing stood there.
            With False the records do not say: an install in the chain is no
            longer recorded, or a rollback or an uninstall changed the path in
            between. The backup is then the last one the search reached, if any.
        """
        listed = self._history(recorded.path)
        known = [_proof(t) for record, t in listed if record.kind == "install"]
        backup: Path | None = None
        version: _Version | None = left
        made = False  # a kept record says a tool made it, the one that did is gone
        for record, target in listed:
            if _when(record) > _when(self.record):
                continue
            if record.kind != "install":
                if reversal_changed(target):
                    break
                continue
            if _proof(target) != version:
                continue
            if target.outcome == "unchanged":
                made = made or created_here(target)
                continue
            made = False
            if target.backup_ref is None:
                created = target.outcome == "created"
                return None if created else backup, created
            backup = Path(target.backup_ref)
            version = self._on_disk(backup)
            if version is None:
                break
            if version in wanted or version not in known:
                return backup, True
        else:
            if made:
                return None, True
        return backup, False

    def _history(self, path: str) -> list[tuple[LedgerRecord, LedgerTarget]]:
        """Return each record of any tool that lists *path*, newest first."""
        if self._past is None:
            self._past = {}
            try:
                records = [record for tool in user_level_ledgers() for record in tool]
            except (LedgerError, OSError):  # the records then say nothing
                records = []
            for record in sorted(records, key=_when, reverse=True):
                for target in record.targets:
                    key = path_key(target.path, self._memo)
                    self._past.setdefault(key, []).append((record, target))
        return self._past.get(path_key(path, self._memo), [])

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


def _when(record: LedgerRecord) -> tuple[str, str]:
    """Return the key that sorts records of different ledgers by time."""
    return record.timestamp, record.install_id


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


def _already_back(path: Path) -> MaterializationResult:
    """Return the row for a path that holds what the install before left there."""
    return _result(
        "unchanged",
        "shared_retained",
        path,
        "kept: it holds the version the install before this one wrote",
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
