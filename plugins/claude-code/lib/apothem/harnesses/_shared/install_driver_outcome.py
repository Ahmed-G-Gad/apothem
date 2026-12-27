"""What an uninstall pass left behind, whether it finished, and its ledger record.

After the removals, :func:`left_behind` names each path the pass kept (files
of the operator's, links, a BEGIN marker left alone), or
:func:`left_before_a_stop` what a pass that stopped kept,
:func:`left_unfinished` tells whether what stays leaves the uninstall
unfinished, and :func:`record_uninstall` appends the record that says which:
``uninstall`` or ``uninstall-incomplete``. A finished uninstall also ends the
harness's install under each other spelling of the same folder
(:func:`end_other_spellings`). An uninstall that a refusal of the real-home
guard stops is recorded unfinished only when it had already changed a file
(:func:`record_before_refusal`).
"""

from __future__ import annotations

import contextlib
from collections.abc import Callable, Iterable
from pathlib import Path

from apothem.lib import home_write_guard, install_ledger
from apothem.lib.error_text import error_text
from apothem.lib.install_ledger import LedgerRecord

from .install_driver_blocks import ANOTHER_BLOCK, UNCLEAR_BLOCK, stray_begin_warnings
from .install_driver_digests import backup_ledger_targets
from .install_driver_pathsafety import _is_link
from .install_driver_retention import unrecorded_warning
from .install_driver_sweep import _link_kept as link_kept
from .install_driver_sweep import kept_link_warnings, links_left_in
from .install_driver_types import (
    KEPT_REASON,
    MaterializationResult,
    _path_text,
    _result,
)
from .install_driver_written import UNPROVEN_REASONS, kept_file_warnings

#: Kept reasons that leave the uninstall unfinished: the ones ``apothem
#: update`` settles (:data:`install_driver_written.UNPROVEN_REASONS`), a file
#: that holds another block between Apothem's markers (``another-block``), and
#: a file whose marker pairs no rule can place (``unclear-block``), one of which
#: may be Apothem's block. The operator fixes those two by hand before a second
#: uninstall.
UNFINISHED_REASONS: frozenset[str] = UNPROVEN_REASONS | {ANOTHER_BLOCK, UNCLEAR_BLOCK}


def links_named(results: Iterable[MaterializationResult]) -> set[str]:
    """Return the links that *results* name in their messages.

    An escape refusal (``target escapes the folders Apothem may write to``)
    records its link in ``detail["symlink"]`` without naming it in the
    message; that link still gets its own warning that it was left in place.
    """
    return {
        link
        for result in results
        if (link := result.detail.get("symlink")) and link in result.message
    }


def left_behind(
    results: list[MaterializationResult],
    active: list[LedgerRecord],
    *,
    floor: Path,
    prior: tuple[MaterializationResult, ...] = (),
) -> list[MaterializationResult]:
    """Warn about each path that an uninstall kept: links and the user's files.

    A file the uninstall changed that still holds a BEGIN marker without END is
    named too (see :func:`stray_begin_warnings`).

    Args:
        results: What the pass did.
        active: The install's records, for the files and folders they list.
        floor: The folder above which no link is looked for.
        prior: What the caller removed before the pass. A link one of these names in its
            message is not named again (see :func:`links_named`).

    Returns:
        The warnings, those for kept links and files first.
    """
    kept = [*kept_link_warnings(results), *kept_file_warnings(results)]
    created = {Path(path) for install in active for path in install.created_dirs}
    named = links_named((*prior, *results))
    kept += [
        warning
        for warning in links_left_in(created, known=kept)
        if warning.path not in named
    ]
    recorded = (target.path for install in active for target in install.targets)
    return [
        *kept,
        *links_on_the_way(recorded, floor, known=[*prior, *results, *kept]),
        *stray_begin_warnings([*prior, *results]),
    ]


def left_before_a_stop(
    results: list[MaterializationResult],
    *,
    prior: tuple[MaterializationResult, ...] = (),
) -> list[MaterializationResult]:
    """Warn about what a pass that stopped had kept.

    These are the files and links its removals left in place, and each changed
    file that still holds a BEGIN marker without END (see
    :func:`stray_begin_warnings`). Unlike :func:`left_behind`, it does not look
    for links on the way to what the install recorded. A check that cannot read
    a path adds nothing, so the error that stopped the pass is still the one
    raised.

    Args:
        results: What the pass did.
        prior: What the caller removed before it.

    Returns:
        The warnings; empty when the pass kept nothing.
    """
    kept = kept_file_warnings(results)
    with contextlib.suppress(OSError):
        kept += kept_link_warnings(results)
    with contextlib.suppress(OSError):
        kept += stray_begin_warnings([*prior, *results])
    return kept


def links_on_the_way(
    paths: Iterable[str],
    floor: Path,
    *,
    known: list[MaterializationResult],
) -> list[MaterializationResult]:
    """Warn about each link on the way to a recorded path.

    An uninstall leaves a link and what it points to in place. When nothing of
    Apothem's is left behind it, nothing else would name it.

    Args:
        paths: The recorded paths.
        floor: The folder to stop at, going up.
        known: Results whose links are not named again (see :func:`links_named`).

    Returns:
        The warnings, one per link not named before.
    """
    seen = {result.path for result in known} | links_named(known)
    notes = []
    for text in paths:
        for ancestor in Path(text).parents:
            if ancestor == floor or floor not in ancestor.parents:
                break
            if _path_text(ancestor) not in seen and _is_link(ancestor):
                seen.add(_path_text(ancestor))
                notes.append(link_kept(ancestor))
    return notes


def left_unfinished(results: list[MaterializationResult]) -> bool:
    """Return True when Apothem's files stay where the uninstall could not finish.

    A removal failed, Apothem's files stay behind a link, files stay because
    this release cannot show whether they are Apothem's (an earlier release
    recorded them without digests, or no install record is left; ``apothem
    update`` records them, then a second uninstall finishes), or a file holds
    another block between Apothem's markers or marker pairs no rule can place
    (fixed by hand, then a second uninstall finishes). See
    :data:`UNFINISHED_REASONS`.
    """
    return any(
        result.outcome == "error"
        or result.detail.get("blocked")
        or result.detail.get(KEPT_REASON) in UNFINISHED_REASONS
        for result in results
    )


def last_uninstall_finished(harness_name: str, root: Path) -> bool:
    """Tell whether a root's latest ledger record is a finished uninstall.

    Unfinished uninstalls after it, and a failed install's own rollback, are
    passed over (see :func:`install_ledger.last_uninstall_finished`), so the
    next run works the same way. Only after such a record, with no install in
    place, does what stays never stop the uninstall (``kept_reason``
    ``no-active-install``). After any other history, such as a rollback,
    unfinished uninstalls only or none, it stays unfinished. See
    :func:`install_driver_written.remove_written`.

    Args:
        harness_name: The adapter's folder name.
        root: The folder.

    Returns:
        False also when the ledger cannot be read.
    """
    try:
        return install_ledger.last_uninstall_finished(harness_name, root=root)
    except (OSError, install_ledger.LedgerError):
        return False


def _latest_record(harness_name: str, root: Path | str) -> LedgerRecord | None:
    """Return *root*'s latest ledger record (``None`` also when it cannot be read)."""
    try:
        return install_ledger.latest_record(harness_name, root=root, kind=None)
    except (OSError, install_ledger.LedgerError):
        return None


def _is_latest(entry: LedgerRecord) -> bool:
    """Return True when *entry* is the latest record at its root (by id, time, kind)."""
    latest = _latest_record(entry.harness, entry.root)
    key = (entry.install_id, entry.timestamp, entry.kind)
    return (
        latest is not None and (latest.install_id, latest.timestamp, latest.kind) == key
    )


def record_uninstall(
    harness_name: str,
    root: Path,
    record: LedgerRecord | None,
    results: list[MaterializationResult],
    *,
    finished: bool,
    own: list[LedgerRecord],
    same: Iterable[str] = (),
) -> list[MaterializationResult]:
    """Append the record of an uninstall.

    It references every backup the pass took.

    A finished uninstall ends the install. A failure to write its record raises,
    so that the caller can record the uninstall as unfinished instead. The
    exception is a root whose latest record is a finished uninstall all the
    same, either this one, left in after the error, or an earlier pass's: it
    stands, with a warning.

    An unfinished one keeps the install active for a second run. It is written
    even when the pass raised, unless the root's latest record is this pass's
    own; an earlier pass's finished uninstall does not count. A failure to write
    it gives a warning that names the ledger, so that it does not hide the
    pass's own error.

    The caller trims the ledger.

    Args:
        harness_name: The adapter's folder name.
        root: The folder.
        record: The install's record, whose id the new one takes, or None.
        results: What the pass did.
        finished: True for ``uninstall``, False for ``uninstall-incomplete``.
        own: This pass's records. The new one is added before it is appended to the
            ledger, because an append interrupted after the record landed returns
            nothing.
        same: The harness's other spellings of the folder. A finished uninstall that
            stands ends the install in place under each (see
            :func:`end_other_spellings`), since this pass removed its files.

    Returns:
        The warnings to report; empty when the record was written, or when this pass had
        already recorded the root.

    Raises:
        RealHomeWriteError: When a test would write the ledger in the real home.
        OSError: When a finished uninstall cannot be recorded.
        apothem.lib.install_ledger.LedgerError: When a finished uninstall cannot be
            recorded.
    """
    if not finished and own and _is_latest(own[-1]):
        return []
    entry = LedgerRecord.create(
        harness=harness_name,
        root=root,
        kind="uninstall" if finished else "uninstall-incomplete",
        targets=backup_ledger_targets(results),
        install_id=record.install_id if record is not None else None,
    )
    own.append(entry)
    warnings: list[MaterializationResult] = []
    try:
        install_ledger.append_record(entry)
    except home_write_guard.RealHomeWriteError:
        raise
    except (OSError, install_ledger.LedgerError) as exc:
        latest = _latest_record(harness_name, root)
        if finished and (latest is None or latest.kind != "uninstall"):
            raise
        warnings.append(unrecorded_warning(entry, exc, finished=finished))
    if finished:
        warnings += end_other_spellings(harness_name, same)
    return warnings


def end_other_spellings(
    harness_name: str, same: Iterable[str]
) -> list[MaterializationResult]:
    """End the install in place under each other spelling of a folder.

    The finished uninstall removed what their records list, so none of them
    holds the shared folders afterwards. It stands when one cannot be recorded:
    that one gives a warning that names the ledger and the spelling whose
    install stays active. A refusal of the real-home guard (see
    :mod:`apothem.lib.home_write_guard`) is raised as it is.

    Args:
        harness_name: The adapter's folder name.
        same: The other spellings, as recorded.

    Returns:
        One warning per spelling that could not be ended.

    Raises:
        RealHomeWriteError: When a test would write the ledger in the real home.
    """
    warnings: list[MaterializationResult] = []
    for other in same:
        try:
            current = install_ledger.current_install_record(harness_name, root=other)
            if current is None:
                continue
            install_ledger.append_record(
                LedgerRecord.create(
                    harness=harness_name,
                    root=other,
                    kind="uninstall",
                    targets=(),
                    install_id=current.install_id,
                )
            )
        except home_write_guard.RealHomeWriteError:
            raise  # a refusal during a test is never a warning
        except Exception as exc:  # the finished uninstall stands either way
            ledger = install_ledger.ledger_path(harness_name)
            message = (
                f"{ledger}: the uninstall removed what the install under {other} "
                f"wrote, but could not record that install's end ({error_text(exc)}). Status "
                "and verify still count it, and it keeps the shared folders, "
                f"until an uninstall runs for {other}"
            )
            warnings.append(_result("warning", "record_uninstall", ledger, message))
    return warnings


def record_before_refusal(
    record_pass: Callable[..., list[MaterializationResult]],
    record: LedgerRecord | None,
    done: list[MaterializationResult],
) -> None:
    """Record an unfinished uninstall before a refusal is raised.

    It is called while the real-home guard's refusal is on its way. A refusal
    before any removal records nothing. A second refusal, or any error in
    writing the record, is dropped, so that the first one goes on.

    Args:
        record_pass: The uninstall's :func:`record_uninstall`, with its harness and root
            filled in.
        record: The install's record, or None.
        done: What the uninstall did so far. The record is written only when this
            changed or backed up a file.
    """
    if any(result.changed or result.backup_path is not None for result in done):
        with contextlib.suppress(OSError, install_ledger.LedgerError):
            record_pass(record, done, finished=False)
