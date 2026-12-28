"""Wiring checks for the readiness, conformance and docs stages of ``/plan``.

``/plan-verify`` and ``/plan-doc`` join the ``/plan`` chain on both sides of
``/plan-execute``. These tests pin each place the chain is declared so a stage
added to one surface and missed on another fails here: the orchestrator's
``--from`` values and stage chain, the handoff-manifest enums, the next-step
validator's stage pattern, the plan-suite skill's stage list and template, and
the separate readiness, conformance and closing verdict files.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Final

import yaml

from apothem.conformity import plan_next_step_consistency_grep as next_step

_REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
_SRC: Final[Path] = _REPO_ROOT / "src" / "apothem"
_PLAN: Final[Path] = _SRC / "commands" / "plan.md"
_MANIFEST: Final[Path] = _SRC / "templates" / "handoff-manifest.yaml"
_SKILL: Final[Path] = _SRC / "skills" / "plan-suite" / "SKILL.md"
_TEMPLATE: Final[Path] = _SRC / "skills" / "plan-suite" / "master-template.md"
_COMMANDS: Final[Path] = _SRC / "commands"
_PLANS_PAGE: Final[Path] = (
    _REPO_ROOT / "site" / "content" / "docs" / "reference" / "plans-discipline.mdx"
)
_READINESS: Final[str] = "_outputs/verify/readiness.md"
_CONFORMANCE: Final[str] = "_outputs/verify/conformance.md"
_CLOSING: Final[str] = "_outputs/verify/closing.md"

# The pipeline stages in run order. `plan-verify` runs three times (readiness,
# conformance, closing) but is one stage command.
_PIPELINE: Final[tuple[str, ...]] = (
    "plan-spec",
    "plan-generate",
    "plan-review",
    "plan-design",
    "plan-verify",
    "plan-execute",
    "plan-doc",
)


def _plan_text() -> str:
    return _PLAN.read_text(encoding="utf-8")


def _template_text() -> str:
    """Return the plan-suite template: the entry index, then each linked part.

    ``master-template.md`` is an index; the template's sections live in the
    sibling files it links, read here in the order the index links them.
    """
    index = _TEMPLATE.read_text(encoding="utf-8")
    parts: list[str] = [index]
    for name in dict.fromkeys(re.findall(r"\]\((template-[a-z-]+\.md)\)", index)):
        parts.append((_TEMPLATE.parent / name).read_text(encoding="utf-8"))
    return "\n".join(parts)


def test_template_index_links_every_part() -> None:
    index = _TEMPLATE.read_text(encoding="utf-8")
    linked = set(re.findall(r"\]\((template-[a-z-]+\.md)\)", index))
    on_disk = {path.name for path in _TEMPLATE.parent.glob("template-*.md")}
    assert linked == on_disk


def _from_values() -> list[str]:
    match = re.search(r"--from ([a-z|]+)\]", _plan_text())
    assert match is not None, "plan.md argument-hint carries no --from values"
    return match.group(1).split("|")


def test_from_values_follow_the_pipeline_order() -> None:
    """``--from`` lists every stage in run order; it also orders the docs nav."""
    assert _from_values() == [stage.removeprefix("plan-") for stage in _PIPELINE]


def test_from_inputs_row_matches_the_argument_hint() -> None:
    escaped = "\\|".join(_from_values())
    assert f"`--from {escaped}`" in _plan_text()


def test_decompose_step_names_verify_around_execute() -> None:
    text = _plan_text()
    step = text[text.index("2. **Decompose the pipeline**") :]
    step = step[: step.index("\n3. ")]
    chain = re.findall(r"/plan-[a-z]+(?: \([a-z]+\))?", step)
    assert chain[:9] == [
        "/plan-spec",
        "/plan-generate",
        "/plan-review",
        "/plan-design",
        "/plan-verify (readiness)",
        "/plan-execute",
        "/plan-verify (conformance)",
        "/plan-doc",
        "/plan-verify (closing)",
    ]


def test_plan_drives_every_pipeline_stage() -> None:
    text = _plan_text()
    drives = next(line for line in text.splitlines() if line.startswith("- **Drives"))
    for stage in _PIPELINE:
        assert f"`commands/{stage}.md`" in drives, stage


def _manifest() -> dict[str, object]:
    data = yaml.safe_load(_MANIFEST.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def test_manifest_command_enum_covers_every_stage() -> None:
    command = _manifest()["command"]
    assert isinstance(command, dict)
    enum = command["enum"]
    # Two writers sit outside the stage chain: /plan-status reports against the
    # manifest and /plan-amend records its amendment time at any point.
    off_chain = {"plan-status", "plan-amend"}
    assert [stage for stage in enum if stage not in off_chain] == list(_PIPELINE)
    assert off_chain <= set(enum)


def test_manifest_deferred_by_enum_covers_every_stage() -> None:
    placeholders = _manifest()["placeholders"]
    assert isinstance(placeholders, dict)
    prop = placeholders["items"]["properties"]["deferred-by-command"]
    assert prop["enum"] == list(_PIPELINE)


def test_manifest_keeps_one_verify_entry_per_mode() -> None:
    block = _manifest()["plan_verify"]
    assert isinstance(block, dict)
    props = block["properties"]
    readiness = props["readiness"]["properties"]
    conformance = props["conformance"]["properties"]
    assert readiness["verdict"]["enum"] == ["READY", "DIVERGES", "BLOCKED"]
    assert conformance["verdict"]["enum"] == ["CONFORMS", "DIVERGES", "BLOCKED"]
    for entry in (readiness, conformance):
        assert "checked_at" in entry
        assert "verdict_path" in entry
    assert _READINESS in readiness["verdict_path"]["description"]
    assert _CONFORMANCE in conformance["verdict_path"]["description"]


def test_manifest_records_the_last_amendment() -> None:
    block = _manifest()["plan_amend"]
    assert isinstance(block, dict)
    assert block["properties"]["amended_at"]["format"] == "iso8601"


def test_next_step_validator_knows_every_pipeline_stage() -> None:
    for stage in _PIPELINE:
        line = f"Run `/{stage}` next."
        assert next_step._first_stage([line]) == f"/{stage}", stage


def test_plan_suite_skill_lists_the_new_stages() -> None:
    text = _SKILL.read_text(encoding="utf-8")
    for stage in ("plan-verify", "plan-doc"):
        assert f"commands/{stage}.md" in text, stage


def _flat(path: Path) -> str:
    return re.sub(r"\s+", " ", path.read_text(encoding="utf-8"))


def _flat_template() -> str:
    return re.sub(r"\s+", " ", _template_text())


def _command(name: str) -> str:
    return _flat(_COMMANDS / f"{name}.md")


def _section(text: str, start: str, end: str) -> str:
    begin = text.index(start)
    return text[begin : text.index(end, begin + len(start))]


def test_verify_writes_one_verdict_file_per_mode() -> None:
    text = _command("plan-verify")
    assert _READINESS in text
    assert _CONFORMANCE in text
    assert _CLOSING in text
    assert "verify/verdict.md" not in text
    assert "mode: readiness | conformance | closing" in text
    assert "checked_at:" in text
    assert "never overwrites another mode's verdict" in text


def test_execute_gates_on_a_current_readiness_verdict_only() -> None:
    text = _command("plan-execute")
    gate = _section(text, "**Readiness verdict.**", "An explicit `--override`")
    assert _READINESS in gate
    assert "verify/verdict.md" not in text
    assert "never stands in for it" in gate
    assert "plan_amend.amended_at" in gate
    assert "stale verdict counts as absent" in gate


def test_full_suite_run_checks_conformance_before_the_next_phase() -> None:
    text = _command("plan-execute")
    step = _section(text, "- **Next phase exists (full-suite):**", "- **Final phase:**")
    assert step.index("conformance checks") < step.index("proceed to Step 1")
    assert _CONFORMANCE in step
    assert "On `DIVERGES` or `BLOCKED`, stop the run before the next phase" in step


def test_new_run_needs_a_current_conformance_verdict_for_the_previous_phase() -> None:
    """A run started after a stop never builds on an unchecked phase."""
    text = _command("plan-execute")
    gate = _section(
        text, "**Conformance of the previous phase.**", "An explicit `--override`"
    )
    assert _CONFORMANCE in gate
    assert "the phase immediately before the one being started" in gate
    assert "most recently completed phase" not in gate
    assert "first runs the `/plan-verify` conformance checks" in gate
    assert "Blocked: run /plan-verify --mode conformance first" in gate
    assert "Only a current `CONFORMS` verdict for the previous phase" in gate
    rules = _section(text, "## Critical Rules", "## Mandates")
    assert "whether the run continues from that phase or is a new invocation" in rules
    assert "the completed phase immediately before it" in rules


def test_a_phase_whose_own_check_diverged_can_be_re_run() -> None:
    """The re-execute choice for a diverged phase is not refused by its verdict."""
    text = _command("plan-execute")
    gate = _section(
        text, "**Conformance of the previous phase.**", "An explicit `--override`"
    )
    assert "The phase's own verdict never blocks it" in gate
    assert "ends with a new conformance check of the phase" in gate
    rules = _section(text, "## Critical Rules", "## Mandates")
    assert "never stops that phase from being re-run" in rules
    tree = _section(text, "## Decision Tree", "## Recommended Next Step")
    assert tree.index("Resolve{Phase argument given?}") < tree.index("PrevConf{")


def test_single_phase_run_checks_the_phase_it_built() -> None:
    text = _command("plan-execute")
    step = _section(
        text, "- **Single-phase invocation:**", "- **Next phase exists (full-suite):**"
    )
    assert _CONFORMANCE in step
    assert step.index("conformance checks for that phase") < step.index("then STOP")


def test_conformance_currency_rule_lives_in_verify() -> None:
    verify = _command("plan-verify")
    rule = _section(verify, "**When a verdict is current.**", "## Output")
    assert "its `phases:` line names that phase" in rule
    assert "newer than that phase's finish time" in rule
    assert "including EXPLORING, where no `REPORT.md` exists" in rule
    assert "A BLOCKED or SKIPPED phase is not executed" in rule
    execute = _command("plan-execute")
    tracker = _section(execute, "**8.3 — Progress Tracker:**", "**8.4")
    assert "carries the UTC time the phase finished" in tracker
    template = _flat_template()
    tm16 = _section(template, "### TM-16: Autonomous Execution", "### TM-17")
    assert "Sequence Gate requires a current `CONFORMS` verdict" in tm16
    assert "A single-phase invocation runs the conformance check" in tm16


def test_amend_records_the_time_execute_compares_against() -> None:
    text = _command("plan-amend")
    assert "plan_amend.amended_at" in text
    assert "now stale" in text


def test_doc_reads_the_conformance_verdict() -> None:
    text = _command("plan-doc")
    assert _CONFORMANCE in text
    gate = _section(text, "## Sequence Gate", "## Workflow")
    assert "current for every executed phase" in gate
    assert "names every executed phase" in gate
    assert "names every phase that has a `REPORT.md`" not in gate
    assert "never keeps a verdict from counting" in gate
    assert "recommend `/plan-verify --mode conformance`" in gate


def test_status_recommends_readiness_before_execute() -> None:
    text = _command("plan-status")
    rules = _section(text, "## Critical Rules", "## Mandates")
    assert rules.index("**Recommend `/plan-verify --mode readiness`**") < rules.index(
        "**Recommend `/plan-execute`**"
    )
    assert "only when the current readiness verdict reads `READY`" in rules
    assert "including an amendment made after some phases have run" in rules
    step = _section(text, "## Recommended Next Step", "## Bindings")
    assert "/plan-verify --mode readiness" in step
    assert "only when `_outputs/verify/readiness.md` reads `READY`" in step


def test_autonomous_run_names_the_draft_review_pause_and_its_flag() -> None:
    text = _plan_text()
    hint = re.search(r'^argument-hint: "([^"]+)"', text, re.M)
    assert hint is not None
    assert "[--no-draft-review]" in hint.group(1)
    row = next(
        line for line in text.splitlines() if line.startswith("| `--autonomous`")
    )
    assert "draft review" in row
    assert "`--no-draft-review`" in row
    assert re.search(r"^\| `--no-draft-review` \|", text, re.M)


def test_template_chain_and_registry_name_verify_and_doc() -> None:
    text = _flat_template()
    chain = _section(text, "### TM-19: Pipeline Orchestration", "### TM-20")
    order = ["`/plan-review`", "`/plan-verify --mode readiness`", "`/plan-execute`"]
    positions = [chain.index(token) for token in order]
    assert positions == sorted(positions)
    assert chain.index("`/plan-verify --mode conformance`") < chain.index("`/plan-doc`")
    assert chain.index("`/plan-doc`") < chain.index("`/plan-verify --mode closing`")
    registry = _section(text, "## 7. Agent Skills Registry", "## 8.")
    for command in ("`/plan-verify`", "`/plan-doc`"):
        assert command in registry, command
    quick_start = _section(text, "### 8.1 Quick Start", "### 8.2")
    assert quick_start.index("/plan-verify --mode readiness") < quick_start.index(
        "`/plan-execute`"
    )
    assert "/plan-doc" in quick_start


def test_template_and_docs_page_agree_on_the_suite_layout() -> None:
    template = _template_text()
    page = _PLANS_PAGE.read_text(encoding="utf-8")
    for folder in ("_decisions/", "_evidence/", "_handoffs/"):
        assert folder not in template, folder
        assert folder not in page, folder
    for name in ("readiness.md", "conformance.md", "closing.md", "findings.md"):
        assert name in template, name
        assert name in page, name


def test_verify_closes_the_pipeline_after_doc() -> None:
    """``/plan-verify --mode closing`` is the final gate, after ``/plan-doc``."""
    verify = _command("plan-verify")
    hint = re.search(r'argument-hint: "([^"]+)"', verify)
    assert hint is not None
    assert "readiness|conformance|closing|both" in hint.group(1)
    assert "### Closing check" in verify
    assert "Blocked: run /plan-doc first" in verify
    step = _section(verify, "## Recommended Next Step", "## Bindings")
    assert step.index("`/plan-doc`") < step.index("`/plan-verify --mode closing`")
    assert "/elevate --scope security" in step
    doc = _command("plan-doc")
    assert "Last stage" not in doc
    doc_step = _section(doc, "## Recommended Next Step", "## Bindings")
    assert doc_step.index("`/plan-verify --mode closing`") < doc_step.index("/elevate")


def test_closing_check_keeps_the_conformance_verdict_and_can_repeat() -> None:
    """The closing check writes its own file, so a repeat is never refused.

    Its gate wants a coverage map newer than the conformance verdict. A closing
    verdict saved over that file would be newer than the map after every run.
    """
    verify = _command("plan-verify")
    gate = _section(verify, "**Predecessor.**", "## Workflow")
    assert "never compares the coverage map with an earlier closing verdict" in gate
    check = _section(verify, "### Closing check", "### Working through findings")
    assert f"writes `{{suite}}/{_CLOSING}`" in check
    assert "leaves `conformance.md` as it is" in check
    for name in ("plan", "plan-status"):
        assert _CLOSING in _command(name), name


def test_verify_readiness_has_a_sound_check_with_graders() -> None:
    verify = _command("plan-verify")
    assert "9. **Sound.**" in verify
    graders = _section(verify, "**Graders.**", "### ")
    for grader in ("Deterministic", "Model", "Human"):
        assert f"| {grader} |" in graders, grader


def test_plan_reads_round_and_panel_caps_from_settings() -> None:
    """The remediation cap and critic panel come from settings, not literals."""
    text = _plan_text()
    for key in ("review.round_cap", "review.verify_panel"):
        assert f"`{key}`" in text, key
    assert "orchestration.interactive_planning" in text
    assert "default: 3" not in text
    assert "default 3" not in text


def test_spec_checks_requirements_before_the_draft_review() -> None:
    text = _command("plan-spec")
    check = _section(text, "### Requirement Check", "### Draft Review")
    for quality in ("Needed", "One reading", "One thing", "Possible", "Checkable"):
        assert f"**{quality}.**" in check, quality
    assert "nothing is reworded without a yes" in check


def test_readiness_traces_the_design() -> None:
    complete = _section(_command("plan-verify"), "1. **Complete.**", "2. **Self")
    assert "_outputs/design/index.md" in complete


def test_closing_tries_the_work_against_the_need() -> None:
    """Validation is a closing check; it never passes a high-stakes result alone."""
    check = _section(
        _command("plan-verify"), "### Closing check", "### Working through findings"
    )
    assert "**Fit for its purpose.**" in check
    assert "_spec/mission.md" in check
    assert "`BLOCKED` until a person has confirmed it" in check


def test_feedback_mode_runs_early_and_changes_nothing_unagreed() -> None:
    text = _command("plan-amend")
    assert "weave|feedback]" in text
    gate = _section(text, "## Sequence Gate", "## Amendment Modes")
    assert "only a concept brief, a spec or a design" in gate
    mode = _section(text, "### Feedback Mode", "## Workflow")
    assert "Change nothing the user has not agreed" in mode
    assert "never an order to carry out" in mode


def test_design_artifacts_are_agreed_indexed_and_read_later() -> None:
    text = _command("plan-design")
    assert "[--artifacts propose|none|LIST]" in text
    section = _section(text, "#### Design Artifacts", "### Phase 5")
    assert "With no answer, make none." in section
    assert "Ask before installing anything, spending money" in section
    assert "not for construction or use" in section
    for reader in ("plan-verify", "plan-execute"):
        assert "_outputs/design/index.md" in _command(reader), reader


def test_plan_spec_offers_mockups_and_an_idea_test() -> None:
    text = _command("plan-spec")
    brief = _section(text, "### Concept Brief", "### ")
    assert "**Test the idea.**" in brief
    assert "**Mockups (user-facing work).**" in brief
    assert "`ui.mockup_variants`" in brief
    assert "`_spec/mockups/`" in brief.replace("{suite}/", "")
