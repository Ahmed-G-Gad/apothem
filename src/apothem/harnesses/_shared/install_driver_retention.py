"""Retention: bound the install ledger and the backup sets it references.

Every install, uninstall and rollback appends a ledger record and may write a
timestamped backup set under ``BACKUP_ROOT/<timestamp>/<harness>/``. After each
of them :func:`apply_retention` keeps the newest :data:`BACKUP_KEEP`; ``apothem
backups prune`` runs the same pass on demand through :func:`prune_history`,
with its own bound and an optional dry run. The uninstall's warnings for what
no ledger record covers are built here too: a record the ledger could not
take, and a managed block in a file no install record lists.
"""

from __future__ import annotations

import contextlib
import os
import shutil
from collections.abc import Collection
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from apothem.lib import home_write_guard, install_ledger
from apothem.lib.error_text import error_text
from apothem.lib.harness_materializer import extract_managed_block, whole_blocks
from apothem.lib.install_ledger import LedgerRecord, LedgerTarget
from apothem.lib.next_command import ANY_UNINSTALL, ANY_UPDATE
from apothem.lib.propagation import USER_LEVEL_PREFIXES, user_home

from .install_driver_blockfiles import BOLT_ON_ANCHORS as BOLT_ON_ANCHORS
from .install_driver_blocks import (
    another_block_at,
    another_block_report,
    endless_block_warning,
    markers_left,
    whole_block_left,
)
from .install_driver_blocktext import unlisted_block_report
from .install_driver_pathsafety import _is_lexically_within
from .install_driver_types import (
    MaterializationResult,
    _handle_rm_error,
    _path_text,
    _result,
)

#: How many install records per install root, and backup sets per harness,
#: retention keeps. Older ones are deleted after each install, uninstall and
#: rollback; anything a kept record still references is never deleted.
BACKUP_KEEP: Final[int] = 10

#: Paths, relative to a harness's backup set, that releases 1.0.1 to 1.5.0
#: removed whole on every install and update and the current release no longer
#: sweeps: a backup set holding one may be the user's only copy of their files
#: (``~/.claude/commands``, ``~/.codex/rules``), so retention never deletes it,
#: and ``apothem backups prune`` neither. Each path is where those releases put
#: the backup, measured by running each release's install: relative to the
#: home, to ``~/.config`` for OpenCode, or to the project for Gemini CLI and
#: Kimi Code. Codex keyed its paths relative to the parent of ``CODEX_HOME``,
#: so a custom ``CODEX_HOME`` put them under its own folder name: the ``*``
#: entries match those (one folder deep, like ``.codex``). An entry is a
#: :meth:`pathlib.Path.glob` pattern. Current releases never back these paths
#: up.
RETIRED_SWEEPS: Final[dict[str, tuple[str, ...]]] = {
    "claude_code": tuple(
        f".claude/{name}"
        for name in (
            "src",
            "conformity",
            "schemas",
            "hooks",
            "config",
            "scripts",
            "tools",
            "lib",
            "templates",
            "docs",
            "tests",
            "packaging",
            "mcp",
            "examples",
            "assets",
            "site",
            "public",
            "commands",
            "statuslines/__init__.py",
            "rules/AGENTS.md",
            "skills/AGENTS.md",
            "agents/AGENTS.md",
            "statuslines/AGENTS.md",
            "output-styles/AGENTS.md",
        )
    ),
    "codex": (
        ".config/apothem/hooks",
        ".agents/skills/AGENTS.md",
        ".codex/rules",
        ".codex/commands",
        "*/rules",
        "*/commands",
    ),
    "gemini_cli": (
        "skills/AGENTS.md",
        ".gemini/apothem/templates",
        ".gemini/apothem/hooks",
        ".gemini/apothem/rules",
    ),
    "opencode": ("opencode/apothem/templates", "opencode/apothem/hooks"),
    "qwen_code": (
        ".qwen/skills/AGENTS.md",
        ".qwen/apothem/templates",
        ".qwen/apothem/hooks",
    ),
    "hermes": (
        ".hermes/cli-config.yaml",
        ".hermes/profile.yaml",
        ".hermes/apothem/templates",
        ".hermes/apothem/hooks",
        ".hermes/apothem/skills",
        ".hermes/apothem/agents",
    ),
    "open_claw": (
        ".open-claw/config.yaml",
        ".openclaw/apothem/templates",
        ".openclaw/apothem/hooks",
        ".openclaw/apothem/skills",
        ".openclaw/apothem/agents",
    ),
    # The old non-dotted folder whole: those releases also wrote "skills.1".
    "kimi_code": (".kimi-code/apothem",),
    # The Antigravity App's own data folder (MCP tokens, transcripts).
    "antigravity": (".gemini/antigravity",),
}


def _holds_retired_sweep(stamp: str, harness_name: str) -> bool:
    """Return True when the backup set *stamp* holds a path in RETIRED_SWEEPS."""
    from apothem.harnesses._shared import install_driver

    base = install_driver.BACKUP_ROOT / stamp / harness_name
    if not base.is_dir():
        return False
    return any(
        next(base.glob(rel), None) is not None
        for rel in RETIRED_SWEEPS.get(harness_name, ())
    )


@dataclass(frozen=True)
class RetentionReport:
    """What one pass over a harness's ledger and backups kept and removed.

    Backup sets are named by their folder, ``BACKUP_ROOT/<timestamp>/``.
    """

    #: The harness.
    harness: str
    #: How many of the newest installs and sets the pass keeps.
    keep: int
    #: Whether it was a preview, which removes nothing.
    dry_run: bool
    #: The newest sets.
    kept: tuple[str, ...]
    #: The sets it removed, or would remove in a preview.
    pruned: tuple[str, ...]
    #: Older sets that stay because a ledger record still refers to them.
    protected: tuple[str, ...]
    #: The *protected* sets kept because they hold a path in RETIRED_SWEEPS.
    retired: tuple[str, ...]
    #: The pruned sets that could not be removed whole.
    failed: tuple[str, ...]
    #: The ledger's records before the pass.
    records_before: int
    #: Its records after it.
    records_after: int

    @property
    def records_dropped(self) -> int:
        """How many ledger records the pass dropped (or would drop)."""
        return self.records_before - self.records_after


def list_backup_timestamps(harness_name: str | None = None) -> list[str]:
    """List the backup sets, oldest first.

    Each is a folder ``~/.apothem/backups/<timestamp>/`` made before an install
    pass changed anything. The names sort by time.

    Args:
        harness_name: List only sets with backups of this harness; None lists all.

    Returns:
        The timestamps; empty when there is no backup.
    """
    from apothem.harnesses._shared import install_driver

    if not install_driver.BACKUP_ROOT.is_dir():
        return []
    stamps: list[str] = []
    for ts_dir in sorted(install_driver.BACKUP_ROOT.iterdir()):
        if not ts_dir.is_dir():
            continue
        if harness_name is None or (ts_dir / harness_name).is_dir():
            stamps.append(ts_dir.name)
    return stamps


def _referenced_timestamps(records: list[LedgerRecord]) -> set[str]:
    """Return the backup-set timestamps the *records* still reference."""
    from apothem.harnesses._shared import install_driver

    backup_root = install_driver.BACKUP_ROOT.resolve()
    stamps: set[str] = set()
    for record in records:
        for target in (*record.targets, *(record.removed or ())):
            if not target.backup_ref:
                continue
            try:
                relative = Path(target.backup_ref).resolve().relative_to(backup_root)
            except ValueError:
                continue
            if relative.parts:
                stamps.add(relative.parts[0])
    return stamps


def unrecorded_warning(
    record: LedgerRecord, error: Exception, *, finished: bool
) -> MaterializationResult:
    """Warn about an uninstall that the ledger may not hold.

    The warning names the ledger and the backup sets the record refers to, since
    these may be deleted when no kept record refers to them.

    Args:
        record: The uninstall's record.
        error: Why it could not be written.
        finished: Whether the uninstall finished.

    Returns:
        The warning, whose path is the ledger file.
    """
    from apothem.harnesses._shared import install_driver

    ledger = install_ledger.ledger_path(record.harness)
    done = (
        "finished, but its record may not have been saved"
        if finished
        else "did not finish, and that could not be recorded"
    )
    message = f"{ledger}: the uninstall {done} ({error_text(error)})"
    sets = [
        str(install_driver.BACKUP_ROOT / stamp / record.harness)
        for stamp in sorted(_referenced_timestamps([record]))
    ]
    if sets:
        message += (
            f". Copy the backups it took ({', '.join(sets)}) if you need them: "
            "with no record, a later prune may delete them"
        )
    return _result("warning", "record_uninstall", ledger, message)


#: What follows the fix in the warning for a bolt-on anchor no install record
#: lists whose second block shows only once Apothem's is out (see
#: :func:`unlisted_block_warnings`). Once the marker lines it names are fixed,
#: the file holds Apothem's block alone, which the uninstall still leaves.
_UNLISTED_THEN = (
    "then delete Apothem's block by hand if you no longer want it: no install "
    "record lists the file, so the uninstall leaves it as it is"
)

#: The same for such a file that holds two or more whole blocks: the update,
#: then the uninstall again. The text names each whole block, not a BEGIN
#: marker of the operator's above Apothem's block and an END marker below it:
#: once Apothem's block was deleted by hand, those two would make one block,
#: and the next update would replace the lines between them. Once the update
#: has recorded the file, the uninstall run again names them first (see
#: :func:`install_driver_blocks.another_block_report`).
_UNLISTED_AGAIN = f"then run {ANY_UPDATE}, then {ANY_UNINSTALL} again"


def unlisted_block_warnings(
    root: Path, *, skip: Collection[str] = ()
) -> list[MaterializationResult]:
    """Warn about each known instruction file with a block no record lists.

    This is for an uninstall without an install record in place. Nothing shows
    which install wrote the block, so the file stays as it is, and the warning
    names it without stopping the uninstall. The text depends on what the file
    holds:

    (1) A block that lost its END marker gets the warning for that (see
    :func:`install_driver_blocks.endless_block_warning`), since no line shows
    where it ends.

    (2) A BEGIN marker outside code whose END marker reads as code, with another
    pair after it (rule 3), gets the warning that names each pair (see
    :func:`install_driver_blocks.unclear_block_warning`). Either pair may be
    Apothem's block.

    (3) Several whole blocks, or a second one that shows only once Apothem's is
    out, get the text that names each and how to fix the file (see
    :func:`install_driver_blocks.another_block_report`). Deleting the lines from
    the first BEGIN marker to the next END marker could take out a pair of the
    user's, or their text between two marker lines. With several whole blocks
    the text ends with the update and the uninstall again, not with deleting a
    block by hand (see :data:`_UNLISTED_AGAIN`).

    (4) One whole block gets a numbered step that deletes it by its lines,
    checked on the file first, or a text without numbered edits when the check
    fails (see :func:`install_driver_blocktext.unlisted_block_report`).

    The texts of (3) and (4) carry no ``detail``, so they change nothing else
    the uninstall does. A file that cannot be read is passed over.

    Args:
        root: The folder the harness is installed in.
        skip: Paths the uninstall has handled already.

    Returns:
        The warnings; empty when no such file holds a block.
    """
    warnings: list[MaterializationResult] = []
    for relative in BOLT_ON_ANCHORS:
        anchor = root / relative
        if _path_text(anchor) in skip:
            continue
        try:
            text = anchor.read_bytes().decode("utf-8", errors="replace")
        except OSError:
            continue
        if extract_managed_block(text) is None:
            continue
        found = whole_blocks(text)
        if not found:
            endless = endless_block_warning(anchor, "surgical_uninstall")
            if endless is not None:
                warnings.append(endless)
            continue
        if len(found) > 1:
            message = another_block_report(anchor, then=_UNLISTED_AGAIN)
        elif another_block_at(anchor):
            message = another_block_report(anchor, then=_UNLISTED_THEN)
        else:
            message = unlisted_block_report(anchor, text, found[0])
        warnings.append(_result("warning", "surgical_uninstall", anchor, message))
    return warnings


def _latest_installs(records: list[LedgerRecord]) -> list[LedgerRecord]:
    """Return the newest ``install`` record of each install root in *records*.

    These are the records ``apothem rollback`` reverses by default.
    """
    latest: dict[str, LedgerRecord] = {}
    for record in records:
        if record.kind == "install":
            latest[record.root] = record
    return list(latest.values())


def _block_left(entry: LedgerTarget) -> bool:
    """Return True when *entry* is a file that still holds Apothem's managed block.

    An update that could not take the block out of a file it no longer writes
    leaves the file to a later one. Once the installs that list the file are
    dropped, nothing else says the block is Apothem's.
    """
    return entry.mode == "sentinel_merge" and (
        whole_block_left(entry) or markers_left(entry)
    )


def _shared_and_replaced(entry: LedgerTarget) -> bool:
    """Return True when *entry* is a shared path in the home whose backup is there.

    An install that is reversed leaves such a path as it wrote it while another
    install uses it. What stood there before is then only in this backup, so it
    stays for the last of them to put back. Once the path is gone, nothing is
    left to put back.
    """
    return (
        entry.backup_ref is not None
        and any(
            _is_lexically_within(Path(entry.path), user_home() / prefix)
            for prefix in USER_LEVEL_PREFIXES
        )
        and os.path.lexists(entry.path)
        and os.path.lexists(entry.backup_ref)
    )


def prune_history(
    harness_name: str, *, keep: int = BACKUP_KEEP, dry_run: bool = False
) -> RetentionReport:
    """Trim a harness's ledger and backup sets to the newest ones.

    The ledger is compacted first (see :func:`install_ledger.compact_records`).
    Then the harness's older backup sets under ``BACKUP_ROOT/<timestamp>/`` are
    removed, and a timestamp folder that this leaves empty. A set stays while a
    kept ledger record, or the latest install record of any root, refers to it,
    so every kept install can still be rolled back.

    Args:
        harness_name: The harness.
        keep: How many of the newest to keep.
        dry_run: True to change nothing and report what a real pass would do.

    Returns:
        What was kept and what was removed, or would be.

    Raises:
        install_ledger.LedgerError: When the ledger is corrupted; nothing is
            changed.
        OSError: When the backup root cannot be listed.
    """
    from apothem.harnesses._shared import install_driver

    before = install_ledger.read_records(harness_name)
    kept_records = install_ledger.compact_records(
        harness_name,
        keep_installs=keep,
        dry_run=dry_run,
        still_there=_block_left,
        replaced=_shared_and_replaced,
    )
    referenced = _referenced_timestamps(kept_records) | _referenced_timestamps(
        _latest_installs(before)
    )
    stamps = list_backup_timestamps(harness_name)
    retired = {s for s in stamps if _holds_retired_sweep(s, harness_name)}
    referenced |= retired
    older = stamps[: max(0, len(stamps) - keep)]
    pruned = tuple(stamp for stamp in older if stamp not in referenced)
    failed: list[str] = []
    if not dry_run:
        if pruned:
            home_write_guard.refuse_real_home_write(
                install_driver.BACKUP_ROOT, operation="prune backup sets in", tree=True
            )
        for stamp in pruned:
            stamp_dir = install_driver.BACKUP_ROOT / stamp
            shutil.rmtree(stamp_dir / harness_name, onerror=_handle_rm_error)
            if (stamp_dir / harness_name).exists():
                failed.append(stamp)
            with contextlib.suppress(OSError):
                stamp_dir.rmdir()
    return RetentionReport(
        harness=harness_name,
        keep=keep,
        dry_run=dry_run,
        kept=tuple(stamp for stamp in stamps if stamp not in pruned),
        pruned=pruned,
        protected=tuple(stamp for stamp in older if stamp in referenced),
        retired=tuple(stamp for stamp in older if stamp in retired),
        failed=tuple(failed),
        records_before=len(before),
        records_after=len(kept_records),
    )


def apply_retention(harness_name: str, *, keep: int = BACKUP_KEEP) -> None:
    """Trim a harness's ledger and backup sets, without ever failing.

    It runs :func:`prune_history` after every install, uninstall and rollback,
    whose own result a failure here must not change.

    Args:
        harness_name: The harness.
        keep: How many of the newest to keep.
    """
    with contextlib.suppress(OSError, install_ledger.LedgerError):
        prune_history(harness_name, keep=keep)
