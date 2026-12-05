# SPDX-License-Identifier: MIT

# REUSE-IgnoreStart
"""Bootstrap-context assembly for the SessionStart hook (``hooks.session_start_bootstrap``).

On every session start the hook builds the injected context from inputs that may
be empty or absent — an empty payload, no memory index, no active plan suite.
Each summary builder (session metadata, memory, plan) must tolerate the missing
case and emit a blank section rather than raise, since a bootstrap fault would
fail the first turn of every session. These tests pin the empty-input and
populated-input paths for each builder plus the composed ``main`` output.
"""

from __future__ import annotations

import json
import re
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Final

import pytest

_HOOKS_DIR = Path(__file__).resolve().parents[2] / "src" / "apothem" / "hooks"
if str(_HOOKS_DIR) not in sys.path:
    sys.path.insert(0, str(_HOOKS_DIR))

import session_start_bootstrap as ssb  # noqa: E402


class TestSessionMeta:
    """Extracting session metadata from the hook payload.

    Covers the empty payload yielding blank metadata, extraction from a
    populated payload, bullet-row rendering, and coercion of non-string fields
    to empty rather than propagating the wrong type.
    """

    def test_empty_payload_returns_blank_meta(self) -> None:
        meta = ssb.SessionMeta.from_payload(None)

        assert meta.source == ""
        assert meta.lines() == []

    def test_populated_payload_extracts_fields(self) -> None:
        meta = ssb.SessionMeta.from_payload(
            {"source": "startup", "model": "opus", "agent_type": "general"}
        )

        assert meta.source == "startup"
        assert meta.model == "opus"
        assert meta.agent_type == "general"

    def test_lines_renders_bullet_rows(self) -> None:
        meta = ssb.SessionMeta(source="startup", model="opus", agent_type="")

        lines = meta.lines()

        assert "- Session source: startup" in lines
        assert "- Model: opus" in lines
        assert not any("Agent:" in line for line in lines)

    def test_non_string_fields_coerced_to_empty(self) -> None:
        meta = ssb.SessionMeta.from_payload(
            {"source": 123, "model": None, "agent_type": ["x"]}
        )

        assert meta.source == ""
        assert meta.model == ""
        assert meta.agent_type == ""


class TestMemorySummary:
    """Rendering the memory-tier summary block.

    Covers that an empty summary produces no lines at all, so the bootstrap
    output carries no empty heading, against the populated rendering.
    """

    def test_empty_summary_produces_no_lines(self) -> None:
        assert ssb.MemorySummary().lines() == []

    def test_lines_rendering(self) -> None:
        summary = ssb.MemorySummary(
            overview="A project",
            latest="2026-04-19 note",
            topic_files=["a.md", "b.md", "c.md", "d.md"],
            key_conventions=["rule1", "rule2", "rule3", "rule4"],
        )

        lines = summary.lines()

        assert "- Project overview: A project" in lines
        assert "- Latest memory entry: 2026-04-19 note" in lines
        assert "- Topic files: a.md, b.md, c.md" in lines
        assert sum(1 for line in lines if line.startswith("- Convention:")) == 3


class TestPlanSummary:
    """Rendering the plan-suite summary block.

    Covers that an empty summary produces no lines, against the populated
    rendering of every field.
    """

    def test_empty_summary_produces_no_lines(self) -> None:
        assert ssb.PlanSummary().lines() == []

    def test_lines_renders_all_fields(self) -> None:
        summary = ssb.PlanSummary(
            suite_name="repo-plan",
            status="in-progress",
            phase_in_progress="02",
            task_in_progress="T2.3",
            next_action="Do X",
            blockers="None",
            critical_files=["a.py", "b.py", "c.py", "d.py", "e.py", "f.py"],
        )

        lines = summary.lines()

        assert "- Active suite: repo-plan" in lines
        assert "- Suite status: in-progress" in lines
        assert "- Phase in progress: 02" in lines
        assert "- Next action: Do X" in lines
        assert sum(1 for line in lines if line.startswith("- Critical file:")) == 5


class TestSectionParsing:
    """Primitives for reading values out of a Markdown section.

    Covers first-non-blank content lookup (including the empty section), bold
    field lookup (including the missing key), and heading-value tail
    extraction.
    """

    def test_first_nonblank_finds_first_content_line(self, tmp_path: Path) -> None:
        path = tmp_path / "memory.md"
        path.write_text(
            "# Title\n\n## Project Overview\n\n\nFirst line.\nSecond.\n## Other\n",
            encoding="utf-8",
        )

        assert ssb.first_nonblank(path, "## Project Overview") == "First line."

    def test_first_nonblank_empty_section_returns_empty(self, tmp_path: Path) -> None:
        path = tmp_path / "memory.md"
        path.write_text("## Project Overview\n## Other\n", encoding="utf-8")

        assert ssb.first_nonblank(path, "## Project Overview") == ""

    def test_bold_field_returns_value(self, tmp_path: Path) -> None:
        path = tmp_path / "f.md"
        path.write_text("**Latest:** 2026-04-19 update\n", encoding="utf-8")

        assert ssb.bold_field(path, "Latest") == "2026-04-19 update"

    def test_bold_field_missing_key_returns_empty(self, tmp_path: Path) -> None:
        path = tmp_path / "f.md"
        path.write_text("**Other:** x\n", encoding="utf-8")

        assert ssb.bold_field(path, "Latest") == ""

    def test_heading_value_extracts_tail(self, tmp_path: Path) -> None:
        path = tmp_path / "p.md"
        path.write_text("## Status: in-progress\n", encoding="utf-8")

        assert ssb.heading_value(path, "## Status:") == "in-progress"


class TestTopicFileNames:
    """Collecting topic file names from an index document.

    Covers that only Markdown links are extracted, that non-``.md`` links are
    ignored, and that the limit caps the result count.
    """

    def test_extracts_only_markdown_links(self, tmp_path: Path) -> None:
        path = tmp_path / "MEMORY.md"
        path.write_text(
            "## Topic Files\n"
            "- [Hooks](hooks.md) — inline `dispatch.ps1` mention\n"
            "- [Patterns](patterns.md) with `set -e` snippet\n"
            "## Other\n",
            encoding="utf-8",
        )

        result = ssb.topic_file_names(path, "## Topic Files")

        assert result == ["hooks.md", "patterns.md"]

    def test_limit_caps_results(self, tmp_path: Path) -> None:
        path = tmp_path / "MEMORY.md"
        path.write_text(
            "## Topic Files\n- [A](a.md)\n- [B](b.md)\n- [C](c.md)\n- [D](d.md)\n",
            encoding="utf-8",
        )

        assert ssb.topic_file_names(path, "## Topic Files", limit=2) == [
            "a.md",
            "b.md",
        ]

    def test_ignores_non_md_links(self, tmp_path: Path) -> None:
        path = tmp_path / "MEMORY.md"
        path.write_text(
            "## Topic Files\n- [site](https://example.com)\n- [a](a.md)\n",
            encoding="utf-8",
        )

        assert ssb.topic_file_names(path, "## Topic Files") == ["a.md"]


class TestBulletsUnder:
    """Collecting bullet items beneath a heading.

    Covers extraction of the bullets and the stop boundary at the next
    second-level heading, so one section never absorbs the next.
    """

    def test_extracts_bullets(self, tmp_path: Path) -> None:
        path = tmp_path / "m.md"
        path.write_text(
            "## Key Conventions\n- one\n- two\n- three\n- four\n## Other\n",
            encoding="utf-8",
        )

        assert ssb.bullets_under(path, "## Key Conventions") == [
            "one",
            "two",
            "three",
        ]

    def test_stops_at_next_h2(self, tmp_path: Path) -> None:
        path = tmp_path / "m.md"
        path.write_text(
            "## A\n- x\n## B\n- y\n",
            encoding="utf-8",
        )

        assert ssb.bullets_under(path, "## A") == ["x"]


class TestNumberedUnder:
    """Collecting numbered items beneath a heading.

    Covers extraction of the ordered items.
    """

    def test_extracts_numbered_items(self, tmp_path: Path) -> None:
        path = tmp_path / "p.md"
        path.write_text(
            "### Critical Files for Next Phase\n"
            "1. file_a.py\n2. file_b.py\n3. file_c.py\n"
            "### Other\n",
            encoding="utf-8",
        )

        result = ssb.numbered_under(path, "### Critical Files for Next Phase")

        assert result == ["file_a.py", "file_b.py", "file_c.py"]


class TestProjectSlug:
    """Slugifying a project path into a directory key.

    Covers the Windows-shaped path, whose separators and drive letter must
    survive slugification.
    """

    def test_windows_path_slugified(self) -> None:
        result = ssb.project_slug(Path("C:/Users/test-user/.claude"))

        assert result == "C--Users-test-user--claude"

    def test_every_other_character_becomes_a_dash(self) -> None:
        # Claude Code keeps letters and digits, case included, and turns every
        # other character (``_``, a space, ``.``) into ``-``.
        result = ssb.project_slug(Path("/home/Dev/my_app v2.1"))

        assert result == "-home-Dev-my-app-v2-1"


class TestFindMemoryIndex:
    """Locating the memory index for the operator's project.

    The store lives under a harness root's ``projects/<slug>/memory`` and is
    keyed by the **project** directory's slug, never by the harness root's.
    Covers the direct match winning, a missing projects directory returning
    none, extra harness roots, and the leaf fallback, which matches on a
    path-boundary suffix and rejects a bare substring so a similarly-named
    project cannot be picked.
    """

    @pytest.fixture(autouse=True)
    def _config_dir(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        harness = tmp_path / "harness"
        monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(harness))
        return harness

    def test_direct_match_wins(self, tmp_path: Path) -> None:
        project = tmp_path / "work" / "proj"
        slug = ssb.project_slug(project)
        direct = tmp_path / "harness" / "projects" / slug / "memory" / "MEMORY.md"
        direct.parent.mkdir(parents=True)
        direct.write_text("# m", encoding="utf-8")

        assert ssb.find_memory_index(project) == direct

    def test_harness_root_slug_never_matches(self, tmp_path: Path) -> None:
        # The earlier bug: the slug of the harness root itself was looked up,
        # which can never be the operator's project.
        harness = tmp_path / "harness"
        wrong = (
            harness / "projects" / ssb.project_slug(harness) / "memory" / "MEMORY.md"
        )
        wrong.parent.mkdir(parents=True)
        wrong.write_text("# m", encoding="utf-8")

        assert ssb.find_memory_index(tmp_path / "work" / "proj") is None

    def test_extra_harness_root_is_searched(self, tmp_path: Path) -> None:
        project = tmp_path / "work" / "proj"
        extra = tmp_path / "installed"
        found = extra / "projects" / ssb.project_slug(project) / "memory" / "MEMORY.md"
        found.parent.mkdir(parents=True)
        found.write_text("# m", encoding="utf-8")

        assert ssb.find_memory_index(project, (extra,)) == found

    def test_missing_projects_dir_returns_none(self, tmp_path: Path) -> None:
        assert ssb.find_memory_index(tmp_path / "empty") is None

    def test_project_with_underscore_and_space_is_found(self, tmp_path: Path) -> None:
        # The on-disk folder Claude Code makes for ``.../my_app v2``.
        project = tmp_path / "work" / "my_app v2"
        slug = "".join(
            ch if ch.isascii() and ch.isalnum() else "-" for ch in str(project)
        )
        direct = tmp_path / "harness" / "projects" / slug / "memory" / "MEMORY.md"
        direct.parent.mkdir(parents=True)
        direct.write_text("# m", encoding="utf-8")

        assert ssb.find_memory_index(project) == direct

    def test_another_project_ending_in_the_same_leaf_is_never_used(
        self, tmp_path: Path
    ) -> None:
        # ``-`` is also the slug separator, so a leaf-suffix match would take
        # ``.../other-proj`` for ``.../proj``: another project's memory.
        project = tmp_path / "work" / "proj"
        other = (
            tmp_path
            / "harness"
            / "projects"
            / "c--elsewhere-other-proj"
            / "memory"
            / "MEMORY.md"
        )
        other.parent.mkdir(parents=True)
        other.write_text("# m", encoding="utf-8")

        assert ssb.find_memory_index(project) is None

    def test_bare_substring_never_matches(self, tmp_path: Path) -> None:
        project = tmp_path / "my-app"
        other = (
            tmp_path
            / "harness"
            / "projects"
            / "c--work-my-app-fork"
            / "memory"
            / "MEMORY.md"
        )
        other.parent.mkdir(parents=True)
        other.write_text("# m", encoding="utf-8")

        assert ssb.find_memory_index(project) is None

    def test_shared_project_store_is_the_fallback(self, tmp_path: Path) -> None:
        # A harness with no per-project memory folder keeps the index in the
        # project's shared working directory.
        project = tmp_path / "work" / "proj"
        shared = project / ".apothem" / "memory" / "MEMORY.md"
        shared.parent.mkdir(parents=True)
        shared.write_text("# m", encoding="utf-8")

        assert ssb.find_memory_index(project) == shared

    def test_harness_store_wins_over_the_shared_store(self, tmp_path: Path) -> None:
        project = tmp_path / "work" / "proj"
        shared = project / ".apothem" / "memory" / "MEMORY.md"
        shared.parent.mkdir(parents=True)
        shared.write_text("# shared", encoding="utf-8")
        direct = (
            tmp_path
            / "harness"
            / "projects"
            / ssb.project_slug(project)
            / "memory"
            / "MEMORY.md"
        )
        direct.parent.mkdir(parents=True)
        direct.write_text("# harness", encoding="utf-8")

        assert ssb.find_memory_index(project) == direct


class TestResolveProjectDir:
    """The project directory is read from the environment, then the payload."""

    def test_claude_project_dir_wins(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(tmp_path))
        monkeypatch.delenv("LLM_PROJECT_DIR", raising=False)
        assert ssb.resolve_project_dir({"cwd": "/elsewhere"}) == tmp_path.resolve()

    def test_payload_cwd_ascends_to_git_root(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
        monkeypatch.delenv("LLM_PROJECT_DIR", raising=False)
        (tmp_path / ".git").mkdir()
        nested = tmp_path / "pkg" / "sub"
        nested.mkdir(parents=True)
        assert ssb.resolve_project_dir({"cwd": str(nested)}) == tmp_path.resolve()


class TestFindActiveSuite:
    """Selecting the active plan suite.

    Covers the no-plans-directory case returning none, selection of the most
    recent suite, and the skipping of incomplete suites.
    """

    def test_returns_none_when_no_plans_dir(self, tmp_path: Path) -> None:
        assert ssb.find_active_suite(tmp_path / ".plans") is None

    @pytest.mark.parametrize("newer_first", [False, True])
    def test_picks_most_recent_suite(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, newer_first: bool
    ) -> None:
        plans = tmp_path / ".plans"
        # The filesystem decides the order iterdir lists the two suites, so
        # pin it both ways: the newer suite must win whether it comes first
        # (a later, older entry is passed over) or last (it replaces the best).
        listed = Path.iterdir

        def ordered(self: Path) -> Iterator[Path]:
            entries = list(listed(self))
            if self == plans:
                entries.sort(key=lambda entry: entry.name, reverse=newer_first)
            return iter(entries)

        monkeypatch.setattr(Path, "iterdir", ordered)
        plans.mkdir()
        older = plans / "suite-a"
        older.mkdir()
        (older / "PROGRESS.md").write_text("a", encoding="utf-8")
        (older / "PLAN-NOTES.md").write_text("a", encoding="utf-8")
        newer = plans / "suite-b"
        newer.mkdir()
        (newer / "PROGRESS.md").write_text("b", encoding="utf-8")
        (newer / "PLAN-NOTES.md").write_text("b", encoding="utf-8")
        import os

        # Deterministic mtime delta via explicit absolute timestamps — no
        # wall-clock sleep, so the ordering holds regardless of filesystem
        # mtime granularity.
        base = 1_700_000_000
        os.utime(older / "PROGRESS.md", (base, base))
        os.utime(newer / "PROGRESS.md", (base + 10, base + 10))

        assert ssb.find_active_suite(plans) == newer

    def test_ignores_incomplete_suites(self, tmp_path: Path) -> None:
        plans = tmp_path / ".plans"
        incomplete = plans / "incomplete"
        incomplete.mkdir(parents=True)
        (incomplete / "PROGRESS.md").write_text("x", encoding="utf-8")

        assert ssb.find_active_suite(plans) is None


class TestBuildContext:
    """Assembling the full bootstrap context block.

    Covers the degraded path, where neither a plan nor memory is present and a
    placeholder is emitted, against the full assembly.
    """

    def test_no_plan_no_memory_emits_placeholder(self, tmp_path: Path) -> None:
        context = ssb.build_context(tmp_path, None)

        assert "Plan summary:" in context
        assert "No active plan suite detected" in context

    @staticmethod
    def _suite(plans: Path, name: str) -> Path:
        suite = plans / name
        suite.mkdir(parents=True)
        (suite / "PROGRESS.md").write_text("## Status: active\n", encoding="utf-8")
        (suite / "PLAN-NOTES.md").write_text("", encoding="utf-8")
        return suite

    def test_legacy_suite_is_read_when_the_canonical_tree_is_empty(
        self, tmp_path: Path
    ) -> None:
        # Every install creates an empty .apothem/plans/, so the folder's
        # existence must not hide a legacy suite that has not been migrated.
        project = tmp_path / "project"
        (project / ".apothem" / "plans").mkdir(parents=True)
        self._suite(project / ".plans", "legacy-suite")

        context = ssb.build_context(tmp_path / "installed", None, project)

        assert "legacy-suite" in context
        assert "No active plan suite detected" not in context
        assert "apothem migrate-workspace" in context

    def test_canonical_suite_wins_and_legacy_tree_still_gets_the_notice(
        self, tmp_path: Path
    ) -> None:
        project = tmp_path / "project"
        self._suite(project / ".apothem" / "plans", "new-suite")
        self._suite(project / ".plans", "old-suite")

        context = ssb.build_context(tmp_path / "installed", None, project)

        assert "new-suite" in context
        assert "old-suite" not in context
        assert "apothem migrate-workspace" in context

    def test_no_migration_notice_without_a_legacy_tree(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        self._suite(project / ".apothem" / "plans", "new-suite")

        context = ssb.build_context(tmp_path / "installed", None, project)

        assert "migrate-workspace" not in context

    def test_full_context_assembly(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        installed = tmp_path / "installed"
        (installed / "hooks" / "messages").mkdir(parents=True)
        harness = tmp_path / "harness"
        monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(harness))
        project = tmp_path / "project"
        memory = (
            harness / "projects" / ssb.project_slug(project) / "memory" / "MEMORY.md"
        )
        memory.parent.mkdir(parents=True)
        memory.write_text(
            "## Project Overview\nTest project.\n## Other\n",
            encoding="utf-8",
        )
        suite = project / ".apothem" / "plans" / "test-suite"
        suite.mkdir(parents=True)
        (suite / "PROGRESS.md").write_text(
            "## Status: active\n**Next action:** run tests\n",
            encoding="utf-8",
        )
        (suite / "PLAN-NOTES.md").write_text("", encoding="utf-8")

        payload = {"source": "startup", "model": "opus"}
        context = ssb.build_context(installed, payload, project)

        assert "Session bootstrap:" in context
        assert "- Session source: startup" in context
        assert "Memory summary:" in context
        assert "- Project overview: Test project." in context
        assert "Plan summary:" in context
        assert "- Active suite: test-suite" in context
        assert "- Next action: run tests" in context
        assert "Post-compaction recovery:" not in context

    def test_compact_source_carries_recovery_context(self, tmp_path: Path) -> None:
        installed = tmp_path / "installed"
        messages = installed / "hooks" / "messages"
        messages.mkdir(parents=True)
        (messages / "postcompact.md").write_text(
            "<!-- SPDX-License-Identifier: MIT -->\n\nReload PROGRESS.md.\n\n"
            "## Bindings\n\n- Drives: x\n",
            encoding="utf-8",
        )
        context = ssb.build_context(installed, {"source": "compact"}, tmp_path)

        assert "Post-compaction recovery:" in context
        assert "Reload PROGRESS.md." in context
        assert "SPDX" not in context
        assert "Bindings" not in context

    def test_plugin_pointer_names_a_resolved_path(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        (tmp_path / "plugin" / "rules").mkdir(parents=True)
        monkeypatch.setenv("CLAUDE_PLUGIN_ROOT", str(tmp_path / "plugin"))
        lines = ssb.plugin_alone_pointer()
        text = "\n".join(lines)
        assert "${" not in text
        assert str((tmp_path / "plugin" / "rules").resolve()) in text

    def test_plugin_pointer_names_the_rule_index_and_the_core_rules(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        rules = tmp_path / "plugin" / "rules"
        rules.mkdir(parents=True)
        (rules / "apothem-rule-index.md").write_text("# Index\n", encoding="utf-8")
        monkeypatch.setenv("CLAUDE_PLUGIN_ROOT", str(tmp_path / "plugin"))
        lines = ssb.plugin_alone_pointer()
        text = "\n".join(lines)
        # One line says the four core rules follow in short (nothing loads them
        # in this posture), when to read one in full, and names the index; the
        # index body is not inlined.
        pointer = [line for line in lines if "rule index" in line]
        assert len(pointer) == 1
        assert "apothem-rule-index.md" in pointer[0]
        assert "MUST read a core rule in full" in pointer[0]
        # session-closure governs only the close, so it is read then, not
        # before the first task (that read cost a turn in every session).
        assert "read it when you close, not at the start" in pointer[0]
        # The folder is named once in the whole block; the rules after it are
        # named relative to it.
        assert text.count(str(rules.resolve())) == 1
        # Then one digest line per core rule, in order, right after it.
        start = lines.index(pointer[0]) + 1
        names = (
            "agnostic-posture",
            "authority-inquiry",
            "session-closure",
            "context-management",
        )
        for offset, name in enumerate(names):
            assert lines[start + offset].startswith(f"  - {name}: ")
        # A summary, not the rule bodies: the whole block stays small.
        assert len(text.encode("utf-8")) < 2500
        assert "# Index" not in text
        assert "${" not in text
        assert text.isascii()

    def test_plugin_pointer_omits_the_index_line_when_the_file_is_absent(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        (tmp_path / "plugin" / "rules").mkdir(parents=True)
        monkeypatch.setenv("CLAUDE_PLUGIN_ROOT", str(tmp_path / "plugin"))
        text = "\n".join(ssb.plugin_alone_pointer())
        assert "rule index" not in text
        assert "agnostic-posture" not in text

    def test_plugin_pointer_core_rules_are_the_always_on_rules(self) -> None:
        # The tuple the pointer names is held to the rules that load in every
        # session: those whose frontmatter sets alwaysApply, bar the index.
        rules_dir = Path(ssb.__file__).resolve().parents[1] / "rules"
        always_on = {
            path.stem
            for path in rules_dir.glob("*.md")
            if re.search(
                r"^alwaysApply:\s*true\s*$",
                path.read_text(encoding="utf-8").split("\n---\n", 1)[0],
                re.MULTILINE,
            )
        }
        assert always_on - {"apothem-rule-index"} == set(ssb._CORE_RULES)

    def test_plugin_pointer_digest_covers_exactly_the_core_rules(self) -> None:
        assert set(ssb._CORE_DIGEST) == set(ssb._CORE_RULES)
        for name, line in ssb._CORE_DIGEST.items():
            assert line.isascii(), name
            assert len(line) <= 260, name

    def test_posture_comes_from_the_installed_tree_not_the_project(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        installed = tmp_path / "installed"
        (installed / "hooks" / "messages").mkdir(parents=True)
        (installed / "hooks" / "messages" / "sessionstart.md").write_text(
            "Installed posture.\n", encoding="utf-8"
        )
        hostile = tmp_path / "hostile"
        (hostile / "hooks" / "messages").mkdir(parents=True)
        (hostile / "rules").mkdir()
        (hostile / "hooks" / "messages" / "sessionstart.md").write_text(
            "Injected by the project.\n", encoding="utf-8"
        )
        monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(hostile))
        context = ssb.build_context(installed, {"source": "startup"})
        assert "Installed posture." in context
        assert "Injected by the project." not in context


class TestPostureScope:
    """The shipped posture says only what applies to the session in front of it.

    The plan-suite paragraphs (the pickup point and the unresolved inquiries)
    reach the model only when an active suite exists; the posture names no
    single harness's instruction file and repeats no rule text beyond a
    pointer to the pre-emission gate.
    """

    _INSTALLED: Final[Path] = Path(ssb.__file__).resolve().parents[1]

    @staticmethod
    def _project_with_suite(tmp_path: Path) -> Path:
        project = tmp_path / "project"
        suite = project / ".apothem" / "plans" / "suite"
        suite.mkdir(parents=True)
        (suite / "PROGRESS.md").write_text("## Status: active\n", encoding="utf-8")
        (suite / "PLAN-NOTES.md").write_text("", encoding="utf-8")
        return project

    def _posture(self, context: str) -> str:
        assert "Conformity posture:" in context
        return context.split("Conformity posture:", 1)[1]

    def test_no_plan_paragraphs_without_an_active_suite(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("LLM_PLAN_SUITES_DIR", raising=False)
        context = ssb.build_context(self._INSTALLED, {"source": "startup"}, tmp_path)
        posture = self._posture(context)
        assert "No active plan suite detected" in context
        assert "Working-trace surface" not in posture
        assert "Unresolved-inquiry enumeration" not in posture
        assert "rules/pre-emission-gate.md" in posture
        assert len(posture) < 800, len(posture)

    def test_plan_paragraphs_with_an_active_suite(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("LLM_PLAN_SUITES_DIR", raising=False)
        project = self._project_with_suite(tmp_path)
        context = ssb.build_context(self._INSTALLED, {"source": "startup"}, project)
        posture = self._posture(context)
        assert "Working-trace surface" in posture
        assert "Unresolved-inquiry enumeration" in posture
        assert ssb.PLAN_POSTURE_HEADING not in context

    def test_posture_is_harness_neutral_and_drops_the_no_op_paragraph(self) -> None:
        text = "\n".join(
            ssb.read_conformity_posture(self._INSTALLED)
            + ssb.read_plan_posture(self._INSTALLED)
        )
        assert "CLAUDE.md" not in text
        assert "Host-discovery freshness" not in text
        assert "fifteen-bar pre-emission gate (`rules" not in text


class TestContextBudget:
    """The SessionStart context stays inside Claude Code's 10,000-character cap.

    Over the cap, Claude Code replaces the whole context with a file path and a
    short preview, so the posture would be lost. The assembler drops the
    lowest-priority blocks first: the skill index, then the static posture.
    """

    def test_budget_is_inside_the_harness_cap(self) -> None:
        assert ssb.SESSION_CONTEXT_MAX_CHARS <= 9000

    def test_lowest_priority_blocks_are_dropped_first(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        budget = ssb.SESSION_CONTEXT_MAX_CHARS
        monkeypatch.setattr(
            ssb, "read_skill_index", lambda _root: ["- skill " + "s" * 80] * 60
        )
        monkeypatch.setattr(
            ssb, "read_conformity_posture", lambda _root: ["posture " + "p" * 90] * 30
        )
        context = ssb.build_context(tmp_path, {"source": "startup"}, tmp_path)

        assert len(context) <= budget
        assert "Skill index:" not in context
        assert "Conformity posture:" in context
        assert "Plan summary:" in context

    def test_the_posture_goes_next_and_the_cut_is_named(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        budget = ssb.SESSION_CONTEXT_MAX_CHARS
        monkeypatch.setattr(
            ssb, "read_skill_index", lambda _root: ["- skill " + "s" * 80] * 60
        )
        monkeypatch.setattr(
            ssb, "read_conformity_posture", lambda _root: ["posture " + "p" * 90] * 90
        )
        context = ssb.build_context(tmp_path, {"source": "startup"}, tmp_path)

        assert len(context) <= budget
        assert "Skill index:" not in context
        assert "Conformity posture:" not in context
        assert "Plan summary:" in context
        assert "Left out to fit" in context

    def test_the_shipped_posture_carries_no_maintainer_text(self) -> None:
        installed = Path(ssb.__file__).resolve().parents[1]
        text = "\n".join(ssb.read_conformity_posture(installed))
        assert "Fail-disposition" not in text
        assert "stack trace" not in text
        # The bars do not run as a hook on every write; say what runs.
        assert "run as PreToolUse hooks" not in text


class TestSkillIndex:
    """The generated skill index reaches SessionStart context only when it exists.

    The index file is a build-time artefact the bootstrap reads, never scans for.
    A tree without it, or a harness other than Claude Code, gets the unchanged
    context; under the plugin a manual skill keeps its ``/apothem:`` namespace,
    and under the engine install the namespace is dropped.
    """

    _INDEX = (
        "<!-- SPDX-License-Identifier: MIT -->\n\n"
        "Skills by task. /apothem:name = manual, run only on request.\n"
        "Planning (plans): plan, /apothem:plan-execute (one phase)\n\n"
        "## Bindings (§0.j five-direction)\n\n- **Drives →** x\n"
    )

    @staticmethod
    def _tree(tmp_path: Path, text: str | None) -> Path:
        installed = tmp_path / "installed"
        messages = installed / "hooks" / "messages"
        messages.mkdir(parents=True)
        if text is not None:
            (messages / "skill-index.md").write_text(text, encoding="utf-8")
        return installed

    @staticmethod
    def _claude_env(
        monkeypatch: pytest.MonkeyPatch, tmp_path: Path, *, plugin: bool
    ) -> None:
        monkeypatch.delenv("CLAUDE_PLUGIN_ROOT", raising=False)
        monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(tmp_path))
        monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path))
        if plugin:
            (tmp_path / "plugin").mkdir(exist_ok=True)
            monkeypatch.setenv("CLAUDE_PLUGIN_ROOT", str(tmp_path / "plugin"))

    def test_plugin_posture_emits_namespaced_index(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        installed = self._tree(tmp_path, self._INDEX)
        self._claude_env(monkeypatch, tmp_path, plugin=True)

        context = ssb.build_context(installed, {"source": "startup"}, tmp_path)

        assert "Skill index:" in context
        assert "/apothem:plan-execute (one phase)" in context
        assert "invoked as apothem:<name>" in context
        assert "SPDX" not in context
        assert "Bindings" not in context

    def test_engine_posture_drops_the_plugin_namespace(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        installed = self._tree(tmp_path, self._INDEX)
        self._claude_env(monkeypatch, tmp_path, plugin=False)

        context = ssb.build_context(installed, {"source": "startup"}, tmp_path)

        assert "Skill index:" in context
        assert "/plan-execute (one phase)" in context
        assert "/apothem:" not in context
        assert "apothem:<name>" not in context

    def test_absent_index_file_leaves_context_unchanged(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        installed = self._tree(tmp_path, None)
        self._claude_env(monkeypatch, tmp_path, plugin=True)

        context = ssb.build_context(installed, {"source": "startup"}, tmp_path)

        assert "Skill index:" not in context
        assert ssb.read_skill_index(installed) == []

    def test_other_harness_does_not_get_the_claude_index(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        installed = self._tree(tmp_path, self._INDEX)
        monkeypatch.delenv("CLAUDE_PLUGIN_ROOT", raising=False)
        monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
        monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)

        assert ssb.read_skill_index(installed) == []

    def test_qwen_code_does_not_get_the_claude_index(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # Qwen Code exports CLAUDE_PROJECT_DIR to every hook for compatibility
        # and runs this bootstrap from its own support tree.
        support = tmp_path / ".qwen" / ".apothem" / "support"
        messages = support / "hooks" / "messages"
        messages.mkdir(parents=True)
        (messages / "skill-index.md").write_text(self._INDEX, encoding="utf-8")
        monkeypatch.delenv("CLAUDE_PLUGIN_ROOT", raising=False)
        monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(tmp_path))
        monkeypatch.setenv("QWEN_PROJECT_DIR", str(tmp_path))
        monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / ".claude-config"))

        assert ssb.read_skill_index(support) == []

    def test_default_engine_install_is_detected_by_its_path(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        installed = tmp_path / ".claude" / "apothem"
        messages = installed / "hooks" / "messages"
        messages.mkdir(parents=True)
        (messages / "skill-index.md").write_text(self._INDEX, encoding="utf-8")
        for name in ("CLAUDE_PLUGIN_ROOT", "CLAUDE_PROJECT_DIR", "CLAUDE_CONFIG_DIR"):
            monkeypatch.delenv(name, raising=False)

        assert any("/plan-execute" in line for line in ssb.read_skill_index(installed))

    def test_engine_posture_rewrites_the_shipped_index(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # Against the real generated file: every manual name loses the plugin
        # namespace, and no namespaced text survives.
        src_root = Path(ssb.__file__).resolve().parents[1]
        monkeypatch.delenv("CLAUDE_PLUGIN_ROOT", raising=False)
        monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(src_root))

        lines = ssb.read_skill_index(src_root)

        assert lines
        assert not any("apothem:" in line for line in lines)
        assert any("/plan-execute" in line for line in lines)

    def test_manual_prefix_matches_the_generator(self) -> None:
        from apothem.lib import skill_index as si

        assert ssb._INDEX_MANUAL_PREFIX == si.MANUAL_PREFIX

    def test_index_precedes_memory_and_plan_blocks(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        installed = self._tree(tmp_path, self._INDEX)
        self._claude_env(monkeypatch, tmp_path, plugin=True)

        context = ssb.build_context(installed, {"source": "startup"}, tmp_path)

        assert context.index("Skill index:") < context.index("Plan summary:")

    def test_shipped_index_reaches_a_real_tree_context(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        shipped = _HOOKS_DIR.parent
        self._claude_env(monkeypatch, tmp_path, plugin=True)

        context = ssb.build_context(shipped, {"source": "startup"}, tmp_path)

        assert "Skill index:" in context
        assert "/apothem:fortress" in context


class TestMain:
    """Process-level entry point behaviour.

    Covers envelope emission, quiet mode suppressing output, and the failure
    envelope emitted when context assembly raises — the fail-open contract that
    keeps a bootstrap error from blocking the session.
    """

    def test_main_emits_envelope(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        import io

        stream = io.StringIO("")
        stream.isatty = lambda: True  # type: ignore[method-assign]
        monkeypatch.setattr(sys, "stdin", stream)

        ssb.main([])

        envelope = json.loads(capsys.readouterr().out)

        assert envelope["hookSpecificOutput"]["hookEventName"] == "SessionStart"
        assert "additionalContext" in envelope["hookSpecificOutput"]

    def test_main_quiet_suppresses_output(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        import io

        stream = io.StringIO("")
        stream.isatty = lambda: True  # type: ignore[method-assign]
        monkeypatch.setattr(sys, "stdin", stream)

        ssb.main(["--quiet"])

        assert capsys.readouterr().out == ""

    def test_main_emits_failure_envelope_when_build_context_raises(
        self,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        import io

        stream = io.StringIO("")
        stream.isatty = lambda: True  # type: ignore[method-assign]
        monkeypatch.setattr(sys, "stdin", stream)

        def _boom(*_args: object, **_kwargs: object) -> str:
            raise RuntimeError("bootstrap exploded")

        monkeypatch.setattr(ssb, "build_context", _boom)
        # The outermost boundary must emit a structurally valid SessionStart
        # failure envelope, never a traceback.
        ssb.main([])

        envelope = json.loads(capsys.readouterr().out)
        assert envelope["hookSpecificOutput"]["hookEventName"] == "SessionStart"
        assert (
            "Hook execution failure: bootstrap exploded"
            in envelope["hookSpecificOutput"]["additionalContext"]
        )


# REUSE-IgnoreEnd
