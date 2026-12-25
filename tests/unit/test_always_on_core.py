# REUSE-IgnoreStart
"""The always-on rule set is four core rules plus the rule index, and no more.

Every rule file that carries ``alwaysApply: true`` is loaded into every session
by a harness that honours the key, so the set is held small by decision. This
module is the gate on that decision:

* the always-on set equals the core list below, so promoting a rule is an
  explicit edit to this file (and, if the bytes need it, to the matcher's
  ceilings), reviewed as a change to what loads in every session;
* the loaded text of that set stays under the byte ceilings;
* every other rule is path-scoped (``alwaysApply: false`` with a real
  ``pathFilter``), and a companion never reaches a file its parent does not;
* the demoted rules do not match the generic source paths of a host project,
  and no scoped rule is unconditional in Claude Code (a ``paths`` list of
  ``**`` alone loads at launch like a rule with none);
* the rule index names every parent rule and only rules that exist, so a rule
  added without an index mention fails here instead of going unreachable.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Final

import pytest
import yaml

from apothem.conformity import always_on_budget_grep as budget
from apothem.harnesses._shared.install_driver import apply_claude_rules
from apothem.harnesses._shared.install_driver_converters import (
    _antigravity_rule_text,
    _claude_rule_text,
)
from apothem.lib.harness_registry import SUPPORTED_PACKAGE_KEYS
from apothem.lib.propagation import InstallEntry
from tests._shared.claude_rule_scope import (
    loads_at_launch_text,
    matches,
    unconditional,
)

_REPO: Final[Path] = Path(__file__).resolve().parents[2]
_RULES: Final[Path] = _REPO / "src" / "apothem" / "rules"

#: The four core rules. Promoting a rule edits this set.
CORE: Final[frozenset[str]] = frozenset(
    {"agnostic-posture", "authority-inquiry", "session-closure", "context-management"}
)
INDEX: Final[str] = "apothem-rule-index"
ALWAYS_ON: Final[frozenset[str]] = CORE | {INDEX}

#: The rules that were always-on before the core was cut to four. Each one now
#: carries a path scope; its companions follow its filter.
DEMOTED: Final[tuple[str, ...]] = (
    "agent-orchestration",
    "agile-sprints",
    "auto-memory",
    "authoritative-referencing",
    "canonical-layout",
    "clean-room-generation",
    "cognitive-identity",
    "definitiveness",
    "disclosure-ledger",
    "etc-extension",
    "expertise-posture",
    "freshness-facade",
    "host-discovery",
    "interactive-questions",
    "operational-mandates",
    "persistent-conventions-vigilance",
    "pre-emission-gate",
    "production-ready-prs",
    "systemic-participation",
    "ten-dimension-check",
    "tool-use-discipline",
)

#: Ceilings, pinned here so that raising one is a visible edit to this file.
EXPECTED_ALWAYS_ON_CEILING: Final[int] = 40_250
EXPECTED_INDEX_CEILING: Final[int] = 5_250
EXPECTED_PATH_LOADED_CEILING: Final[int] = 115_000
EXPECTED_ANCHOR_PATH_LOADED_CEILING: Final[int] = 32_000
EXPECTED_DOCS_PATH_LOADED_CEILING: Final[int] = 147_000

#: Paths that stand for generic source files in a host project.
GENERIC_PATHS: Final[tuple[str, ...]] = (
    "src/app/main.py",
    "tests/test_main.py",
    "scripts/build.sh",
    "web/App.tsx",
    "src/agents/planner.py",
    "src/services/update.py",
    "src/cli/install.ts",
    "lib/install.rb",
    "pkg/uninstall.go",
    "app/update.js",
)

#: One path per demoted rule that its filter is meant to match.
INTENDED_PATH: Final[dict[str, str]] = {
    "agent-orchestration": ".claude/agents/reviewer.md",
    "agile-sprints": ".apothem/plans/suite/MASTER-PLAN.md",
    # A project-local path. Claude Code matches a rule only against files inside
    # the working directory, so the real auto-memory directory (under the
    # user's Claude home) never path-loads this rule; it reaches a session
    # through the rule index.
    "auto-memory": "memory/MEMORY.md",
    "authoritative-referencing": "docs/guide.md",
    "canonical-layout": ".apothem/plans/suite/phases/01-setup/REPORT.md",
    "clean-room-generation": ".claude/skills/review/SKILL.md",
    "cognitive-identity": ".claude/skills/review/SKILL.md",
    "definitiveness": "src/apothem/rules/definitiveness.md",
    "disclosure-ledger": ".claude/commands/ship.md",
    "etc-extension": ".claude/commands/ship.md",
    "expertise-posture": ".claude/agents/reviewer.md",
    "freshness-facade": "README.md",
    "host-discovery": "pyproject.toml",
    "interactive-questions": ".claude/commands/ship.md",
    "operational-mandates": ".claude/agents/reviewer.md",
    "persistent-conventions-vigilance": ".claude/hooks/notes.md",
    "pre-emission-gate": ".claude/skills/review/SKILL.md",
    "production-ready-prs": "CHANGELOG.md",
    "systemic-participation": "src/pkg/__init__.py",
    "ten-dimension-check": ".claude/commands/ship.md",
    "tool-use-discipline": ".claude/agents/reviewer.md",
}


def _read(stem: str) -> str:
    return (_RULES / f"{stem}.md").read_text(encoding="utf-8")


def _fields(stem: str) -> dict[str, str]:
    return budget.parse_frontmatter(_read(stem))[0]


def _globs(stem: str) -> list[str]:
    raw = _fields(stem).get("pathFilter", "")
    return [item.strip() for item in raw.split(",") if item.strip()]


def _stems() -> list[str]:
    return sorted(p.stem for p in _RULES.glob("*.md") if p.name != "README.md")


def _is_parent(stem: str, stems: list[str]) -> bool:
    """A parent has no other rule's stem as a prefix before a hyphen."""
    return not any(stem != other and stem.startswith(other + "-") for other in stems)


def _companions(parent: str) -> list[str]:
    return [s for s in _stems() if s.startswith(parent + "-")]


def _index_body() -> str:
    """The index text before its ``## Bindings`` section."""
    return budget.strip_bindings_section(budget.parse_frontmatter(_read(INDEX))[1])


# --- the always-on set --------------------------------------------------


def test_always_on_set_is_the_core_plus_the_index() -> None:
    actual = {stem for stem in _stems() if budget.is_always_on(_fields(stem))}
    assert actual == ALWAYS_ON, (
        "the always-on set changed; edit CORE in this module in the same "
        f"change-set as the promotion. Unexpected: {sorted(actual - ALWAYS_ON)}; "
        f"missing: {sorted(ALWAYS_ON - actual)}"
    )


def test_ceilings_are_the_reviewed_values() -> None:
    assert budget.MAX_ALWAYS_ON_LOADED_BYTES == EXPECTED_ALWAYS_ON_CEILING
    assert budget.MAX_INDEX_LOADED_BYTES == EXPECTED_INDEX_CEILING
    assert budget.INDEX_RULE_STEM == INDEX


def test_always_on_set_fits_the_byte_ceiling() -> None:
    loaded = {stem: budget.measure_loaded(_read(stem))[0] for stem in ALWAYS_ON}
    assert sum(loaded.values()) <= budget.MAX_ALWAYS_ON_LOADED_BYTES, loaded
    assert loaded[INDEX] <= budget.MAX_INDEX_LOADED_BYTES, loaded[INDEX]


def test_every_always_on_body_is_under_the_word_budget() -> None:
    for stem in sorted(ALWAYS_ON):
        _, words = budget.measure(_read(stem))
        assert words <= budget.MAX_SUBSTANTIVE_WORDS, (stem, words)


def test_every_other_rule_is_path_scoped() -> None:
    for stem in _stems():
        if stem in ALWAYS_ON:
            continue
        fields = _fields(stem)
        assert fields.get("alwaysApply", "").lower() == "false", stem
        assert _globs(stem), f"{stem}: a scoped rule needs a non-empty pathFilter"


def test_core_and_index_carry_no_path_scope() -> None:
    for stem in sorted(ALWAYS_ON):
        fields = _fields(stem)
        assert fields.get("pathFilter", "").strip() == "", stem
        assert fields.get("alwaysApply", "").lower() == "true", stem


# --- the demoted rules' filters ------------------------------------------


def test_demoted_list_names_existing_scoped_parents() -> None:
    stems = _stems()
    assert len(set(DEMOTED)) == len(DEMOTED) == 21
    for stem in DEMOTED:
        assert stem in stems, stem
        assert _is_parent(stem, stems), stem
        assert stem not in ALWAYS_ON, stem


def test_companions_never_reach_a_file_their_parent_does_not() -> None:
    # Every scoped parent, not only the demoted ones: a companion that reaches
    # further than its parent loads without it.
    stems = _stems()
    scoped = [s for s in stems if s not in ALWAYS_ON and _is_parent(s, stems)]
    assert set(DEMOTED) <= set(scoped)
    for parent in scoped:
        parent_globs = set(_globs(parent))
        for companion in _companions(parent):
            extra = set(_globs(companion)) - parent_globs
            assert not extra, (
                f"{companion} would load without {parent} on: {sorted(extra)}"
            )


@pytest.mark.parametrize("path", GENERIC_PATHS)
def test_demoted_rules_do_not_match_generic_source_paths(path: str) -> None:
    for stem in DEMOTED:
        assert not matches(_globs(stem), path), f"{stem} matches {path}"
        for companion in _companions(stem):
            assert not matches(_globs(companion), path), f"{companion} matches {path}"


def test_no_scoped_rule_is_unconditional_in_claude_code() -> None:
    # Claude Code loads a rule at launch when its ``paths`` list is empty after
    # a trailing ``/**`` is stripped, or is ``**`` alone. Such a rule would load
    # in every session while ``alwaysApply: false`` kept it out of the budget.
    catch_all = {"**", "**/*", "*", "**/*.*"}
    for stem in _stems():
        if stem in ALWAYS_ON:
            continue
        globs = _globs(stem)
        assert not unconditional(globs), f"{stem} loads at launch: {globs}"
        assert not catch_all & set(globs), stem


#: Rules whose globs once matched nearly every file a session reads
#: (``**/*.md``, ``**/*.py``, ``**/*.json`` ...). Each now names the surfaces
#: it governs, mapped here to one path it must still match.
FORMER_CATCH_ALL: Final[dict[str, str]] = {
    "propagation": ".claude-plugin/plugin.json",
    "surgical-manipulation": ".cursor/rules/apothem-rules.mdc",
    "code-craft-markdown": "docs/guide.md",
    "large-files": ".apothem/plans/suite/MASTER-PLAN.md",
    "authority-inquiry-categories": ".github/CODEOWNERS",
    "bidirectional-binding": "docs/adr/0001-record.md",
    "visual-leverage": "docs/architecture.md",
}

#: Generic reads: none of the former catch-all rules may load on these.
GENERIC_READS: Final[tuple[str, ...]] = (
    *GENERIC_PATHS,
    "README.md",
    "notes.md",
    "src/app/README.md",
    "config/settings.yaml",
    "package.json",
    "pyproject.toml",
    "data/report.json",
)


@pytest.mark.parametrize("stem", sorted(FORMER_CATCH_ALL))
def test_former_catch_all_rules_skip_generic_reads(stem: str) -> None:
    globs = _globs(stem)
    hits = [path for path in GENERIC_READS if matches(globs, path)]
    assert not hits, f"{stem} loads on generic reads: {hits}"
    assert matches(globs, FORMER_CATCH_ALL[stem]), stem


#: Anchor and docs reads load only the rules that govern those files. The
#: general authoring rules below reach them through the rule index.
ANCHOR_AND_DOCS_READS: Final[tuple[str, ...]] = (
    "CLAUDE.md",
    "AGENTS.md",
    ".github/copilot-instructions.md",
    "docs/guide.md",
    "site/content/docs/guide.mdx",
)
OFF_ANCHOR_AND_DOCS: Final[tuple[str, ...]] = (
    "authority-inquiry-categories",
    "bidirectional-binding",
    "clean-room-generation",
    "cognitive-identity",
    "definitiveness",
    "disclosure-ledger",
    "etc-extension",
    "expertise-posture",
    "interactive-questions",
    "human-sign-off",
    "logic-vigilance",
    "operational-mandates",
    "persistent-conventions-vigilance",
    "pre-emission-gate",
    "systemic-participation",
    "ten-dimension-check",
    "tool-use-discipline",
)


@pytest.mark.parametrize("stem", OFF_ANCHOR_AND_DOCS)
def test_authoring_rules_skip_anchor_and_docs_reads(stem: str) -> None:
    family = [stem, *(p.stem for p in _RULES.glob(f"{stem}-*.md"))]
    for name in family:
        globs = _globs(name)
        hits = [path for path in ANCHOR_AND_DOCS_READS if matches(globs, path)]
        assert not hits, f"{name} loads on anchor or docs reads: {hits}"


#: Rules for ``.github`` files name the files they govern, so the Copilot
#: instruction file under ``.github`` loads none of them.
GITHUB_FILE_RULES: Final[tuple[str, ...]] = (
    "production-ready-prs",
    "sota-elevation",
    "systemic-participation",
)


@pytest.mark.parametrize("stem", GITHUB_FILE_RULES)
def test_github_rules_skip_the_copilot_instruction_file(stem: str) -> None:
    family = [stem, *(p.stem for p in _RULES.glob(f"{stem}-*.md"))]
    for name in family:
        globs = _globs(name)
        assert not matches(globs, ".github/copilot-instructions.md"), name
        assert matches(globs, ".github/workflows/ci.yml"), name
        assert matches(globs, ".github/actions/setup/action.yml"), name


def test_path_loaded_ceiling_is_the_reviewed_value() -> None:
    assert budget.MAX_PATH_LOADED_BYTES == EXPECTED_PATH_LOADED_CEILING
    assert budget.MAX_ANCHOR_PATH_LOADED_BYTES == EXPECTED_ANCHOR_PATH_LOADED_CEILING
    assert budget.MAX_DOCS_PATH_LOADED_BYTES == EXPECTED_DOCS_PATH_LOADED_CEILING


def test_code_craft_conventions_is_scoped_and_covers_its_ui_companion() -> None:
    # The universal floor: it loads on source files of every language, Python
    # and shell included (their language rules add bindings on top), and stays
    # off prose and docs.
    globs = _globs("code-craft-conventions")
    assert set(_globs("code-craft-ui")) <= set(globs)
    for path in ("docs/guide.md", "README.md", "notes.md", "CHANGELOG.md"):
        assert not matches(globs, path), path
    for path in (
        "web/app.ts",
        "cmd/main.go",
        "src/lib.rs",
        "Cargo.toml",
        "ui/App.tsx",
        "src/app/main.py",
        "scripts/build.sh",
        "scripts/build.ps1",
        "pyproject.toml",
    ):
        assert matches(globs, path), path


def test_language_rules_cover_only_their_language() -> None:
    # Language rules hold bindings for their own language only.
    python = _globs("code-craft-python")
    shell = _globs("code-craft-shell")
    assert matches(python, "src/app/main.py")
    assert matches(shell, "scripts/build.sh")
    for path in ("web/app.ts", "cmd/main.go", "scripts/build.sh"):
        assert not matches(python, path), path
    for path in ("web/app.ts", "cmd/main.go", "src/app/main.py"):
        assert not matches(shell, path), path


#: Parent rules added for any kind of work, each with one path it must match
#: and generic reads it must not load on.
NEW_PARENT_PATHS: Final[dict[str, str]] = {
    "large-files": ".apothem/plans/suite/PROGRESS.md",
    "logic-vigilance": ".claude/commands/ship.md",
    "stage-files": ".apothem/work/01-intent.md",
    "human-sign-off": ".claude/skills/release/SKILL.md",
    "user-experience-first": ".claude/output-styles/terse.md",
    "code-craft-comments": "src/app/main.py",
}


@pytest.mark.parametrize("stem", sorted(NEW_PARENT_PATHS))
def test_new_parent_rules_are_scoped_and_match_their_surface(stem: str) -> None:
    stems = _stems()
    assert stem in stems, stem
    assert _is_parent(stem, stems), stem
    globs = _globs(stem)
    assert matches(globs, NEW_PARENT_PATHS[stem]), stem
    for path in ("README.md", "notes.md", "CLAUDE.md", "AGENTS.md", "package.json"):
        assert not matches(globs, path), (stem, path)


def test_merged_companions_stay_inside_their_parents() -> None:
    for parent, companion in (
        ("interactive-questions", "interactive-questions-detail"),
        ("authoritative-referencing", "authoritative-referencing-access"),
        ("visual-leverage", "visual-leverage-math"),
    ):
        assert set(_globs(companion)) <= set(_globs(parent)), companion
    assert matches(_globs("visual-leverage-math"), "paper/manuscript/main.tex")


def test_installer_scripts_still_match_production_ready_prs() -> None:
    globs = _globs("production-ready-prs")
    assert globs == _globs("production-ready-prs-surfaces")
    for path in (
        "install.sh",
        "install.ps1",
        "bin/update.sh",
        "scripts/installer/uninstall.ps1",
        ".github/workflows/ci.yml",
    ):
        assert matches(globs, path), path


def test_demoted_rules_match_the_surface_they_govern() -> None:
    assert set(INTENDED_PATH) == set(DEMOTED)
    for stem, path in INTENDED_PATH.items():
        assert matches(_globs(stem), path), f"{stem} does not match {path}"


def test_glob_helper_semantics() -> None:
    assert matches(["**/rules/**/*.md"], "rules/x.md")
    assert matches(["**/rules/**/*.md"], "src/apothem/rules/x.md")
    assert not matches(["**/rules/**/*.md"], "src/apothem/rules/x.py")
    assert matches(["**/README.md"], "README.md")
    assert matches(["**/docs/**"], "docs/a/b.md")
    assert not matches(["**/docs/**"], "src/documents/b.md")


def test_glob_helper_uses_gitignore_semantics_for_bare_patterns() -> None:
    # Claude Code matches rule globs the way .gitignore does: a pattern with no
    # slash matches at any depth, so ``update.*`` is not a root-only pattern.
    assert matches(["update.*"], "src/services/update.py")
    assert matches(["*.md"], "docs/b.md")
    assert matches(["/update.*"], "update.sh")
    assert not matches(["/update.*"], "src/services/update.py")
    assert not unconditional(["/update.*"])


# --- the rule index ------------------------------------------------------


def test_index_names_every_parent_rule() -> None:
    stems = _stems()
    body = _index_body()
    missing = [
        stem
        for stem in stems
        if _is_parent(stem, stems) and stem != INDEX and f"`{stem}`" not in body
    ]
    assert not missing, (
        f"add these rules to src/apothem/rules/{INDEX}.md under the situation "
        f"that calls for each: {missing}"
    )


def test_index_names_only_rules_that_exist() -> None:
    stems = set(_stems())
    named = set(re.findall(r"`([a-z0-9]+(?:-[a-z0-9]+)+)`", _index_body()))
    assert named, "the index names no rules"
    assert not named - stems, f"the index names missing rules: {sorted(named - stems)}"


#: The one companion the index names itself: prompt refinement and the
#: loop-until-dry check are situations of their own, and a reader sent to the
#: parent would load a rule that holds neither procedure.
INDEXED_COMPANIONS: Final[frozenset[str]] = frozenset({"agent-orchestration-patterns"})


def test_index_names_no_companion() -> None:
    stems = _stems()
    named = set(re.findall(r"`([a-z0-9]+(?:-[a-z0-9]+)+)`", _index_body()))
    companions = {s for s in named if not _is_parent(s, stems)} - INDEXED_COMPANIONS
    assert not companions, (
        f"companions are opened from their parent: {sorted(companions)}"
    )


def test_index_points_refinement_and_convergence_at_their_procedures() -> None:
    line = next(row for row in _index_body().splitlines() if "Refining a prompt" in row)
    assert "`agent-orchestration-patterns` (§3.4, §7.7)" in line
    patterns = _read("agent-orchestration-patterns")
    assert "**3.4 — Prompt refinement.**" in patterns
    assert "**7.7 — Loop until dry.**" in patterns


def test_index_has_a_row_for_committing_and_publishing() -> None:
    line = next(row for row in _index_body().splitlines() if "**Committing" in row)
    assert "human authors only" in line
    assert "`production-ready-prs`" in line
    assert "`human-sign-off`" in line


def test_index_names_the_core_rules() -> None:
    body = _index_body()
    for stem in CORE:
        assert f"`{stem}`" in body, stem


def test_index_does_not_say_the_core_is_loaded_unconditionally() -> None:
    # Some harnesses load no rule file at launch (and the Claude Code plugin
    # used alone loads none), so the index cannot tell the reader the core is
    # already in context. It tells the reader to read the core where it is not.
    section = _index_body().split("## What loads", 1)[1].split("## When to read", 1)[0]
    assert "MUST read them now" in section
    lowered = section.lower()
    for phrase in ("always on", "always-on", "loads with them", "already in context"):
        assert phrase not in lowered, phrase


def test_index_is_harness_neutral() -> None:
    text = _read(INDEX)
    for brand in ("Claude Code", "Claude Opus", "Claude Sonnet", "Claude Haiku"):
        assert brand not in text, brand


# --- what each harness loads ---------------------------------------------

#: Provider files that carry no Apothem rule text at all.
NO_RULE_TEXT: Final[frozenset[str]] = frozenset({"glm"})


def test_core_states_the_definite_and_reasoned_floor() -> None:
    text = _read("authority-inquiry")
    assert 'every "done" or "pass" names what was checked' in text
    assert 'say "I cannot confirm this" and what would confirm it' in text
    assert "label code you did not run as untested" in text
    assert "(Recommended) states its reason and the evidence behind it" in text


def test_every_rule_carrying_harness_gets_the_definite_floor() -> None:
    # A harness gets the sentence from the shared disciplines section in its
    # anchor, or from the core rules it installs (loaded at launch, or read on
    # the instruction of the rule index it is pointed at).
    harnesses = _REPO / "src" / "apothem" / "harnesses"
    disciplines = (harnesses / "_shared" / "disciplines.md").read_text(encoding="utf-8")
    assert 'every "done" or "pass" names what was checked' in disciplines
    assert "An option marked (Recommended) states why it is preferred" in disciplines
    manifest = yaml.safe_load(
        (_REPO / "src/apothem/lib/propagation-manifest.yaml").read_text(
            encoding="utf-8"
        )
    )["harnesses"]
    for package in sorted(set(SUPPORTED_PACKAGE_KEYS) - NO_RULE_TEXT):
        carries_section = any(
            "## Engineering disciplines in force"
            in path.read_text(encoding="utf-8", errors="replace")
            for path in (harnesses / package / "templates").glob("*")
            if path.is_file()
        )
        installs_core = any(
            entry.get("source") == "rules/"
            for entry in manifest[package].get("install", [])
        )
        assert carries_section or installs_core, package


def test_claude_copy_scopes_every_rule_but_the_core_and_index() -> None:
    launch = {
        stem
        for stem in _stems()
        if loads_at_launch_text(_claude_rule_text(_RULES / f"{stem}.md"))
    }
    assert launch == ALWAYS_ON


def test_engine_install_leaves_only_the_core_and_index_unscoped(
    tmp_path: Path,
) -> None:
    entry = InstallEntry(
        source="rules/", target="${HARNESS_ROOT}/rules/", mode="claude_rules"
    )
    root = tmp_path / ".claude"
    results = apply_claude_rules(entry, harness_root=root, harness_name="claude_code")
    assert results
    assert all(r.outcome in {"created", "updated", "unchanged"} for r in results), [
        (r.outcome, r.message) for r in results if r.outcome == "error"
    ]
    installed = sorted((root / "rules").glob("*.md"))
    assert installed
    launch = {
        p.stem for p in installed if loads_at_launch_text(p.read_text(encoding="utf-8"))
    }
    assert launch == ALWAYS_ON


def test_antigravity_copies_leave_out_the_bindings_section() -> None:
    # Antigravity loads a trigger: always_on rule whole in every session; the
    # closing ``## Bindings`` section is maintainer text, not instructions.
    for stem in sorted(ALWAYS_ON | {"propagation", "surgical-manipulation"}):
        rendered = _antigravity_rule_text(_RULES / f"{stem}.md")
        assert "\n## Bindings (" not in rendered, stem


def test_antigravity_marks_exactly_the_five_always_on() -> None:
    always_on_bytes = 0
    triggers: dict[str, str] = {}
    for stem in _stems():
        rendered = _antigravity_rule_text(_RULES / f"{stem}.md")
        match = re.search(r"^trigger: (\w+)$", rendered, re.MULTILINE)
        assert match, stem
        triggers[stem] = match.group(1)
        if match.group(1) == "always_on":
            always_on_bytes += len(rendered.encode("utf-8"))
    assert {s for s, t in triggers.items() if t == "always_on"} == ALWAYS_ON
    assert {t for s, t in triggers.items() if s not in ALWAYS_ON} == {"glob"}
    # The vendor shares 20,000 tokens across the always-on rule files.
    assert always_on_bytes / 3.5 < 20_000


# REUSE-IgnoreEnd
