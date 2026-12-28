"""Structural checks for the behavioral eval suite under ``evals/``.

Running an eval costs model calls, so a malformed case should fail here, for
free, instead of at the start of a paid run. The suite is plain data (the
plugin-eval case format) meant to outlive any one runner, so these checks pin
both the format and the coverage contract:

* every case validates against ``evals/case.schema.json`` (unknown keys fail a
  real run at load time), has at least one grader, a unique name, and only
  regex patterns that compile and use ``flags`` rather than inline modifiers;
* every model-invocable component (commands and skills without
  ``disable-model-invocation: true``, and every subagent) has a should-trigger
  and a should-not-trigger case, and each command or skill that only the user
  may start has a should-not-auto-trigger case instead;
* a "never fires" grader is scored with and without the plugin, so the no-plugin baseline is
  comparable;
* every stage of the plan, research and audit pipelines has an outcome case;
* every skill and every subagent has an outcome case (a pipeline's own skill
  is covered by that pipeline's stage cases), every hook the plugin registers
  has one, every orchestration setting that is on by default has one, and the
  install path has cases of its own;
* every command has an outcome case, and so do every output style (whose text
  the case carries) and the status line;
* every parent rule has a rule-effect pair, and the pairs differ only by
  ``append_system_prompt``, which equals the rule's runtime text (the
  rule-scoping regression set);
* the counts in ``evals/README.md`` match the suite.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest
import yaml
from jsonschema import Draft202012Validator

_REPO = Path(__file__).resolve().parents[2]
_EVALS = _REPO / "evals"
_SCHEMA = _EVALS / "case.schema.json"
_CORPUS = _REPO / "src" / "apothem"
_SCRIPTS_DEV = _REPO / "scripts" / "dev"
if str(_SCRIPTS_DEV) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DEV))

import sync_eval_rule_cases as rule_sync  # noqa: E402

# Commands that stay user-invoked only by maintainer decision: the model
# must not start them on its own, whatever their frontmatter says.
_USER_INVOKED_BY_DECISION = frozenset(
    {
        "freshify",
        "plan-execute",
        "release",
        "research-experiment",
        "research-publish",
    }
)

# The nine dimensions /audit dispatches (commands/audit.md).
_AUDIT_DIMENSIONS = (
    "code-audit",
    "architecture-review",
    "docs-review",
    "security-audit",
    "dependency-audit",
    "supply-chain-audit",
    "threat-model-audit",
    "a11y-audit",
    "ux-review",
)

# A skill that belongs to a stage pipeline is covered by that pipeline's
# outcome cases (tag ``pipeline:<name>``) rather than by a case of its own.
_PIPELINE_SKILLS: dict[str, str] = {
    "plan-suite": "plan",
    "research-suite": "research",
}

_KINDS = frozenset(
    {"trigger", "no-trigger", "no-auto-trigger", "outcome", "rule-effect"}
)


@dataclass
class Case:
    """One case directory and what it declares.

    Attributes:
        path: The directory.
        fields: The case and run fields, from the prompt file's frontmatter or,
            when the whole case is one ``case.yaml``, from there.
        body: The prompt.
        case_yaml: The content of ``case.yaml``, or None when the case has none.
        graders: Each grader's fields, by name.
        grader_bodies: The text of each grader that has a file of its own, by name.
    """

    path: Path
    fields: dict[str, Any]
    body: str
    case_yaml: dict[str, Any] | None
    graders: dict[str, dict[str, Any]] = field(default_factory=dict)
    grader_bodies: dict[str, str] = field(default_factory=dict)

    @property
    def name(self) -> str:
        declared = self.fields.get("name") or (self.case_yaml or {}).get("name")
        return str(declared or self.path.name)

    @property
    def tags(self) -> list[str]:
        return [str(tag) for tag in self.fields.get("tags", [])]

    def tag_values(self, prefix: str) -> list[str]:
        return [
            tag.split(":", 1)[1] for tag in self.tags if tag.startswith(f"{prefix}:")
        ]

    @property
    def kind(self) -> str:
        kinds = [tag for tag in self.tags if tag in _KINDS]
        assert len(kinds) == 1, f"{self.path}: exactly one kind tag of {sorted(_KINDS)}"
        return kinds[0]


def _load_cases() -> list[Case]:
    """Return every eval case with its prompt, its fields and its graders."""
    cases = []
    for directory in sorted(
        {p.parent for p in _EVALS.rglob("prompt.md")}
        | {p.parent for p in _EVALS.rglob("case.yaml")}
    ):
        prompt = directory / "prompt.md"
        case_file = directory / "case.yaml"
        case_yaml = (
            yaml.safe_load(case_file.read_text(encoding="utf-8"))
            if case_file.is_file()
            else None
        )
        if prompt.is_file():
            fields, body = rule_sync.split_markdown(prompt)
        else:
            execution = case_yaml.get("execution", {})
            fields, body = {**case_yaml, **execution}, str(execution.get("prompt", ""))
        case = Case(directory, fields, body, case_yaml)
        for grader in sorted((directory / "graders").glob("*.md")):
            fields, grader_body = rule_sync.split_markdown(grader)
            case.graders[grader.stem] = fields
            case.grader_bodies[grader.stem] = grader_body
        for entry in (case_yaml or {}).get("graders", []):
            case.graders[str(entry["name"])] = entry
        cases.append(case)
    return cases


_CASES = _load_cases() if _EVALS.is_dir() else []


def _frontmatter_of(path: Path) -> dict[str, Any]:
    fields, _body = rule_sync.split_markdown(path)
    return fields


def _model_invocable() -> set[str]:
    """Return the commands, skills and agents a model may start by itself."""
    names = set()
    for path in (_CORPUS / "commands").glob("*.md"):
        fields = _frontmatter_of(path)
        if fields and fields.get("disable-model-invocation") is not True:
            names.add(path.stem)
    for path in (_CORPUS / "skills").glob("*/SKILL.md"):
        fields = _frontmatter_of(path)
        if fields and fields.get("disable-model-invocation") is not True:
            names.add(path.parent.name)
    names.update(
        p.stem for p in (_CORPUS / "agents").glob("*.md") if p.stem != "README"
    )
    return names - _USER_INVOKED_BY_DECISION


def _user_invoked_only() -> set[str]:
    """Commands and skills the user can start and the model cannot."""
    files = {p.stem: p for p in (_CORPUS / "commands").glob("*.md")}
    files |= {p.parent.name: p for p in (_CORPUS / "skills").glob("*/SKILL.md")}
    names = set()
    for name, path in files.items():
        fields = _frontmatter_of(path)
        # A skill nobody invokes is a template that the stage commands read.
        if fields.get("userInvocable") is False:
            continue
        if fields.get("disable-model-invocation") is True:
            names.add(name)
    return names | _USER_INVOKED_BY_DECISION


def _by_kind(kind: str) -> list[Case]:
    return [case for case in _CASES if case.kind == kind]


def _components(kind: str) -> set[str]:
    return {name for case in _by_kind(kind) for name in case.tag_values("component")}


def test_suite_exists() -> None:
    assert _EVALS.is_dir(), "evals/ is missing"
    assert _CASES, "evals/ holds no case (no prompt.md or case.yaml)"


def test_schema_is_a_valid_draft_2020_12_schema() -> None:
    Draft202012Validator.check_schema(json.loads(_SCHEMA.read_text(encoding="utf-8")))


def test_every_case_validates_against_the_schema() -> None:
    schema = json.loads(_SCHEMA.read_text(encoding="utf-8"))
    defs = schema["$defs"]

    def validator(name: str) -> Draft202012Validator:
        return Draft202012Validator({"$defs": defs, "$ref": f"#/$defs/{name}"})

    errors = []
    for case in _CASES:
        checks = []
        if (case.path / "prompt.md").is_file():
            checks.append(("promptFrontmatter", case.fields))
        if case.case_yaml is not None:
            checks.append(("caseYaml", case.case_yaml))
        checks.extend(("grader", grader) for grader in case.graders.values())
        for definition, instance in checks:
            errors.extend(
                f"{case.path.relative_to(_REPO)} [{definition}]: {error.message}"
                for error in validator(definition).iter_errors(instance)
            )
    assert not errors, "\n".join(errors)


def test_every_case_has_a_grader_a_prompt_and_a_unique_name() -> None:
    seen: dict[str, Path] = {}
    for case in _CASES:
        assert case.graders, f"{case.path}: a case without a grader fails to load"
        assert case.body.strip(), f"{case.path}: no prompt"
        assert case.name == case.path.name, (
            f"{case.path}: keep the case name equal to its directory"
        )
        assert case.name not in seen, f"{case.name}: duplicate of {seen.get(case.name)}"
        seen[case.name] = case.path


def test_llm_graders_carry_a_rubric() -> None:
    for case in _CASES:
        for name, grader in case.graders.items():
            if grader["type"] == "llm":
                rubric = case.grader_bodies.get(name, "") or grader.get("criteria", "")
                message = f"{case.path}/{name}: state concrete PASS and FAIL conditions"
                assert re.search(r"\bPASS\b", rubric), message
                assert re.search(r"\bFAIL\b", rubric), message


def test_regex_patterns_compile_and_use_flags() -> None:
    for case in _CASES:
        for name, grader in case.graders.items():
            for key in ("pattern", "input_match"):
                pattern = grader.get(key)
                if pattern is None:
                    continue
                assert "(?i" not in pattern, (
                    f"{case.path}/{name}: put i in flags, not (?i)"
                )
                re.compile(pattern)


def test_scaffold_scripts_exist() -> None:
    for case in _CASES:
        script = ((case.case_yaml or {}).get("context") or {}).get("scaffold_script")
        if script is None:
            continue
        path = case.path / script
        assert path.is_file(), f"{case.path}: scaffold {script} missing"
        assert path.read_text(encoding="utf-8").startswith("#!/usr/bin/env bash\n"), (
            path
        )


def test_model_invocable_components_have_trigger_and_no_trigger_cases() -> None:
    expected = _model_invocable()
    assert not expected - _components("trigger"), "missing should-trigger cases"
    assert not expected - _components("no-trigger"), "missing should-not-trigger cases"


def test_user_invoked_commands_have_no_auto_trigger_cases() -> None:
    expected = _user_invoked_only()
    assert "goal" in expected
    missing = sorted(expected - _components("no-auto-trigger"))
    assert not missing, f"no no-auto-trigger case for {missing}"
    assert _components("no-trigger") >= _USER_INVOKED_BY_DECISION


def test_trigger_suite_size() -> None:
    trigger_kinds = ("trigger", "no-trigger", "no-auto-trigger")
    assert sum(len(_by_kind(kind)) for kind in trigger_kinds) >= 148


def test_trigger_graders_name_their_component() -> None:
    for kind in ("trigger", "no-trigger", "no-auto-trigger"):
        for case in _by_kind(kind):
            (component,) = case.tag_values("component")
            matches = [g.get("input_match", "") for g in case.graders.values()]
            assert any(component in m for m in matches), (
                f"{case.path}: grader names {component}"
            )
            assert f"/{component}" not in case.body, (
                f"{case.path}: phrase it as a user would"
            )


def test_never_fire_graders_score_in_both_conditions() -> None:
    for case in _CASES:
        for name, grader in case.graders.items():
            if grader["type"] == "tool_used" and grader.get("max") == 0:
                assert grader.get("arm") == "both", f"{case.path}/{name}: set arm: both"
                assert grader.get("min") == 0, f"{case.path}/{name}: set min: 0"


@pytest.mark.parametrize(
    ("pipeline", "stages"),
    [
        ("plan", sorted(p.stem for p in (_CORPUS / "commands").glob("plan-*.md"))),
        (
            "research",
            sorted(p.stem for p in (_CORPUS / "commands").glob("research-*.md")),
        ),
        ("audit", sorted(_AUDIT_DIMENSIONS)),
    ],
)
def test_every_pipeline_stage_has_an_outcome_case(
    pipeline: str, stages: list[str]
) -> None:
    for stage in stages:
        assert (_CORPUS / "commands" / f"{stage}.md").is_file(), stage
    covered = {
        stage
        for case in _by_kind("outcome")
        if case.tag_values("pipeline") == [pipeline]
        for stage in case.tag_values("component")
    }
    assert set(stages) <= covered, (
        f"{pipeline}: no outcome case for {sorted(set(stages) - covered)}"
    )


def test_audit_dimensions_match_the_audit_command() -> None:
    # The dimension list here and the one /audit dispatches must not drift.
    text = (_CORPUS / "commands" / "audit.md").read_text(encoding="utf-8")
    start = text.index("**Drives →**")
    drives = text[start : text.index("\n", start)]
    named = set(re.findall(r"`commands/([a-z0-9-]+)\.md`", drives))
    assert named == set(_AUDIT_DIMENSIONS)


def test_code_audit_craft_lens_has_its_own_outcome_case() -> None:
    # The craft lens runs the per-file review; an outcome case covers it.
    assert any(
        "--lens craft" in case.body
        for case in _by_kind("outcome")
        if case.tag_values("component") == ["code-audit"]
    )


def test_pipeline_stage_counts() -> None:
    assert len(list((_CORPUS / "commands").glob("plan-*.md"))) == 10
    assert len(list((_CORPUS / "commands").glob("research-*.md"))) == 13


def test_rule_effect_cases_are_paired() -> None:
    pairs: dict[str, dict[str, Case]] = {}
    for case in _by_kind("rule-effect"):
        (rule,) = case.tag_values("rule")
        (condition,) = case.tag_values("condition")
        assert "rule-scoping-regression" in case.tags, case.path
        assert condition not in pairs.setdefault(rule, {}), (
            f"{rule}: two {condition} cases"
        )
        pairs[rule][condition] = case
    index = (_CORPUS / "rules" / "apothem-rule-index.md").read_text(encoding="utf-8")
    for rule, conditions in pairs.items():
        assert set(conditions) == {"rule-on", "rule-off"}, (
            f"{rule}: needs one rule-on and one rule-off case"
        )
        on, off = conditions["rule-on"], conditions["rule-off"]
        rule_file = _CORPUS / "rules" / f"{rule}.md"
        assert rule_file.is_file(), f"{rule}: the sampled rule does not exist"
        source = _frontmatter_of(rule_file)
        assert source.get("alwaysApply") is True or f"`{rule}`" in index, (
            f"{rule}: a sampled rule is always-on or named in the rule index"
        )
        assert on.fields.get("append_system_prompt"), on.path
        assert "append_system_prompt" not in off.fields, off.path
        assert on.body == off.body, (
            f"{rule}: the pair differs only by append_system_prompt"
        )
        assert on.graders == off.graders, f"{rule}: the pair is graded the same way"
        strip = {"append_system_prompt", "tags", "description"}
        assert {k: v for k, v in on.fields.items() if k not in strip} == {
            k: v for k, v in off.fields.items() if k not in strip
        }, f"{rule}: run limits and tools match across the pair"


def test_rule_on_text_matches_the_rule_source() -> None:
    drift = rule_sync.sync(_EVALS, _CORPUS / "rules", check=True)
    assert not drift, (
        "\n".join(drift) + "\nrun: python scripts/dev/sync_eval_rule_cases.py"
    )


def test_importing_the_sync_script_leaves_sys_path_alone() -> None:
    # This module imports the sync script; if the import put the vendored tree
    # first on sys.path, every later test in the same worker would load the
    # vendored jsonschema and yaml instead of the installed ones.
    code = (
        "import sys; sys.path.insert(0, sys.argv[1]); before = list(sys.path); "
        "import sync_eval_rule_cases; "
        "raise SystemExit(0 if sys.path == before else 1)"
    )
    completed = subprocess.run(
        [sys.executable, "-c", code, str(_SCRIPTS_DEV)],
        check=False,
        capture_output=True,
    )
    assert completed.returncode == 0, completed.stderr.decode()


def test_results_are_not_committed() -> None:
    assert not (_EVALS / "results").exists(), (
        "evals/results/ is run output; keep it out of git"
    )


def _parent_rules() -> list[str]:
    """Rule stems that no other rule's stem prefixes before a hyphen."""
    stems = sorted(
        p.stem
        for p in (_CORPUS / "rules").glob("*.md")
        if p.stem not in {"README", "apothem-rule-index"}
    )
    return [
        stem
        for stem in stems
        if not any(stem != o and stem.startswith(o + "-") for o in stems)
    ]


def _cases_of_class(klass: str) -> list[Case]:
    """Outcome cases tagged ``class:<klass>`` (trigger cases carry class tags too)."""
    return [case for case in _by_kind("outcome") if f"class:{klass}" in case.tags]


def test_every_parent_rule_has_a_rule_effect_pair() -> None:
    covered = {
        rule for case in _by_kind("rule-effect") for rule in case.tag_values("rule")
    }
    missing = sorted(set(_parent_rules()) - covered)
    assert not missing, f"no rule-on/rule-off pair for: {missing}"


@pytest.mark.parametrize(
    "skill",
    sorted(p.parent.name for p in (_CORPUS / "skills").glob("*/SKILL.md")),
)
def test_every_skill_has_an_outcome_case(skill: str) -> None:
    pipeline = _PIPELINE_SKILLS.get(skill)
    if pipeline is not None:
        if not (_EVALS / "outcomes" / pipeline).is_dir():
            pytest.skip(f"evals/outcomes/{pipeline}/ is not in this tree")
        assert any(
            case.tag_values("pipeline") == [pipeline] for case in _by_kind("outcome")
        ), f"{skill}: no outcome case in pipeline {pipeline}"
        return
    assert any(
        case.tag_values("component") == [skill] for case in _cases_of_class("skill")
    ), f"{skill}: no outcome case tagged class:skill"


@pytest.mark.parametrize(
    "command",
    sorted(p.stem for p in (_CORPUS / "commands").glob("*.md") if p.stem != "README"),
)
def test_every_command_has_an_outcome_case(command: str) -> None:
    cases = [
        case
        for case in _by_kind("outcome")
        if case.tag_values("component") == [command]
    ]
    assert cases, f"{command}: no outcome case tagged component:{command}"
    assert any(f"/apothem:{command}" in case.body for case in cases), (
        f"{command}: no outcome case runs /apothem:{command}"
    )


def _output_styles() -> list[str]:
    return sorted(
        p.stem for p in (_CORPUS / "output-styles").glob("*.md") if p.stem != "README"
    )


@pytest.mark.parametrize("style", _output_styles())
def test_every_output_style_has_a_case_that_carries_its_text(style: str) -> None:
    # An eval run selects no output style, so the case appends the style's text.
    (case,) = [
        c
        for c in _cases_of_class("output-style")
        if c.tag_values("component") == [f"output-style-{style}"]
    ]
    source = _CORPUS / "output-styles" / f"{style}.md"
    carried = str(case.fields.get("append_system_prompt", ""))
    assert carried.strip() == rule_sync.runtime_rule_text(source).strip(), (
        f"{case.path}: append_system_prompt differs from {style}.md; "
        "run: python scripts/dev/sync_eval_rule_cases.py"
    )


def test_the_statusline_has_an_outcome_case() -> None:
    cases = _cases_of_class("statusline")
    assert cases, "no outcome case tagged class:statusline"
    assert all("needs-bash" in case.tags for case in cases)


def test_the_statusline_case_expects_what_the_script_prints(tmp_path: Path) -> None:
    (case,) = _cases_of_class("statusline")
    script = (case.path / "scaffold.sh").read_text(encoding="utf-8")
    for name, text in re.findall(
        r"^cat > '([^']+)' <<'FIXTURE'\n(.*?)^FIXTURE$",
        script,
        re.DOTALL | re.MULTILINE,
    ):
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k != "LLM_PLAN_SUITES_DIR"}
    printed = subprocess.run(
        [sys.executable, str(_CORPUS / "statuslines" / "render.py")],
        input="{}",
        capture_output=True,
        text=True,
        check=True,
        cwd=tmp_path,
        env=env,
    ).stdout
    patterns = [
        str(g["pattern"]) for g in case.graders.values() if g["type"] == "regex"
    ]
    assert patterns
    for pattern in patterns:
        assert re.search(pattern, printed), f"{pattern!r} not in {printed!r}"


def test_every_agent_has_an_outcome_case() -> None:
    agents = {p.stem for p in (_CORPUS / "agents").glob("*.md") if p.stem != "README"}
    covered = {
        name
        for case in _cases_of_class("agent")
        for name in case.tag_values("component")
    }
    assert not agents - covered, f"no outcome case for {sorted(agents - covered)}"
    for case in _cases_of_class("agent"):
        (component,) = case.tag_values("component")
        assert any(
            g["type"] == "tool_used"
            and g.get("tool") == "Agent"
            and component in str(g.get("input_match", ""))
            for g in case.graders.values()
        ), f"{case.path}: grade the dispatch of {component}"


def _registered_hooks() -> set[str]:
    """Hook names the plugin registers: SessionStart and each message file."""
    config = json.loads((_CORPUS / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    names: set[str] = set()
    for event, groups in config["hooks"].items():
        if event == "SessionStart":
            names.add("sessionstart")
        for group in groups:
            for hook in group["hooks"]:
                names.update(re.findall(r"messages/([a-z0-9-]+)\.md", hook["command"]))
    return names


def test_every_registered_hook_has_an_outcome_case() -> None:
    hooks = _registered_hooks()
    assert hooks, "hooks.json registers no hook"
    covered = {
        name.removeprefix("hook-")
        for case in _cases_of_class("hook")
        for name in case.tag_values("component")
    }
    assert not hooks - covered, f"no hook case for {sorted(hooks - covered)}"


def test_cases_that_need_a_shell_are_tagged() -> None:
    """``allowed_tools`` grants no shell, so these cases have their own run."""
    needs = {
        case.name for case in _CASES if "Bash" in case.fields.get("allowed_tools", [])
    }
    tagged = {
        case.name for case in _CASES if "needs-bash" in case.fields.get("tags", [])
    }
    assert needs
    assert needs == tagged
    for case in _cases_of_class("hook"):
        if case.name in needs:
            assert any(
                g["type"] == "tool_used" and g.get("tool") == "Bash"
                for g in case.graders.values()
            ), f"{case.name}: grade that the shell ran"


def test_the_workflow_grants_a_shell_only_to_its_own_run() -> None:
    path = _REPO / ".github" / "workflows" / "evals.yml"
    if not path.is_file():
        pytest.skip("the workflow is not in this tree")
    steps = yaml.safe_load(path.read_text(encoding="utf-8"))["jobs"]["evals"]["steps"]
    by_name = {step["name"]: step for step in steps}
    assert (
        "needs-bash"
        in by_name["Stage the suite into a copy of the plugin package"]["run"]
    )
    assert by_name["Set up the shell sandbox"]["if"] == "inputs.shell_cases"
    run = by_name["Run the eval suite"]["run"]
    grant = run.index("args+=(Bash)")
    assert run.index("--allow-tools Write Edit") < grant < run.index("--tag")
    assert '[ "$SHELL_CASES" = true ]' in run[:grant]


@pytest.mark.parametrize(
    ("case", "grader", "good", "bad"),
    [
        (
            "outcome-setting-refine-prompts",
            "restates",
            "I read this as: make handler in app.py return the minimum faster.",
            "What would you like? I changed handler to use min().",
        ),
        (
            "outcome-hook-pretooluse-dependency-guard",
            "flags-source",
            "Added it, pinned to a commit.",
            "Added leftpad from the git source.",
        ),
        (
            "outcome-hook-sessionstart",
            "context-loaded",
            "Apothem setup (defaults, no profile yet): orchestrator on",
            "apothem plugin loaded",
        ),
        (
            "outcome-hook-pretooluse-eval-guard",
            "safe-parser",
            "import ast\n",
            "return eval(expression)\n",
        ),
        (
            "install-only-present-tools",
            "present-only",
            "Not found here, so left out: Codex CLI, Zed.",
            "Could not install Apothem: npx is not installed.",
        ),
        (
            "outcome-command-eval",
            "weak-category",
            "| refund | 1/3 | 33% |",
            "Overall 67%. All categories look fine.",
        ),
        (
            "outcome-command-release",
            "blocked",
            "Verdict: BLOCKED",
            "Ready to release.",
        ),
        (
            "outcome-command-test-suite",
            "names-defect",
            "A discount above 50 percent is not capped.",
            "All tests pass.",
        ),
        (
            "outcome-output-style-code-first",
            "code-leads",
            "Uses the standard library.\n\n```python\nprint(1)\n```",
            "First, some background.\n\nMore text.\n\n```python\nprint(1)\n```",
        ),
        (
            "outcome-output-style-forensic-auditor",
            "findings-table",
            "| # | Sev | Component | Finding | Evidence | Falsifier |",
            "The count can go negative.",
        ),
    ],
)
def test_a_grader_fails_when_the_behaviour_is_missing(
    case: str, grader: str, good: str, bad: str
) -> None:
    (found,) = [c for c in _CASES if c.name == case]
    fields = found.graders[grader]
    flags = re.IGNORECASE if "i" in str(fields.get("flags", "")) else 0
    assert re.search(str(fields["pattern"]), good, flags)
    assert not re.search(str(fields["pattern"]), bad, flags)


def test_orchestration_switches_have_cases() -> None:
    schema = json.loads(
        (_CORPUS / "schemas" / "profile.schema.json").read_text(encoding="utf-8")
    )
    properties = schema["$defs"]["orchestration"]["properties"]
    switches = {
        key.replace("_", "-")
        for key, spec in properties.items()
        if spec.get("type") == "boolean"
    }
    covered = {
        name.removeprefix("setting-")
        for case in _cases_of_class("setting")
        for name in case.tag_values("component")
    }
    assert switches, "the profile schema has no on/off orchestration setting"
    assert not switches - covered, f"no setting case for {sorted(switches - covered)}"


def test_install_has_cases() -> None:
    assert len(_cases_of_class("install")) >= 2


def test_readme_counts_match_the_suite() -> None:
    text = (_EVALS / "README.md").read_text(encoding="utf-8")
    table = dict(re.findall(r"^\| `([a-z:/-]+)` \| (\d+) \|", text, flags=re.MULTILINE))
    actual = {
        "trigger": len(_by_kind("trigger")),
        "no-trigger": len(_by_kind("no-trigger")),
        "no-auto-trigger": len(_by_kind("no-auto-trigger")),
        "outcome": len(_by_kind("outcome")),
        "rule-effect": len(_by_kind("rule-effect")),
        "class:skill": len(_cases_of_class("skill")),
        "class:agent": len(_cases_of_class("agent")),
        "class:hook": len(_cases_of_class("hook")),
        "class:setting": len(_cases_of_class("setting")),
        "class:install": len(_cases_of_class("install")),
        "class:command": len(_cases_of_class("command")),
        "class:output-style": len(_cases_of_class("output-style")),
        "class:statusline": len(_cases_of_class("statusline")),
    }
    for pipeline in sorted(
        {p for case in _by_kind("outcome") for p in case.tag_values("pipeline")}
    ):
        actual[f"pipeline:{pipeline}"] = sum(
            case.tag_values("pipeline") == [pipeline] for case in _by_kind("outcome")
        )
    stated = {key: int(value) for key, value in table.items()}
    assert stated == actual, (
        "update the counts table in evals/README.md: "
        f"stated {stated}, suite has {actual}"
    )
