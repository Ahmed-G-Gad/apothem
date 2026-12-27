"""What a managed-block file shows, and the warnings for the markers left in one.

A managed-block file (``sentinel_merge``) holds the operator's text beside
Apothem's block, which runs from a BEGIN marker to the next END marker. This
module reads such a file as install evidence (a whole block counts; a BEGIN
marker without its END counts only while the install may be open) and builds
the warnings an uninstall gives when it leaves a file because of its markers:
a block that lost its END marker, another whole block that is not a copy of
Apothem's own, a marker pair no rule can place, and a BEGIN marker of the
operator's left alone once Apothem's block is out. Each of those warnings
carries :data:`MARKER_LEFT`; the second and third leave the uninstall
unfinished. It also finds the files whose markers verify reports
(:func:`stray_begin_files`): a BEGIN marker that starts no whole block, which
install and update keep as they are; two or more whole blocks
(:func:`whole_blocks_at`), which install and update leave as they are; and
marker pairs no rule can place (:func:`unclear_pairs_at`), which install and
update leave as they are while an install record lists the file; with no
record, only when rule 3 fired (a BEGIN marker outside code whose END marker
reads as code, with another pair after it) or a pair holds exactly the block
being written. The text for those (:mod:`install_driver_blocktext`) names each
pair or block, where its marker lines read, each BEGIN marker outside code
that starts no pair (:func:`lone_begins_at`), and a fix for each case with
what follows from it.
"""

from __future__ import annotations

from pathlib import Path

from apothem.lib import install_ledger
from apothem.lib.harness_materializer import (
    UncertainPair,
    complete_managed_block,
    extract_managed_block,
    has_stray_begin,
    lone_begins,
    numbered_lines,
    uncertain_block,
    uncertain_pairs,
    whole_blocks,
)
from apothem.lib.install_ledger import LedgerTarget
from apothem.lib.next_command import ANY_UPDATE

from .install_driver_blockfiles import (
    manifest_block_files,
    recorded_block_files,
    without_block,
    without_repeats,
)
from .install_driver_blockfiles import text_at as text_at
from .install_driver_blocktext import (
    begin_left_report,
    block_place_report,
    endless_block_report,
    stray_install_report,
    two_blocks_report,
    unclear_block_report,
)
from .install_driver_pathsafety import _root_for
from .install_driver_types import (
    KEPT_REASON,
    MaterializationResult,
    _path_text,
    _result,
)

#: ``detail`` key (``"1"``) of a warning that names a file the uninstall left
#: as it is because of its markers: a BEGIN marker with no END marker after it
#: (:func:`endless_block_warning`, :func:`stray_begin_warnings`), another
#: whole block (:func:`another_block_warning`), or a marker pair no rule can
#: place (:func:`unclear_block_warning`). An install or update keeps a BEGIN
#: marker with no END and writes Apothem's block apart from it, and verify
#: fails until the operator changes that marker line; a file with two whole
#: blocks or an unclear pair it leaves as it is. So an uninstall whose next
#: step is ``apothem update`` says to fix such a file first.
MARKER_LEFT = "marker_left"

#: ``kept_reason`` of a file that holds another whole block besides Apothem's
#: own (see :func:`another_block_warning`); it leaves the uninstall unfinished.
ANOTHER_BLOCK = "another-block"

#: ``kept_reason`` of a file whose marker pairs no rule can place (see
#: :func:`unclear_block_warning`): a recorded one, or one where rule 3 fired.
#: It leaves the uninstall unfinished, as another block does: one of those
#: pairs may be Apothem's block, so the install record stays until the
#: operator fixes the marker lines, and a second uninstall then finishes.
UNCLEAR_BLOCK = "unclear-block"

#: ``detail`` key (``"1"``) of an install or update warning for a file the
#: merge left as it is because of its markers: two or more whole blocks, or
#: marker pairs no rule can place (see :func:`stray_begin_install_warnings`).
#: The tool gets no current Apothem block from that file, so the CLI reports
#: the run as partial (exit code 2), not as a success.
LEFT_AS_IS = "left_as_is"


def stray_begin_at(path: Path) -> bool:
    """Tell whether a file holds a BEGIN marker that starts no whole block.

    Args:
        path: The file.

    Returns:
        False also when the file cannot be read.
    """
    try:
        text = path.read_bytes().decode("utf-8", errors="replace")
    except OSError:
        return False
    return has_stray_begin(text)


def unclear_block_at(path: Path) -> tuple[int, int | None] | None:
    """Return where a file holds a marker pair that no rule can place.

    See :func:`apothem.lib.harness_materializer.uncertain_block`.

    Args:
        path: The file.

    Returns:
        The line of the first such pair's BEGIN marker, and the line that opens the code
        around it. When rule 3 fired on the pair, that is the code around its END
        marker. The second line is None when no fence opens the code, as for indented
        code. None alone means that there is a whole block, no such pair, or no way to
        read the file.
    """
    try:
        text = path.read_bytes().decode("utf-8", errors="replace")
    except OSError:
        return None
    return uncertain_block(text)


def unclear_pairs_at(path: Path) -> list[UncertainPair]:
    """Return each marker pair no rule can place in *path*, in order.

    See :func:`apothem.lib.harness_materializer.uncertain_pairs`. Empty when
    the file holds a whole block, no such pair, or cannot be read.
    """
    return uncertain_pairs(text_at(path))


def lone_begins_at(path: Path) -> list[int]:
    """Return the lines of *path*'s BEGIN markers outside code that start no pair.

    See :func:`apothem.lib.harness_materializer.lone_begins`. Empty when the
    file cannot be read.
    """
    return lone_begins(text_at(path))


def whole_blocks_at(path: Path) -> list[tuple[int, int]]:
    """Return the lines of each whole block's BEGIN and END marker in *path*.

    See :func:`apothem.lib.harness_materializer.whole_blocks`. Empty when the
    file cannot be read.
    """
    return whole_blocks(text_at(path))


def markers_to_fix_at(path: Path) -> bool:
    """Tell whether a file holds Apothem markers that only the user can fix.

    Args:
        path: The file.

    Returns:
        True for a BEGIN marker that starts no whole block (:func:`stray_begin_at`), a
        pair no rule can place (:func:`unclear_block_at`) or several whole blocks
        (:func:`whole_blocks_at`). False also when the file cannot be read.
    """
    try:
        text = path.read_bytes().decode("utf-8", errors="replace")
    except OSError:
        return False
    return (
        has_stray_begin(text)
        or uncertain_block(text) is not None
        or len(whole_blocks(text)) > 1
    )


def stray_begin_files(
    harness_name: str,
    *,
    harness_root: Path | None,
    project_root: Path | None,
) -> list[Path]:
    """List the managed-block files of an install whose markers need a fix.

    Two sources name the files. The manifest's ``sentinel_merge`` targets come
    first, as ``verify_install`` resolves them. Then come those of the install
    records still in effect, newest first: they add files outside the manifest,
    such as an OpenClaw workspace's rules file, and files a later install no
    longer writes but keeps naming until it can take the block out.

    Without a readable record only the manifest counts. Nothing then shows which
    other file the install wrote, and a project's own ``CLAUDE.md`` must not
    fail this harness's verify.

    Args:
        harness_name: The adapter's folder name.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.

    Returns:
        The files :func:`markers_to_fix_at` picks, each once.
    """
    root = _root_for(harness_root, project_root)
    try:
        records = install_ledger.active_install_records(harness_name, root=root)
    except (OSError, install_ledger.LedgerError):
        records = []
    candidates = [
        *manifest_block_files(
            harness_name, harness_root=harness_root, project_root=project_root
        ),
        *recorded_block_files(reversed(records)),
    ]
    return [
        path
        for path in without_repeats(candidates)
        if path.is_file() and markers_to_fix_at(path)
    ]


#: What follows an install or update's warning for a file it cannot place
#: Apothem's block in.
_UPDATE_AGAIN = (
    f" Then run {ANY_UPDATE} again. apothem verify fails for this tool until "
    "you fix the file."
)


def stray_begin_install_warnings(
    results: list[MaterializationResult], *, dry_run: bool = False
) -> list[MaterializationResult]:
    """Warn about each file that an install or update keeps Apothem markers in.

    There are three cases, each with its own text:

    (1) A BEGIN marker without END. The text below it is kept, and Apothem's
    block is written apart from it. The marker stays until the user changes it
    (see :func:`stray_install_report`), and verify reports the file until then.

    (2) Marker pairs no rule can place (:func:`unclear_pairs_at`). The warning
    names each pair and the fix. It comes for a file the merge left alone, and
    for one it wrote that now holds such pairs and no whole block, because a
    code block of the user's was open above. It does not come for a preview in
    which every pair is quoted text.

    (3) Several whole blocks (:func:`whole_blocks_at`). The file is left alone,
    and the warning names each block.

    A warning for a file that was left alone because of its markers carries
    :data:`LEFT_AS_IS`, except in a preview.

    Args:
        results: What the merge reported for each file.
        dry_run: True for a preview, which says what would happen.

    Returns:
        One warning per file that needs one, in the order the files were merged.
    """
    held: dict[str, bool] = {}
    for result in results:
        if result.operation == "sentinel_merge" and result.outcome != "error":
            unchanged = result.outcome == "unchanged"
            held[result.path] = held.get(result.path, False) or unchanged
    warnings: list[MaterializationResult] = []
    for path, unchanged in held.items():
        found = _install_warning(path, unchanged=unchanged, dry_run=dry_run)
        if found is not None:
            message, left = found
            detail = {LEFT_AS_IS: "1"} if left and not dry_run else None
            warning = _result(
                "warning", "stray_begin", Path(path), message, detail=detail
            )
            warnings.append(warning)
    return warnings


def _install_warning(
    path: str, *, unchanged: bool, dry_run: bool
) -> tuple[str, bool] | None:
    """Return the install or update warning for the managed-block file *path*.

    See :func:`stray_begin_install_warnings`; ``None`` when it needs none.
    A file whose one whole block sits right, but below an open code block or
    beside another block of Apothem's in code, gets the text of
    :func:`block_place_report`. With the text comes whether the merge left the file as it is because of
    its markers: two or more whole blocks, or marker pairs no rule can place.
    """
    target = Path(path)
    text = text_at(target)
    blocks = whole_blocks(text)
    if len(blocks) > 1:
        report = two_blocks_report(path, text, blocks, left=unchanged, dry_run=dry_run)
        return f"{report}{_UPDATE_AGAIN}", unchanged
    pairs = uncertain_pairs(text)
    # A write that leaves no whole block gets the same text, without the claim
    # that the file was left as it is: a code block of the operator's left
    # open above the block, which a line in the block closes, or the pair rule
    # 3 fired on (a code block in Apothem's block hides its END marker). A
    # preview reads the file as it was before the write, so there only the
    # rule 3 pair counts. The text says install and update hold the file back
    # only when that is so: this run left it as it is, or wrote it, and the
    # record of the run then lists it, so the next run leaves it.
    if pairs and (unchanged or not dry_run or any(pair.split for pair in pairs)):
        lone, held = lone_begins(text), unchanged or not dry_run
        report = unclear_block_report(
            path,
            text,
            pairs,
            left=unchanged,
            lone=lone,
            dry_run=dry_run,
            held=held,
            wrote=not unchanged and not dry_run,
        )
        return f"{report}{_UPDATE_AGAIN}", unchanged
    if has_stray_begin(text):
        return stray_install_report(path, text), False
    note = block_place_report(path, text, blocks[0]) if blocks else ""
    return (note, False) if note else None


def whole_block_left(entry: LedgerTarget) -> bool:
    """Tell whether a recorded file still holds a whole block.

    The block with both its markers is what Apothem wrote, whatever the user
    wrote around it (see :func:`install_driver_written.still_written`). A BEGIN
    marker without END does not count, since the uninstall leaves such a file
    alone.

    Args:
        entry: The file, as the ledger records it.

    Returns:
        False also when the file cannot be read.
    """
    try:
        text = Path(entry.path).read_bytes().decode("utf-8", errors="replace")
    except OSError:
        return False
    return complete_managed_block(text) is not None


def markers_left(entry: LedgerTarget) -> bool:
    """Tell whether a recorded file holds markers that need a fix by hand.

    They are a BEGIN marker without END, and a pair no rule can place
    (:func:`unclear_block_at`). :func:`whole_block_left` counts neither. Such a
    file keeps an unfinished uninstall open, so the next one runs and names it.
    That one gets past a lone BEGIN marker, but stays unfinished while an
    unplaced pair is there (see :data:`UNCLEAR_BLOCK`).

    Args:
        entry: The file, as the ledger records it.

    Returns:
        False for an entry of any other mode.
    """
    if entry.mode != "sentinel_merge":
        return False
    path = Path(entry.path)
    return stray_begin_at(path) or unclear_block_at(path) is not None


def install_may_be_open(harness_name: str, root: Path) -> bool:
    """Tell whether an install may still be in place at a folder.

    It is closed only when the ledger's latest record there is an ``uninstall``,
    or a rollback of a known install. A folder the ledger knows nothing about
    may be open: the install may be older than the ledger, or the ledger lost.
    What depends on the install keeps counting there.

    Args:
        harness_name: The adapter's folder name.
        root: The folder.

    Returns:
        True also when the ledger cannot be read.
    """
    try:
        if install_ledger.current_install_record(harness_name, root=root):
            return True
        here = [
            record
            for record in install_ledger.read_records(harness_name)
            if record.root == str(root)
        ]
    except (OSError, install_ledger.LedgerError):
        return True
    if not here:
        return True
    # Closed: an uninstall, or a rollback of an install recorded here. An
    # unfinished uninstall or a rollback of no known install leaves it open.
    latest = here[-1]
    installs = {record.install_id for record in here if record.kind == "install"}
    return not (
        latest.kind == "uninstall"
        or (latest.kind == "rollback" and latest.install_id in installs)
    )


def endless_block_warning(
    target: Path, operation: str, *, dry_run: bool = False
) -> MaterializationResult | None:
    """Warn about a managed block that lost its END marker.

    The text below the BEGIN marker may be the user's, so nothing is removed,
    and the file no longer counts as Apothem's (see :func:`whole_block_left`).
    The warning gives the marker's line and the step that changes it (see
    :func:`endless_block_report`).

    An END marker that only reads as code, with another pair after it, is not
    lost. That file gets the warning that names each pair (see
    :func:`unclear_block_warning`), with or without an install record.

    Args:
        target: The managed-block file.
        operation: The step's name, for the warning.
        dry_run: True for a preview, which says what would happen.

    Returns:
        The warning, or None when the file holds a whole block or no marker, or cannot
        be read.
    """
    try:
        text = target.read_bytes().decode("utf-8", errors="replace")
    except OSError:
        return None
    if extract_managed_block(text) is None or complete_managed_block(text):
        return None
    if any(pair.split for pair in uncertain_pairs(text)):
        return unclear_block_warning(target, operation, dry_run=dry_run)
    left = "would leave" if dry_run else "left"
    return _result(
        "warning",
        operation,
        target,
        endless_block_report(_path_text(target), text, left=left),
        detail={MARKER_LEFT: "1"},
    )


def another_block_at(path: Path) -> bool:
    """Tell whether a file holds a whole block besides Apothem's own.

    Apothem's is the first whole block, and exact copies of it go with it (see
    :func:`apothem.lib.harness_materializer.remove_managed_block`). Any other
    may be the user's. One counts when its lines differ from the first block's,
    apart from blanks around them (see :func:`_copies_only`), or when a whole
    block remains once Apothem's is out. The latter happens with a BEGIN marker
    above Apothem's block and an END marker below it.

    The first case counts even when no whole block would remain. Take a BEGIN
    marker above Apothem's block, an END marker quoted in code below it, and a
    pair of the user's further down. With Apothem's block out, rule 3 fires (see
    :func:`apothem.lib.harness_materializer.uncertain_pairs`), only that BEGIN
    marker is left to name, and deleting it as told would make the user's pair
    the one block, which the next install replaces.

    Args:
        path: The file.

    Returns:
        False also when the file cannot be read.
    """
    try:
        text = path.read_bytes().decode("utf-8", errors="replace")
    except OSError:
        return False
    if not _copies_only(text):
        return True
    return complete_managed_block(without_block(path, text)) is not None


def _copies_only(text: str) -> bool:
    """Return True when each whole block of *text* after the first copies it.

    Lines are compared without their surrounding whitespace, and numbered as
    :func:`apothem.lib.harness_materializer.whole_blocks` numbers them: a byte
    order mark at offset 0 is not part of the first line. True when *text*
    holds one whole block or none.
    """
    found = whole_blocks(text)
    if len(found) < 2:
        return True
    lines = numbered_lines(text)
    blocks = [[line.strip() for line in lines[begin - 1 : end]] for begin, end in found]
    return all(block == blocks[0] for block in blocks[1:])


def sentinel_refusal(
    target: Path, *, recorded: bool = False
) -> MaterializationResult | None:
    """Return why an uninstall must leave a managed-block file alone.

    An exact copy of Apothem's block is no reason; it goes with the block.

    Args:
        target: The managed-block file.
        recorded: Whether an install record lists the file. Only then do pairs no rule
            can place count (:func:`unclear_block_warning`).

    Returns:
        The first warning that applies: such a pair, a block without its END marker
        (:func:`endless_block_warning`), or another whole block
        (:func:`another_block_at`). None when the block can go, or when there is none.
    """
    unclear = unclear_block_warning(target, "surgical_uninstall") if recorded else None
    if unclear is not None:
        return unclear
    endless = endless_block_warning(target, "surgical_uninstall")
    if endless is not None:
        return endless
    if another_block_at(target):
        return another_block_warning(target)
    return None


#: The next step :func:`another_block_warning` gives an uninstall.
UNINSTALL_AGAIN = "then run the uninstall again"


def unclear_block_warning(
    target: Path, operation: str, *, outcome: str | None = None, dry_run: bool = False
) -> MaterializationResult | None:
    """Warn about marker pairs that no rule can place.

    One of them may be Apothem's block, or text the user quotes, so nothing is
    changed, and an uninstall stays unfinished until the marker lines are fixed
    (see :data:`UNCLEAR_BLOCK`). The warning names each pair
    (:func:`unclear_pairs_at`) with numbered fixes (see
    :func:`unclear_block_report`).

    The caller makes sure that an install record lists the file. One that
    Apothem never wrote may quote a pair, which is not Apothem's to report. Rule
    3 is the exception (see :func:`endless_block_warning`).

    Args:
        target: The managed-block file.
        operation: The step's name, for the warning.
        outcome: What the next run does after a fix, such as :data:`TAKES_OUT`. None, as
            for an uninstall, says to run the uninstall again.
        dry_run: True for a preview, which says what would happen.

    Returns:
        The warning, or None when the file holds a whole block or no such pair.
    """
    text = text_at(target)
    pairs = uncertain_pairs(text)
    if not pairs:
        return None
    return _result(
        "warning",
        operation,
        target,
        unclear_block_report(
            _path_text(target),
            text,
            pairs,
            outcome=outcome,
            lone=lone_begins(text),
            dry_run=dry_run,
        ),
        detail={KEPT_REASON: UNCLEAR_BLOCK, MARKER_LEFT: "1"},
    )


def another_block_warning(
    target: Path,
    *,
    operation: str = "surgical_uninstall",
    then: str = UNINSTALL_AGAIN,
    dry_run: bool = False,
) -> MaterializationResult:
    """Name a file that holds another whole block besides Apothem's own.

    It is not a copy of Apothem's block, so it may be the operator's (a marker
    pair they quote), an older Apothem block, or one pasted in a second time:
    nothing changes, and the uninstall stays unfinished. The text is the one
    install and update give (see :func:`two_blocks_report`): it names each
    whole block by its lines, and its numbered fixes change BEGIN marker
    lines in place: that of every block but Apothem's (never deleting
    Apothem's block to keep a pair of the operator's: the strip would then
    take that pair out), so the strip then takes out the one block left, or
    every one, so no block is left. A second block that shows only once
    Apothem's is out is named by its marker lines (see
    :func:`another_block_report`). *then* is the step after the fix (an
    install or update that retires the file gives its own). With *dry_run* (a
    preview), it says Apothem would leave the file as it is.
    """
    return _result(
        "warning",
        operation,
        target,
        another_block_report(target, then=then, dry_run=dry_run),
        detail={KEPT_REASON: ANOTHER_BLOCK, MARKER_LEFT: "1"},
    )


def another_block_report(
    target: Path, *, then: str | None, dry_run: bool = False
) -> str:
    """Name the blocks of a file that holds another one, with the fix.

    Each whole block is named by its lines. When a second block shows only once
    Apothem's is out (see :func:`_revealed_block`), the text names Apothem's
    block and the marker lines around it instead (see
    :func:`two_blocks_report`). :func:`another_block_warning` uses it, and so
    does the warning of an uninstall without an install record (see
    :func:`install_driver_retention.unlisted_block_warnings`).

    Args:
        target: The managed-block file.
        then: The step after the fix, or None to name none.
        dry_run: True for a preview, which says what would happen.

    Returns:
        The warning's text, with the numbered fixes.
    """
    text = text_at(target)
    found = whole_blocks(text)
    revealed = _revealed_block(text, found[0]) if len(found) == 1 else None
    return two_blocks_report(
        _path_text(target),
        text,
        found,
        dry_run=dry_run,
        then=then,
        revealed=revealed,
        outcome=None,
    )


def _revealed_block(text: str, block: tuple[int, int]) -> tuple[int, int] | None:
    """Return the whole block *text* shows once *block* is out.

    The lines of *block* are blanked, not cut, so every other line keeps its
    number. They are split and numbered as
    :func:`apothem.lib.harness_materializer.whole_blocks` numbers *block*'s:
    at CRLF, a lone CR and LF, with a byte order mark at offset 0 kept out of
    the first line. ``None`` when no whole block shows then.
    """
    lines = numbered_lines(text)
    begin, end = block
    lines[begin - 1 : end] = [""] * (end - begin + 1)
    found = whole_blocks("\n".join(lines))
    return found[0] if found else None


#: Why the operator changes a BEGIN marker an uninstall leaves alone.
_STILL_READ = "an install keeps it as it is, and the tool still reads the text below it"

#: The same for a rules file an update took Apothem's block out of because
#: the install no longer writes it: no install writes there, and verify names
#: the file while an install record lists it.
RETIRED_WHY = "apothem verify fails for this tool until you change it"


def stray_begin_warnings(
    results: list[MaterializationResult], *, why: str = _STILL_READ
) -> list[MaterializationResult]:
    """Warn about each file the uninstall changed that still holds a lone BEGIN.

    Taking Apothem's block out can leave such a line above it: one of the
    user's, or the rest of an older block that lost its END marker. An install
    keeps the line, so the warning gives its number and the step that changes it
    (see :func:`begin_left_report`). The old text below it is the user's to keep
    or delete.

    Args:
        results: What the uninstall reported for each file.
        why: Why the line matters, for the text. :data:`RETIRED_WHY` is for a rules file
            an update took the block out of.

    Returns:
        One warning per file; empty when no file holds such a marker.
    """
    rewritten = {
        result.path: result.operation
        for result in results
        if result.outcome == "updated"
        and result.operation in {"surgical_uninstall", "retire_anchor"}
    }
    return [
        _result(
            "warning",
            operation,
            Path(path),
            begin_left_report(path, text_at(Path(path)), why=why),
            detail={MARKER_LEFT: "1"},
        )
        for path, operation in rewritten.items()
        if stray_begin_at(Path(path))
    ]
