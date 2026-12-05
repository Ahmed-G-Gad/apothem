# SPDX-License-Identifier: MIT

"""The Codex page tells users how to keep the skill descriptions whole.

Codex lists the installed skills within a budget of 2% of the context window,
or 8,000 characters when the window is unknown, and shortens descriptions
first (https://learn.chatgpt.com/docs/build-skills, retrieved 2026-11-28). The
Codex install writes every skill and command, and no session-start index
reaches Codex, so the page names the setting that raises the budget.
"""

from __future__ import annotations

from pathlib import Path

import yaml

_ROOT = Path(__file__).resolve().parents[2]
_PAGE = _ROOT / "site" / "content" / "docs" / "harnesses" / "codex.mdx"
_DEFAULT_BUDGET_CHARS = 8000


def _description_chars() -> int:
    total = 0
    pkg = _ROOT / "src" / "apothem"
    paths = sorted(pkg.glob("skills/*/SKILL.md")) + sorted(pkg.glob("commands/*.md"))
    for path in paths:
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            continue
        fields = yaml.safe_load(text[4 : text.index("\n---\n", 4)])
        total += len(str(fields.get("description", "")))
    return total


def test_the_descriptions_outgrow_the_default_budget() -> None:
    # The page's advice holds only while this does; drop it if it stops.
    assert _description_chars() > _DEFAULT_BUDGET_CHARS


def test_the_page_states_the_description_total() -> None:
    # The page says "more than 10,000 characters"; keep the tree and the page in step.
    assert 10_000 < _description_chars() <= 12_000
    page = " ".join(_PAGE.read_text(encoding="utf-8").split())
    assert "descriptions come to more than 10,000 characters" in page


def test_the_codex_page_names_the_budget_setting() -> None:
    page = _PAGE.read_text(encoding="utf-8")
    assert "[skills]\nmax_context_tokens = " in page
    assert "learn.chatgpt.com/docs/build-skills" in page
