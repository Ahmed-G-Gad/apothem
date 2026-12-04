# SPDX-License-Identifier: MIT

"""Instruction anchors keep their operator notes to one sentence.

Each single-file anchor loads into every session as model context. The
install, uninstall and verify commands, backup paths and loading notes are
for the operator, who finds them on the harness page; the anchor keeps one
sentence that says Apothem manages the block and how to refresh or remove it.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Final

import pytest

_HARNESSES: Final[Path] = (
    Path(__file__).resolve().parents[2] / "src" / "apothem" / "harnesses"
)

#: Every anchor template that carries an operator section, and its harness slug.
ANCHORS: Final[dict[str, str]] = {
    "codebuddy/templates/apothem-rules.md": "codebuddy",
    "cursor/templates/apothem-rules.mdc": "cursor",
    "gemini_cli/templates/GEMINI.md": "gemini-cli",
    "github_copilot/templates/copilot-instructions.md": "github-copilot",
    "kimi_code/templates/AGENTS.md": "kimi-code",
    "kiro/templates/apothem-rules.md": "kiro",
    "trae/templates/apothem-rules.md": "trae",
    "windsurf/templates/apothem-rules.md": "windsurf",
    "zed/templates/apothem-rules.md": "zed",
}

_OPERATOR_HEADINGS: Final[tuple[str, ...]] = (
    "## Maintaining this block",
    "## Refreshing the file",
)
_MAX_SECTION_BYTES: Final[int] = 320


def _section(text: str, heading: str) -> str:
    start = text.index(heading) + len(heading)
    rest = text[start:]
    end = re.search(r"^## |^<!-- apothem:end|\Z", rest, re.MULTILINE)
    assert end is not None
    return rest[: end.start()].strip()


@pytest.mark.parametrize("relative", sorted(ANCHORS))
def test_operator_section_is_one_sentence(relative: str) -> None:
    text = (_HARNESSES / relative).read_text(encoding="utf-8")
    headings = [h for h in _OPERATOR_HEADINGS if h in text]
    assert len(headings) == 1, (relative, headings)
    body = _section(text, headings[0])
    assert len(body.encode("utf-8")) <= _MAX_SECTION_BYTES, (relative, len(body))
    slug = ANCHORS[relative]
    assert f"apothem install --harness {slug}" in body, relative
    assert f"apothem uninstall --harness {slug}" in body, relative
    assert "backups" not in body, relative


def test_cursor_anchor_drops_its_loading_note() -> None:
    text = (_HARNESSES / "cursor/templates/apothem-rules.mdc").read_text(
        encoding="utf-8"
    )
    assert "## How this rule loads" not in text
