"""Append-only per-install state ledger — the source of truth for uninstall.

Every install pass appends one self-contained JSON record to
``~/.apothem/state/<harness>/ledger.jsonl`` describing exactly what was written
(per-target path, install mode, ownership class, and backup reference). Uninstall
and rollback read the latest record rather than re-deriving intent from the live
manifest, so manifest drift after install cannot strand or over-remove operator
files.

Durability model (mirrors :mod:`apothem.lib.atomic_io`):

- Each record is appended as one ``O_APPEND`` + ``fsync`` line via
  :func:`apothem.lib.atomic_io.append_line_durably` under an advisory lock — the
  whole file is never rewritten, so a crash mid-append can lose at most the final
  partial line, never a prior record.
- :func:`compact_records` is the one rewrite: retention drops records older
  than the newest kept installs, writing the remainder through a sibling temp
  file and an atomic replace under the same lock, so a crash leaves either the
  old or the new ledger, never a partial one.
- The reader tolerates and drops only a torn FINAL line — the one artifact the
  crash-during-append model can produce — so every complete prior record stays
  recoverable. A malformed line anywhere earlier cannot be a tear; it means the
  uninstall source of truth is corrupted and raises :class:`LedgerError` rather
  than being silently skipped. A torn line that is the only one raises too: the
  install it records would otherwise read as no install.

Earlier names. An earlier release may have recorded a harness's installs under
another name. The ``harnesses`` table of ``retired-names.yaml`` lists those
names per harness (see :func:`earlier_names`). :func:`read_records` reads the
ledgers kept under them first, as the oldest records of the harness, so an
update, uninstall, rollback or status check finds such an install, and
:func:`compact_records` folds them into the harness's own ledger and removes
them.

This module depends only on :mod:`apothem.lib.atomic_io` and that data file;
the projection from a materialization pass to :class:`LedgerRecord` lives in the
install driver to keep the ledger free of an import cycle.
"""

from __future__ import annotations

import ctypes
import functools
import json
import os
import stat
import time
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from importlib.resources import as_file, files
from pathlib import Path
from types import MappingProxyType
from typing import Literal, cast

import yaml

from apothem.lib import atomic_io

#: Root of the per-harness state ledgers: ``~/.apothem/state/<harness>/``.
STATE_ROOT: Path = Path.home() / ".apothem" / "state"

#: The per-harness ledger filename under ``STATE_ROOT/<harness>/``.
LEDGER_FILENAME = "ledger.jsonl"

#: Suffix for the sibling advisory-lock file serializing concurrent appends.
_LOCK_SUFFIX = ".lock"

#: The data file, in ``apothem.lib``, whose ``harnesses`` table lists the names
#: an earlier release recorded each harness's installs under.
EARLIER_NAMES_FILENAME = "retired-names.yaml"

#: Crockford base32 alphabet (excludes ``I``, ``L``, ``O``, ``U``). Its symbols
#: are in ascending ASCII order, so a ULID's lexical string order matches its
#: numeric order — and therefore its time order.
_CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


class LedgerError(ValueError):
    """A ledger line other than a torn final append is unreadable.

    The ledger is the source of truth for uninstall and rollback, so a
    malformed record anywhere before the final line means the file was
    corrupted or hand-edited — masking it could strand or over-remove operator
    files. Only the final line may legitimately be unparseable: a crash
    mid-append tears at most that one record.
    """


#: A ledger record's lifecycle kind. ``uninstall-incomplete`` records an
#: uninstall that did not finish: it leaves the install active (a reader that
#: does not know the kind skips it the same way), so a second run can finish.
RecordKind = Literal["install", "uninstall", "rollback", "uninstall-incomplete"]

#: The accepted record kinds, validated on construction.
RECORD_KINDS: tuple[RecordKind, ...] = (
    "install",
    "uninstall",
    "rollback",
    "uninstall-incomplete",
)


def generate_ulid() -> str:
    """Return a fresh 26-character Crockford-base32 ULID.

    A ULID is a 128-bit value — 48 bits of millisecond timestamp in the high
    bits followed by 80 bits of randomness — encoded most-significant-first. The
    timestamp prefix makes ULIDs minted in different milliseconds sort lexically
    in time order; within a single millisecond order is undefined (the random
    suffix is unordered). The ledger establishes recency by append position, not
    by sorting install-ids, so within-millisecond monotonicity is not required.

    Returns:
        26 characters from ``0-9`` and ``A-Z`` without ``I``, ``L``, ``O`` and ``U``.

    Example:
        >>> len(generate_ulid())
        26
    """
    timestamp_ms = time.time_ns() // 1_000_000
    randomness = int.from_bytes(os.urandom(10), "big")
    value = (timestamp_ms << 80) | randomness
    chars = [""] * 26
    for index in range(25, -1, -1):
        chars[index] = _CROCKFORD[value & 0x1F]
        value >>= 5
    return "".join(chars)


def _utc_now_iso() -> str:
    """Return the current UTC instant as an ISO-8601 string with a ``Z`` suffix."""
    return (
        datetime.now(timezone.utc)
        .isoformat(timespec="microseconds")
        .replace("+00:00", "Z")
    )


#: The kinds of entry Apothem can own inside a structured (JSON / YAML) config.
#: ``key``: a mapping key Apothem added with a scalar value (removed on
#: uninstall while it still holds that value). ``item``: one list item Apothem
#: appended. ``container``: a mapping or list Apothem created (removed on
#: uninstall only once it is empty, so operator entries added to it survive).
OwnedKind = Literal["key", "item", "container"]

#: The accepted owned-entry kinds, validated on construction.
OWNED_KINDS: tuple[OwnedKind, ...] = ("key", "item", "container")


@dataclass(frozen=True)
class OwnedEntry:
    """One entry Apothem added to an operator-owned structured config.

    Attributes:
        path: The mapping keys from the document root to the entry (for an
            ``item``, the path of the list that holds it).
        kind: One of :data:`OWNED_KINDS`.
        value: The scalar value (``key``) or list item (``item``) Apothem
            wrote; ``None`` for a ``container``.
    """

    path: tuple[str, ...]
    kind: str
    value: object = None

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable representation.

        Returns:
            ``path`` and ``kind``, plus ``value`` for every kind but ``container``.
        """
        payload: dict[str, object] = {"path": list(self.path), "kind": self.kind}
        if self.kind != "container":
            payload["value"] = self.value
        return payload

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> OwnedEntry:
        """Reconstruct an entry from its serialized form.

        Args:
            data: A mapping :meth:`to_dict` wrote.

        Returns:
            The entry; a ``path`` that is not a list reads as an empty path.

        Raises:
            KeyError: When a required field is missing.
            ValueError: When the kind is not one of :data:`OWNED_KINDS`.
        """
        kind = str(data["kind"])
        if kind not in OWNED_KINDS:
            raise ValueError(f"unknown owned-entry kind: {kind!r}")
        raw_path = data["path"]
        path = (
            tuple(str(part) for part in raw_path) if isinstance(raw_path, list) else ()
        )
        return cls(path=path, kind=kind, value=data.get("value"))


@dataclass(frozen=True)
class LedgerTarget:
    """One file a pass wrote or backed up, with the data needed to reverse it.

    An install record lists every file the install wrote. An uninstall or
    rollback record lists the files that pass backed up before changing them,
    so retention keeps those backup sets while the record is kept. In those
    records only *path* and *backup_ref* are relied on: *mode* is the
    operation, *ownership_class* falls back to ``operator-owned``, and
    *outcome* can be ``skipped`` or ``error`` for a file the pass backed up
    but did not change.

    Attributes:
        path: Absolute on-disk path that was written (or, in an uninstall or
            rollback record, backed up).
        mode: The install entry mode (e.g. ``write_text``, ``sentinel_merge``,
            ``replace_tree``) that produced the write — selects the surgical
            reversal strategy on uninstall. In an uninstall or rollback record,
            the operation that changed the file.
        ownership_class: One of the five
            :data:`apothem.lib.propagation.OWNERSHIP_CLASSES` (``apothem-owned``,
            ``operator-owned``, ``vendor-reserved``, ``generated``,
            ``immutable``) — governs whether uninstall strips only the managed
            contribution or removes the whole file.
        backup_ref: Absolute path of the pre-write backup captured under
            ``BACKUP_ROOT`` (defined in
            :mod:`apothem.harnesses._shared.install_driver_types`), or ``None``
            when the target did not previously exist (nothing to restore;
            reversal is a delete).
        outcome: What this pass did to the target (``created``, ``updated``,
            or ``unchanged``); ``None`` in records written before the field
            existed.
        created: Whether Apothem created the file in the current install cycle
            (this pass or an earlier install since the last uninstall), carried
            forward from record to record; ``None`` when unknown (older
            records).
        owned: The entries Apothem added to this structured config (see
            :class:`OwnedEntry`), carried forward from record to record;
            ``None`` when not recorded (a non-structured target, or an older
            record).
        digest: The SHA-256 of the file as this pass left it, for a target
            that is a file; ``None`` for a folder and in older records.
            Uninstall removes the file only while it still has this content.
        files: For a target that is a folder, each file in it as this pass
            left it (a ``/``-separated path relative to the folder, mapped to
            its SHA-256; links are not followed). ``None`` for a file and in
            older records. Uninstall removes only the listed files whose
            content still matches.
    """

    path: str
    mode: str
    ownership_class: str
    backup_ref: str | None = None
    outcome: str | None = None
    created: bool | None = None
    owned: tuple[OwnedEntry, ...] | None = field(default=None)
    digest: str | None = None
    files: dict[str, str] | None = field(default=None, hash=False)

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable representation, omitting absent fields.

        Returns:
            The three required fields, plus each optional one that is set.
        """
        payload: dict[str, object] = {
            "path": self.path,
            "mode": self.mode,
            "ownership_class": self.ownership_class,
        }
        if self.backup_ref is not None:
            payload["backup_ref"] = self.backup_ref
        if self.outcome is not None:
            payload["outcome"] = self.outcome
        if self.created is not None:
            payload["created"] = self.created
        if self.owned is not None:
            payload["owned"] = [entry.to_dict() for entry in self.owned]
        if self.digest is not None:
            payload["digest"] = self.digest
        if self.files is not None:
            payload["files"] = dict(sorted(self.files.items()))
        return payload

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> LedgerTarget:
        """Reconstruct a target from its serialized form.

        Args:
            data: A mapping :meth:`to_dict` wrote; extra keys are ignored.

        Returns:
            The target, with None for each optional field that is absent or of the wrong
            type.

        Raises:
            KeyError: When a required field is missing.
        """
        backup_ref = data.get("backup_ref")
        outcome = data.get("outcome")
        created = data.get("created")
        raw_owned = data.get("owned")
        owned = (
            tuple(
                OwnedEntry.from_dict(cast("dict[str, object]", entry))
                for entry in raw_owned
                if isinstance(entry, dict)
            )
            if isinstance(raw_owned, list)
            else None
        )
        return cls(
            path=str(data["path"]),
            mode=str(data["mode"]),
            ownership_class=str(data["ownership_class"]),
            backup_ref=None if backup_ref is None else str(backup_ref),
            outcome=None if outcome is None else str(outcome),
            created=created if isinstance(created, bool) else None,
            owned=owned,
            digest=_text_or_none(data.get("digest")),
            files=_digest_map(data.get("files")),
        )


def _text_or_none(value: object) -> str | None:
    """Return *value* when it is a non-empty string, else ``None``."""
    return value if isinstance(value, str) and value else None


def _digest_map(value: object) -> dict[str, str] | None:
    """Return a recorded ``files`` map, keeping only string-to-string entries."""
    if not isinstance(value, dict):
        return None
    return {
        str(path): digest for path, digest in value.items() if isinstance(digest, str)
    }


@dataclass(frozen=True)
class LedgerRecord:
    """One lifecycle event (install, uninstall, or rollback) for a harness+root.

    Attributes:
        install_id: The ULID identifying the originating install pass. An
            uninstall or rollback record carries the install-id it acted on.
        timestamp: ISO-8601 UTC instant the record was created.
        harness: The harness identifier (e.g. ``claude-code``).
        root: The install root the pass targeted, as a string.
        kind: One of :data:`RECORD_KINDS`.
        targets: The typed list of files the pass touched (see
            :class:`LedgerTarget` for what each kind of record lists).
        created_dirs: The directories this install pass created (they did not
            exist before it), so rollback and uninstall can remove them once
            empty. Empty for other kinds and for records written before the
            field existed.
        data_home: The shared Apothem working directory (memory, contexts,
            learning, plans) the install pass resolved and wrote its data
            stores under, as an absolute path string. Set on install records
            only; ``None`` for other kinds and for records written before the
            field existed, which reverse against the default location.
        python_bin: The interpreter path the install pass wrote into hook
            commands (the rendered ``${PYTHON_BIN}``), so ``doctor`` can tell
            the install's own interpreter from one a changed hook file names.
            Set on install records whose pass rendered it; ``None`` otherwise
            and for records written before the field existed.
        removed: What an install pass took out because the release no longer
            writes it there, each with its backup, so rollback can put it
            back. Kept apart from *targets*, which lists what is installed.
            Set on install records only; ``None`` for other kinds and for
            records written before the field existed.
    """

    install_id: str
    timestamp: str
    harness: str
    root: str
    kind: str
    targets: tuple[LedgerTarget, ...] = ()
    created_dirs: tuple[str, ...] = ()
    data_home: str | None = None
    python_bin: str | None = None
    removed: tuple[LedgerTarget, ...] | None = None

    @classmethod
    def create(
        cls,
        *,
        harness: str,
        root: Path | str,
        kind: RecordKind,
        targets: tuple[LedgerTarget, ...] = (),
        install_id: str | None = None,
        created_dirs: tuple[str, ...] = (),
        data_home: str | None = None,
        python_bin: str | None = None,
        removed: tuple[LedgerTarget, ...] | None = None,
    ) -> LedgerRecord:
        """Build a record, stamping a fresh ULID and UTC timestamp.

        Pass *install_id* to bind an uninstall/rollback record to the install
        pass it reverses; omit it on an install record to mint a new ULID.

        Args:
            harness: The harness name the ledger is kept under.
            root: The install root, recorded as text exactly as given.
            kind: What the pass did, one of :data:`RECORD_KINDS`.
            targets: The files and entries the pass wrote.
            install_id: The install pass this record belongs to; None mints a new id.
            created_dirs: The folders the pass created.
            data_home: The data folder the install used; None or empty records none.
            python_bin: The Python the installed hooks run; None or empty records none.
            removed: What an install pass took out; None records nothing about it.

        Returns:
            The record, not yet written; :func:`append_record` writes it.

        Raises:
            ValueError: When *kind* is not a recognized record kind.
        """
        if kind not in RECORD_KINDS:
            raise ValueError(f"unknown ledger record kind: {kind!r}")
        return cls(
            install_id=install_id if install_id is not None else generate_ulid(),
            timestamp=_utc_now_iso(),
            harness=harness,
            root=str(root),
            kind=kind,
            targets=tuple(targets),
            created_dirs=tuple(created_dirs),
            data_home=data_home or None,
            python_bin=python_bin or None,
            removed=removed,
        )

    def to_json_line(self) -> str:
        """Return the single-line JSON encoding appended to the ledger.

        Keys are sorted and separators compact so the line is deterministic and
        free of embedded newlines (the append primitive adds the terminator).

        Returns:
            One line of JSON without a final newline.
        """
        payload = {
            "install_id": self.install_id,
            "timestamp": self.timestamp,
            "harness": self.harness,
            "root": self.root,
            "kind": self.kind,
            "targets": [target.to_dict() for target in self.targets],
        }
        if self.created_dirs:
            payload["created_dirs"] = list(self.created_dirs)
        if self.data_home is not None:
            payload["data_home"] = self.data_home
        if self.python_bin is not None:
            payload["python_bin"] = self.python_bin
        if self.removed is not None:
            payload["removed"] = [target.to_dict() for target in self.removed]
        return json.dumps(payload, sort_keys=True, separators=(",", ":"))

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> LedgerRecord:
        """Reconstruct a record from its parsed JSON form.

        Args:
            data: One parsed ledger line; extra keys are ignored.

        Returns:
            The record. An optional field that is absent or of the wrong type takes its
            empty value.

        Raises:
            KeyError: When a required field is missing.
        """
        raw_removed = data.get("removed")
        raw_dirs = data.get("created_dirs")
        created_dirs = (
            tuple(str(entry) for entry in raw_dirs)
            if isinstance(raw_dirs, list)
            else ()
        )
        raw_home = data.get("data_home")
        data_home = str(raw_home) if isinstance(raw_home, str) and raw_home else None
        raw_python = data.get("python_bin")
        python_bin = raw_python if isinstance(raw_python, str) and raw_python else None
        return cls(
            install_id=str(data["install_id"]),
            timestamp=str(data["timestamp"]),
            harness=str(data["harness"]),
            root=str(data["root"]),
            kind=str(data["kind"]),
            targets=_targets_from(data.get("targets")),
            created_dirs=created_dirs,
            data_home=data_home,
            python_bin=python_bin,
            removed=(
                _targets_from(raw_removed) if isinstance(raw_removed, list) else None
            ),
        )


def _targets_from(value: object) -> tuple[LedgerTarget, ...]:
    """Return the targets a parsed record lists; empty when *value* is not a list."""
    entries = value if isinstance(value, list) else []
    return tuple(
        LedgerTarget.from_dict(entry) for entry in entries if isinstance(entry, dict)
    )


def _is_plain_name(value: object) -> bool:
    """Return True when *value* is a name that can be a ledger folder."""
    return (
        isinstance(value, str)
        and value not in {"", ".", ".."}
        and "/" not in value
        and "\\" not in value
    )


def parse_earlier_names(text: str) -> Mapping[str, tuple[str, ...]]:
    """Parse the ``harnesses`` table of ``retired-names.yaml``.

    Returns harness name -> the names an earlier release recorded its installs
    under, oldest first; an absent table is empty.

    Args:
        text: The YAML text of the file.

    Returns:
        A read-only mapping, empty when the text has no ``harnesses`` table.

    Raises:
        ValueError: When the table does not have the documented shape: a name
            that is not a plain folder name, a name listed twice, or an earlier
            name that is also a harness of the table.

    Example:
        >>> dict(parse_earlier_names("harnesses:\\n  new-tool: [old-tool]\\n"))
        {'new-tool': ('old-tool',)}
    """
    raw = yaml.safe_load(text)
    table = raw.get("harnesses") if isinstance(raw, dict) else None
    if table is None:
        return MappingProxyType({})
    if not isinstance(table, dict):
        raise ValueError(f"{EARLIER_NAMES_FILENAME}: 'harnesses' must be a mapping")
    parsed: dict[str, tuple[str, ...]] = {}
    seen: set[str] = set()
    for harness, names in table.items():
        if not _is_plain_name(harness):
            raise ValueError(f"{EARLIER_NAMES_FILENAME}: bad harness {harness!r}")
        if not isinstance(names, list) or not all(map(_is_plain_name, names)):
            raise ValueError(
                f"{EARLIER_NAMES_FILENAME}: '{harness}' must list plain names"
            )
        for name in names:
            if name in seen or name in table:
                raise ValueError(f"{EARLIER_NAMES_FILENAME}: '{name}' is listed twice")
            seen.add(name)
        parsed[harness] = tuple(names)
    return MappingProxyType(parsed)


@functools.cache
def _earlier_names_table() -> Mapping[str, tuple[str, ...]]:
    """Return the parsed ``harnesses`` table of the packaged data file."""
    traversable = files("apothem.lib") / EARLIER_NAMES_FILENAME
    with as_file(traversable) as concrete:
        text = Path(concrete).read_text(encoding="utf-8")
    return parse_earlier_names(text)


def earlier_names(harness: str) -> tuple[str, ...]:
    """Return the names an earlier release recorded *harness*'s installs under.

    Raises:
        FileNotFoundError: When the data file is missing from the package.
        ValueError: When the data file is malformed.
    """
    return _earlier_names_table().get(harness, ())


def ledger_path(harness: str, *, state_root: Path | None = None) -> Path:
    """Return the ledger path for *harness* under *state_root*.

    Args:
        harness: The harness's name in the ledger folder.
        state_root: The folder of all ledgers. The default is the live module-level
            :data:`STATE_ROOT`, read at call time (not bound once at import), so a test
            or the install driver can redirect every ledger write by monkeypatching
            ``install_ledger.STATE_ROOT``. The install driver's ``BACKUP_ROOT`` is
            isolated the same way.

    Returns:
        The file's path, whether or not the file exists.
    """
    root = STATE_ROOT if state_root is None else state_root
    return root / harness / LEDGER_FILENAME


def append_record(record: LedgerRecord, *, state_root: Path | None = None) -> Path:
    """Durably append *record* to its harness ledger and return the ledger path.

    The append runs under an advisory lock on a sibling ``.lock`` file so
    concurrent install passes into the same harness serialize their writes, and
    through :func:`apothem.lib.atomic_io.append_line_durably` so the record is
    fsynced without rewriting prior records.

    Args:
        record: The event to add. Its ``harness`` picks the ledger.
        state_root: The folder of all ledgers; by default :data:`STATE_ROOT`.

    Returns:
        The path of the ledger written to.

    Raises:
        TimeoutError: Another process kept the ledger locked.
        OSError: The record could not be written; the ledger is as it was.
    """
    path = ledger_path(record.harness, state_root=state_root)
    lock = path.with_name(path.name + _LOCK_SUFFIX)
    with atomic_io.advisory_lock(lock):
        atomic_io.append_line_durably(path, record.to_json_line())
    return path


def read_records(harness: str, *, state_root: Path | None = None) -> list[LedgerRecord]:
    """Return every complete record for *harness*, oldest first.

    The records of the ledgers kept under the names an earlier release used for
    *harness* (see :func:`earlier_names`) come first, each read as a record of
    *harness*.

    Torn-line policy: under the ``O_APPEND`` + ``fsync`` durability model a
    crash mid-append can tear at most the FINAL line, so an unparseable final
    line is tolerated and dropped — every prior complete record is still
    recovered. Any other malformed line — invalid JSON before the final line, or
    a line anywhere that parses to something other than a record object carrying
    the required fields (a strict prefix of a one-line JSON object never parses,
    so a complete-but-invalid line is not a tear) — means the uninstall source
    of truth is corrupted and raises instead of being silently skipped. So does
    a torn line with no complete record before it: the one install it stood for
    would read as no install.

    Args:
        harness: The harness whose records to read.
        state_root: The folder of all ledgers; by default :data:`STATE_ROOT`.

    Returns:
        The records, oldest first; empty when there is no ledger.

    Raises:
        LedgerError: When the path is not a file, when the file is not UTF-8
            text, when a non-final line is not valid JSON (nesting too deep to
            parse counts as invalid), when the only line is torn, or when any
            line parses to a non-object or to an object missing a required
            record field.
        OSError: When the system will not open the file.
    """
    records: list[LedgerRecord] = []
    for name in earlier_names(harness):
        records.extend(
            replace(record, harness=harness)
            for record in _read_ledger(ledger_path(name, state_root=state_root))
        )
    records.extend(_read_ledger(ledger_path(harness, state_root=state_root)))
    return records


def require_writable(harness: str, *, state_root: Path | None = None) -> None:
    """Raise when the system will not let a record be added to *harness*'s ledger.

    Opens the file as an append does and writes nothing, so a caller learns
    before its first write that it could not record what it is about to do. An
    absent ledger passes: the append creates it.

    Args:
        harness: The harness whose ledger to try.
        state_root: The folder of all ledgers; by default :data:`STATE_ROOT`.

    Raises:
        OSError: When the file cannot be opened for writing.
    """
    path = ledger_path(harness, state_root=state_root)
    if os.path.lexists(path):
        with path.open("ab"):
            pass


def way_out(exc: Exception) -> str:
    """Return what to do about another tool's ledger whose reading raised *exc*.

    Args:
        exc: What reading the ledger raised.

    Returns:
        A clause to put before "then run the command again".
    """
    if isinstance(exc, OSError):
        return "close any program that has it open, or give your account access to it"
    return "repair it, or move it to another folder and update the tool it belongs to"


def _read_ledger(path: Path) -> list[LedgerRecord]:
    """Return every complete record of the ledger file at *path*, oldest first.

    See :func:`read_records` for the torn-line policy and the errors raised.
    """
    records: list[LedgerRecord] = []
    try:
        if not stat.S_ISREG(path.stat().st_mode):
            raise LedgerError(f"{path} is not a file")
        text = path.read_text(encoding="utf-8")
    except (FileNotFoundError, NotADirectoryError):
        return []
    except UnicodeDecodeError as exc:
        # Apothem writes ASCII-only lines (json.dumps escapes the rest), so a
        # byte that is not UTF-8 is damage, not a torn append.
        raise LedgerError(
            f"{path}: byte {exc.start} is not UTF-8 text: {exc.reason}"
        ) from exc
    lines = text.splitlines()
    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            data = json.loads(stripped)
        except (ValueError, RecursionError) as exc:
            # Only the final line can be a torn crash-mid-append artifact.
            if index == len(lines) - 1:
                if records:
                    break
                raise LedgerError(
                    f"{path}: its only record is cut off before the end"
                ) from exc
            raise LedgerError(
                f"{path}: line {index + 1} is not valid JSON: {exc}"
            ) from exc
        if not isinstance(data, dict):
            raise LedgerError(f"{path}: line {index + 1} is not a record object")
        try:
            records.append(LedgerRecord.from_dict(data))
        except (KeyError, TypeError, ValueError) as exc:
            raise LedgerError(
                f"{path}: line {index + 1} is not a well-formed record: {exc!r}"
            ) from exc
    return records


def latest_record(
    harness: str,
    *,
    root: Path | str | None = None,
    kind: RecordKind | None = "install",
    state_root: Path | None = None,
) -> LedgerRecord | None:
    """Return the most recent matching record for *harness*, or ``None``.

    Args:
        harness: The harness whose records to search.
        root: Only records of this install root count. By default those of every root
            do.
        kind: Only records of this kind count; ``None`` matches any kind.
        state_root: The folder of all ledgers; by default :data:`STATE_ROOT`.

    Returns:
        The last matching record in append order, which is the newest, or ``None``.

    Raises:
        LedgerError: Propagated from :func:`read_records` on a corrupted ledger.
    """
    root_str = None if root is None else str(root)
    match: LedgerRecord | None = None
    for record in read_records(harness, state_root=state_root):
        if root_str is not None and record.root != root_str:
            continue
        if kind is not None and record.kind != kind:
            continue
        match = record
    return match


def active_install_records(
    harness: str,
    *,
    root: Path | str,
    state_root: Path | None = None,
) -> list[LedgerRecord]:
    """Return the install records whose changes are still in place at *root*.

    Replays the harness+root history in append order: an ``install`` record
    joins the stack; an ``uninstall`` clears it; a ``rollback`` of install *X*
    drops *X* and every later install (their changes were undone). A
    ``rollback`` with no install-id (a failed install that undid itself) changes
    nothing.

    Args:
        harness: The harness whose records to replay.
        root: The install root, spelled as the records spell it (see
            :func:`recorded_root`).
        state_root: The folder of all ledgers; by default :data:`STATE_ROOT`.

    Returns:
        The active records, oldest first; empty when nothing is installed at *root*.

    Raises:
        LedgerError: Propagated from :func:`read_records` on a corrupted ledger.
    """
    root_str = str(root)
    installs: list[LedgerRecord] = []
    for record in read_records(harness, state_root=state_root):
        if record.root != root_str:
            continue
        if record.kind == "install":
            installs.append(record)
        elif record.kind == "uninstall":
            installs.clear()
        elif record.kind == "rollback":
            for index in range(len(installs) - 1, -1, -1):
                if installs[index].install_id == record.install_id:
                    del installs[index:]
                    break
    return installs


def current_install_record(
    harness: str,
    *,
    root: Path | str,
    state_root: Path | None = None,
) -> LedgerRecord | None:
    """Return the install record that describes *root*'s current state.

    Args:
        harness: The harness whose records to read.
        root: The install root, spelled as the records spell it (see
            :func:`recorded_root`).
        state_root: The folder of all ledgers; by default :data:`STATE_ROOT`.

    Returns:
        The newest of :func:`active_install_records`, or ``None`` when nothing is
        installed at *root*.

    Raises:
        LedgerError: Propagated from :func:`read_records` on a corrupted ledger.
    """
    installs = active_install_records(harness, root=root, state_root=state_root)
    return installs[-1] if installs else None


def _settled_records(
    harness: str, root: Path | str, state_root: Path | None
) -> list[LedgerRecord]:
    """Return *root*'s records in ledger order, less the rollbacks that changed nothing.

    A failed install that undid itself appends a rollback of an id no install
    at *root* has; it changed nothing, so it supersedes nothing.

    Raises:
        LedgerError: Propagated from :func:`read_records` on a corrupted ledger.
    """
    root_str = str(root)
    return _settled(
        [
            record
            for record in read_records(harness, state_root=state_root)
            if record.root == root_str
        ]
    )


def _settled(records: list[LedgerRecord]) -> list[LedgerRecord]:
    """Return one root's *records* less the rollbacks that changed nothing."""
    installed = {record.install_id for record in records if record.kind == "install"}
    return [
        record
        for record in records
        if record.kind != "rollback" or record.install_id in installed
    ]


def unfinished_uninstall(
    harness: str,
    *,
    root: Path | str,
    state_root: Path | None = None,
) -> LedgerRecord | None:
    """Return the ``uninstall-incomplete`` record when it is *root*'s latest.

    An install, update, rollback or finished uninstall appended after it
    supersedes it, so ``None`` then, and when *root* has no record. The
    rollback a failed install appends to undo itself (its id matches no
    install) changed nothing and supersedes nothing.

    Raises:
        LedgerError: Propagated from :func:`read_records` on a corrupted ledger.
    """
    return _unfinished(_settled_records(harness, root, state_root))


def _unfinished(records: list[LedgerRecord]) -> LedgerRecord | None:
    """Return the ``uninstall-incomplete`` record when it is one root's latest.

    The rollbacks that changed nothing are passed over (see :func:`_settled`).
    """
    settled = _settled(records)
    if settled and settled[-1].kind == "uninstall-incomplete":
        return settled[-1]
    return None


def last_uninstall_finished(
    harness: str,
    *,
    root: Path | str,
    state_root: Path | None = None,
) -> bool:
    """Return True when *root*'s latest record is a finished ``uninstall``.

    The ``uninstall-incomplete`` records after it (passes that did not
    finish) are passed over, and so is the rollback a failed install appends
    to undo itself, as :func:`unfinished_uninstall` passes it over.

    Args:
        harness: The harness whose records to read.
        root: The install root, spelled as the records spell it (see
            :func:`recorded_root`).
        state_root: The folder of all ledgers; by default :data:`STATE_ROOT`.

    Returns:
        False also when *root* has no record.

    Raises:
        LedgerError: Propagated from :func:`read_records` on a corrupted ledger.
    """
    for record in reversed(_settled_records(harness, root, state_root)):
        if record.kind != "uninstall-incomplete":
            return record.kind == "uninstall"
    return False


def recorded_root(harness: str, root: Path, *, state_root: Path | None = None) -> Path:
    """Return the spelling of *root* that *harness*'s install records use.

    A record keeps its install root as a string, and every reader matches it
    exactly. The CLI resolves ``--project`` before it reads or writes a
    record, while a Python caller passes the folder as it typed it, so the
    two can name one folder two ways: through a link, or with ``~``. Use
    this before reading a record by root, so both find the same record; an
    install or update writes through :func:`install_spelling` instead, and
    an uninstall through :func:`uninstall_spelling`. A
    spelling whose install is still active (installed and not uninstalled)
    comes first, in this order:

    1. *root* as given;
    2. *root* resolved (``~`` expanded, links followed);
    3. another recorded root that names the same folder, as recorded (see
       :func:`_same_folder_installs`); the one with the most recorded files
       in the folder wins, then the newest.

    Then a spelling whose install is no longer active, *root* as given, then
    *root* resolved; otherwise *root* resolved, so a new install records the
    folder the way the CLI does.

    Text is compared exactly, never with the case folded. In a
    case-sensitive folder (one WSL made, say) ``Proj`` and ``proj`` are two
    folders and are never taken for each other. In an ordinary Windows
    folder resolving gives both the case on disk, so they are one folder, as
    Windows treats them; resolving keeps the case as typed for a folder that
    no longer exists, so then only the spelling the record has finds it.

    Rule 3 cannot always tell two installs apart. When two installs were
    made through two links to two different folders, and one link was later
    pointed at the other folder, it takes the install with more of its files
    in that folder. If both wrote the same file names (the same release), or
    an earlier release recorded them (it did not list its files), it takes
    the newer one, whose files may be in the folder the link used to lead
    to.

    A ledger that cannot be read gives *root* resolved, without raising: the
    caller that reads the ledger next reports the error itself. A *root* that
    cannot be resolved (a link loop) is returned as given.

    Args:
        harness: The harness whose records to search.
        root: The folder, in any spelling.
        state_root: The folder of all ledgers; by default :data:`STATE_ROOT`.

    Returns:
        One spelling of the folder; it need not exist.
    """
    try:
        resolved = root.expanduser().resolve(strict=False)
    except (OSError, RuntimeError):
        return root
    try:
        records = read_records(harness, state_root=state_root)
    except (LedgerError, OSError):
        return resolved
    by_root: dict[str, list[LedgerRecord]] = {}
    for record in records:
        by_root.setdefault(record.root, []).append(record)
    live = {spelling: _live_install(group) for spelling, group in by_root.items()}
    as_given, as_resolved = str(root), str(resolved)
    if live.get(as_given) is not None:
        return root
    if live.get(as_resolved) is not None:
        return resolved
    # How many records came after each root's newest one: 0 for the newest.
    age = {record.root: len(records) - i for i, record in enumerate(records, 1)}
    unfinished = {s for s, group in by_root.items() if _unfinished(group) is not None}
    others = [
        (-present, age[spelling], spelling)
        for spelling, present in _same_folder_installs(
            live, resolved, skip=(as_given, as_resolved), unfinished=unfinished
        )
    ]
    if others:
        return Path(min(others)[2])
    if as_given in by_root:
        return root
    return resolved


def install_spelling(
    harness: str, root: Path, *, state_root: Path | None = None
) -> tuple[Path, Path | None]:
    r"""Return ``(spelling, moving)`` for an install or update into *root*.

    *spelling* is the one the install writes and records: the spelling
    :func:`recorded_root` gives, resolved, as the CLI records it, so no
    install keeps its record under a link that may later be removed (after
    which no command would find it). Resolving the recorded spelling, not
    *root*, keeps a disk-only match (a ``\\localhost\C$`` path for a
    folder recorded as ``C:\...``) on the spelling the record has, which
    every spelling of the folder still finds.

    *moving* is the spelling whose active install :func:`move_install` must
    move to *spelling* before the install writes anything, or ``None``. It is
    ``None`` when nothing is active under another spelling, and when
    *spelling* already has an active install of its own (a duplicate an
    earlier release left, or a link pointed at another installed folder):
    moving would put the older records after the newer ones, and could
    merge two folders' installs. Reads only; nothing is written.

    A relative or ``~`` recorded root with an active install (an earlier
    Python call from some folder) is kept as given, as are a *root* that
    cannot be resolved and a ledger that cannot be read: the install then
    writes under the spelling its record has, as it did before.

    Args:
        harness: The harness being installed.
        root: The folder to install into, in any spelling.
        state_root: The folder of all ledgers; by default :data:`STATE_ROOT`.

    Returns:
        The spelling to write under, and the spelling to move from or ``None``.
    """
    _recorded, spelling, moving = _spellings(harness, root, state_root)
    return spelling, moving


def uninstall_spelling(
    harness: str, root: Path, *, state_root: Path | None = None
) -> tuple[Path, Path | None]:
    """Return ``(spelling, moving)`` for an uninstall of *root*.

    *moving* is the spelling, such as a link, whose active install an
    install or update into *root* would move (see :func:`install_spelling`),
    or ``None``. The uninstall moves that install to *spelling*, the folder
    resolved, with :func:`move_install` before it removes anything, and runs
    there, so its own record, an unfinished one included, is still found
    after the link is removed. With nothing to move, *spelling* is the one
    :func:`recorded_root` gives. Reads only; nothing is written.

    Args:
        harness: The harness being uninstalled.
        root: The folder to uninstall from, in any spelling.
        state_root: The folder of all ledgers; by default :data:`STATE_ROOT`.

    Returns:
        The spelling to run under, and the spelling to move from or ``None``.
    """
    recorded, spelling, moving = _spellings(harness, root, state_root)
    if moving is None:
        return recorded, None
    return spelling, moving


def _spellings(
    harness: str, root: Path, state_root: Path | None
) -> tuple[Path, Path, Path | None]:
    """Return ``(recorded, spelling, moving)`` for *root*, from one lookup.

    *recorded* is the spelling :func:`recorded_root` gives, and *spelling*
    and *moving* are what :func:`install_spelling` returns. Both public
    functions take them from here, so an uninstall looks the folder up once.
    """
    recorded = recorded_root(harness, root, state_root=state_root)
    try:
        resolved = recorded.expanduser().resolve(strict=False)
        records = read_records(harness, state_root=state_root)
    except (LedgerError, OSError, RuntimeError):
        return recorded, recorded, None
    if str(recorded) == str(resolved):
        return recorded, resolved, None
    by_root: dict[str, list[LedgerRecord]] = {}
    for record in records:
        by_root.setdefault(record.root, []).append(record)
    if _live_install(by_root.get(str(recorded), [])) is None:
        return recorded, resolved, None
    if not recorded.is_absolute():
        return recorded, recorded, None
    if _live_install(by_root.get(str(resolved), [])) is not None:
        return recorded, resolved, None
    return recorded, resolved, recorded


def move_install(
    harness: str, old: Path, new: Path, *, state_root: Path | None = None
) -> None:
    """Move *harness*'s active install recorded under *old* to *new*.

    Its active install records, and an unfinished uninstall after them, are
    appended again under *new* with every path below *old* moved below
    *new*, and an ``uninstall`` record that lists nothing closes *old*. The
    install keeps its ids, so a rollback by install id still works. It is
    one append under the ledger lock: a crash can tear only its end, which
    leaves both spellings active (two live records for one folder), never
    the install unrecorded. Nothing is appended when nothing is active
    under *old*, or when *new* has an active install of its own. The caller
    chose to move when *new* had none (see :func:`install_spelling`); one
    recorded since, by an install that ran in between, is newer, and moving
    would put the older records after it. The check is made under the same
    lock as the append.

    Args:
        harness: The harness whose install moves.
        old: The spelling its records use now.
        new: The spelling they get.
        state_root: The folder of all ledgers; by default :data:`STATE_ROOT`.

    Raises:
        LedgerError: The ledger is corrupted.
        OSError: The ledger cannot be written.
    """
    path = ledger_path(harness, state_root=state_root)
    with atomic_io.advisory_lock(path.with_name(path.name + _LOCK_SUFFIX)):
        records = read_records(harness, state_root=state_root)
        if _live_install([r for r in records if r.root == str(new)]) is not None:
            return
        own = [record for record in records if record.root == str(old)]
        moved = _moved_records(own, str(old), new)
        if moved:
            lines = "\n".join(record.to_json_line() for record in moved)
            atomic_io.append_line_durably(path, lines)


def _moved_records(
    records: list[LedgerRecord], old: str, new: Path
) -> list[LedgerRecord]:
    """Return the records that move one root's active install from *old* to *new*.

    Empty when nothing is active under *old*. Otherwise the active installs
    and an unfinished uninstall after them, each with *new* as its root and
    every path below *old* moved below *new*, then an ``uninstall`` record
    of *old* that closes it.
    """
    active_ids = active_install_ids(records)
    active = [r for r in records if r.kind == "install" and r.install_id in active_ids]
    if not active:
        return []
    unfinished = _unfinished(records)
    moved = [_rebased(record, old, new) for record in active]
    if unfinished is not None:
        moved.append(_rebased(unfinished, old, new))
    closing = LedgerRecord.create(
        harness=active[-1].harness,
        root=old,
        kind="uninstall",
        install_id=active[-1].install_id,
    )
    return [*moved, closing]


def _rebased(record: LedgerRecord, old: str, new: Path) -> LedgerRecord:
    """Return *record* with root *new* and its paths below *old* moved below *new*."""

    def moved(path: str) -> str:
        try:
            return str(new / Path(path).relative_to(old))
        except ValueError:
            return path

    def rebased(targets: tuple[LedgerTarget, ...]) -> tuple[LedgerTarget, ...]:
        return tuple(replace(t, path=moved(t.path)) for t in targets)

    return replace(
        record,
        root=str(new),
        targets=rebased(record.targets),
        removed=None if record.removed is None else rebased(record.removed),
        created_dirs=tuple(moved(path) for path in record.created_dirs),
        data_home=None if record.data_home is None else moved(record.data_home),
    )


def _same_folder_installs(
    live: dict[str, LedgerRecord | None],
    resolved: Path,
    *,
    skip: tuple[str, ...],
    unfinished: set[str],
) -> list[tuple[str, int]]:
    """Return ``(recorded root, files present)`` for live installs of *resolved*.

    Only an absolute recorded root counts: a relative or ``~`` one was kept
    as typed, relative to the folder the install ran from, so it cannot be
    matched from here. A recorded root names the folder when, resolved, it
    is the same text, or when both are the same folder on disk (see
    :func:`_same_on_disk`) and at least one file the install recorded is in
    the folder: file identity alone is no proof, since some network and
    cloud drives give every folder the same ID. A root none of whose
    recorded files is in the folder is left out (its link may have been
    pointed elsewhere), unless its latest record is an unfinished uninstall
    (*unfinished*), which removed them: the next uninstall finishes it.
    *files present* counts the recorded files the folder holds.
    """
    found: list[tuple[str, int]] = []
    for spelling, install in live.items():
        if install is None or spelling in skip:
            continue
        match = _names_folder(spelling, resolved)
        if match is None:
            continue
        missing, counted = _file_counts(spelling, install, resolved)
        if counted and missing == counted and spelling not in unfinished:
            continue
        if match == "disk" and not counted:
            continue
        found.append((spelling, counted - missing))
    return found


def _live_install(records: list[LedgerRecord]) -> LedgerRecord | None:
    """Return the newest install of one root's *records* that is still active."""
    active = active_install_ids(records)
    for record in reversed(records):
        if record.kind == "install" and record.install_id in active:
            return record
    return None


def _file_counts(spelling: str, install: LedgerRecord, folder: Path) -> tuple[int, int]:
    """Return ``(missing, counted)`` for *install*'s recorded files under *spelling*.

    Each target the install wrote (a file with a digest, or a folder with
    its file list) under its root *spelling* is counted and looked for at
    the same place under *folder*; *missing* is how many *folder* lacks.
    Targets outside the root (shared folders in the home) and targets
    without that proof (every target an earlier release recorded) are not
    counted.
    """
    base = Path(spelling)
    missing = counted = 0
    for target in install.targets:
        if target.digest is None and target.files is None:
            continue
        try:
            relative = Path(target.path).relative_to(base)
            exists = os.path.lexists(folder / relative)
        except (OSError, ValueError):
            continue
        counted += 1
        missing += not exists
    return missing, counted


def _names_folder(recorded: str, resolved: Path) -> str | None:
    """Return how the recorded root *recorded* names the folder *resolved*.

    ``"text"`` when *recorded*, resolved, is the same text as *resolved*;
    ``"disk"`` when the text differs but both are the same folder on disk
    (see :func:`_same_on_disk`); ``None`` when it names another folder or
    none. Path equality is not used: on Windows it ignores case, and a
    case-sensitive folder can hold ``Proj`` and ``proj`` as two folders. A
    relative recorded root (``~`` included, which the driver never expanded)
    names no folder. One on a network share (see :func:`_share`) other than
    *resolved*'s is not looked up: a share that cannot be reached stalls for
    many seconds.
    """
    path = Path(recorded)
    if not path.is_absolute():
        return None
    share = _share(path)
    if share is not None and share != (
        _share(resolved) or os.path.normcase(resolved.drive)
    ):
        return None
    try:
        candidate = path.resolve(strict=False)
        if str(candidate) == str(resolved):
            return "text"
        return "disk" if _same_on_disk(candidate, resolved) else None
    except (OSError, RuntimeError, ValueError):
        return None


#: ``GetDriveTypeW``'s answer for a drive letter mapped to a network share.
_DRIVE_REMOTE = 4


def _share(path: Path) -> str | None:
    r"""Return the network share *path* is on, case folded, or ``None``.

    A ``\\server\share`` path (``\\?\UNC\server\share`` too) gives its
    ``\\server\share``; server and share names ignore case. On Windows a
    drive letter mapped to a share gives the share it is connected to, or
    the letter itself when it is not connected now. Windows answers both
    from its own tables, without reaching the server.
    """
    drive = path.drive.replace("/", "\\")
    if drive[:4] in {"\\\\?\\", "\\\\.\\"}:
        unc = drive[4:8].upper() == "UNC\\"
        return os.path.normcase("\\\\" + drive[8:]) if unc else None
    if drive[:2] == "\\\\":
        return os.path.normcase(drive)
    if len(drive) == 2 and drive[1] == ":" and _drive_type(drive) == _DRIVE_REMOTE:
        return os.path.normcase(_mapped_share(drive) or drive)
    return None


def _drive_type(drive: str) -> int:
    """Return ``GetDriveTypeW`` of the drive letter *drive*; 0 off Windows.

    ``ctypes.WinDLL`` exists only on Windows, so the ignores below cover mypy
    on POSIX hosts and the ``unused-ignore`` code covers mypy on Windows.
    """
    if os.name != "nt":
        return 0
    try:
        kernel32 = ctypes.WinDLL("kernel32")  # type: ignore[attr-defined, unused-ignore]
        return int(kernel32.GetDriveTypeW(drive + "\\"))
    except (AttributeError, OSError):
        return 0


def _mapped_share(drive: str) -> str | None:
    """Return the share the drive letter *drive* is connected to, or ``None``.

    ``None`` too when the mapping is remembered but not connected now.
    """
    try:
        mpr = ctypes.WinDLL("mpr")  # type: ignore[attr-defined, unused-ignore]
        name = ctypes.create_unicode_buffer(1024)
        size = ctypes.c_ulong(1024)
        if mpr.WNetGetConnectionW(drive, name, ctypes.byref(size)) != 0:
            return None
    except (AttributeError, OSError):
        return None
    return str(name.value) or None


def _same_on_disk(left: Path, right: Path) -> bool:
    r"""Return True when the existing folders *left* and *right* are one folder.

    They are one when their volume and file ID match. A volume that reports
    an ID of 0 (some network, WebDAV and cloud drives) cannot tell its
    folders apart, so a 0 never matches. A cloned or restored volume
    attached beside the original keeps its volume serial number and file
    IDs, so on Windows the two volumes' names (``\\?\Volume{...}``) must
    match too when both can be read.
    """
    try:
        first, second = left.stat(), right.stat()
    except OSError:
        return False
    if not (first.st_ino and first.st_dev and second.st_ino and second.st_dev):
        return False
    if not os.path.samestat(first, second):
        return False
    names = _volume_name(left), _volume_name(right)
    return None in names or names[0] == names[1]


def _volume_name(path: Path) -> str | None:
    r"""Return the name (``\\?\Volume{GUID}\``) of the volume *path* is on.

    ``None`` off Windows, and when Windows gives none (a network share). The
    name differs between two volumes even when one is a clone of the other.
    """
    if os.name != "nt":
        return None
    try:
        kernel32 = ctypes.WinDLL("kernel32")  # type: ignore[attr-defined, unused-ignore]
        mount = ctypes.create_unicode_buffer(1024)
        if not kernel32.GetVolumePathNameW(ctypes.c_wchar_p(str(path)), mount, 1024):
            return None
        name = ctypes.create_unicode_buffer(1024)
        if not kernel32.GetVolumeNameForVolumeMountPointW(mount, name, 1024):
            return None
    except (AttributeError, OSError):
        return None
    return str(name.value)


def active_install_ids(records: list[LedgerRecord]) -> set[str]:
    """Return the install-ids still active in one root's *records* (replayed).

    Args:
        records: One harness+root's records in ledger order, as :func:`read_records`
            returns them grouped by ``root``.

    Returns:
        The active ids; empty when nothing is installed.
    """
    installs: list[str] = []
    for record in records:
        if record.kind == "install":
            installs.append(record.install_id)
        elif record.kind == "uninstall":
            installs.clear()
        elif record.kind == "rollback" and record.install_id in installs:
            del installs[installs.index(record.install_id) :]
    return set(installs)


def created_here(target: LedgerTarget) -> bool:
    """Return True when the install record listing *target* says Apothem made it.

    The pass created the file, or an earlier install still in place at the
    same root did and the record carried that forward (``created``).
    """
    return target.outcome == "created" or target.created is True


#: The modes by which a rollback record says it put back what an install wrote.
PUT_BACK_MODES: frozenset[str] = frozenset({"restore_removed", "restore_shared"})

#: What an uninstall or rollback record says of a target it backed up but
#: did not change.
_LEFT_AS_IT_WAS = frozenset({"skipped", "error"})


def reversal_changed(target: LedgerTarget) -> bool:
    """Return True when the uninstall or rollback record listing *target* changed it.

    Not when it left the path as it was, nor when it put back what an install
    wrote: such a path is Apothem's own again.
    """
    return target.outcome not in _LEFT_AS_IT_WAS and target.mode not in PUT_BACK_MODES


def _endings(records: list[LedgerRecord]) -> dict[int, int]:
    """Map each install in one root's *records* that a later record ended to it.

    Positions index *records*, replayed as :func:`active_install_records`
    does: an ``uninstall`` ends every install still in place; a ``rollback``
    ends the install it names and every later one.
    """
    stack: list[int] = []
    ended: dict[int, int] = {}
    for position, record in enumerate(records):
        ids = [records[index].install_id for index in stack]
        if record.kind == "install":
            stack.append(position)
        elif record.kind == "uninstall" or (
            record.kind == "rollback" and record.install_id in ids
        ):
            cut = 0 if record.kind == "uninstall" else ids.index(record.install_id)
            ended.update(dict.fromkeys(stack[cut:], position))
            del stack[cut:]
    return ended


def _without_backups(record: LedgerRecord) -> LedgerRecord:
    """Return *record* with no backup set referenced, so retention pins none."""
    return replace(
        record,
        targets=tuple(replace(t, backup_ref=None) for t in record.targets),
        removed=None,
    )


def _with_dirs(record: LedgerRecord, dirs: Iterable[str]) -> LedgerRecord:
    """Return *record* also listing *dirs* among the directories it created, sorted."""
    known = set(record.created_dirs)
    added = set(dirs) - known
    if not added:
        return record
    return replace(record, created_dirs=tuple(sorted(known | added)))


def _content(target: LedgerTarget) -> tuple[object, ...]:
    """Return the path of *target* with the content its install left there."""
    files = None if target.files is None else tuple(sorted(target.files.items()))
    return target.path, target.digest, files


def _provenance(
    records: list[LedgerRecord],
    before: int,
    replaced: Callable[[LedgerTarget], bool] | None = None,
) -> dict[int, LedgerRecord]:
    """Return the records before position *before* that say what Apothem made.

    *records* are one root's. Each install ended before *before* that made a
    file (see :func:`created_here`) its ending record did not change is kept,
    cut down to those files, with the record that ended it, and for a rollback
    the install it names, so the kept records still replay to nothing in
    place. A file a later kept install made with the same content is left out
    of an earlier one. A target *replaced* passes is kept too, with its backup: a shared folder this
    install changed that still stands, so the last holder's rollback can put
    back what stood there before. No other kept record references a backup set.
    A shared folder another install kept
    is then still known as made by Apothem, so the last holder's rollback
    removes it (see ``UserLevelGate.inherited``). The kept install keeps the
    directories its pass created, so once such a folder is gone the last
    holder's rollback or uninstall also removes the empty folders that held
    it (see ``install_driver_keys.made_dirs``); nothing else reads them, as
    the record replays to nothing in place.

    A later install of the root that made such a file while the earlier one
    was still in place (a second install or an update carries ``created``
    forward) may be the only record left that says Apothem made it, so it
    also lists the directories the earlier one created. One installed after
    the earlier one ended made the file anew and gets none of them: the
    folders that stood then may be ones someone put back.
    """
    ended = _endings(records)
    kept: dict[int, LedgerRecord] = {}
    claimed: dict[str, int] = {}  # each file a kept install made, to its position
    listed: set[tuple[object, ...]] = set()  # each kept without a backup, by content
    for position in sorted((p for p in ended if p < before), reverse=True):
        record, end = records[position], records[ended[position]]
        changed = {t.path for t in end.targets if reversal_changed(t)}
        left = [t for t in record.targets if t.path not in changed]
        mine = [t for t in left if created_here(t)]
        before_it = (
            {t.path for t in left if t.backup_ref is not None and replaced(t)}
            if replaced is not None
            else set()
        )
        heirs = {
            claimed[target.path]
            for target in mine
            if target.path in claimed and claimed[target.path] < ended[position]
        }
        for heir in heirs:
            kept[heir] = _with_dirs(kept[heir], record.created_dirs)
        made = {t.path for t in mine if _content(t) not in listed}
        if not made and not before_it:
            continue
        listed.update(_content(t) for t in mine if t.path not in before_it)
        claimed.update(dict.fromkeys(made, position))
        targets = tuple(
            t if t.path in before_it else replace(t, backup_ref=None)
            for t in left
            if t.path in made or t.path in before_it
        )
        kept[position] = replace(record, targets=targets, removed=None)
        kept[ended[position]] = _without_backups(end)
        if end.kind == "rollback":
            named = next(
                index
                for index in range(position + 1)
                if records[index].kind == "install"
                and records[index].install_id == end.install_id
            )
            kept.setdefault(
                named,
                replace(records[named], targets=(), created_dirs=(), removed=None),
            )
    return kept


def _with_targets(record: LedgerRecord, found: list[LedgerTarget]) -> LedgerRecord:
    """Return *record* with each of *found* added, as a file it did not change."""
    if not found:
        return record
    carried = (replace(one, backup_ref=None, outcome="unchanged") for one in found)
    return replace(record, targets=(*record.targets, *carried))


def _retained(
    records: list[LedgerRecord],
    keep_installs: int,
    still_there: Callable[[LedgerTarget], bool] | None = None,
    replaced: Callable[[LedgerTarget], bool] | None = None,
) -> list[LedgerRecord]:
    """Return the records retention keeps, per root, in ledger order.

    For each root the kept records are a contiguous tail starting at the
    oldest of the newest *keep_installs* active installs, so replaying the tail
    gives the same active installs as replaying the whole history. The
    directories older dropped installs created are folded into the first kept
    install, so uninstall still removes them, and so is each target of theirs
    no kept install lists that *still_there* passes. A root with no active install
    keeps every record from its last finished uninstall on (its last record
    when none finished), so the next uninstall there still finds that
    finished one behind the unfinished ones that follow it. Before the tail
    the records :func:`_provenance` picks before the oldest kept active
    install (the last record when none is active) are kept too; they replay
    to nothing in place, and one inside the tail is kept whole.
    """
    by_root: dict[str, list[int]] = {}
    for index, record in enumerate(records):
        by_root.setdefault(record.root, []).append(index)
    kept: dict[int, LedgerRecord] = {}
    for indices in by_root.values():
        group = [records[index] for index in indices]
        active = active_install_ids(group)
        active_positions = [
            index
            for index in indices
            if records[index].kind == "install" and records[index].install_id in active
        ]
        if active_positions:
            start = settled = active_positions[-keep_installs:][0]
        else:
            finished = [
                index for index in indices if records[index].kind == "uninstall"
            ]
            settled = indices[-1]
            start = finished[-1] if finished else settled
        # Provenance is judged against the last record, not the tail start: a
        # file an install in the tail made is claimed there, so an earlier
        # install that made it too is not kept for it.
        made = _provenance(group, indices.index(settled), replaced)
        for position, record in made.items():
            kept[indices[position]] = record
        for index in indices:
            if index >= start:
                kept[index] = records[index]
        dropped_dirs = {
            path
            for index in active_positions
            if index < start
            for path in records[index].created_dirs
        }
        kept[start] = _with_dirs(kept[start], dropped_dirs)
        if still_there is not None and active_positions:
            listed = {
                target.path
                for index in active_positions
                if index >= start
                for target in records[index].targets
            }
            dropped = {
                target.path: target
                for index in active_positions
                if index < start
                for target in records[index].targets
                if target.path not in listed and still_there(target)
            }
            kept[start] = _with_targets(kept[start], list(dropped.values()))
    return [kept[index] for index in sorted(kept)]


def compact_records(
    harness: str,
    *,
    keep_installs: int,
    state_root: Path | None = None,
    dry_run: bool = False,
    still_there: Callable[[LedgerTarget], bool] | None = None,
    replaced: Callable[[LedgerTarget], bool] | None = None,
) -> list[LedgerRecord]:
    """Drop *harness* ledger records retention no longer needs; return the rest.

    Keeps, per install root, the newest *keep_installs* installs whose changes
    are still in place and every record after the oldest of them (see
    :func:`_retained`). Older installs can no longer be rolled back by id. The
    ledger is rewritten atomically under its lock, and only when something is
    dropped or a ledger is kept under an earlier name of *harness*, which the
    rewrite takes in and then removes. With *dry_run* the ledger is left untouched and the records a
    real compaction would keep are returned.

    Args:
        harness: The harness whose ledger to compact.
        keep_installs: Active installs to keep per root; a value under 1 counts as 1.
        state_root: The folder that holds the ledgers; None means :data:`STATE_ROOT`.
        dry_run: True to work out the result and write nothing.
        still_there: Tells whether a target only a dropped install lists still holds
            what Apothem wrote; the oldest install kept then lists it.
        replaced: Tells whether a target of an ended install is a shared path that
            still stands and whose backup says what stood there before.

    Returns:
        The records kept, in ledger order.

    Raises:
        LedgerError: Propagated from :func:`read_records` on a corrupted ledger.
    """
    if dry_run:
        return _retained(
            read_records(harness, state_root=state_root),
            max(1, keep_installs),
            still_there,
            replaced,
        )
    path = ledger_path(harness, state_root=state_root)
    lock = path.with_name(path.name + _LOCK_SUFFIX)
    with atomic_io.advisory_lock(lock):
        records = read_records(harness, state_root=state_root)
        kept = _retained(records, max(1, keep_installs), still_there, replaced)
        earlier = [
            old
            for name in earlier_names(harness)
            if (old := ledger_path(name, state_root=state_root)).is_file()
        ]
        if kept != records or earlier:
            text = "".join(record.to_json_line() + "\n" for record in kept)
            atomic_io.write_bytes_atomically(path, text.encode("utf-8"))
        # The kept records are in this harness's own ledger now, so the ledgers
        # kept under its earlier names go; read again, they would repeat them.
        for old in earlier:
            old.unlink(missing_ok=True)
    return kept


def find_record(
    harness: str,
    install_id: str,
    *,
    root: Path | str | None = None,
    kind: RecordKind | None = "install",
    state_root: Path | None = None,
) -> LedgerRecord | None:
    """Return the record with *install_id* for *harness*, or ``None``.

    A harness's ledger holds records for every install root. An install-id is
    unique per pass, but only *root* rejects a record of a different root
    outright.

    Args:
        harness: The harness whose records to search.
        install_id: The id of the install pass.
        root: Only a record of this install root counts. By default those of every root
            do.
        kind: Only a record of this kind counts, by default the originating ``install``
            record, so rollback resolves an install-id to what was written; ``None``
            matches any kind.
        state_root: The folder of all ledgers; by default :data:`STATE_ROOT`.

    Returns:
        The first record that matches, or ``None``.

    Raises:
        LedgerError: Propagated from :func:`read_records` on a corrupted ledger.
    """
    root_str = None if root is None else str(root)
    for record in read_records(harness, state_root=state_root):
        if record.install_id != install_id:
            continue
        if root_str is not None and record.root != root_str:
            continue
        if kind is not None and record.kind != kind:
            continue
        return record
    return None


__all__ = [
    "EARLIER_NAMES_FILENAME",
    "LEDGER_FILENAME",
    "OWNED_KINDS",
    "PUT_BACK_MODES",
    "RECORD_KINDS",
    "STATE_ROOT",
    "LedgerError",
    "LedgerRecord",
    "LedgerTarget",
    "OwnedEntry",
    "OwnedKind",
    "RecordKind",
    "active_install_ids",
    "active_install_records",
    "append_record",
    "compact_records",
    "created_here",
    "current_install_record",
    "earlier_names",
    "find_record",
    "generate_ulid",
    "install_spelling",
    "last_uninstall_finished",
    "latest_record",
    "ledger_path",
    "move_install",
    "parse_earlier_names",
    "read_records",
    "recorded_root",
    "require_writable",
    "reversal_changed",
    "unfinished_uninstall",
    "uninstall_spelling",
]
