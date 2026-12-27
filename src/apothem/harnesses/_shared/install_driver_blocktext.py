"""The text of the warnings for Apothem marker lines Apothem cannot place.

Three kinds of file get such a warning, from install, update, verify, doctor
and uninstall alike (see :mod:`install_driver_blocks`): one whose marker
pairs no rule can place (:func:`unclear_block_report`), which names each pair
and where its marker lines read; one that holds two or more whole blocks
(:func:`two_blocks_report`), which names each block by its lines (a block
that shows only once Apothem's is out, by its two marker lines); and one
with a BEGIN marker that starts no whole block, which each caller names by
its line (see :func:`stray_fix_text`). Another text,
:func:`unlisted_block_report`, is for the one whole block an uninstall with
no install record leaves. Each then gives its fixes as numbered steps that
change BEGIN marker lines in place (see :mod:`install_driver_steps`): one
fix for each case whose block the layout of the file shows then reads whole
(this pair or block is Apothem's), and one that changes every BEGIN marker
line, so Apothem finds no block of its own. Old Apothem text below a changed
line, with its END marker line, is the operator's to delete by hand.
Everything here builds text from the file's text and reads nothing.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from apothem.lib.harness_materializer import (
    APOTHEM_BLOCK_END,
    MarkerLine,
    MarkerPlace,
    UncertainPair,
    quoted_blocks,
    stray_begins,
    whole_blocks,
)

from .install_driver_steps import (
    Fix,
    block_fixes,
    open_code_above,
    render_fixes,
    split_lines,
    stray_fixes,
    unclear_fixes,
    unlisted_fixes,
)

#: The outcome of an install or update (see :func:`unclear_block_report`): the
#: next update replaces Apothem's block once a fix makes it the one whole
#: block, or writes it at the end of a file that then holds none.
REPLACES = "the next update then replaces {lines}"

#: The same for an OpenClaw rules file: the update writes it only while it
#: fits OpenClaw's per-file limit, which old Apothem text left in it counts
#: against (see :mod:`apothem.harnesses.open_claw.rules_file`).
FITS = "the next update then writes {lines} if the file fits"

#: The same for a rules file an install or update takes Apothem's block out of.
TAKES_OUT = "the next install, update or uninstall then takes {lines} out"

#: OpenClaw's per-file limit, as a :data:`FITS` promise names it.
_LIMIT = (
    "if the file then fits OpenClaw's per-file limit (bootstrapMaxChars), which "
    "old Apothem text you keep counts against"
)

#: What a fix that leaves no block says the next run then does: Apothem reads
#: none of the lines it changed as its markers.
_NONE_LEFT = "Apothem then finds no block of its own in this file"
_AT_END = (
    "Apothem then reads none of these lines as its markers, and the next update "
    "writes its block at the end of the file"
)

#: What the next run does after a fix, by outcome (``None``: an uninstall),
#: when the file then holds Apothem's block and when it holds none.
_PROMISES: dict[str | None, tuple[str, str]] = {
    REPLACES: ("The next update then replaces Apothem's block", _AT_END),
    FITS: (
        f"The next update then replaces Apothem's block {_LIMIT}",
        f"{_AT_END} {_LIMIT}",
    ),
    TAKES_OUT: (
        "The next install, update or uninstall then takes Apothem's block out",
        _NONE_LEFT,
    ),
    None: ("The uninstall run again then takes Apothem's block out", _NONE_LEFT),
}

#: The outcomes whose next run writes Apothem's block, at the end of a file
#: that holds none.
_WRITES = frozenset({REPLACES, FITS})

#: What every list of fixes says about the text below the marker lines it
#: changes.
OLD_TEXT = (
    "Any old Apothem text below a marker line you change, and its END marker "
    "line if it has one, is then yours to delete by hand."
)

#: What follows when a fix adds the closing line of a code block: alone, that
#: line would open one.
WITH_ITS_CLOSER = (
    "If the code block an added closing line closes starts in that old text, "
    "delete the closing line too."
)

#: What a two-block text says about which block is Apothem's.
_FRONTMATTER = (
    "In a file that starts with Apothem's frontmatter, Apothem's block is the one "
    "right below it."
)


def _left(left: bool, dry_run: bool) -> str:
    """Return how a warning's first sentence ends: what Apothem did with the file."""
    if not left:
        return "."
    if dry_run:
        return ", so it would leave the file as it is."
    return ", so it left the file as it is."


def _reads(marker: MarkerLine) -> str:
    """Return what the line of *marker* reads as, after the marker's name."""
    if marker.place is MarkerPlace.FENCE:
        return f"sits inside a code block that opens at line {marker.fence}"
    if marker.place is MarkerPlace.INDENTED:
        return "sits in indented code"
    if marker.place is MarkerPlace.PARAGRAPH:
        return "reads as part of the paragraph above it"
    return "is outside code"


#: What both marker lines of a pair read as, when they read alike.
_BOTH = {
    MarkerPlace.INDENTED: "sit in indented code",
    MarkerPlace.PARAGRAPH: "read as part of the paragraph above them",
    MarkerPlace.OUTSIDE: "are outside code: that pair may be Apothem's block",
}


def _outside(pair: UncertainPair) -> bool:
    """Return True when both marker lines of *pair* read outside code."""
    return pair.begin.place is pair.end.place is MarkerPlace.OUTSIDE


def _pair_text(pair: UncertainPair, later: UncertainPair | None) -> str:
    """Return where the marker lines of *pair* read; *later* is the next pair."""
    begin, end = pair.begin, pair.end
    subject = f"The BEGIN marker at line {begin.line}"
    if pair.split:
        follows = (
            f"the marker pair from line {later.begin.line} to line {later.end.line} "
            "comes after them: that pair may be Apothem's block"
            if later is not None and _outside(later)
            else "another marker pair comes after them"
        )
        return (
            f"{subject} is outside code, but its END marker at line {end.line} "
            f"{_reads(end)}, and {follows}."
        )
    if begin.place is end.place and begin.fence == end.fence:
        both = (
            f"sit inside a code block that opens at line {begin.fence}"
            if begin.place is MarkerPlace.FENCE
            else _BOTH[begin.place]
        )
        return f"{subject} and the END marker at line {end.line} {both}."
    return (
        f"{subject} {_reads(begin)}, and the END marker at line {end.line} "
        f"{_reads(end)}."
    )


def _lone_text(lone: Sequence[int]) -> str:
    """Return what the BEGIN markers on lines *lone*, which start no pair, are.

    Each fix changes them (see :func:`install_driver_steps.unclear_fixes`):
    left in place, such a marker can pair with an END marker below it once
    the marker lines between are changed.
    """
    if not lone:
        return ""
    if len(lone) == 1:
        return (
            f"The BEGIN marker at line {lone[0]} starts no marker pair: its END "
            "marker is gone, or the marker is yours."
        )
    listed = ", ".join(str(line) for line in lone[:-1])
    return (
        f"The BEGIN markers at lines {listed} and {lone[-1]} start no marker pair: "
        "their END markers are gone, or the markers are yours."
    )


def _fixes_text(fixes: Sequence[Fix], outcome: str | None) -> str:
    """Return *fixes*, numbered, each ended by what the next run then does.

    Then :data:`OLD_TEXT`, since every fix changes marker lines, and
    :data:`WITH_ITS_CLOSER` when one adds a closing line.
    """
    kept, gone = _PROMISES[outcome]
    promises = [kept if fix.keeps else gone for fix in fixes]
    closes = any(step.fence for fix in fixes for step in fix.steps)
    rest = f"{OLD_TEXT} {WITH_ITS_CLOSER}" if closes else OLD_TEXT
    return f"{render_fixes(fixes, promises)} {rest}"


def _example_reads(pairs: Sequence[UncertainPair]) -> str:
    """Return where a marker example of the operator's among *pairs* reads.

    In code (a fenced code block or indented code), as part of a paragraph
    (a marker line indented four or more columns under a line of text), or
    either, after "A marker example of yours".
    """
    code = paragraph = False
    for pair in pairs:
        if pair.split or _outside(pair):
            continue
        places = {pair.begin.place, pair.end.place}
        if places & {MarkerPlace.FENCE, MarkerPlace.INDENTED}:
            code = True
        else:
            paragraph = True
    if code and paragraph:
        return "in code or in a paragraph"
    return "in code" if code else "that reads as part of a paragraph"


def _held_until(pairs: Sequence[UncertainPair], held: bool, wrote: bool) -> str:
    """Return how long install and update leave a file with *pairs* as it is.

    Until its marker lines are fixed, whoever wrote them, but only where the
    merge holds the file back: the pair rule 3 fired on does with or without
    an install record, and while *held* (an install record lists the file,
    as an install or update reads it, or will once the run that gives the
    text is recorded, or that run left the file as it is) every pair does.
    A pair in code may then be Apothem's block, so a marker example of the
    operator's in code holds the file back too, and nothing else ends that.
    A pair that holds exactly the block the merge writes holds the file back
    with or without a record: an install or update that met one left the
    file as it is and passes *held*, but verify and doctor do not check for
    it, so their text then leaves this out. Each such run ends as partial. Empty
    when nothing holds the file back: the next update then adds its block
    after the pairs, so the text must not say it leaves the file as it is.
    With *wrote* (the run that gives the text wrote its block, and ends as a
    success), the text says that holds from the next run on. The example
    sentence says where the operator's pairs read (see :func:`_example_reads`).
    """
    if not held and not any(pair.split for pair in pairs):
        return ""
    when = "From the next run on, until" if wrote else "Until"
    text = (
        f"{when} you fix these marker lines as this text says, install and update "
        "leave this file as it is and end as partial (exit code 2)."
    )
    if held and any(not pair.split and not _outside(pair) for pair in pairs):
        text += (
            f" A marker example of yours {_example_reads(pairs)} holds the file "
            "back the same way, until you change its BEGIN marker line."
        )
    return text


def unclear_block_report(
    path: str | Path,
    text: str,
    pairs: Sequence[UncertainPair],
    *,
    outcome: str | None = REPLACES,
    left: bool = True,
    lone: Sequence[int] = (),
    dry_run: bool = False,
    held: bool = False,
    wrote: bool = False,
) -> str:
    """Describe the marker pairs no rule can place, with the numbered fixes.

    Each pair is named by the lines of its two markers and what they read as
    (see :func:`install_driver_blocks.unclear_pairs_at`). A pair behind the one
    rule 3 fired on is named with it when both its lines read outside code.

    There is one fix for each pair that would read as the one whole block once
    every other BEGIN marker line changes, and one fix that changes every BEGIN
    marker line (see :func:`install_driver_steps.unclear_fixes`).

    Args:
        path: The file, for the text.
        text: The file's text.
        pairs: The pairs.
        outcome: What the next run does after a fix. It is :data:`REPLACES` for an
            install or update, :data:`FITS` for an OpenClaw rules file, and
            :data:`TAKES_OUT` for a rules file the block is taken out of. None is for an
            uninstall, which stays unfinished, so the text ends by asking to run it
            again.
        left: Whether to say that Apothem left the file alone.
        lone: The lines of BEGIN markers outside code that start no pair (see
            :func:`install_driver_blocks.lone_begins_at`), to name as well.
        dry_run: True for a preview, which says what would happen.
        held: Whether the merge holds the file back until its markers are fixed (see
            :func:`_held_until`). The text then says so, and that the run ends as
            partial.
        wrote: Whether this run wrote its block; the file is then held back from the
            next run on.

    Returns:
        The warning's text, sentences joined by single spaces.
    """
    head = (
        f"{path}: Apothem cannot tell whether the marker lines in this file mark "
        "its block or text of yours"
    )
    parts = [f"{head}{_left(left, dry_run)}", _lone_text(lone)]
    for index, pair in enumerate(pairs):
        if index and pairs[index - 1].split and _outside(pair):
            continue
        later = pairs[index + 1] if index + 1 < len(pairs) else None
        parts.append(_pair_text(pair, later))
    fixes = unclear_fixes(text, pairs)
    parts.append(_fixes_text(fixes, outcome))
    if outcome is None:
        parts.append("Then run the uninstall again.")
    elif outcome in _WRITES:
        parts.append(_held_until(pairs, held, wrote))
    return " ".join(part for part in parts if part)


def _revealed_text(block: tuple[int, int], revealed: tuple[int, int]) -> str:
    """Return why the block from *block* stays, when *revealed* shows once it is out.

    *revealed* is a BEGIN marker above Apothem's block and an END marker
    below it. Deleting Apothem's block would leave them the one block in the
    file, and the next run would take the lines between them for Apothem's.
    """
    (begin, end), (outer, outer_end) = block, revealed
    return (
        f"Do not delete the block from line {begin} to line {end}: the next run "
        f"would then read lines {outer} to {outer_end} as Apothem's block, and "
        "replace or take out what is between them."
    )


def two_blocks_report(
    path: str | Path,
    text: str,
    blocks: Sequence[tuple[int, int]],
    *,
    left: bool = True,
    dry_run: bool = False,
    then: str | None = None,
    revealed: tuple[int, int] | None = None,
    outcome: str | None = REPLACES,
) -> str:
    """Describe the whole blocks of a file that should hold one, with the fixes.

    Each block is named by the lines of its markers (see
    :func:`apothem.lib.harness_materializer.whole_blocks`). Apothem cannot tell
    which one is its own, so there is one numbered fix per block, for the case
    that it is Apothem's: it changes every other BEGIN marker line (see
    :func:`install_driver_steps.block_fixes`). A block whose fix would not hold
    in this layout gets none, and one more fix changes every BEGIN marker line.

    Args:
        path: The file, for the text.
        text: The file's text.
        blocks: The first and last line of each block. A single one means that a second
            shows only once it is out.
        left: Whether to say that Apothem left the file alone.
        dry_run: True for a preview, which says what would happen.
        then: The step after the fix, or None to name none.
        revealed: The first and last line of that second block, whose BEGIN marker line
            the one fix changes.
        outcome: What the next run does after a fix, as for
            :func:`unclear_block_report`.

    Returns:
        The warning's text, sentences joined by single spaces.
    """
    if len(blocks) > 1:
        spans = [f"lines {begin} to {end}" for begin, end in blocks]
        listed = f"{', '.join(spans[:-1])}, and {spans[-1]}"
        head = (
            f"{path} holds {len(blocks)} whole blocks between Apothem's markers "
            f"({listed})"
        )
    else:
        head = f"{path} holds two different blocks between Apothem's markers"
    parts: list[str] = []
    if len(blocks) == 1 and revealed is not None:
        (begin, stop), (outer, outer_end) = blocks[0], revealed
        head += (
            f": once the block from line {begin} to line {stop} is out, the "
            f"BEGIN marker at line {outer} and the END marker at line "
            f"{outer_end} make another"
        )
        parts.append(_revealed_text(blocks[0], revealed))
    parts.insert(
        0,
        f"{head}. Apothem writes one block per file and cannot tell which one is "
        f"its own{_left(left, dry_run)}",
    )
    fixes = block_fixes(text, blocks, revealed=revealed is not None)
    limit = f", and the next update replaces it {_LIMIT}" if outcome == FITS else ""
    promises = [
        f"Lines {fix.block[0]} to {fix.block[1]} are then the one block in the "
        f"file{limit}"
        if fix.block is not None
        else _PROMISES[outcome][1]
        for fix in fixes
    ]
    parts.append(f"{render_fixes(fixes, promises)} {OLD_TEXT}")
    if any(fix.keeps for fix in fixes):
        parts.append(_FRONTMATTER)
    if then is not None:
        parts.append(f"{then[0].upper()}{then[1:]}.")
    return " ".join(parts)


def unlisted_block_report(path: str | Path, text: str, block: tuple[int, int]) -> str:
    """Describe a block that an uninstall leaves, since no record lists the file.

    Nothing shows which install wrote the block. The fix changes every BEGIN
    marker line, the block's own included (see
    :func:`install_driver_steps.unlisted_fixes`), because a changed line cannot
    alter how the lines around it read, and a deleted one can. The old text
    below it is the user's to delete.

    Args:
        path: The file, for the text.
        text: The file's text.
        block: The first and last line of the block.

    Returns:
        The warning's text, with the numbered fixes.
    """
    fixes = unlisted_fixes(text)
    return (
        f"{path} still holds Apothem's managed block (lines {block[0]} to "
        f"{block[1]}): no install record lists the file, so the uninstall leaves "
        "it as it is. If you no longer want the block, take it out by hand. "
        + _fixes_text(fixes, None)
    )


def _at(lines: Sequence[int]) -> str:
    """Return where *lines* are, after a marker's name: `` at line 2``, say.

    `` at lines 1 and 4`` for two or more, and empty for none.
    """
    if len(lines) < 2:
        return f" at line {lines[0]}" if lines else ""
    listed = ", ".join(str(line) for line in lines[:-1])
    return f" at lines {listed} and {lines[-1]}"


def stray_subject(
    text: str, *, article: str = "an", strays: Sequence[int] | None = None
) -> str:
    """Name the BEGIN markers that start no whole block, by their lines.

    The result reads ``an Apothem BEGIN marker at line 2`` or ``Apothem BEGIN
    markers at lines 1 and 4``.

    Args:
        text: The file's text.
        article: The word before a single marker.
        strays: The markers' lines, or None to look for them (see
            :func:`apothem.lib.harness_materializer.stray_begins`).

    Returns:
        The phrase, for use inside a sentence. It has no line when the text holds no
        such marker.
    """
    lines = stray_begins(text) if strays is None else strays
    if len(lines) > 1:
        return f"Apothem BEGIN markers{_at(lines)}"
    return f"{article} Apothem BEGIN marker{_at(lines)}"


def stray_fix_text(
    text: str,
    outcome: str | None = REPLACES,
    *,
    strays: Sequence[int] | None = None,
    blocks: Sequence[tuple[int, int]] | None = None,
) -> str:
    """Return the numbered fix for BEGIN markers that start no whole block.

    The steps change every BEGIN marker line except that of the file's one whole
    block (see :func:`install_driver_steps.stray_fixes`). The text ends with
    what the next run then does, and with the old Apothem text below the marker,
    which is the user's to delete.

    Args:
        text: The file's text.
        outcome: What the next run does after the fix, as for
            :func:`unclear_block_report`.
        strays: The markers' lines, or None to look for them.
        blocks: The whole blocks, or None to look for them.

    Returns:
        The steps as one text, or ``""`` when there is no such marker.
    """
    found = stray_begins(text) if strays is None else strays
    whole = whole_blocks(text) if blocks is None else blocks
    fixes = stray_fixes(text, found, whole)
    return _fixes_text(fixes, outcome) if fixes else ""


def not_back_text(text: str, *, blocks: Sequence[tuple[int, int]] | None = None) -> str:
    """Say why the END marker should not be added back instead.

    With a whole block in the file it would then hold two. Without one, a marker
    put back right below the old text makes a whole block again, but the next
    run takes every line between the two markers for Apothem's, and two blocks
    follow once a run has written its own. After the marker line is changed an
    END marker below it pairs with nothing, so this only concerns adding it in
    place of the fix.

    Args:
        text: The file's text.
        blocks: The whole blocks, or None to look for them.

    Returns:
        One or two sentences to put after the fix.
    """
    if whole_blocks(text) if blocks is None else blocks:
        return (
            "Do not add the END marker back instead of changing the marker line: "
            "the file would then hold two Apothem blocks, which install and "
            "update leave as they are."
        )
    return (
        "If you add the END marker back instead of changing the marker line, put "
        "no line of yours between the two markers: the next run would replace or "
        "take out every line between them. Once an install or update has written "
        "Apothem's block apart from the marker, do not add it back at all: the "
        "file would then hold two Apothem blocks, which install and update leave "
        "as they are."
    )


def endless_block_report(path: str | Path, text: str, *, left: str) -> str:
    """Describe a block that lost its END marker, with the fix.

    Args:
        path: The file, for the text.
        text: The file's text.
        left: ``left``, or ``would leave`` for a preview.

    Returns:
        The warning's text, with the numbered fix.
    """
    strays = stray_begins(text)
    fix = stray_fix_text(text, TAKES_OUT, strays=strays)
    return (
        f"{path} has {stray_subject(text, article='the', strays=strays)} but no "
        f"END marker ({APOTHEM_BLOCK_END}) after it, so Apothem cannot tell where "
        f"its block ends and {left} the file as it is. {fix}"
    )


def begin_left_report(path: str | Path, text: str, *, why: str) -> str:
    """Describe a BEGIN marker that is left after Apothem's block was taken out.

    Args:
        path: The file, for the text.
        text: The file's text.
        why: Why the line matters.

    Returns:
        The warning's text, with the numbered fix.
    """
    lines = stray_begins(text)
    which = "lines that read" if len(lines) > 1 else "a line that reads"
    return (
        f"{path} still holds {which} as the Apothem BEGIN marker{_at(lines)}, "
        f"with no END marker ({APOTHEM_BLOCK_END}) "
        f"after it, now that Apothem's block is out: {why}. "
        f"{stray_fix_text(text, TAKES_OUT, strays=lines)}"
    )


def stray_install_report(path: str | Path, text: str) -> str:
    """Describe a BEGIN marker that an install or update found without its END.

    Both keep the text after it and write Apothem's block apart from it, so the
    fix changes the marker line (see :func:`stray_fix_text`), and the text
    advises against adding the END marker back (see :func:`not_back_text`). A
    preview reads the file before the write, when there may be no whole block
    yet; the text then says so.

    Args:
        path: The file, for the text.
        text: The file's text.

    Returns:
        The warning's text, with the numbered fix.
    """
    strays, blocks = stray_begins(text), whole_blocks(text)
    one = len(strays) < 2
    block = "a whole block" if blocks else "a block"
    gone = (
        f"its END marker {APOTHEM_BLOCK_END} is gone, or the marker is yours"
        if one
        else f"their END markers {APOTHEM_BLOCK_END} are gone, or the markers are yours"
    )
    return (
        f"{path} has {stray_subject(text, strays=strays)} that "
        f"{'starts' if one else 'start'} "
        f"no whole block of {'its' if one else 'their'} own ({gone}). Apothem "
        "never cuts the text after it: install and update keep that text as it "
        f"is and write {block} of their own apart from it, and apothem verify "
        "fails for this tool until you change "
        f"{'that marker line' if one else 'those marker lines'}. "
        f"{stray_fix_text(text, strays=strays, blocks=blocks)} "
        f"{not_back_text(text, blocks=blocks)}"
    )


#: How the first heading of every block Apothem writes starts.
_TITLE = "# Apothem"


def block_place_report(path: str | Path, text: str, block: tuple[int, int]) -> str:
    """Return what to fix around the one whole block of a file.

    Apothem reads past two things that a Markdown viewer, or a harness, does
    not. One is a code block of the user's above it that no line closes, which
    makes the block read as code. The other is a further Apothem block inside a
    code block: without a record from before, an install cannot tell it from
    text the user quotes, so it writes its own block and leaves that one.

    Args:
        path: The file, for the text.
        text: The file's text.
        block: The first and last line of the whole block.

    Returns:
        The warning's text, or ``""`` when there is nothing to fix.
    """
    begin, end = block
    lines = split_lines(text)
    found: list[str] = []
    opened = open_code_above(text, begin)
    if opened is not None:
        found.append(
            f"line {opened[0]} opens a code block that no line closes before "
            f"Apothem's block (lines {begin} to {end}), so the block reads as "
            f"code. Add {opened[1]} above line {begin}."
        )
    found += [
        f"lines {first} to {last} hold another block of Apothem's in a code block, "
        f"beside the one it keeps current (lines {begin} to {end}). Delete them, "
        "unless you quote that block on purpose."
        for first, last in quoted_blocks(text)
        if any(line.startswith(_TITLE) for line in lines[first : last - 1])
    ]
    return f"{path}: {' Also, '.join(found)}" if found else ""
