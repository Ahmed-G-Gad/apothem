"""Apothem's extra skill keys: folded under ``metadata``, or left out.

The shared skill folders get the fold; the Claude Code plugin leaves the keys out.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from apothem.harnesses._shared.install_driver_skill_emission import (
    _native_skill_emission,
    claude_code_skill_text,
    short_description,
)
from apothem.lib.claude_skill_frontmatter import (
    METADATA_KEYS,
    drop_apothem_keys,
    fold_apothem_metadata,
)
from apothem.lib.frontmatter import split_frontmatter
from apothem.lib.propagation import SHARED_EMISSION

_PKG = Path(__file__).resolve().parents[2] / "src" / "apothem"
_COMMANDS = sorted(p for p in (_PKG / "commands").glob("*.md") if p.name != "README.md")
_SKILLS = sorted((_PKG / "skills").glob("*/SKILL.md"))


def _doc(frontmatter: str, body: str = "\n# Title\n\nBody.\n") -> str:
    return f"---\n{frontmatter}---\n{body}"


def _load(text: str) -> dict[str, object]:
    """Return the frontmatter of *text* as a mapping."""
    parts = split_frontmatter(text)
    assert parts is not None
    block = parts[0]
    loaded = yaml.safe_load(block[4 : block.rindex("---")])
    assert isinstance(loaded, dict)
    return loaded


def test_fold_moves_keys_in_fixed_order_before_the_closing_fence() -> None:
    text = _doc(
        'name: "x"\nportability: "universal"\nupdated: "2026-10-02"\n'
        'version: "0.1.0"\ndescription: "d"\narchetype: "workflow-template"\n'
    )
    assert fold_apothem_metadata(text) == _doc(
        'name: "x"\ndescription: "d"\nmetadata:\n  version: "0.1.0"\n'
        '  updated: "2026-10-02"\n  archetype: "workflow-template"\n'
        '  portability: "universal"\n'
    )


def test_fold_quotes_every_value_as_a_string() -> None:
    text = _doc("version: 1.0\nupdated: 2026-10-02\nportability: 'uni''versal'\n")
    folded = fold_apothem_metadata(text)
    metadata = _load(folded)["metadata"]
    assert metadata == {
        "version": "1.0",
        "updated": "2026-10-02",
        "portability": "uni'versal",
    }


def test_fold_is_idempotent() -> None:
    text = _doc('name: "x"\nversion: "1"\narchetype: "a"\n')
    once = fold_apothem_metadata(text)
    assert fold_apothem_metadata(once) == once


def test_fold_touches_only_unindented_keys() -> None:
    text = _doc('name: "x"\nnested:\n  version: "9"\nversion: "1"\n')
    folded = fold_apothem_metadata(text)
    assert _load(folded)["nested"] == {"version": "9"}
    assert _load(folded)["metadata"] == {"version": "1"}


def test_fold_leaves_the_body_untouched() -> None:
    body = "\nversion: not frontmatter\n---\n\n## H\n"
    folded = fold_apothem_metadata(_doc('version: "1"\n', body))
    assert folded.endswith(body)


def test_fold_returns_text_without_frontmatter_or_foldable_keys() -> None:
    assert fold_apothem_metadata("# Just a body\n") == "# Just a body\n"
    plain = _doc('name: "x"\ndescription: "d"\n')
    assert fold_apothem_metadata(plain) == plain


def test_fold_leaves_block_scalar_and_empty_values_in_place() -> None:
    text = _doc('version: "1"\nupdated: >\n  folded\narchetype:\n')
    folded = fold_apothem_metadata(text)
    assert "updated: >\n  folded\n" in folded
    assert "archetype:\n" in folded
    assert _load(folded)["metadata"] == {"version": "1"}


def test_fold_rejects_an_existing_metadata_key() -> None:
    text = _doc('version: "1"\nmetadata:\n  a: "b"\n')
    with pytest.raises(ValueError, match="metadata"):
        fold_apothem_metadata(text)


def test_existing_metadata_without_fold_keys_is_not_an_error() -> None:
    text = _doc('metadata:\n  a: "b"\n')
    assert fold_apothem_metadata(text) == text


def test_drop_removes_apothem_keys_and_comments_only() -> None:
    body = "\n# Title\n\nversion: kept\n# kept\n"
    text = _doc(
        'name: "x"\nversion: "1"\n# why\nmaxTurns: 15\nnotes: |\n  # kept\n'
        "  version: kept\n",
        body,
    )
    once = drop_apothem_keys(text)
    assert once == _doc(
        'name: "x"\nmaxTurns: 15\nnotes: |\n  # kept\n  version: kept\n', body
    )
    assert drop_apothem_keys(once) == once
    assert drop_apothem_keys("# Just a body\n") == "# Just a body\n"


@pytest.mark.parametrize(
    "path", [*_COMMANDS, *_SKILLS], ids=lambda p: p.parent.name + "/" + p.name
)
def test_the_plugin_form_drops_only_the_apothem_keys(path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    emitted = claude_code_skill_text(source)
    expected = _load(source)
    for key in METADATA_KEYS:
        expected.pop(key, None)
    if "userInvocable" in expected:
        expected["user-invocable"] = expected.pop("userInvocable")
    assert _load(emitted) == expected
    assert emitted.endswith(split_frontmatter(source)[1])  # type: ignore[index]


def _shared_text(text: str) -> str:
    return _native_skill_emission(SHARED_EMISSION, text)[0]


def test_user_invocable_rename_composes_with_the_fold() -> None:
    text = _doc('name: "x"\nversion: "1"\nuserInvocable: false\n')
    emitted = _shared_text(text)
    fields = _load(emitted)
    assert fields["user-invocable"] is False
    assert "userInvocable" not in fields
    assert fields["metadata"] == {"version": "1"}


def test_other_harnesses_get_the_source_with_the_native_key_name() -> None:
    text = _doc('name: "x"\nversion: "1"\nuserInvocable: false\n')
    native = _doc('name: "x"\nversion: "1"\nuser-invocable: false\n')
    for harness in ("opencode", "codex", "kimi_code"):
        assert _native_skill_emission(harness, text)[0] == native


def _unfold(emitted: str) -> dict[str, object]:
    """Return the installed frontmatter with its fields named as in the source."""
    fields = _load(emitted)
    metadata = fields.pop("metadata", {})
    assert isinstance(metadata, dict)
    if "user-invocable" in fields:
        fields["userInvocable"] = fields.pop("user-invocable")
    fields.update(metadata)
    return fields


@pytest.mark.parametrize(
    "path", [*_COMMANDS, *_SKILLS], ids=lambda p: p.parent.name + "/" + p.name
)
def test_corpus_fold_keeps_every_key_and_value(path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    emitted = _shared_text(source)
    fields = _load(emitted)
    for key in METADATA_KEYS:
        assert key not in fields
    metadata = fields["metadata"]
    assert isinstance(metadata, dict)
    assert all(isinstance(v, str) for v in metadata.values())
    short = metadata.pop("short-description")
    assert short == short_description(str(fields["description"]))
    assert list(metadata) == [k for k in METADATA_KEYS if k in metadata]
    unfolded = _unfold(emitted)
    assert unfolded.pop("short-description") == short
    assert unfolded == _load(source)
    assert emitted.endswith(split_frontmatter(source)[1])  # type: ignore[index]


@pytest.mark.parametrize(
    ("description", "short"),
    [
        (
            "Tests one unit: edges, failures. Use for 'write tests' or 'cover x'.",
            "Tests one unit. Use for 'write tests'.",
        ),
        (
            "Writes a report (cited), then a PDF. Use for 'write up'. Slides: deck.",
            "Writes a report. Use for 'write up'.",
        ),
        (
            "Takes a defect to a fix: size, reproduce. Manual only.",
            "Takes a defect to a fix: size, reproduce.",
        ),
        ("One sentence", "One sentence."),
    ],
)
def test_the_short_description_keeps_the_first_request(
    description: str, short: str
) -> None:
    """Muse Code shows it in place of a description that it would cut."""
    assert short_description(description) == short


def test_the_first_map_entries_are_the_given_ones() -> None:
    text = _doc('name: "x"\nversion: "1"\n')
    folded = fold_apothem_metadata(text, {"short-description": 'Say "x": y'})
    assert folded == _doc(
        'name: "x"\nmetadata:\n  short-description: "Say \\"x\\": y"\n  version: "1"\n'
    )
