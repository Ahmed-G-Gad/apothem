# SPDX-License-Identifier: MIT

"""The plan commands agree with the plan schema and resolve a missing suite.

Slash commands are Markdown read by the model, so these tests pin the contract
text: ``/plan-spec --quick`` writes every field ``plan.schema.json`` requires
and the canonical ``.gitignore`` snippet, and the stage commands that take an
optional suite path say how they pick one and what they do when the project
has no suite at all, instead of sending the user to a later stage's
predecessor.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
_COMMANDS = _ROOT / "src" / "apothem" / "commands"
_SCHEMA = _ROOT / "src" / "apothem" / "schemas" / "plan.schema.json"


def _read(name: str) -> str:
    return re.sub(r"\s+", " ", (_COMMANDS / f"{name}.md").read_text(encoding="utf-8"))


def _quick_frontmatter_step() -> str:
    text = _read("plan-spec")
    start = text.index("**Write the plan file with frontmatter.**")
    return text[start : text.index("6. **", start)]


def test_quick_mode_writes_every_required_schema_field() -> None:
    required = json.loads(_SCHEMA.read_text(encoding="utf-8"))["required"]
    step = _quick_frontmatter_step()
    missing = [name for name in required if f"`{name}`" not in step]
    assert missing == []
    assert "forward-reference" not in step
    assert "`name` (the slug)" not in step


@pytest.mark.parametrize("command", ["plan-spec", "plan-generate", "research-spec"])
def test_gitignore_step_names_the_canonical_snippet(command: str) -> None:
    text = _read(command)
    assert "`.apothem/*`" in text
    assert "`!.apothem/.keep`" in text
    assert "for the `.plans/` ignore" not in text
    assert "`.apothem/plans/` ignore" not in text


_NO_SUITE_LINE = "No plan suite found under <project-root>/.apothem/plans/"
_SUITE_COMMANDS = ["plan-execute", "plan-design", "plan-review", "plan-status"]


@pytest.mark.parametrize("command", _SUITE_COMMANDS)
def test_no_suite_points_at_the_first_stage(command: str) -> None:
    text = _read(command)
    assert _NO_SUITE_LINE in text
    assert "run /plan-spec" in text


@pytest.mark.parametrize("command", _SUITE_COMMANDS)
def test_an_omitted_suite_path_has_a_resolution_rule(command: str) -> None:
    assert "most recently modified suite" in _read(command)


@pytest.mark.parametrize("command", ["plan-execute", "plan-design", "plan-review"])
def test_no_suite_check_runs_before_the_predecessor_gate(command: str) -> None:
    text = _read(command)
    gate = text.index("## Sequence Gate")
    assert gate < text.index(_NO_SUITE_LINE) < text.index("Blocked: run /", gate)


def test_plan_status_reports_instead_of_stopping() -> None:
    text = _read("plan-status")
    step = text[text.index("### Step 1: Load State") : text.index("### Step 2")]
    assert "STOP" not in step
