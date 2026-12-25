"""The plan commands agree with the plan schema and resolve a missing suite.

Slash commands are Markdown read by the model, so these tests pin the contract
text: ``/plan-spec --quick`` writes every field ``plan.schema.json`` requires
and the canonical ``.gitignore`` snippet, and the stage commands that take an
optional suite path say how they pick one and what they do when the project
has no suite at all, instead of sending the user to a later stage's
predecessor. Quick plans are dated folders too, so every stage that picks the
most recent suite by default skips folders marked ``kind: quick``, and every
writer under ``.apothem/plans/`` follows the same folder convention.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
_COMMANDS = _ROOT / "src" / "apothem" / "commands"
_SKILLS = _ROOT / "src" / "apothem" / "skills"
_SCHEMA = _ROOT / "src" / "apothem" / "schemas" / "plan.schema.json"
_SUITE_HOME = "`skills/plan-suite/suite-resolution.md`"
_RESEARCH_HOME = "`skills/research-suite/references/directory-structure.md`"


def _read(name: str) -> str:
    return re.sub(r"\s+", " ", (_COMMANDS / f"{name}.md").read_text(encoding="utf-8"))


def _read_home(cited: str) -> str:
    """Return the text of the skill file a command cites, whitespace collapsed."""
    path = _SKILLS.parent / cited.strip("`")
    return re.sub(r"\s+", " ", path.read_text(encoding="utf-8"))


def _quick_frontmatter_step() -> str:
    text = _read("plan-spec")
    start = text.index("**Write `plan.md` with frontmatter.**")
    return text[start : text.index("6. **", start)]


def test_schema_declares_the_quick_marker() -> None:
    kind = json.loads(_SCHEMA.read_text(encoding="utf-8"))["properties"]["kind"]
    assert kind["enum"] == ["quick", "suite"]


def test_quick_mode_marks_the_plan_as_quick() -> None:
    assert "`kind` (`quick`)" in _quick_frontmatter_step()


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
    assert "git check-ignore -q .apothem/private" in text
    assert "`rules/canonical-layout.md` §8" in text
    assert "for the `.plans/` ignore" not in text
    assert "`.apothem/plans/` ignore" not in text


_NO_SUITE_LINE = "No plan suite found under <project-root>/.apothem/plans/"
_SUITE_COMMANDS = [
    "plan-execute",
    "plan-design",
    "plan-review",
    "plan-verify",
    "plan-status",
]


@pytest.mark.parametrize("command", _SUITE_COMMANDS)
def test_no_suite_points_at_the_first_stage(command: str) -> None:
    text = _read(command)
    assert _SUITE_HOME in text
    assert "that file's no-suite line" in text
    home = _read_home(_SUITE_HOME)
    assert _NO_SUITE_LINE in home
    assert "run /plan-spec" in home


@pytest.mark.parametrize("command", _SUITE_COMMANDS)
def test_an_omitted_suite_path_has_a_resolution_rule(command: str) -> None:
    assert "most recently modified suite" in _read(command)


@pytest.mark.parametrize(
    "command", ["plan-execute", "plan-design", "plan-review", "plan-verify"]
)
def test_no_suite_check_runs_before_the_predecessor_gate(command: str) -> None:
    text = _read(command)
    gate = text.index("## Sequence Gate")
    no_suite = text.index("that file's no-suite line")
    assert gate < no_suite < text.index("Blocked: run /", gate)


def test_plan_status_reports_instead_of_stopping() -> None:
    text = _read("plan-status")
    step = text[text.index("### Step 1: Load State") : text.index("### Step 2")]
    assert "STOP" not in step


# Every stage that falls back to "the most recently modified suite" when no
# path is given. Each one must skip quick plans, by the one marker the plans
# page documents.
_RESOLVING_COMMANDS = [
    "plan-execute",
    "plan-review",
    "plan-design",
    "plan-verify",
    "plan-status",
    "plan-amend",
    "plan-audit",
]
_SKIP_QUICK = (
    "skipping quick plans (folders whose entry file's frontmatter reads `kind: quick`)"
)
_SKIP_RESEARCH = (
    "and research suites (only a folder holding `MASTER-PLAN.md` or `_spec/spec.md`"
    " is a plan suite)"
)


@pytest.mark.parametrize("command", _RESOLVING_COMMANDS)
def test_default_resolution_skips_quick_plans(command: str) -> None:
    text = _read(command)
    assert _SUITE_HOME in text
    assert "neither a quick plan nor a research suite" in text
    starts = [m.start() for m in re.finditer("most recently modified suite", text)]
    assert starts
    for start in starts:
        assert re.search(
            "skipping quick plans|neither a quick plan", text[start : start + 120]
        ), text[start:][:160]


def test_the_suite_rule_has_one_home() -> None:
    assert _SKIP_QUICK + " " + _SKIP_RESEARCH in _read_home(_SUITE_HOME)
    copies = [p.stem for p in _COMMANDS.glob("*.md") if _SKIP_QUICK in _read(p.stem)]
    assert copies == []


def test_every_command_that_resolves_a_suite_is_covered() -> None:
    resolving = sorted(
        path.stem
        for path in _COMMANDS.glob("plan*.md")
        if "most recently modified suite" in _read(path.stem)
    )
    assert resolving == sorted(_RESOLVING_COMMANDS)


_PLANS_PAGE = _ROOT / "site" / "content" / "docs" / "reference" / "plans-discipline.mdx"


def test_plans_page_documents_the_marker_once_for_every_stage() -> None:
    text = re.sub(r"\s+", " ", _PLANS_PAGE.read_text(encoding="utf-8"))
    assert "`kind` is the one marker every `/plan` stage tests." in text
    assert "skips every folder marked `kind: quick`" in text


_OLD_SINGLE_FILE = re.compile(r"<YYYY-MM-DD>--|YYYY-MM-DD--<")


@pytest.mark.parametrize(
    "path",
    [
        "src/apothem/commands/plan-spec.md",
        "src/apothem/commands/research-spec.md",
        "src/apothem/commands/research-review.md",
        "src/apothem/hooks/messages/precompact.md",
        "src/apothem/skills/research-suite/research-template.md",
    ],
)
def test_writers_use_the_dated_folder_convention(path: str) -> None:
    text = (_ROOT / path).read_text(encoding="utf-8")
    assert not _OLD_SINGLE_FILE.search(text), path


# Every research command that takes ``--suite-name`` resolves the one dated
# folder the suite's first stage created, so a suite never splits in two.
_RESEARCH_LATER_STAGES = [
    "research-analysis",
    "research-design",
    "research-disseminate",
    "research-experiment",
    "research-paper",
    "research-proposal",
    "research-publish",
    "research-review",
    "research-synthesis",
    "research-theory",
]


@pytest.mark.parametrize("command", _RESEARCH_LATER_STAGES)
def test_later_research_stages_reuse_the_dated_suite_folder(command: str) -> None:
    text = _read(command)
    assert "The research-suite folder name." not in text
    assert _RESEARCH_HOME in text
    assert "never create another" in text


@pytest.mark.parametrize("source", ["research-ideate", "research-spec", _RESEARCH_HOME])
def test_every_research_stage_matches_the_suite_folder_exactly(source: str) -> None:
    """One match rule everywhere: a date, then ``-<slug>``; ask on a tie.

    A suffix match would let slug ``study`` pick up
    ``2026-12-20-edge-inference-study``.
    """
    text = _read_home(source) if source == _RESEARCH_HOME else _read(source)
    assert "whose name is a date followed by `-<slug>`" in text
    assert "when more than one matches" in text.lower()
    assert "ending in `-<slug>`" not in text


def test_research_suite_folder_is_created_dated_by_the_first_stages() -> None:
    ideate = _read("research-ideate")
    assert "`<project-root>/.apothem/plans/<YYYY-MM-DD>-<slug>/`, dated today" in ideate
    assert "plans/edge-inference-study/" not in ideate
    spec = _read("research-spec")
    assert "folder `/research-ideate` created" in spec
    sources = _read("research-sources")
    assert "plans/new-question" not in sources


def test_research_writers_name_their_folders() -> None:
    spec = _read("research-spec")
    assert "`<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/brief.md`" in spec
    assert "`kind` (`quick`)" in spec
    review = _read("research-review")
    assert (
        "`<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<paper-slug>/review.md`"
        in review
    )
    assert "`kind: quick`" in review
    template = (
        _ROOT / "src" / "apothem" / "skills" / "research-suite" / "research-template.md"
    ).read_text(encoding="utf-8")
    assert "**Suite folders:** `<YYYY-MM-DD>-<slug>`" in template
