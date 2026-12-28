"""Properties of the managed-block merge and removal over generated documents.

Each document is built from fragments a user writes (prose, lists with
tabs, thematic breaks, fences of both kinds and lengths, fences left open,
closers with an info string, indented code, marker lines quoted in code,
together or alone), plus zero or one real block. That block is either as the
merge writes it, or holds the body as it is, so a code fence may stand open in
it. The document may start with a byte order mark and use CRLF or CR line
endings. Merge (with and without an install record) and removal must each
return one of:

* the input, unchanged;
* the input with only the real block's span changed (replaced by a merge
  with the block the merge writes, taken out by a removal);
* the input plus one appended block, only when the document holds no real
  block, or when it holds one but no install record lists the file and the
  merge writes another block (the merge cannot tell a block of Apothem's
  inside a user's code block from a quoted pair without a record).

A merge never adds a block next to the same block, and a document whose
fragments hold no code, marker or fence above or below the real block always
has that block replaced.
"""

from __future__ import annotations

from dataclasses import dataclass

from hypothesis import given, settings
from hypothesis import strategies as st

from apothem.lib.harness_materializer import (
    APOTHEM_BLOCK_BEGIN,
    APOTHEM_BLOCK_END,
    complete_managed_block,
    merge_managed_block,
    remove_managed_block,
    wrap_managed_block,
)

B = APOTHEM_BLOCK_BEGIN
E = APOTHEM_BLOCK_END

#: Fragments with no code and no marker: a real block among only these must
#: always be found.
_PLAIN = [
    "Some notes.",
    "# Heading",
    "- item\n- other item",
    "1. step\n2. next step",
    "-\tItem with a tab",
    "1.\tStep with a tab",
    "10)\tTenth",
    "* * *",
    "- - -",
    "___",
    "Text with `inline code` in it.",
]

#: Fragments that hold code, fences, or marker lines quoted in code.
_CODE = [
    "```\ncode\n```",
    "~~~\ncode\n~~~",
    "````\ncode\n````",
    "```md\ncode\n```",
    "~~~~text\ncode\n~~~~",
    "```bash\nmake\n```bash\nstill code\n```",
    "    indented code",
    "Para\n    continuation",
    f"```\n{B}\nquoted\n{E}\n```",
    f"~~~\n{B}\nquoted\n{E}\n~~~",
    f"````\n{B}\n```\n{E}\n````",
    f"    {B}\n    quoted\n    {E}",
    f"-\tExample:\n\n        {B}\n        quoted\n        {E}",
    f"* * *\n\n    {B}\n    quoted\n    {E}",
    f"```\n{B}\n```",
    f"~~~\n{E}\n~~~",
    f"```md\n{B}\n```",
    f"````\n{E}\n````",
    f"    {B}",
    f"    {E}",
    f"Para\n    {B}",
    "```\ncode\n```  ",
]

#: Fences left open: one may end the user's text above the real block (an
#: install then appends the block after it) or end the document. Each is
#: generated only where no fragment holding a marker follows it, since a fence
#: left open turns a later fragment's quoted markers into bare ones.
_OPEN = ["```\nleft open", "~~~\nleft open", "````md\nleft open"]

#: Between two fragments, so a list item or indented code in one does not run
#: into the next: each fragment reads as it reads alone.
_JOIN = "\n\nNext.\n\n"

_BODIES = [
    "old rules",
    "rules\n```sh\nls\n```\nmore",
    "## Custom\n\n- Wrap like:\n```bash\nls",
    "rules\n~~~\nx\n~~~",
]
_NEW_BODY = "new rules\n- one\n- two"


def _real_block(body: str) -> str:
    """Return a block that holds *body* as it is, its sentinels defused."""
    for sentinel in (B, E):
        body = body.replace(sentinel, "&lt;" + sentinel[1:])
    return f"{B}\n{body.strip()}\n{E}\n"


def _with_block(existing: str, block: str) -> str:
    """Return *existing* with *block* appended after one blank line."""
    if not existing.strip():
        return block
    separator = "" if existing.endswith("\n") else "\n"
    return f"{existing}{separator}\n{block}"


def _eol(text: str, ending: str) -> str:
    return text.replace("\n", ending)


@dataclass(frozen=True)
class _Doc:
    """A generated document and where its real block sits, if it has one.

    Attributes:
        text: The document.
        real: The start and end of the real block in *text*, or None.
        body: The rules the real block is made from, or None.
        block: The real block with LF endings and no last newline, or None.
        plain: True when no marker stands in the text around the block.
    """

    text: str
    real: tuple[int, int] | None
    body: str | None
    block: str | None
    plain: bool


@st.composite
def _documents(draw: st.DrawFn) -> _Doc:
    """Draw a file with text, markers in code and, at times, a real block."""
    plain_only = draw(st.booleans())
    pool = _PLAIN if plain_only else _PLAIN + _CODE
    before = draw(st.lists(st.sampled_from(pool), max_size=5))
    after = draw(st.lists(st.sampled_from(pool), max_size=4))
    if not plain_only:
        marked = any(B in fragment or E in fragment for fragment in after)
        if not marked and draw(st.booleans()):
            before.append(draw(st.sampled_from(_OPEN)))
        if draw(st.booleans()):
            after.append(draw(st.sampled_from(_OPEN)))
    has_real = draw(st.booleans())
    bom = "\ufeff" if draw(st.booleans()) else ""
    ending = draw(st.sampled_from(["\n", "\n", "\r\n", "\r"]))
    if not has_real:
        text = _JOIN.join(before + after) + "\n"
        if not text.strip():
            text = "Some notes.\n"
        return _Doc(bom + _eol(text, ending), None, None, None, plain_only)
    head = _JOIN.join(before) + ("\n" if before else "")
    tail = ("\n" + _JOIN.join(after) + "\n") if after else ""
    body = draw(st.sampled_from(_BODIES))
    block = draw(st.sampled_from([wrap_managed_block(body), _real_block(body)]))
    written = _with_block(head, block)
    core = written[: len(written) - 1]  # the block without its last newline
    start = len(bom) + len(_eol(written[: written.rindex(B)], ending))
    end = len(bom) + len(_eol(core, ending))
    text = bom + _eol(written + tail, ending)
    return _Doc(text, (start, end), body, block.rstrip("\n"), plain_only)


def _appended(text: str, body: str) -> str:
    """Return *text* with the block the merge writes for *body* appended."""
    separator = "" if text.endswith("\n") else "\n"
    return f"{text}{separator}\n{wrap_managed_block(body)}"


def _spliced(doc: _Doc, body: str) -> str:
    """Return *doc* with its real block replaced by the one the merge writes.

    That block closes a fence the body leaves open.
    """
    assert doc.real is not None
    start, end = doc.real
    return doc.text[:start] + wrap_managed_block(body).rstrip("\n") + doc.text[end:]


def _removed(doc: _Doc, out: str) -> bool:
    """Return True when *out* is *doc* with only its real block taken out."""
    assert doc.real is not None
    start, end = doc.real
    head = doc.text[:start].rstrip("\r\n")
    tail = doc.text[end:].lstrip("\r\n")
    if not (head + tail).strip(" \t\r\n\ufeff"):
        return out == ""
    # The blank lines around the block collapse to one blank line; CR endings
    # next to it may stay (removal joins with LF), so only line endings and
    # blank lines may sit between the text before and after it.
    middle = out[len(head) : len(out) - len(tail)]
    return (
        len(out) >= len(head) + len(tail)
        and out.startswith(head)
        and out.endswith(tail)
        and not middle.strip()
    )


def _pairable(text: str) -> bool:
    """Return True when a BEGIN marker line in *text* has an END marker after it.

    Then some BEGIN marker's next marker line is an END marker: a marker pair
    the merge may take for Apothem's block.
    """
    return B in text and E in text[text.index(B) :]


def _check_merge(doc: _Doc, out: str, body: str, *, recorded: bool) -> None:
    """Check that a merge kept the file, replaced its block or added one at the end.

    It may add one only when the file has no block of its own, or has no install
    record and gets another block than the one it holds.
    """
    if out == doc.text:
        return
    if doc.real is None:
        assert not (recorded and _pairable(doc.text)), "a recorded pair was passed"
        assert out == _appended(doc.text, body), "not a plain append"
        return
    if out == _spliced(doc, body):
        return
    assert not recorded, "a recorded file gained a block next to its own"
    wrapped = wrap_managed_block(body).rstrip("\n")
    assert wrapped != doc.block, "the same block was added a second time"
    assert complete_managed_block(doc.text) is None
    assert out == _appended(doc.text, body), "not a plain append"


@settings(derandomize=True, max_examples=300, deadline=None)
@given(_documents())
def test_merge_and_remove_change_only_the_real_block(doc: _Doc) -> None:
    bodies = [_NEW_BODY] if doc.body is None else [_NEW_BODY, doc.body]
    for body in bodies:
        for recorded in (False, True):
            merged = merge_managed_block(doc.text, body, recorded=recorded)

            _check_merge(doc, merged, body, recorded=recorded)
            assert merge_managed_block(merged, body, recorded=recorded) == merged
            if doc.real is not None and doc.plain:
                assert merged == _spliced(doc, body), "a plain block was missed"

    removed = remove_managed_block(doc.text)

    if doc.real is None:
        assert removed == doc.text
    else:
        assert removed == doc.text or _removed(doc, removed)
        if doc.plain:
            assert removed != doc.text, "a plain block was not taken out"
