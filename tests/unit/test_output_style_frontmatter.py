"""Output-style frontmatter keeps Claude Code's coding instructions.

Claude Code drops its built-in software-engineering instructions (how to scope
changes, write comments, verify work) for any custom output style unless the
style sets ``keep-coding-instructions: true`` (default ``false``), per
https://code.claude.com/docs/en/output-styles (retrieved 2026-10-02). Every
Apothem style shapes how engineering work is presented, not whether it is done,
so each one must keep those instructions.
"""

from __future__ import annotations

import json
from pathlib import Path

import jsonschema
import pytest
import yaml

_PKG = Path(__file__).resolve().parents[2] / "src" / "apothem"
_STYLES_DIR = _PKG / "output-styles"
_SCHEMA = _PKG / "schemas" / "output-style.schema.json"
_STYLES = sorted(p for p in _STYLES_DIR.glob("*.md") if p.name != "README.md")

#: The styles Claude Code ships itself, lower-case, from the page above
#: (retrieved 2026-12-22). Which style a shared name selects is not documented,
#: so no Apothem style may use one.
_BUILT_IN_STYLES = frozenset(
    {"default", "proactive", "concise", "explanatory", "learning"}
)


def _frontmatter(path: Path) -> dict[str, object]:
    """Return the frontmatter of *path*, which must open the file."""
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{path.name}: frontmatter must open at byte 0"
    block = text.split("---", 2)[1]
    loaded = yaml.safe_load(block)
    assert isinstance(loaded, dict)
    return loaded


def test_style_corpus_is_present() -> None:
    assert len(_STYLES) == 5


@pytest.mark.parametrize("style", _STYLES, ids=lambda p: p.stem)
def test_style_keeps_coding_instructions(style: Path) -> None:
    assert _frontmatter(style).get("keep-coding-instructions") is True


@pytest.mark.parametrize("style", _STYLES, ids=lambda p: p.stem)
def test_style_frontmatter_validates_against_schema(style: Path) -> None:
    schema = json.loads(_SCHEMA.read_text(encoding="utf-8"))
    jsonschema.validate(_frontmatter(style), schema)


@pytest.mark.parametrize("style", _STYLES, ids=lambda p: p.stem)
def test_style_name_is_not_a_built_in(style: Path) -> None:
    name = str(_frontmatter(style)["name"]).lower()
    assert name not in _BUILT_IN_STYLES
    assert style.stem not in _BUILT_IN_STYLES


@pytest.mark.parametrize("old", ["default.md", "concise-engineer.md"])
def test_a_renamed_style_is_cleaned_up_on_update(old: str) -> None:
    retired = yaml.safe_load(
        (_PKG / "lib" / "retired-names.yaml").read_text(encoding="utf-8")
    )
    assert old in retired["sources"]["output-styles"]
    assert not (_STYLES_DIR / old).exists()


def test_schema_types_keep_coding_instructions_as_boolean() -> None:
    schema = json.loads(_SCHEMA.read_text(encoding="utf-8"))
    bad = {"name": "X", "description": "Y", "keep-coding-instructions": "yes"}
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(bad, schema)
