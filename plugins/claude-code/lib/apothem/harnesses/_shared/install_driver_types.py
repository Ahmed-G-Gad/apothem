"""Shared dataclasses, type aliases, constants, and leaf helpers for the install driver."""

from __future__ import annotations

import fnmatch
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Final, Literal

import apothem
from apothem.lib.harness_builtin_names import reserved_names
from apothem.lib.install_ledger import OwnedEntry
from apothem.lib.propagation import HarnessRules, InstallEntry

IgnoreFn = Callable[[str, list[str]], list[str]]

# Apothem source-package directory (e.g., src/apothem/ in dev installs).
APOTHEM_SRC: Path = Path(apothem.__file__).resolve().parent
BACKUP_ROOT: Path = Path.home() / ".apothem" / "backups"

MaterializationOutcome = Literal[
    "created",
    "updated",
    "unchanged",
    "skipped",
    "warning",
    "error",
]

_OUTCOMES: tuple[MaterializationOutcome, ...] = (
    "created",
    "updated",
    "unchanged",
    "skipped",
    "warning",
    "error",
)

_INSTALL_ENTRY_MODES: tuple[str, ...] = (
    "write_text",
    "sentinel_merge",
    "replace_tree",
    "merge_tree_entries",
    "command_skills",
    "codex_agents",
    "gemini_agents",
    "opencode_agents",
    "qwen_agents",
    "gemini_commands",
    "markdown_commands",
    "claude_rules",
    "claude_agents",
    "antigravity_rules",
    "opencode_rules",
    "native_skills",
    "antigravity_agents",
    "codebuddy_agents",
    "trae_agents",
    "copilot_agents",
    "grok_build_agents",
    "kimi_agents",
    "devin_agents",
    "kiro_agents",
    "native_hooks",
)

#: Suffix of the sibling folder a user-level skill folder is staged in before it
#: is renamed into place. A hidden name with no ``SKILL.md`` inside: no tool
#: reads it as a skill, and the next write of the same skill replaces it.
STAGING_SUFFIX: Final[str] = ".apothem-staging"

#: Result ``detail`` key for a line the operator needs on a normal run (the
#: Claude Code plugin turning on at the next start, say). The CLI prints it as
#: a ``Note:`` in plain output; the result keeps its normal outcome, so it is
#: not one of the run's warnings.
NOTICE: Final[str] = "notice"

#: Result ``detail`` key (value ``"1"``) that marks an adapter's warning as an
#: advisory: the install is complete, but the operator may need to act (a file
#: the tool reads in place of the Apothem one, say). The CLI reports it as the
#: install advisories are reported: a ``Note:`` line in plain output, with or
#: without --verbose, and an ``outcome: "advisory"`` entry in the JSON
#: ``warnings``.
ADVISORY: Final[str] = "advisory"

#: Plain-language verb phrase for each operation kind. Preview surfaces (the
#: ``diff`` command, any future dry-run preview) render these instead of the
#: internal snake_case identifier so an operator reads an action, not a token.
#: Kept beside the operation-kind definitions above so a newly-added kind gets
#: its label in the same edit; a kind absent here falls back to a humanized
#: form via :func:`operation_label`.
OPERATION_LABELS: Final[dict[str, str]] = {
    "write_text": "Write file",
    "sentinel_merge": "Merge into file",
    "replace_tree": "Replace directory",
    "merge_tree_entries": "Merge directory",
    "command_skills": "Install skills",
    "codex_agents": "Install agents",
    "gemini_agents": "Install agents",
    "opencode_agents": "Install agents",
    "qwen_agents": "Install agents",
    "gemini_commands": "Install commands",
    "markdown_commands": "Install commands",
    "claude_rules": "Install rules",
    "claude_agents": "Install agents",
    "antigravity_rules": "Install rules",
    "opencode_rules": "Install rules",
    "native_skills": "Install skills",
    "antigravity_agents": "Install agents",
    "codebuddy_agents": "Install agents",
    "trae_agents": "Install agents",
    "copilot_agents": "Install agents",
    "grok_build_agents": "Install agents",
    "kimi_agents": "Install agents",
    "devin_agents": "Install agents",
    "kiro_agents": "Install agents",
    "native_hooks": "Register hooks",
    "sweep_stale": "Prune stale files",
    "capability_projection": "Not supported",
    "data_surface": "Write data file",
    "surgical_uninstall": "Remove file",
    "remove_existing": "Replace existing target",
    "restore_backup": "Restore backup",
    "restore_removed": "Restore removed file",
    "remove_created": "Remove created file",
    "remove_directory": "Remove empty directory",
    "remove_data_home": "Remove data directory",
    "claude_plugin": "Install Claude Code plugin",
    "retire_builtin_name": "Remove earlier copy",
    "retire_entry": "Remove earlier copy",
    "retire_unshipped_name": "Remove earlier copy",
}


def operation_label(operation: str) -> str:
    """Return an operation's name in plain words.

    A kind that :data:`OPERATION_LABELS` lacks is spelled out from its
    identifier, so that a new one never reaches the user as a code name.

    Args:
        operation: The operation's kind.

    Returns:
        The phrase, capitalized.
    """
    label = OPERATION_LABELS.get(operation)
    if label is not None:
        return label
    return operation.replace("_", " ").strip().capitalize() or operation


def preview_status(operation: str, outcome: str, *, dry_run: bool) -> str:
    """Return a result's outcome in the words of a preview.

    A preview writes nothing but works out what each entry would do. ``skipped``
    then stands for one of two things: a stale path that a sweep would remove,
    or an entry for a file of the user's whose source is missing.

    Args:
        operation: The operation's kind.
        outcome: The outcome.
        dry_run: Whether it is a preview; without one the outcome is returned as it is.

    Returns:
        ``would create``, ``would update`` or ``no change``; for ``skipped``, ``would
        remove`` for a sweep and ``would write`` otherwise.
    """
    if not dry_run:
        return outcome
    if outcome == "unchanged":
        return "no change"
    if outcome == "skipped":
        return "would remove" if operation == "sweep_stale" else "would write"
    if outcome == "created":
        return "would create"
    if outcome == "updated":
        return "would update"
    return outcome


# Ownership classes whose write targets are refused outright: a manifest
# entry pointing at a vendor-managed or append-only-record path is a defect,
# not an operation the operator can authorize.
_REFUSED_OWNERSHIP_CLASSES: frozenset[str] = frozenset({"vendor-reserved", "immutable"})


@dataclass(frozen=True)
class AuthorizationRequest:
    """One change to a file of the user's that waits for a yes.

    An :data:`AuthorizeFn` gets it before the install replaces something in the
    file. When it returns False, the write is skipped and the file stays as it
    is.

    Attributes:
        harness: The harness.
        path: The file.
        operation: The operation's kind.
        ownership_class: Whose file it is.
        diff: The change as a unified diff, for the user to read.
    """

    harness: str
    path: str
    operation: str
    ownership_class: str
    diff: str


# An operator-supplied authorization gate. Returns ``True`` to proceed with
# the backed-up overwrite, ``False`` to skip it. ``None`` (no callback) is the
# non-interactive default: proceed with a backup, never silently lose operator
# content without one.
AuthorizeFn = Callable[[AuthorizationRequest], bool]


@dataclass(frozen=True)
class MaterializationResult:
    """What an install, uninstall or rollback did at one path."""

    #: What happened, such as ``created``, ``updated`` or ``error``.
    outcome: MaterializationOutcome
    #: The operation's kind (see :func:`operation_label`).
    operation: str
    #: The file or folder.
    path: str
    #: One line about it, for the user.
    message: str
    #: The file or folder it was written from.
    source: str | None = None
    #: The copy taken before the change.
    backup_path: str | None = None
    #: More facts by name, such as ``diff`` or ``fix``.
    detail: dict[str, str] = field(default_factory=dict)
    #: Entries Apothem added to this structured operator config, recorded in
    #: the install ledger so uninstall removes exactly those. ``None`` for a
    #: non-structured target. Internal bookkeeping: not part of ``to_dict``.
    owned: tuple[OwnedEntry, ...] | None = None

    @property
    def changed(self) -> bool:
        """Return True when this result represents an on-disk mutation."""
        return self.outcome in {"created", "updated"}

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable representation.

        Returns:
            The four required fields, then ``source``, ``backup_path`` and ``detail``
            when they hold something.
        """
        payload: dict[str, object] = {
            "outcome": self.outcome,
            "operation": self.operation,
            "path": self.path,
            "message": self.message,
        }
        if self.source is not None:
            payload["source"] = self.source
        if self.backup_path is not None:
            payload["backup_path"] = self.backup_path
        if self.detail:
            payload["detail"] = dict(self.detail)
        return payload


@dataclass(frozen=True)
class MaterializationRun:
    """What one pass over a harness did.

    Attributes:
        harness: The harness.
        dry_run: Whether it was a preview.
        results: The results, in order.
    """

    harness: str
    dry_run: bool
    results: tuple[MaterializationResult, ...]

    @property
    def changed(self) -> bool:
        """Return True when any result wrote, replaced, or removed content.

        A dry run writes nothing, so it is never ``changed`` — even though its
        per-result outcomes now carry the *prospective* ``created`` / ``updated``
        classification a real install would produce. The would-this-change
        signal lives on each result; this run-level flag reflects only actual
        on-disk mutation.
        """
        if self.dry_run:
            return False
        return any(result.changed for result in self.results)

    @property
    def files_written(self) -> list[str]:
        """Return paths with created or updated outcomes (empty for a dry run)."""
        if self.dry_run:
            return []
        return [result.path for result in self.results if result.changed]

    @property
    def warnings(self) -> list[MaterializationResult]:
        """Return warning outcomes."""
        return [result for result in self.results if result.outcome == "warning"]

    @property
    def errors(self) -> list[MaterializationResult]:
        """Return error outcomes."""
        return [result for result in self.results if result.outcome == "error"]

    @property
    def counts(self) -> dict[str, int]:
        """Return deterministic per-outcome counts."""
        return {
            outcome: sum(1 for result in self.results if result.outcome == outcome)
            for outcome in _OUTCOMES
        }

    def extend(self, results: list[MaterializationResult]) -> MaterializationRun:
        """Return a copy with additional results appended."""
        return MaterializationRun(
            harness=self.harness,
            dry_run=self.dry_run,
            results=(*self.results, *results),
        )

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable representation."""
        return {
            "harness": self.harness,
            "dry_run": self.dry_run,
            "changed": self.changed,
            "files_written": self.files_written,
            "counts": self.counts,
            "results": [result.to_dict() for result in self.results],
        }


class MaterializationError(ValueError):
    """Raised when validation or a failed write stops a pass."""

    def __init__(self, message: str, run: MaterializationRun) -> None:
        """Keep what the pass did next to the message.

        Pre-conditions: ``run`` is the :class:`MaterializationRun` assembled up
        to the point the pass stopped. When validation rejected it, no file has
        been written. When a write failed, the install undoes what it wrote and
        then leaves in ``run`` only the writes still on disk.
        Post-conditions: ``message`` reaches ``ValueError`` for the traceback,
        and ``run`` stays reachable so a caller can report exactly which
        planned writes were abandoned instead of only that something failed.

        Args:
            message: The error's text.
            run: The results up to the point the pass stopped. When validation refused
                the plan, no file was written. When a write failed, the install undid
                what it wrote, and *run* lists as made only the writes still on disk.
        """
        super().__init__(message)
        self.run = run


def resolve_source(source: str) -> Path:
    """Return the path on disk of a manifest source.

    Args:
        source: The source, below the package folder.

    Returns:
        The path, which is not checked to exist.
    """
    from apothem.harnesses._shared import install_driver

    return install_driver.APOTHEM_SRC / source.rstrip("/")


def _path_text(path: Path) -> str:
    """Return a stable display path for result payloads."""
    return str(path)


#: ``detail`` key naming why an uninstall kept a target (see
#: :func:`install_driver_written.remove_written` and
#: :func:`install_driver_blocks.another_block_warning`).
KEPT_REASON = "kept_reason"


def _result(
    outcome: MaterializationOutcome,
    operation: str,
    path: Path,
    message: str,
    *,
    source: Path | None = None,
    backup_path: Path | None = None,
    detail: dict[str, str] | None = None,
) -> MaterializationResult:
    """Build one materialization result with normalized path strings."""
    return MaterializationResult(
        outcome=outcome,
        operation=operation,
        path=_path_text(path),
        message=message,
        source=_path_text(source) if source is not None else None,
        backup_path=_path_text(backup_path) if backup_path is not None else None,
        detail=dict(detail or {}),
    )


def _handle_rm_error(
    func: Callable[..., Any], path: str, exc_info: object
) -> None:  # pragma: no cover
    """Best-effort error handler for ``shutil.rmtree`` — ignore stale handles."""
    return


#: The operation of a row about a path the install removed. It is not
#: ``restore_backup``, so a shared folder that came back still counts as made by
#: Apothem, and the last install that uses it removes it (see
#: :func:`~.install_driver_keys.made_keys`).
RESTORE_REMOVED: Final[str] = "restore_removed"

#: The operation of a row that put the version an install wrote back at a shared
#: path. It counts as made by Apothem for the same reason.
RESTORE_SHARED: Final[str] = "restore_shared"

#: The backup timestamp an operation pinned with :func:`backup_session`.
_SESSION_SLUG: ContextVar[str | None] = ContextVar(
    "apothem_backup_session_slug", default=None
)


def _now_slug() -> str:
    """Return the current UTC time as a backup-directory timestamp slug."""
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _timestamp_slug() -> str:
    """Return the UTC timestamp slug used for backup directories.

    Inside :func:`backup_session` every call returns the slug the session
    pinned, so one operation writes one backup set however long it runs.
    """
    pinned = _SESSION_SLUG.get()
    return pinned if pinned is not None else _now_slug()


@contextmanager
def backup_session() -> Iterator[str]:
    """Pin one backup timestamp for the install, uninstall or rollback inside.

    Retention keeps the newest backup sets per harness, one set per
    timestamp. Without a pinned slug, an operation that runs longer than a
    second writes a set per second, and on a slow disk the retention pass at
    its end could delete that operation's own earliest backups. A nested
    session keeps the outer session's slug. Also usable as a decorator.

    Returns:
        A context manager that yields the timestamp in use.
    """
    pinned = _SESSION_SLUG.get()
    if pinned is not None:
        yield pinned
        return
    token = _SESSION_SLUG.set(_now_slug())
    try:
        yield _SESSION_SLUG.get() or ""
    finally:
        _SESSION_SLUG.reset(token)


#: What the running install pass has written, see :func:`recording_writes`.
_PASS_WRITES: ContextVar[list[MaterializationResult] | None] = ContextVar(
    "apothem_pass_writes", default=None
)


@contextmanager
def recording_writes() -> Iterator[list[MaterializationResult]]:
    """Collect every write made inside, as it happens.

    A step returns its results only when it ends. When it raises partway, or
    returns an error for a folder it had already emptied, this list is what
    shows the writes to undo.

    Returns:
        A context manager that yields the list, oldest write first.
    """
    writes: list[MaterializationResult] = []
    token = _PASS_WRITES.set(writes)
    try:
        yield writes
    finally:
        _PASS_WRITES.reset(token)


def note_write(target: Path, *, backup: Path | None = None) -> None:
    """Note a change for :func:`recording_writes`, when one is active.

    With *backup*, *target* existed and *backup* holds a full copy of it.
    Without, *target* was absent and the caller creates it.

    Args:
        target: The path that changes.
        backup: A full copy of what was there, or None when *target* was absent and the
            caller creates it.
    """
    writes = _PASS_WRITES.get()
    if writes is not None:
        outcome: MaterializationOutcome = "created" if backup is None else "updated"
        writes.append(
            _result(outcome, "install_write", target, "wrote", backup_path=backup)
        )


def _is_excluded_path(path: Path, exclude: list[str]) -> bool:
    """Return True when *path* is excluded by manifest basename globs."""
    return any(fnmatch.fnmatch(path.name, pattern) for pattern in exclude)


def skills_sharing_command_target(
    entry: InstallEntry, rules: HarnessRules
) -> frozenset[str]:
    """Return the skills that a ``command_skills`` entry must leave in place.

    A command turned into a skill goes to ``<target>/<name>/SKILL.md``. When the
    harness also installs ``skills/`` there, a skill with the command's name
    would be written twice. The skill wins, as in Claude Code when both share a
    name
    (https://code.claude.com/docs/en/skills.md#resolve-skills-that-share-a-name,
    retrieved 2026-10-03). The plugin ships both and so loads the skill, and the
    command-line install then carries the same text. A skill the manifest
    filters out does not hide its command.

    Args:
        entry: The manifest entry to apply.
        rules: The harness's part of the manifest.

    Returns:
        The names; empty for an entry of another mode or when no name is shared.
    """
    if entry.mode != "command_skills":
        return frozenset()
    target = entry.target.rstrip("/")
    names: set[str] = set()
    for other in rules.install:
        if other.source.rstrip("/") != "skills" or other.target.rstrip("/") != target:
            continue
        skills_dir = resolve_source(other.source)
        if not skills_dir.is_dir():
            continue
        filtered = set(rules.per_directory_filters.get(skills_dir.name, []))
        names.update(
            child.name
            for child in skills_dir.iterdir()
            if (child / "SKILL.md").is_file()
            and child.name not in filtered
            and not _is_excluded_path(child, rules.exclude)
        )
    return frozenset(names)


def names_left_out(
    entry: InstallEntry, rules: HarnessRules, harness_name: str
) -> frozenset[str]:
    """Return the command or skill names *entry* does not write for *harness_name*.

    Two kinds: a command whose name a skill in the same folder takes (see
    :func:`skills_sharing_command_target`), and a name the harness uses for
    one of its own commands or skills (see
    :func:`apothem.lib.harness_builtin_names.reserved_names`), so the
    harness's own feature stays reachable under its name.
    """
    return skills_sharing_command_target(entry, rules) | reserved_names(
        harness_name, entry
    )


def entry_exclude(
    entry: InstallEntry, rules: HarnessRules, harness_name: str
) -> list[str]:
    """Return the basename globs a copy of *entry*'s source leaves out.

    The manifest's ``exclude`` globs, plus each name *harness_name* uses for
    its own commands or skills when *entry* writes skill folders. A name is
    added as a pattern that matches only itself (see :func:`literal_glob`):
    the Gemini CLI built-in ``?``, taken as a glob, would leave out every
    one-character name.
    """
    return [
        *rules.exclude,
        *(literal_glob(name) for name in sorted(reserved_names(harness_name, entry))),
    ]


def literal_glob(name: str) -> str:
    """Return an :mod:`fnmatch` pattern that matches *name* and nothing else.

    Each pattern character (``*``, ``?``, ``[``) is put in a one-character
    class, the escape :mod:`fnmatch` documents for a literal match.
    """
    return "".join(f"[{char}]" if char in "*?[" else char for char in name)


# Sentinel marking a key that the Apothem-removal recursion has emptied out
# (every value it carried was an Apothem contribution). The caller drops the
# key entirely rather than leaving an empty container behind. Distinct object
# identity so it can never collide with a legitimate operator value.
_REMOVE_KEY: Final[object] = object()


def _with_detail(
    result: MaterializationResult, extra: dict[str, str]
) -> MaterializationResult:
    """Return *result* with *extra* keys merged into its detail mapping."""
    if not extra:
        return result
    merged = dict(result.detail)
    merged.update(extra)
    return replace(result, detail=merged)
