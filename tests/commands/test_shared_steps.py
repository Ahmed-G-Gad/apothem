"""Steps that several commands, skills and agents must carry.

Each surface that changes things revises what depends on the change, each
orchestrator writes a trace, one diagnosis path reads it, leftovers reach the
open-items file, and a surface that overlaps an installed tool hands over to
it. These tests fail when one of those steps is dropped from a surface.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Final

import pytest

from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver_types import names_left_out
from apothem.lib.harness_builtin_names import writes_bare_names
from apothem.lib.propagation import load_manifest

_SRC: Final[Path] = Path(__file__).resolve().parents[2] / "src" / "apothem"
_GOAL_WORKFLOW: Final[str] = "skills/dev-toolkit/references/goal-workflow.md"


def _read(relative: str) -> str:
    return (_SRC / relative).read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "relative",
    [
        "commands/plan-execute.md",
        "commands/release.md",
        "commands/research-analysis.md",
        "commands/research-design.md",
        "commands/research-spec.md",
        "commands/research-synthesis.md",
        "commands/research-theory.md",
        "agents/refactor-surgeon.md",
        _GOAL_WORKFLOW,
    ],
)
def test_changing_surfaces_revise_every_dependent(relative: str) -> None:
    text = _read(relative)
    assert re.search(r"revise (every )?dependent", text, re.IGNORECASE)
    assert "rules/propagation.md" in text


def test_plan_execute_revises_dependents_before_the_commit() -> None:
    text = _read("commands/plan-execute.md")
    assert text.index("Revise every dependent:**") < text.index("**3.6 — Commit")


@pytest.mark.parametrize(
    "relative",
    [
        "commands/audit.md",
        "commands/elevate.md",
        "commands/eval.md",
        "commands/plan.md",
        "commands/plan-execute.md",
        "commands/research.md",
        "skills/dev-toolkit/SKILL.md",
        _GOAL_WORKFLOW,
    ],
)
def test_multi_step_surfaces_write_a_trace(relative: str) -> None:
    text = _read(relative)
    assert ".apothem/traces/" in text
    assert "rules/goal-plan-action.md` §3" in text


@pytest.mark.parametrize(
    "relative",
    [
        "commands/eval.md",
        "commands/research.md",
        "skills/dev-toolkit/SKILL.md",
        "skills/eval-harness/SKILL.md",
    ],
)
def test_failure_work_starts_from_the_trace(relative: str) -> None:
    assert "python -m apothem.lib.tracing summarize --run-id" in _read(relative)


@pytest.mark.parametrize(
    "relative",
    [
        "commands/plan-execute.md",
        "commands/plan-verify.md",
        "commands/research.md",
        _GOAL_WORKFLOW,
    ],
)
def test_leftovers_reach_the_open_items_file(relative: str) -> None:
    assert "<project-root>/.apothem/open-items.md" in _read(relative)


@pytest.mark.parametrize(
    "relative",
    [
        "commands/release.md",
        "commands/research-disseminate.md",
        "skills/incident-runbook/SKILL.md",
    ],
)
def test_signal_sources_write_the_signal_file(relative: str) -> None:
    text = _read(relative)
    assert "append one dated entry to `<project-root>/.apothem/signals.md`" in text
    assert "`open`" in text


@pytest.mark.parametrize(
    "relative",
    [
        "agents/design-critic.md",
        "agents/mcp-builder.md",
        "commands/a11y-audit.md",
        "commands/research-sources.md",
        "commands/security-audit.md",
        "commands/threat-model-audit.md",
        "skills/dev-toolkit/SKILL.md",
        "skills/ui-design/references/surface-classes.md",
    ],
)
def test_overlapping_surfaces_hand_over_to_an_installed_tool(relative: str) -> None:
    text = " ".join(_read(relative).split())
    assert re.search(r"installed skill, plugin or agent", text)
    assert "name it" in text


@pytest.mark.parametrize(
    "relative", ["commands/plan.md", "commands/plan-spec.md", _GOAL_WORKFLOW]
)
def test_new_work_starts_from_adopted_work(relative: str) -> None:
    text = _read(relative)
    assert "<project-root>/.apothem/adopted/" in text
    assert "`REPORT.md`" in text


@pytest.mark.parametrize(
    ("skill", "default"),
    [
        ("dependency-upgrade", 1500),
        ("incident-runbook", 800),
        ("refactor-extract", 500),
        ("secret-rotation", 800),
        ("test-authoring", 800),
    ],
)
def test_response_caps_name_their_setting(skill: str, default: int) -> None:
    cap = f"`agents.return_contract_tokens` setting for `{skill}` (default {default})"
    assert cap in _read(f"skills/{skill}/SKILL.md")


@pytest.mark.parametrize(
    "relative",
    [
        "commands/plan-generate.md",
        "skills/plan-suite/plan-review-workflow.md",
        "skills/plan-suite/template-mandates.md",
        "skills/plan-suite/template-preamble.md",
    ],
)
def test_phase_limits_name_their_settings(relative: str) -> None:
    text = _read(relative)
    for name in ("phase_max_tasks", "phase_max_files", "phase_max_tokens"):
        assert f"`plan.{name}`" in text


def test_plan_doc_defines_every_scope_value() -> None:
    text = _read("commands/plan-doc.md")
    hint = re.search(r"--scope ([a-z|]+)\]", text)
    assert hint is not None
    row = next(line for line in text.splitlines() if line.startswith("| `--scope"))
    for value in hint.group(1).split("|"):
        assert f"`{value}`:" in row, value


def test_the_goal_command_and_skill_mode_share_one_workflow() -> None:
    assert _GOAL_WORKFLOW in _read("commands/goal.md")
    skill = _read("skills/dev-toolkit/SKILL.md")
    assert "### Mode: goal" in skill
    assert "references/goal-workflow.md" in skill


def test_every_install_that_leaves_goal_out_carries_the_workflow() -> None:
    """Where ``/goal`` is left out, the skill that holds its workflow is not."""
    checked = 0
    for harness, rules in load_manifest().items():
        named = [entry for entry in rules.install if writes_bare_names(entry)]
        if not any("goal" in names_left_out(e, rules, harness) for e in named):
            continue
        skills = [entry for entry in named if entry.source.rstrip("/") == "skills"]
        assert any(
            "dev-toolkit" not in names_left_out(entry, rules, harness)
            for entry in skills
        ), harness
        checked += 1
    assert checked > 0


def test_an_install_without_the_goal_command_writes_the_workflow(
    tmp_path: Path,
) -> None:
    install_driver.run_install("qwen_code", harness_root=tmp_path)
    assert not (tmp_path / "commands" / "goal.md").exists()
    written = tmp_path / _GOAL_WORKFLOW
    assert "PASS/BLOCKED table" in written.read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "path",
    [
        "commands/plan-design.md",
        "commands/plan-execute.md",
        "commands/plan-generate.md",
        "commands/plan-review.md",
        "skills/plan-suite/plan-review-workflow.md",
    ],
)
def test_agent_return_budgets_name_their_setting(path: str) -> None:
    text = _read(path)
    assert "`agents.return_contract_tokens`" in text
    assert not re.search(r"max \d+ tokens|\d-failure escalation", text)


def _content_files() -> list[Path]:
    folders = ("agents", "commands", "output-styles", "skills")
    return sorted(path for name in folders for path in (_SRC / name).rglob("*.md"))


def test_limits_are_not_written_as_bare_numbers() -> None:
    """A size limit beside no setting ignores the value the user chose."""
    bare = re.compile(
        r"≤ ?\d+ (?:unrelated )?(?:task|file|token)"
        r"|(?:exceed(?:s|ing)?|above) \d+ lines"
        r"|(?:after )?every \d+ (?:task|file|phase)s"
        r"|turn ceiling of \d+"
        r"|(?:older than|within|past|exceeds?) 90 days"
    )
    found = [
        f"{path.relative_to(_SRC).as_posix()}: {match.group()}"
        for path in _content_files()
        for match in bare.finditer(path.read_text(encoding="utf-8"))
    ]
    assert found == []


@pytest.mark.parametrize(
    ("relative", "setting"),
    [
        ("commands/plan-execute.md", "plan.progress_every_tasks"),
        ("rules/agent-capability-discipline-matrix.md", "audit.freshness_days"),
        ("rules/harness-adapter-shape-schemas.md", "audit.freshness_days"),
        ("skills/knowledge-wiki/references/drift-and-hubs.md", "memory.hub_report"),
        ("skills/paper-toolkit/SKILL.md", "research.compare_max_papers"),
        ("skills/ui-design/references/direction-and-themes.md", "ui.direction_rounds"),
        ("skills/ui-design/references/review-protocols.md", "ui.review_findings"),
    ],
)
def test_a_limit_names_the_setting_that_changes_it(relative: str, setting: str) -> None:
    assert f"`{setting}" in _read(relative)


@pytest.mark.parametrize(
    "path",
    sorted((_SRC / "agents").glob("[!R]*.md")),
    ids=lambda path: path.stem,
)
def test_every_agent_states_its_shipped_turn_ceiling(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    shipped = re.search(r"^maxTurns: (\d+)$", text, re.MULTILINE)
    assert shipped is not None
    assert f"`agents.max_turns` setting (default {shipped.group(1)})" in text


_REVIEW_FOLDER: Final[str] = ".apothem/plans/<YYYY-MM-DD>-review-<slug>/"


@pytest.mark.parametrize(
    "command",
    [
        "a11y-audit",
        "architecture-review",
        "audit",
        "code-audit",
        "dependency-audit",
        "docs-review",
        "elevate",
        "eval",
        "freshify",
        "security-audit",
        "supply-chain-audit",
        "test-suite",
        "threat-model-audit",
        "ux-review",
    ],
)
def test_a_review_with_no_suite_has_one_home(command: str) -> None:
    text = _read(f"commands/{command}.md")
    assert _REVIEW_FOLDER in text
    assert "In a git project, before the first write, run `git check-ignore" in text
    assert "`rules/canonical-layout.md` §8" in text
    assert "the target's `_inputs/" not in text


def test_the_layout_rule_defines_the_review_folder() -> None:
    text = _read("rules/canonical-layout.md")
    assert "**Reviews with no suite.**" in text
    assert "git check-ignore" in text


def test_the_plan_check_reads_the_text_quality_dimensions() -> None:
    dimensions = "skills/document-authoring/references/quality-dimensions.md"
    assert dimensions in _read("commands/plan-verify.md")
    assert "plan-verify" in _read(dimensions)


@pytest.mark.parametrize("relative", ["commands/plan.md", _GOAL_WORKFLOW])
def test_an_opted_in_run_takes_up_open_signals(relative: str) -> None:
    text = _read(relative)
    assert "opted into taking signals" in text
    assert "§7.5.1" in text


def test_plan_execute_builds_work_of_any_field() -> None:
    text = _read("commands/plan-execute.md")
    assert "code-bearing" not in text
    assert "**Changes committed (this phase):**" in text


def test_no_table_row_is_cut_off_from_its_table() -> None:
    """A blank line ends a table, so rows after it need their own header."""
    found = []
    for path in _content_files():
        lines = path.read_text(encoding="utf-8").splitlines()
        fenced = False
        for index, line in enumerate(lines):
            if line.lstrip().startswith("```"):
                fenced = not fenced
            if fenced or index < 2 or not line.startswith("|"):
                continue
            after_gap = not lines[index - 1].strip()
            below = lines[index + 1] if index + 1 < len(lines) else ""
            if after_gap and not re.match(r"\|[ :|-]+\|\s*$", below):
                found.append(f"{path.relative_to(_SRC).as_posix()}:{index + 1}")
    assert found == []


def test_the_security_audit_keeps_what_a_scanner_leaves_out() -> None:
    text = _read("commands/security-audit.md")
    kept = next(line for line in text.splitlines() if "This command then keeps" in line)
    for check in ("input-validation walk", "logic check", "did not cover"):
        assert check in kept, check
    dispatch = next(line for line in text.splitlines() if "by default dispatch" in line)
    assert "Unless an installed scanner took the scan" in dispatch


@pytest.mark.parametrize(
    ("relative", "marker"),
    [
        ("commands/plan-execute.md", "Deploy a Quality Team"),
        ("skills/plan-suite/plan-review-workflow.md", "**4.3 — Standards.**"),
    ],
)
def test_plan_checks_come_from_the_discipline_profile(
    relative: str, marker: str
) -> None:
    line = next(line for line in _read(relative).splitlines() if marker in line)
    assert line.index("discipline profile") < line.index("For software")


def test_plan_files_name_deliverables_of_any_field() -> None:
    paths = [
        _SRC / "commands" / "plan-execute.md",
        *sorted((_SRC / "skills" / "plan-suite").glob("*.md")),
    ]
    for path in paths:
        assert "codebase deliverable" not in path.read_text(encoding="utf-8"), path


def test_plan_helper_scripts_stay_with_their_phase() -> None:
    text = _read("skills/plan-suite/template-protocol.md")
    assert "stays in the folder of the phase that uses it" in text
    assert "_outputs/scripts/" not in text


def test_an_eval_starts_from_the_failures_already_seen() -> None:
    text = _read("skills/eval-harness/SKILL.md")
    assert text.index("before writing any scorer") < text.index("Define a scorer")


def test_the_readiness_check_compares_claims_with_the_evidence() -> None:
    text = _read("skills/research-suite/references/submission-readiness.md")
    assert "correct each one that grew stronger" in text
    assert "against its registration line by line" in text


def test_the_design_skill_opens_with_its_hand_over_step() -> None:
    text = _read("skills/ui-design/SKILL.md")
    assert 'surface-classes.md`, "Hand over first"' in text
    assert "## Hand over first" in _read(
        "skills/ui-design/references/surface-classes.md"
    )
