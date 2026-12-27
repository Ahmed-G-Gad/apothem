"""Properties of the user's standing instructions, over Markdown-shaped text.

A tool's copy may leave text out only where ``only_for`` or the tool's size limit
says so. Over texts made of headings, tags, comments, code fences and lists:

* a cut text is a beginning of the whole one, plus the lines that close what the
  cut left open, and is no longer than the limit;
* every ``<tag>`` block and code fence it opens is closed;
* withholding a section that is not there changes nothing, and withholding one
  leaves every line outside it;
* moving headings changes nothing else.
"""

from __future__ import annotations

import re
from functools import partial

from hypothesis import given, settings
from hypothesis import strategies as st

from apothem.lib.harness_materializer import trailing_fence
from apothem.lib.user_instructions import (
    InstructionsConfig,
    fit,
    for_harness,
    nest,
    normalized,
    sections,
    size,
)

_LINES = (
    *("# One", "## C#", "### Two ###", "Words.", "Under\n=====", "Low\n---", ""),
    *("", "- item", "  - inner", "1. first", "  # indented", "    code", "---"),
    *("```", "```sh", "``` ", "~~~", "- ```", "  ```", "  text é", "> quote"),
    *("<note>", "</note>", "<rules>", "</rules>", "<!--", "-->", "<!-- one -->"),
)
_TEXTS = st.lists(st.sampled_from(_LINES), max_size=40).map(
    lambda lines: normalized("\n".join(lines))
)
_SETTINGS = settings(max_examples=400, deadline=None, derandomize=True)


@_SETTINGS
@given(
    text=_TEXTS,
    limit=st.integers(0, 200),
    unit=st.sampled_from(["bytes", "chars"]),
    crlf=st.booleans(),
)
def test_a_cut_is_a_beginning_that_fits_and_is_closed(
    text: str, limit: int, unit: str, crlf: bool
) -> None:
    measure = partial(size, unit=unit, crlf=crlf)
    cut = fit(text, limit, measure=measure)
    assert measure(cut.text) <= limit
    if cut.whole or not cut.text:
        assert cut.text in {text, ""}
        return
    kept = cut.text.split("\n")
    while kept and not text.startswith("\n".join(kept)):
        assert re.fullmatch(r" *(`{3,}|~{3,})|</\w+>", kept.pop())
    # The reader of the installed block takes a fence in a comment for a fence.
    assert "<!--\n" in cut.text or trailing_fence(cut.text) is None
    for tag in ("note", "rules"):
        closed = {s.start for s in sections(cut.text) if s.title == tag}
        assert closed == {
            s.start for s in sections(text) if s.title == tag and s.start < len(kept)
        }


@_SETTINGS
@given(text=_TEXTS)
def test_withholding_a_section_leaves_every_line_outside_it(text: str) -> None:
    config = InstructionsConfig(text=text, only_for={"no such section": ("zed",)})
    assert for_harness(config, "codex") == text
    lines = text.split("\n")
    for section in sections(text):
        if not section.title:
            continue
        named = [
            s for s in sections(text) if s.title.casefold() == section.title.casefold()
        ]
        gone = {i for s in named for i in range(s.start, s.end)}
        config = InstructionsConfig(text=text, only_for={section.title: ("zed",)})
        left = [line for i, line in enumerate(lines) if i not in gone]
        assert for_harness(config, "codex") == "\n".join(left).strip("\n")


@_SETTINGS
@given(text=_TEXTS)
def test_moving_the_headings_changes_nothing_else(text: str) -> None:
    before, after = text.split("\n"), nest(text, below=2).split("\n")
    assert len(before) == len(after)
    for old, new in zip(before, after, strict=True):
        assert old == new or re.sub("#+", "", old, count=1) == re.sub(
            "#+", "", new, count=1
        )
    assert [s.start for s in sections(text)] == [
        s.start for s in sections("\n".join(after))
    ]
