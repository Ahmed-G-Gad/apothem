"""Where a Markdown viewer may read a file otherwise than Apothem does.

Apothem reads the lines of an HTML block, and a line of a list item's text that
goes on at the left margin, otherwise than a Markdown viewer does (see
:func:`apothem.lib.harness_materializer._marker_lines`). The two checks here
say whether the lines above a code block may hold either. A fix in
:mod:`install_driver_steps` that would add a closing line below such a block
gives no numbered steps.
"""

from __future__ import annotations

import re
from collections.abc import Sequence

from apothem.lib.harness_materializer import (
    HTML_BLOCK_TAG,
    MarkdownKind,
    MarkdownLines,
    MarkdownState,
)

#: A line that may start an HTML block of any kind but a comment that ends on
#: its own line, such as ``<!-- note -->`` (a marker line among them): after
#: the indent and any list bullets or block-quote marks, ``<`` and a letter,
#: ``/``, ``?`` or ``!``. A Markdown viewer reads the lines of such a block as
#: its text, where Apothem can read a code fence. Only these lines are read
#: further (see :func:`_html_block_above`).
_HTML_START = re.compile(
    r"^[ \t]*(?:(?:[-+*]|[0-9]{1,9}[.)])[ \t]+|>[ \t]*)*"
    r"<(?:[A-Za-z/?]|!(?!--.*-->))",
    re.MULTILINE,
)


#: The start of a CommonMark HTML block of kinds 1 to 5, such as ``<!--`` or
#: ``<pre``: these and kind 6, a block-level tag, can end a paragraph.
_HTML_OPEN = re.compile(
    r"<!--|<\?|<![A-Za-z]|<!\[CDATA\["
    r"|(?i:<(?:pre|script|style|textarea)(?:[ \t>]|\Z))"
)


#: A line that starts with an autolink (CommonMark: a scheme and URI, or an
#: email address, in ``<>``) after at most 3 spaces and holds no other ``<``.
_AUTOLINK_LINE = re.compile(
    r" {0,3}<(?:[A-Za-z][A-Za-z0-9+.-]{1,31}:[^\x00-\x20<>]*"
    r"|[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}"
    r"[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*)>[^<]*\Z"
)


#: A line of plain paragraph text: at most 3 spaces, then no list bullet, ``>``,
#: heading, break, fence, underline, HTML, link label or ``|`` (a table cell).
_PLAIN_TEXT = re.compile(r" {0,3}(?!\d{1,9}[.)](?:[ \t]|\Z))[^-\s+*>#`~<=_\[|][^|]*\Z")


#: A line that may start a link reference definition or be a table row: ``[``
#: after the indent, list bullets and ``>`` marks, or a ``|`` anywhere.
_LABEL = re.compile(r"[ \t>]*(?:(?:[-+*]|[0-9]{1,9}[.)])[ \t][ \t>]*)*\[|.*\|")


#: A line's list bullets after the indent, each with the gap after it: the
#: text of the innermost item starts at the column where the match ends.
_ITEM = re.compile(r"[ \t]*(?:(?:[-+*]|[0-9]{1,9}[.)])(?:[ \t]+|\Z))+")


#: Columns of indentation that make a line indented code.
_CODE_INDENT = 4


def _columns(line: str) -> int:
    """Return the columns of *line*'s indent; a tab reaches the next multiple of 4."""
    indent = line[: len(line) - len(line.lstrip(" \t"))]
    return len(indent.expandtabs(_CODE_INDENT))


def _html_block_above(text: str) -> bool:
    """Return True when a line of *text* may start an HTML block in a Markdown viewer.

    *text* is the lines above the opener of the code block the file ends in,
    each ended by a line break. Each line :data:`_HTML_START` finds counts
    unless it plainly starts none: a line in a fenced or indented code block
    (Apothem reads which lines are code as a viewer does, up to the first
    HTML block), one that starts with an autolink such as
    ``<https://example.com>`` (see :data:`_AUTOLINK_LINE`), or one that goes
    on a paragraph (see :func:`_goes_on_text`) in which no line since the
    last blank one may start a link reference definition or be a table row
    (see :data:`_LABEL`): the address and title lines of a definition look
    like plain text but are none. Any other counts: the check errs wide.
    The lines between are read as :func:`trailing_fence` reads them.
    """
    found = _HTML_START.search(text)
    if found is None:
        return False
    lines = MarkdownLines(text)
    texts = lines.texts
    state = MarkdownState(lines, None)
    index, pos, label = 0, 0, False
    while found is not None:
        start = found.start()
        line = index + text.count("\n", pos, start)
        state.advance(index, pos, line, start)
        for row in texts[index:line]:
            label = bool(row.strip()) and (label or _LABEL.match(row) is not None)
        on_text = line > 0 and not label
        on_text = on_text and _goes_on_text(state, texts[line - 1], texts[line])
        code = state.step(line) is MarkdownKind.CODE
        if not (code or on_text or _AUTOLINK_LINE.match(texts[line])):
            return True
        index, pos = line + 1, text.find("\n", start) + 1
        found = _HTML_START.search(text, pos)
    return False


def _goes_on_text(state: MarkdownState, above: str, line: str) -> bool:
    """Return True when *line* plainly goes on the paragraph *above* is in.

    *state* is read up to *above*, a line of plain text in a paragraph outside
    any list item and block quote (see :data:`_PLAIN_TEXT`). After its indent
    *line* starts with a tag, not a list bullet or ``>``, of none of the
    CommonMark HTML block kinds 1 to 6, which alone can end a paragraph (see
    :data:`_HTML_OPEN` and the materializer's ``HTML_BLOCK_TAG``).
    """
    tag = line.lstrip(" \t")
    return (
        not (state.can_interrupt or state.items or state.para_column)
        and not (state.fence or state.raw_html)
        and _PLAIN_TEXT.match(above) is not None
        and tag.startswith("<")
        and not (_HTML_OPEN.match(tag) or HTML_BLOCK_TAG.match(tag))
    )


def _lazy_item_above(lines: Sequence[str]) -> bool:
    """Return True when a viewer may keep a list item open over an indented line of *lines*.

    A line that is not blank, starts no list item and sits left of the text
    of a list item above it, with no blank line between them, may go on
    that item's text at the left margin: Apothem then ends the item, while a
    viewer keeps it open. An indented line after it, the last of *lines*
    included, can then sit in that item for a viewer and outside it for
    Apothem, so a code fence it opens or closes can pair otherwise, as can
    every fence line below it. Lines at the left margin up to there read
    alike: each goes on the item's text, or ends the item for a viewer as
    for Apothem. The item ends for both at a line at the left margin after a
    blank line, or at a list item there, so an indented line only after
    that reads alike, too.
    """
    # The text column of the innermost list item a line may sit in; whether a
    # line went on an item's text at the left margin, the item maybe still open
    # for a viewer; and whether a blank line came just before.
    column: int | None = None
    lazy = blank = False
    for line in lines:
        if not line.strip():
            blank = True
            continue
        columns = _columns(line)
        if lazy and columns:
            return True
        item = _ITEM.match(line)
        if item is not None:
            lazy = False
            column = len(item.group().expandtabs(_CODE_INDENT))
        elif lazy or (column is not None and columns < column):
            lazy = not blank
            column = None
        blank = False
    return False
