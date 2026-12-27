"""Remove a Hermes install from a ``~/.hermes`` folder Hermes never reads.

On native Windows with ``HERMES_HOME`` unset, Hermes reads only
``%LOCALAPPDATA%\\hermes``, so an install recorded in ``~/.hermes`` has no
effect. Once an install or update has written the folder Hermes reads, it copies
the memory, contexts and learning files of the old install there and removes that
install through the standard uninstall, which works from the install ledger.

``HERMES_HOME`` can be set only where Hermes starts, so its absence here does not
prove that Hermes never reads ``~/.hermes``. A home Hermes uses holds files of its
own (``.env``, ``auth.json``, ``SOUL.md``, ``state.db``, ``memories/``,
``sessions/``, ``logs/``; https://hermesagent.com/docs/user-guide/configuration).
So the install goes only when nothing but Apothem's own files is there (see
:func:`_signs_of_use`); otherwise all of it stays, with a warning.
Anywhere else ``~/.hermes`` can be a home the operator chose, and it is left alone.
"""

from __future__ import annotations

import os
from collections.abc import Sequence
from pathlib import Path

from apothem.harnesses._shared.install_driver import (
    MaterializationError,
    MaterializationResult,
)
from apothem.harnesses._shared.install_driver_datahome import (
    _data_home_for,
    holds_no_entry,
)
from apothem.harnesses._shared.install_driver_jsonmerge import (
    _leading_comment_block,
    _LossyRewriteError,
    _yaml_has_operator_comments,
)
from apothem.harnesses._shared.install_driver_ownership import remove_owned_text
from apothem.harnesses._shared.install_driver_pathsafety import (
    _is_link,
    _validate_target_path,
    _walk_without_links,
)
from apothem.harnesses._shared.install_driver_types import NOTICE, _result
from apothem.harnesses.hermes.materializer import materialize_at
from apothem.harnesses.hermes.uninstall import uninstall
from apothem.lib import home_write_guard, install_ledger
from apothem.lib.atomic_io import write_bytes_atomically
from apothem.lib.data_home import DataHome
from apothem.lib.error_text import error_text
from apothem.lib.hermes_home import HERMES_HOME_ENV, unread_hermes_home
from apothem.lib.tool_folder import same_folder

_HARNESS_NAME: str = "hermes"
_OPERATION: str = "retire_unread_home"


def _unfinished(old: Path, reason: str) -> MaterializationResult:
    """Return the warning for an install in *old* that is still there."""
    return _result(
        "warning",
        _OPERATION,
        old,
        f"The Apothem install in {old}, a folder Hermes does not read, was not "
        f"fully removed: {reason}. The next update tries again.",
    )


def _only_apothems(config: Path, target: install_ledger.LedgerTarget) -> bool:
    """Return True when *config* holds only what the install recorded in *target*.

    A record from before Apothem recorded its entries cannot show that, and
    neither can a file with comments of the operator's.
    """
    if target.owned is None:
        return False
    try:
        text = config.read_text(encoding="utf-8-sig")
        header = _leading_comment_block(materialize_at(config, {}))
        if _yaml_has_operator_comments(text, header):
            return False
        rest = remove_owned_text(
            config,
            text,
            owned=target.owned,
            created=target.created,
            harness_root=config.parent,
            managed_header=header,
        )
    except (_LossyRewriteError, UnicodeDecodeError):
        return False
    return not (rest or "").strip()


def _signs_of_use(
    old: Path, records: Sequence[install_ledger.LedgerRecord], data_home: Path
) -> list[Path]:
    """Return what in *old* the installs in *records* did not write.

    Anything there counts except the paths those installs recorded, the Apothem
    data folder, and a ``config.yaml`` that holds only Apothem's entries. A
    folder on the way to a recorded path is looked into; no link is followed.
    """

    def key(path: Path | str) -> str:
        return os.path.normcase(str(path))

    targets = {key(t.path): t for record in records for t in record.targets}
    on_the_way = {key(parent) for path in targets for parent in Path(path).parents}
    on_the_way |= {key(made) for record in records for made in record.created_dirs}
    apothems = {key(data_home), key(old / ".apothem")}
    found: list[Path] = []
    # Nothing to look at when the folder is gone; a broken link is an error.
    pending = [old] if old.exists() or _is_link(old) else []
    while pending:
        for path in sorted(pending.pop().iterdir()):
            name = key(path)
            if name in apothems:
                continue
            if name in targets:
                if path.name == "config.yaml" and not _only_apothems(
                    path, targets[name]
                ):
                    found.append(path)
            elif name in on_the_way and path.is_dir() and not _is_link(path):
                pending.append(path)
            else:
                found.append(path)
    return found


def _in_use(old: Path, signs: list[Path]) -> MaterializationResult:
    """Return the warning for an install kept because Hermes may read *old*."""
    named = ", ".join(path.relative_to(old).as_posix() for path in signs[:5])
    if len(signs) > 5:
        named += f" and {len(signs) - 5} more"
    return _result(
        "warning",
        _OPERATION,
        old,
        f"The Apothem install in {old} stays: that folder also holds {named}, so "
        f"Hermes may use it through {HERMES_HOME_ENV}, which is not set here. If "
        f"Hermes uses it, set {HERMES_HOME_ENV} to {old} where you run Apothem "
        "too, then run the update again. If it does not, move those files out of "
        "the folder and run the update again, which then removes the install.",
    )


def _plans_line(data_home: Path) -> str:
    """Return the sentence for plans in *data_home*, ``""`` when there are none.

    An earlier release could leave an empty ``plans`` folder there.
    """
    plans = DataHome.from_root(data_home).plans
    if _is_link(plans) or not plans.is_dir() or not _walk_without_links(plans).files:
        return ""
    return (
        f" The plans in {plans} are not moved: plans live in a project, so copy "
        "the ones you want to that project's .apothem/plans folder."
    )


def _pending_copies(
    old_home: Path, new_home: Path
) -> tuple[list[tuple[Path, bytes]], list[str]]:
    """Return the store files to write under *new_home*, and what prevents it.

    Each file in the memory, contexts and learning folders of *old_home* keeps
    its relative path. A file *new_home* already holds is never replaced, unless
    it has no entry in it yet; one with other content is a problem, and so is a
    link or a file that cannot be read.
    """
    copies: list[tuple[Path, bytes]] = []
    problems: list[str] = []
    stores = DataHome.from_root(old_home)
    for store in (stores.memory, stores.contexts, stores.learning):
        if _is_link(store):
            problems.append(f"{store} is a link, which is not followed")
            continue
        if not store.is_dir():
            continue
        walk = _walk_without_links(store)
        problems.extend(
            f"{path} is a link, which is not followed" for path in walk.links
        )
        problems.extend(f"{path} could not be read" for path in walk.unreadable)
        for source in walk.files:
            target = new_home / source.relative_to(old_home)
            refused = _validate_target_path(
                target,
                allowed_root=new_home.parent,
                operation=_OPERATION,
                mutating=False,  # the write itself is guarded
            )
            if refused is not None:
                problems.append(refused.message)
                continue
            try:
                data = source.read_bytes()
                current = target.read_bytes() if target.exists() else None
            except OSError as exc:
                problems.append(f"{source} could not be copied ({error_text(exc)})")
                continue
            if current is None or (holds_no_entry(current) and current != data):
                copies.append((target, data))
            elif current != data and not holds_no_entry(data):
                problems.append(
                    f"{source} and {target} differ; merge them into the second "
                    "one, then delete the first"
                )
    return copies, problems


def retire_unread_install(
    root: Path, *, dry_run: bool = False
) -> list[MaterializationResult]:
    """Remove the install recorded in a ``~/.hermes`` that Hermes never reads.

    Its memory, contexts and learning files are first copied into the data
    folder of the new install. When a check finds one that cannot be copied,
    nothing is copied or removed. When a write fails, nothing is removed, and
    the files already copied stay in the new folder, where the next try finds
    them equal. An install in a folder Hermes may use stays whole, with a
    warning (see :func:`_signs_of_use`).

    A removal that does not finish gives a warning and stays recorded. It never
    undoes the new install, and the next update tries it again.

    Args:
        root: The folder of the new install.
        dry_run: True for a preview, which returns only the line.

    Returns:
        The results of the uninstall, then a line for the user. Empty when there is no
        such folder, when it is *root*, or when the ledger shows no install in place
        there.

    Raises:
        RealHomeWriteError: When a test would write into the real home.
    """
    old = unread_hermes_home(Path.home())
    if old is None or same_folder(old, root):
        return []
    try:
        records = install_ledger.active_install_records(_HARNESS_NAME, root=old)
        current = install_ledger.current_install_record(_HARNESS_NAME, root=root)
    except (OSError, install_ledger.LedgerError):
        return []  # the install into root reports a ledger it cannot read
    if not records:
        return []
    try:
        old_data = _data_home_for(records[-1], root=old)
        signs = _signs_of_use(old, records, old_data)
        if signs:
            return [_in_use(old, signs)]
        new_home = _data_home_for(current, root=root)
        copies, problems = _pending_copies(old_data, new_home)
        plans = _plans_line(old_data)
    except (OSError, RuntimeError) as exc:  # RuntimeError: a link loop
        copies, problems, plans = [], [error_text(exc)], ""
    if problems and dry_run:
        line = f"The Apothem install in {old} would stay: {'; '.join(problems)}."
        return [_result("warning", _OPERATION, old, line)]
    if problems:
        return [_unfinished(old, "; ".join(problems))]
    if dry_run:
        line = f"Would remove the Apothem install in {old}: Hermes does not read it."
        if copies:
            line += (
                f" Its memory, contexts and learning files would move to {new_home}."
            )
        line += plans
        return [_result("skipped", _OPERATION, old, line, detail={NOTICE: line})]
    try:
        for target, data in copies:
            write_bytes_atomically(target, data)
        results = list(uninstall(old / "config.yaml").results)
        finished = install_ledger.last_uninstall_finished(_HARNESS_NAME, root=old)
    except home_write_guard.RealHomeWriteError:
        raise  # a refusal during a test, not a failed removal
    except (
        MaterializationError,
        OSError,
        RuntimeError,  # a link loop
        install_ledger.LedgerError,
    ) as exc:
        return [_unfinished(old, error_text(exc))]
    errors = [result.message for result in results if result.outcome == "error"]
    kept = [result for result in results if result.outcome != "error"]
    if errors or not finished:
        reason = "; ".join(errors) or "some files are still in place"
        return [*kept, _unfinished(old, reason)]
    line = f"Removed the Apothem install in {old}: Hermes does not read it."
    if copies:
        line += f" Its memory, contexts and learning files are now in {new_home}."
    line += plans
    backups = any(result.backup_path for result in results)
    if backups:
        line += " Every file it changed was backed up first."
    return [*kept, _result("unchanged", _OPERATION, old, line, detail={NOTICE: line})]
