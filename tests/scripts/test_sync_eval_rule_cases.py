"""The eval cases that carry a rule or an output style follow their source."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_SCRIPTS_DEV = Path(__file__).resolve().parents[2] / "scripts" / "dev"
if str(_SCRIPTS_DEV) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DEV))

import sync_eval_rule_cases as sync_cases  # noqa: E402

_SOURCE = (
    '---\nname: "calm"\ndescription: "d"\n---\n\n# Calm\n\nNew text.\n\n'
    "## Bindings\n\n- **Drives →** x\n"
)


def _case(evals: Path, name: str, tags: str, text: str = "Old text.") -> Path:
    """Write a case whose system prompt is *text*, and return its prompt file."""
    prompt = evals / name / "prompt.md"
    prompt.parent.mkdir(parents=True)
    prompt.write_text(
        f"---\ntags: [{tags}]\nappend_system_prompt: |\n  {text}\n---\n\nAsk.\n",
        encoding="utf-8",
        newline="\n",
    )
    return prompt


def _styles(tmp_path: Path) -> Path:
    styles = tmp_path / "output-styles"
    styles.mkdir()
    (styles / "calm.md").write_text(_SOURCE, encoding="utf-8", newline="\n")
    return styles


def test_an_output_style_case_is_rewritten_from_its_style(tmp_path: Path) -> None:
    styles = _styles(tmp_path)
    evals = tmp_path / "evals"
    prompt = _case(evals, "calm", "'class:output-style', 'component:output-style-calm'")
    before = prompt.read_text(encoding="utf-8")

    assert len(sync_cases.sync_output_styles(evals, styles, check=True)) == 1
    assert prompt.read_text(encoding="utf-8") == before

    assert len(sync_cases.sync_output_styles(evals, styles, check=False)) == 1
    fields, body = sync_cases.split_markdown(prompt)
    assert fields["append_system_prompt"].strip() == "# Calm\n\nNew text."
    assert body == "\nAsk.\n"
    assert sync_cases.sync_output_styles(evals, styles, check=True) == []


def test_a_rule_case_is_left_to_the_rule_sync(tmp_path: Path) -> None:
    evals = tmp_path / "evals"
    _case(evals, "pair", "'rule:calm', 'condition:rule-on'")
    assert sync_cases.output_style_cases(evals) == []
    assert [name for _path, name in sync_cases.rule_on_cases(evals)] == ["calm"]


def test_a_missing_style_is_reported(tmp_path: Path) -> None:
    evals = tmp_path / "evals"
    _case(evals, "gone", "'class:output-style', 'component:output-style-gone'")
    (line,) = sync_cases.sync_output_styles(evals, _styles(tmp_path), check=False)
    assert "gone.md" in line


def test_a_case_that_names_no_style_is_an_error(tmp_path: Path) -> None:
    evals = tmp_path / "evals"
    _case(evals, "anonymous", "'class:output-style'")
    with pytest.raises(ValueError, match="exactly one"):
        sync_cases.output_style_cases(evals)
