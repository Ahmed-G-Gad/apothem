"""Behavioral coverage for the cited-path validator.

The validator reads the corpus prose, the root agent files and the English docs
pages, and reports every ``rules/<x>.md``, ``commands/<x>.md``,
``agents/<x>.md`` or ``skills/<x>/`` citation whose target is absent. The
passing fixture is a small checkout whose every citation resolves; the failing
fixture is the same checkout with one citation to a removed file on each
surface. Further cases pin the exemptions: a path that continues another path,
a placeholder name, a translated page and the changelog page. A section number
cited after a path is checked against the sections its file declares.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from apothem.conformity import gate
from apothem.conformity._grep_base import EXIT_FAIL, EXIT_PASS
from apothem.conformity.cited_path_grep import GREP_NAME, _main, check


def _write(root: Path, files: dict[str, str]) -> None:
    """Write *files* (relative path to text) under *root* with LF endings."""
    for rel, text in files.items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode("utf-8"))


def _passing_checkout(root: Path) -> None:
    """A checkout whose every citation resolves."""
    _write(
        root,
        {
            "src/apothem/rules/large-files.md": "# Large files\n\n### 3. Writing\n",
            "src/apothem/rules/dynamism.md": (
                "# Dynamism\n\nSee `rules/large-files.md` §3.\n\n### 4. Settings\n"
            ),
            "src/apothem/commands/elevate.md": (
                "# Elevate\n\nPer `src/apothem/rules/dynamism.md` §4 and "
                "[the gate](../agents/quality-gate.md).\n"
            ),
            "src/apothem/agents/quality-gate.md": "# Quality gate\n",
            "src/apothem/skills/research-suite/SKILL.md": (
                "# Research\n\nSee `skills/research-suite/references/source-discovery.md`"
                ", `skills/research-suite/` and `skills/research-suite/references/`.\n"
            ),
            "src/apothem/skills/research-suite/references/source-discovery.md": (
                "# Discovery\n"
            ),
            "AGENTS.md": "# Agents\n\nThe loop closes at `commands/elevate.md`.\n",
            "site/content/docs/guide.mdx": (
                "# Guide\n\n```text\nrules/large-files.md\n```\n"
            ),
        },
    )


def _failing_checkout(root: Path) -> None:
    """The passing checkout plus one citation to a removed file per surface."""
    _passing_checkout(root)
    _write(
        root,
        {
            "src/apothem/commands/plan.md": (
                "# Plan\n\nPer `rules/determinism.md` and `commands/fortress.md`.\n"
            ),
            "src/apothem/agents/helper.yml": "see: agents/test-runner.md\n",
            "src/apothem/skills/research-suite/references/more.md": (
                "See `skills/research-suite/references/gone.md` and "
                "`skills/workflow/SKILL.md`.\n"
            ),
            "CLAUDE.md": "# Claude\n\nSee `src/apothem/rules/multi-agent-workflow.md`.\n",
            "site/content/docs/howto.md": "Read [it](../../rules/option-annotation.md).\n",
        },
    )


def test_passing_fixture_passes(tmp_path: Path) -> None:
    _passing_checkout(tmp_path)
    result = check(tmp_path)
    assert result.passed, [f.detail for f in result.findings]
    assert result.findings == []
    # Six corpus files, AGENTS.md and one docs page.
    assert result.inspected == 8


def test_failing_fixture_reports_every_missing_target(tmp_path: Path) -> None:
    _failing_checkout(tmp_path)
    result = check(tmp_path)
    assert not result.passed
    reported = {(f.file, f.line, f.cited) for f in result.findings}
    assert reported == {
        ("src/apothem/commands/plan.md", 3, "rules/determinism.md"),
        ("src/apothem/commands/plan.md", 3, "commands/fortress.md"),
        ("src/apothem/agents/helper.yml", 1, "agents/test-runner.md"),
        (
            "src/apothem/skills/research-suite/references/more.md",
            1,
            "skills/research-suite/references/gone.md",
        ),
        (
            "src/apothem/skills/research-suite/references/more.md",
            1,
            "skills/workflow/SKILL.md",
        ),
        ("CLAUDE.md", 3, "rules/multi-agent-workflow.md"),
        ("site/content/docs/howto.md", 1, "rules/option-annotation.md"),
    }


def test_a_path_inside_another_tree_is_not_a_citation(tmp_path: Path) -> None:
    _passing_checkout(tmp_path)
    _write(
        tmp_path,
        {
            "src/apothem/rules/hosts.md": (
                "Write `~/.claude/rules/kebab.md`, `.cursor/rules/x.md`,\n"
                "`plugins/apothem/skills/apothem/SKILL.md` and "
                "`apothem/rules/00-profile.md`.\n"
            ),
        },
    )
    result = check(tmp_path)
    assert result.passed, [f.detail for f in result.findings]


def test_a_placeholder_name_is_skipped(tmp_path: Path) -> None:
    _passing_checkout(tmp_path)
    _write(
        tmp_path,
        {
            "site/content/docs/authoring.md": (
                "Add `rules/my-rule.md`, `agents/your-worker.md` and "
                "`skills/example-skill/SKILL.md`.\n"
            ),
        },
    )
    result = check(tmp_path)
    assert result.passed, [f.detail for f in result.findings]


def test_translated_pages_and_the_changelog_are_not_read(tmp_path: Path) -> None:
    _passing_checkout(tmp_path)
    _write(
        tmp_path,
        {
            "site/content/docs/de/guide.mdx": "Siehe `rules/determinism.md`.\n",
            "site/content/docs/changelog.mdx": "Removed `commands/fortress.md`.\n",
        },
    )
    result = check(tmp_path)
    assert result.passed, [f.detail for f in result.findings]
    assert result.inspected == 8


def test_a_missing_path_in_source_code_is_not_reported(tmp_path: Path) -> None:
    _passing_checkout(tmp_path)
    _write(
        tmp_path,
        {"src/apothem/lib/retire.py": '"""Removes `commands/fortress.md`."""\n'},
    )
    result = check(tmp_path)
    assert result.passed, [f.detail for f in result.findings]


_TARGET = (
    "# Target\n\n### 1. First\n\n**1.2 — A lead-in.** Text.\n\n"
    "#### 2.1 Nested\n\n### 4A. Lettered\n\n### 5-7. Moved\n\n"
    "### CM-7 \u2014 A mandate\n\n"
    "(Companion Sub-Rule Anchor) **§8 — moved.** Text.\n\n"
    "| Section | Holds |\n|---|---|\n| §9 and §9.1 Files | x |\n"
)


@pytest.mark.parametrize(
    "citation",
    [
        "`rules/target.md` §1",
        "`rules/target.md` §1.2.",
        "[target](../rules/target.md) §2.1",
        "[`rules/target.md`](../rules/target.md) §4A",
        "`rules/target.md` §§5-7",
        "`rules/target.md` §5\u20137",
        "`rules/target.md` §1 / §6",
        "`rules/target.md` §8, §9 and §9.1",
        "rules/target.md §1 and 40 other files",
        "`rules/target.md` §Bindings",
        "`rules/target.md` §CM-7",
        "§CM-7 of `rules/target.md`",
        "`rules/target.md` (§3 of this file)",
        "`rules/target.md`, and later §3",
        "§1.2 of `rules/target.md`",
        "§§5-7 of ``rules/target.md``",
        "§1, §8 and §9.1 of [`rules/target.md`](../rules/target.md)",
        "§Bindings of `rules/target.md`",
        "§3 of this file and `rules/target.md`",
    ],
)
def test_a_cited_section_that_exists_passes(tmp_path: Path, citation: str) -> None:
    _passing_checkout(tmp_path)
    _write(
        tmp_path,
        {
            "src/apothem/rules/target.md": _TARGET,
            "src/apothem/commands/cites.md": f"See {citation}\n",
        },
    )
    result = check(tmp_path)
    assert result.passed, [f.detail for f in result.findings]


@pytest.mark.parametrize(
    ("citation", "absent"),
    [
        ("`rules/target.md` §3", ["3"]),
        ("`rules/target.md` §1.3", ["1.3"]),
        ("[target](../rules/target.md) §4", ["4"]),
        ("`rules/target.md` §1 / §3", ["3"]),
        ("`rules/target.md` §§1-4", ["2", "3", "4"]),
        ("§3 of `rules/target.md`", ["3"]),
        ("§1 and §3 of the `../rules/target.md`", ["3"]),
        ("§§1 to §3 of rules/target.md", ["2", "3"]),
        ("§3 of [target](../rules/target.md) §4", ["4"]),
        ("`rules/target.md` §CM-21", ["CM-21"]),
        ("`rules/target.md` §CM-7 and §CM-8", ["CM-8"]),
    ],
)
def test_a_cited_section_that_is_absent_is_reported(
    tmp_path: Path, citation: str, absent: list[str]
) -> None:
    _passing_checkout(tmp_path)
    _write(
        tmp_path,
        {
            "src/apothem/rules/target.md": _TARGET,
            "src/apothem/commands/cites.md": f"See {citation}.\n",
        },
    )
    result = check(tmp_path)
    assert [f.cited for f in result.findings] == [
        f"rules/target.md §{label}" for label in absent
    ]


def test_a_section_cited_from_code_and_from_a_skill_file_is_checked(
    tmp_path: Path,
) -> None:
    _passing_checkout(tmp_path)
    _write(
        tmp_path,
        {
            "src/apothem/lib/anchor.py": 'RULE = "rules/large-files.md §7 (name)"\n',
            "AGENTS.md": (
                "See `skills/research-suite/references/source-discovery.md` §2.\n"
            ),
        },
    )
    result = check(tmp_path)
    assert {(f.file, f.cited) for f in result.findings} == {
        ("src/apothem/lib/anchor.py", "rules/large-files.md §7"),
        (
            "AGENTS.md",
            "skills/research-suite/references/source-discovery.md §2",
        ),
    }


def test_a_behavior_scenario_is_read(tmp_path: Path) -> None:
    _passing_checkout(tmp_path)
    scenario = "tests/conformity-scenarios/fixtures/F-1-x/expected-behavior.md"
    _write(tmp_path, {scenario: "Per `src/apothem/rules/large-files.md` §9.\n"})
    result = check(tmp_path)
    assert [(f.file, f.cited) for f in result.findings] == [
        (scenario, "rules/large-files.md §9")
    ]


def test_an_installed_tree_is_an_expected_empty_scope(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # An install reshapes the corpus per tool (a command lands as
    # ``skills/<name>/SKILL.md``), so source paths are not checked there.
    _write(
        tmp_path,
        {
            "rules/dynamism.md": "See `commands/elevate.md`.\n",
            "skills/elevate/SKILL.md": "# Elevate\n",
        },
    )
    result = check(tmp_path)
    assert result.passed
    assert result.inspected == 0
    assert _main([GREP_NAME, str(tmp_path)]) == EXIT_PASS
    payload = json.loads(capsys.readouterr().out)
    assert payload["inspected"] == 0
    assert payload["empty_scope_expected"] is True


def test_a_root_without_a_corpus_inspects_nothing(tmp_path: Path) -> None:
    _write(tmp_path, {"README.md": "See `rules/gone.md`.\n"})
    result = check(tmp_path)
    assert result.passed
    assert result.inspected == 0


def test_cli_exits_pass_on_the_passing_fixture(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _passing_checkout(tmp_path)
    assert _main([GREP_NAME, str(tmp_path)]) == EXIT_PASS
    payload = json.loads(capsys.readouterr().out)
    assert payload["grep"] == GREP_NAME
    assert payload["passed"] is True
    assert payload["inspected"] == 8


def test_cli_exits_fail_on_the_failing_fixture(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _failing_checkout(tmp_path)
    assert _main([GREP_NAME, str(tmp_path)]) == EXIT_FAIL
    payload = json.loads(capsys.readouterr().out)
    assert payload["passed"] is False
    assert len(payload["findings"]) == 7


def test_cli_fails_an_empty_scope(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _main([GREP_NAME, str(tmp_path)]) == EXIT_FAIL
    payload = json.loads(capsys.readouterr().out)
    assert payload["inspected"] == 0
    assert payload["passed"] is False


def test_the_gate_runs_it_as_a_standalone_validator(tmp_path: Path) -> None:
    assert GREP_NAME in gate.STANDALONE_MODULES
    _failing_checkout(tmp_path)
    passed, _output = gate._run_standalone(GREP_NAME, tmp_path)
    assert passed is False
    clean = tmp_path / "clean"
    clean.mkdir()
    _passing_checkout(clean)
    passed, _output = gate._run_standalone(GREP_NAME, clean)
    assert passed is True
