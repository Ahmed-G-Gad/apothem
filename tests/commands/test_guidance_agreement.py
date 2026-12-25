"""Commands and references that must agree with the rule they cite.

A rule states the behavior once. A command, template or reference that still
orders the opposite wins in practice, because the agent reads it last.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Final

import pytest

_SRC: Final[Path] = Path(__file__).resolve().parents[2] / "src" / "apothem"
_SUGGEST: Final[str] = "rules/persistent-conventions-vigilance-checklist.md` §2"


def _read(relative: str) -> str:
    return " ".join((_SRC / relative).read_text(encoding="utf-8").split())


@pytest.mark.parametrize(
    "relative",
    [
        "commands/plan-execute.md",
        "commands/plan-generate.md",
        "skills/plan-suite/plan-review-workflow.md",
        "skills/plan-suite/template-preamble.md",
        "skills/research-suite/research-template.md",
        "rules/operational-mandates.md",
        "rules/operational-mandates-expanded.md",
    ],
)
def test_artifacts_are_suggested_never_created_unasked(relative: str) -> None:
    text = _read(relative)
    assert _SUGGEST in text
    for order in (
        "create/evolve",
        "create / evolve",
        "Create or Evolve Artifacts",
        "evolve the covering artifact",
        "evolve the appropriate artifact",
        "graduate to skills",
    ):
        assert order not in text


def test_no_command_repeats_the_whole_gate_after_one_failed_bar() -> None:
    assert "check again the failed bars" in _read("rules/pre-emission-gate-bars.md")
    offenders = [
        path.name
        for path in sorted((_SRC / "commands").glob("*.md"))
        if any(
            phrase in path.read_text(encoding="utf-8")
            for phrase in ("failed bar and run the gate again", "· re-run the gate")
        )
    ]
    assert offenders == []


def test_the_pilot_condition_is_the_same_in_the_command_and_its_reference() -> None:
    scaffold = _read("skills/research-suite/references/experiment-program-scaffold.md")
    assert "not already fixed by the design" in _read("commands/research-experiment.md")
    assert "unless the design or cited prior work already fixes them" in scaffold
    assert "A skipped pilot is recorded" in scaffold


def test_smart_is_the_default_form_for_aims_not_the_only_one() -> None:
    text = _read("commands/research-proposal.md")
    assert "SMART Aims Hierarchy" not in text
    assert "`## §2 Aims Hierarchy` (in the funder's or field's form" in text
    # The one place that names the hierarchy SMART states when it applies.
    assert text.count("SMART aims hierarchy") == 1
    assert "Where neither sets one, express the objectives as a **SMART" in text


@pytest.mark.parametrize(
    ("relative", "phrase"),
    [
        ("skills/ui-design/SKILL.md", "A small job, or a host that cannot run"),
        (
            "skills/ui-design/references/pre-delivery-checklist.md",
            "The same-thread route is for a small job",
        ),
        ("commands/code-audit.md", "For a small sweep, or without agent dispatch"),
    ],
)
def test_a_small_job_may_stay_in_the_main_thread(relative: str, phrase: str) -> None:
    text = _read(relative)
    assert phrase in text
    assert "MUST dispatch the `design-critic`" not in text


#: Wording that asks about every ambiguity, or right after one failed fetch.
_ASK_ALWAYS: Final[tuple[str, ...]] = (
    r"for any ambigu",
    r"for ANY vagueness",
    r"ask immediately",
    r"structured inquiry immediately",
    r"every ambiguity surfaces",
    r"(?:surface|route) every ambiguity",
    r"every (?:[\w/, -]*)ambiguity routes through",
    r"on any uncertainty about",
    r"STOP and request the full source",
    r"(?:every|all) branch-points?(?:, deletions?,)? and judgment-calls?",
)


def test_nothing_asks_about_every_ambiguity_or_after_one_failed_fetch() -> None:
    """The evidence settles what it can; only the rest is asked."""
    pattern = re.compile("|".join(_ASK_ALWAYS), re.IGNORECASE)
    found = [
        f"{path.relative_to(_SRC).as_posix()}:{number}: {match.group()}"
        for path in sorted(_SRC.rglob("*.md"))
        if "_vendor" not in path.parts
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        for match in pattern.finditer(line)
    ]
    assert found == []


@pytest.mark.parametrize(
    "relative",
    [
        "skills/plan-suite/template-mandates.md",
        "skills/plan-suite/template-preamble.md",
        "commands/plan-execute.md",
        "rules/operational-mandates-expanded.md",
    ],
)
def test_required_categories_are_always_asked(relative: str) -> None:
    text = _read(relative)
    assert "always for the required categories of `rules/authority-inquiry.md`" in text


def test_change_now_describes_what_the_command_does() -> None:
    text = _read("commands/plan-spec.md")
    assert "rather than as authoritative spec" not in text
    assert "re-runs Phases 4\u20136 on the affected parts before handoff" in text
