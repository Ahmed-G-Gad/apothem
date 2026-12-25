"""The Codex page says what Codex's first skill list holds and how to widen it.

From CLI 0.176.0 Codex lists the installed skills by name and location only;
``omit_skill_descriptions = false`` puts the descriptions back. The list has a
budget of 2% of the context window, or 8,000 characters when the window is
unknown, and descriptions are shortened first
(https://learn.chatgpt.com/docs/build-skills, retrieved 2026-12-22). No
session-start index reaches Codex, so the page names both settings, and it
states the size of the descriptions the Codex install writes.
"""

from __future__ import annotations

from pathlib import Path

import yaml

from apothem.harnesses._shared.install_driver_types import (
    skills_sharing_command_target,
)
from apothem.lib.harness_builtin_names import reserved_names, writes_bare_names
from apothem.lib.propagation import load_manifest

_ROOT = Path(__file__).resolve().parents[2]
_PKG = _ROOT / "src" / "apothem"
_PAGE = _ROOT / "site" / "content" / "docs" / "harnesses" / "codex.mdx"
_DEFAULT_BUDGET_CHARS = 8000


def _installed_descriptions() -> dict[str, str]:
    """Map each skill name the Codex install writes to its description."""
    rules = load_manifest()["codex"]
    found: dict[str, str] = {}
    for entry in rules.install:
        if not writes_bare_names(entry):
            continue
        left_out = reserved_names("codex", entry) | skills_sharing_command_target(
            entry, rules
        )
        source = _PKG / entry.source
        for path in [*source.glob("*/SKILL.md"), *source.glob("*.md")]:
            name = path.parent.name if path.name == "SKILL.md" else path.stem
            text = path.read_text(encoding="utf-8")
            if name in left_out or path.name in rules.exclude:
                continue
            fields = yaml.safe_load(text[4 : text.index("\n---\n", 4)])
            assert name not in found, name
            found[name] = str(fields["description"])
    return found


def _page() -> str:
    return " ".join(_PAGE.read_text(encoding="utf-8").split())


def test_names_codex_uses_are_not_counted() -> None:
    installed = _installed_descriptions()
    assert "plan-spec" in installed
    assert not {"plan", "goal"} & set(installed)


def test_the_descriptions_outgrow_the_default_budget() -> None:
    # The page's advice holds only while this does; drop it if it stops.
    total = sum(map(len, _installed_descriptions().values()))
    assert total > _DEFAULT_BUDGET_CHARS


def test_the_page_states_the_description_total() -> None:
    # The page rounds the total down to a whole thousand.
    total = sum(map(len, _installed_descriptions().values()))
    stated = f"{total // 1000 * 1000:,}"
    assert f"come to more than {stated} characters" in _page(), total


def test_the_codex_page_names_both_settings() -> None:
    page = _PAGE.read_text(encoding="utf-8")
    assert "[features]\nomit_skill_descriptions = false" in page
    assert "[skills]\nmax_context_tokens = " in page
    assert "learn.chatgpt.com/docs/build-skills" in page


def test_the_codex_page_says_descriptions_are_left_out_by_default() -> None:
    page = _page()
    assert "list each installed skill by name and location only" in page
    assert "`$skill-name`" in page
