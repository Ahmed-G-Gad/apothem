"""The logic and operations check is a real part of the pre-emission gate.

``rules/logic-vigilance.md`` says the gate carries its check. That claim holds
only while bar 3 of ``rules/pre-emission-gate-bars.md`` and dimension 2 of
``rules/ten-dimension-check-dimensions.md`` name the rule, and while the
reviewer surfaces that judge other work cite it. This module fails when any
of those links is dropped.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Final

import pytest

_SRC: Final[Path] = Path(__file__).resolve().parents[2] / "src" / "apothem"
_RULES: Final[Path] = _SRC / "rules"
_CITATION: Final[str] = "rules/logic-vigilance.md"

#: Surfaces whose job is to judge other work; each applies the check.
REVIEWERS: Final[tuple[str, ...]] = (
    "agents/quality-gate.md",
    "agents/design-critic.md",
    "agents/fact-checker.md",
    "agents/convention-auditor.md",
    "agents/refactor-surgeon.md",
    "commands/architecture-review.md",
    "commands/code-audit.md",
    "commands/docs-review.md",
    "commands/plan-audit.md",
    "commands/plan-review.md",
    "commands/research-review.md",
    "commands/security-audit.md",
)


def _read(path: Path) -> str:
    return path.read_bytes().decode("utf-8")


def _bar_row(number: int) -> str:
    text = _read(_RULES / "pre-emission-gate-bars.md")
    match = re.search(rf"^\| {number} \| M{number} — .*$", text, re.MULTILINE)
    assert match is not None, f"bar {number} row not found"
    return match.group(0)


def test_bar_three_carries_the_logic_check() -> None:
    row = _bar_row(3)
    assert _CITATION in row
    assert "dimension 2" in row


def test_dimension_two_names_the_logic_check() -> None:
    text = _read(_RULES / "ten-dimension-check-dimensions.md")
    match = re.search(r"^2\. \*\*Consistency.*$", text, re.MULTILINE)
    assert match is not None
    assert _CITATION in match.group(0)


def test_the_rule_points_at_the_bar_that_carries_it() -> None:
    text = _read(_RULES / "logic-vigilance.md")
    assert "`rules/pre-emission-gate-bars.md` (bar 3" in text


@pytest.mark.parametrize("relative", REVIEWERS)
def test_reviewer_surface_cites_the_rule(relative: str) -> None:
    assert _CITATION in _read(_SRC / relative), relative


def test_code_audit_has_a_logic_phase_with_severities() -> None:
    text = _read(_SRC / "commands" / "code-audit.md")
    match = re.search(r"^### Phase 4b — Logic.*?(?=^### )", text, re.M | re.S)
    assert match is not None
    phase = match.group(0)
    assert _CITATION in phase
    assert "**HIGH**" in phase
    assert "**MEDIUM**" in phase
    assert "architecture, logic, all}" in text
