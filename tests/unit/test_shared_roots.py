"""Shared roots: one declared owner, and harness-neutral text in shared files.

Several harnesses load the same instruction file. A project ``AGENTS.md`` is
read by Cline, Codex, GitHub Copilot, Grok Build, Kiro, Devin Desktop, OpenCode, Hermes,
Antigravity, CodeBuddy, Zed and Claude Code as well as Kimi Code; a project
``GEMINI.md`` is read by Antigravity, the Copilot CLI and Zed as well as Gemini
CLI;
``~/.gemini/GEMINI.md`` is the global context file of both Gemini CLI and
Antigravity; and Devin Desktop imports the Grok Build rules file
``.cursor/rules/apothem-rules.mdc``, which Hermes also loads as its last
project context fallback. An Apothem block written there must not tell
every one of those tools that it is one particular harness.

The registry records each such path once, with the adapter it belongs to (its
owner), the other adapters that write the same bytes to it (its co-installers),
and the harnesses whose vendor docs only load it (its readers). A user-level
folder several installs write is counted through the install ledger.
"""

from __future__ import annotations

import itertools
import re
from collections import Counter
from pathlib import Path

import pytest

import apothem
from apothem.harnesses.zed.install import LOWER_PRIORITY_INSTRUCTION_FILES
from apothem.lib.harness_registry import (
    CROSS_TOOL_INSTRUCTION_FILES,
    HARNESS_REGISTRY,
    PRIVATE_INSTRUCTION_TARGETS,
    SHARED_ROOTS,
    SUPPORTED_HARNESS_IDS,
    SharedRoot,
)

_PACKAGE_ROOT = Path(apothem.__file__).resolve().parent

# Templates the adapters write into an instruction file another harness reads.
_SHARED_ANCHOR_TEMPLATES = (
    "harnesses/kimi_code/templates/AGENTS.md",
    "harnesses/gemini_cli/templates/GEMINI.md",
    "harnesses/antigravity/templates/GEMINI.md",
    "harnesses/github_copilot/templates/copilot-instructions.md",
    "harnesses/grok_build/templates/apothem-rules.mdc",
    "harnesses/muse_code/templates/AGENTS.md",
)

_DISPLAY_NAMES = sorted(
    {entry.display_name for entry in HARNESS_REGISTRY}
    | {"Gemini", "Kimi", "Copilot", "Devin"},
    key=len,
    reverse=True,
)


@pytest.mark.parametrize("template", _SHARED_ANCHOR_TEMPLATES)
def test_shared_anchor_title_and_description_name_no_harness(template: str) -> None:
    text = (_PACKAGE_ROOT / template).read_text(encoding="utf-8")
    headings = [line for line in text.splitlines() if line.startswith("#")]
    assert headings, template
    # A tool that loads the file as plain text shows its frontmatter too.
    frontmatter = re.match(r"---\n(.*?)\n---\n", text, re.S)
    fields = frontmatter.group(1).splitlines() if frontmatter else []
    descriptions = [line for line in fields if line.startswith("description:")]
    for line in headings + descriptions:
        for name in _DISPLAY_NAMES:
            # A whole-word match: "Zed" inside "summarized" names no tool.
            assert not re.search(rf"(?i)(?<!\w){re.escape(name)}(?!\w)", line), (
                template,
                line,
            )


@pytest.mark.parametrize("template", _SHARED_ANCHOR_TEMPLATES)
def test_shared_anchor_claims_no_single_reader(template: str) -> None:
    # The block may say which install wrote it, but never that the file is one
    # harness's own surface: other harnesses read the same file.
    text = " ".join((_PACKAGE_ROOT / template).read_text(encoding="utf-8").split())
    assert not re.search(r"(?i)this file is the [^.]*surface for", text), template
    assert not re.search(r"(?i)is read by `?[a-z-]+`? at every session", text), template
    for name in map(re.escape, _DISPLAY_NAMES):
        for pattern in (
            rf"(?i)\binside {name}(?!\w)",
            rf"(?i)\b{name} reads this [^.]* at every session",
            rf"(?i)\b{name}-facing\b",
        ):
            assert not re.search(pattern, text), (template, pattern)


def test_every_shared_instruction_file_template_is_checked() -> None:
    # The template an owner or co-installer writes into an instruction file
    # another harness loads is one the two tests above read, and they read no
    # other.
    entries = {entry.public_id: entry for entry in HARNESS_REGISTRY}
    shared: set[str] = set()
    for root in SHARED_ROOTS:
        if root.kind != "load" or root.path.endswith("/"):
            continue
        names = {path.rsplit("/", 1)[-1] for path in _expand(root.path)}
        for public_id in (root.owner, *root.co_installers):
            shared.update(
                template
                for template in entries[public_id].template_sources
                if template.rsplit("/", 1)[-1] in names
            )
    assert shared == set(_SHARED_ANCHOR_TEMPLATES)


def _expand(path: str) -> list[str]:
    """Expand the registry's ``{a,b}`` brace notation into concrete paths."""
    parts = re.split(r"(\{[^}]*\})", path)
    choices = [
        part[1:-1].split(",") if part.startswith("{") else [part] for part in parts
    ]
    return ["".join(combo) for combo in itertools.product(*choices)]


def _normalized(path: str) -> str:
    return path.rstrip("/")


def _written_paths() -> dict[str, list[str]]:
    """Map each concrete registry target path to the harnesses that write it."""
    writers: dict[str, list[str]] = {}
    for entry in HARNESS_REGISTRY:
        for target in entry.target_paths:
            for concrete in _expand(target):
                path = _normalized(concrete)
                writers.setdefault(path, []).append(entry.public_id)
                # A glob target such as ``~/.codex/agents/*.toml`` writes into
                # its parent folder, which is the path another tool loads.
                parent, _, name = path.rpartition("/")
                if "*" in name:
                    writers.setdefault(parent, []).append(entry.public_id)
    return writers


_DECLARED = {_normalized(root.path): root for root in SHARED_ROOTS}


def test_every_shared_root_is_declared_once() -> None:
    counts = Counter(_normalized(root.path) for root in SHARED_ROOTS)
    assert [path for path, n in counts.items() if n > 1] == []


@pytest.mark.parametrize("root", SHARED_ROOTS, ids=lambda root: root.path)
def test_shared_root_owner_writes_it_and_readers_are_registered(
    root: SharedRoot,
) -> None:
    path = _normalized(root.path)
    assert root.owner in SUPPORTED_HARNESS_IDS
    # The owner and the co-installers are exactly the adapters that write it.
    assert sorted(_written_paths().get(path, [])) == sorted(
        [root.owner, *root.co_installers]
    ), (path, root.owner)
    assert root.owner not in root.co_installers
    assert set(root.co_installers) <= set(SUPPORTED_HARNESS_IDS)
    assert list(root.co_installers) == sorted(root.co_installers)
    assert root.kind in {"load", "support"}
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", root.retrieved)
    if root.kind == "support":
        # A folder only Apothem's own files cite: nothing else loads it.
        assert root.co_installers, path
        assert not root.readers, path
        assert not root.evidence, path
        return
    assert root.readers, path
    assert root.owner not in root.readers
    assert set(root.readers) <= set(SUPPORTED_HARNESS_IDS)
    assert set(root.readers).isdisjoint(root.co_installers)
    assert list(root.readers) == sorted(root.readers)
    assert set(root.reader_conditions) <= set(root.readers)
    assert all(condition.strip() for condition in root.reader_conditions.values())
    assert root.evidence
    assert all(url.startswith("https://") for url in root.evidence)


def test_paths_written_by_more_than_one_harness_declare_an_owner() -> None:
    shared = {
        path: writers for path, writers in _written_paths().items() if len(writers) > 1
    }
    undeclared = sorted(set(shared) - set(_DECLARED))
    assert undeclared == [], shared


def test_cross_tool_instruction_targets_declare_an_owner() -> None:
    # A target named like an instruction file several vendors read (AGENTS.md,
    # GEMINI.md, CLAUDE.md, copilot-instructions.md) is read by another
    # harness unless it sits in a directory only its own harness reads.
    undeclared = []
    for path, writers in _written_paths().items():
        if path.rsplit("/", 1)[-1] not in CROSS_TOOL_INSTRUCTION_FILES:
            continue
        if path in PRIVATE_INSTRUCTION_TARGETS:
            continue
        root = _DECLARED.get(path)
        if root is None or root.owner not in writers:
            undeclared.append((path, writers))
    assert undeclared == []


def test_private_instruction_targets_are_real_registry_targets() -> None:
    written = _written_paths()
    for path, reason in PRIVATE_INSTRUCTION_TARGETS.items():
        assert path in written, path
        assert reason.strip()


def test_codex_owns_the_shared_agents_skills_root() -> None:
    root = _DECLARED["~/.agents/skills"]
    assert root.owner == "codex"
    # Cline, DeepSeek Harness, GitHub Copilot, Grok Build, Muse Code, Windsurf
    # and Zed write the same copy Codex does; the ledger decides which install
    # removes it. The rest only load it.
    assert root.co_installers == (
        "cline",
        "deepseek-harness",
        "github-copilot",
        "grok-build",
        "muse-code",
        "windsurf",
        "zed",
    )
    assert {
        "antigravity",
        "codebuddy",
        "gemini-cli",
        "kimi-code",
        "kiro",
        "open-claw",
        "opencode",
        "qwen-code",
    } == set(root.readers)


def test_agents_skills_root_writers_are_the_manifest_entries_for_it() -> None:
    # The registry and the manifest agree on who writes the shared folder: every
    # harness whose manifest has a user-level entry for it is the owner or a
    # co-installer, and no other harness is.
    from apothem.lib.propagation import load_manifest

    writers = {
        public_id
        for entry in HARNESS_REGISTRY
        for public_id in [entry.public_id]
        if any(
            install.user_level
            and install.target.rstrip("/") == "${USER_HOME}/.agents/skills"
            for install in load_manifest()[entry.package_key].install
        )
    }
    root = _DECLARED["~/.agents/skills"]
    assert writers == {root.owner, *root.co_installers}


def test_support_roots_are_written_by_the_user_scope_and_rules_adapters() -> None:
    # Codex, Cline and DeepSeek Harness, the user-scope adapters whose skills
    # cite the corpus, and the project-scope rules adapters.
    expected = {
        "cline",
        "codex",
        "codebuddy",
        "deepseek-harness",
        "grok-build",
        "github-copilot",
        "kiro",
        "muse-code",
        "trae",
        "windsurf",
        "zed",
    }
    for name in ("rules", "templates"):
        root = _DECLARED[f"~/.config/apothem/{name}"]
        assert root.kind == "support"
        assert {root.owner, *root.co_installers} == expected


@pytest.mark.parametrize(
    ("public_id", "folder"),
    [
        ("codebuddy", "~/.codebuddy/skills"),
        ("kiro", "~/.kiro/skills"),
        ("trae", "~/.trae/skills"),
    ],
)
def test_own_skill_folders_are_written_by_their_own_adapter_only(
    public_id: str, folder: str
) -> None:
    # Trae documents its own user folder and not ~/.agents/skills, and only the
    # command-line tools of CodeBuddy and Kiro load the shared one, so each writes
    # its own folder and no other adapter does.
    assert _written_paths()[folder] == [public_id]


def test_only_the_kiro_skills_folder_has_a_reader_besides_its_own_tool() -> None:
    # Devin (Windsurf) imports Kiro's skill folders by default from Devin CLI
    # v3000.13.4 (read 2026-11-29); no other tool documents loading the
    # CodeBuddy or Trae folder.
    assert "~/.codebuddy/skills" not in _DECLARED
    assert "~/.trae/skills" not in _DECLARED
    root = _DECLARED["~/.kiro/skills"]
    assert root.owner == "kiro"
    assert root.readers == ("windsurf",)
    assert "read_config_from.kiro" in root.reader_conditions["windsurf"]
    assert (
        "https://docs.devin.ai/cli/reference/configuration/read-config-from.md#kiro"
        in root.evidence
    )


def test_agents_skills_root_lists_no_tool_the_vendor_docs_leave_open() -> None:
    # Trae does not document a default load of ~/.agents/skills, and Hermes names it
    # only as a skills.external_dirs example. Add one only with a vendor page that
    # shows the load.
    root = _DECLARED["~/.agents/skills"]
    open_gaps = {"hermes", "trae"}
    assert open_gaps.isdisjoint(root.readers)


def test_codebuddy_reads_agents_skills_from_the_release_that_added_it() -> None:
    # CodeBuddy Code 2.192.0 (2026-12-25); its own folder wins for the same name.
    root = _DECLARED["~/.agents/skills"]
    assert "codebuddy" in root.readers
    assert root.reader_conditions["codebuddy"] == (
        "only in CodeBuddy Code 2.192.0 or later"
    )
    assert "https://www.codebuddy.cn/docs/cli/skills" in root.evidence


def test_antigravity_reads_agents_skills_from_the_releases_that_added_it() -> None:
    # The Antigravity changelog: CLI 1.5.16 (2026-11-24) and App 2.36.0
    # (2026-11-27) discover user-global skills in ~/.agents/skills.
    root = _DECLARED["~/.agents/skills"]
    assert "antigravity" in root.readers
    assert root.reader_conditions["antigravity"] == (
        "only in CLI 1.5.16, App 2.36.0 or later"
    )
    assert "https://antigravity.google/docs/changelog" in root.evidence


def test_kiro_reads_agents_skills_from_the_cli_release_that_added_it() -> None:
    # The Kiro skills page: "In Kiro CLI 3.7.1 or later, Kiro also loads skills
    # from .agents/skills/ in the workspace and ~/.agents/skills/ in your home
    # directory"; it names no IDE release.
    root = _DECLARED["~/.agents/skills"]
    assert "kiro" in root.readers
    assert root.reader_conditions["kiro"] == "only in Kiro CLI 3.7.1 or later"
    assert "https://kiro.dev/docs/skills/" in root.evidence


def test_open_claw_reads_agents_skills_only_under_its_default_state_dir() -> None:
    root = _DECLARED["~/.agents/skills"]
    assert "default state directory" in root.reader_conditions["open-claw"]


def test_opencode_loads_claude_md_only_without_its_global_agents_md() -> None:
    # The OpenCode Instructions page (re-read 2026-11-28): without a global
    # ~/.config/opencode/AGENTS.md, OpenCode reads ~/.claude/CLAUDE.md. Both
    # lines have the fallback since OpenCode 2 v2.3.1, so the condition names
    # no version.
    root = _DECLARED["~/.claude/CLAUDE.md"]
    assert "https://opencode.ai/docs/instructions/" in root.evidence
    condition = root.reader_conditions["opencode"]
    assert "OpenCode 1" not in condition
    assert "configuration folder holds no AGENTS.md" in condition


def test_muse_code_loads_claude_md_unless_it_uses_its_own_rules() -> None:
    # The Muse Code changelog for 1.4.23 (read 2026-12-27) names the user rules
    # file as ~/.claude/CLAUDE.md or rules in Muse Code's own config folder, and
    # 1.5.5 reads ~/.config/muse/AGENTS.md as the second.
    root = _DECLARED["~/.claude/CLAUDE.md"]
    assert "muse-code" in root.readers
    assert "https://dev.meta.ai/docs/muse-code/changelog" in root.evidence
    condition = root.reader_conditions["muse-code"]
    assert condition == "when ~/.config/muse/AGENTS.md does not exist"


def test_the_claude_code_skill_and_agent_folders_are_not_shared() -> None:
    # The Claude Code install loads its skills and agents from the Apothem
    # plugin, so it writes neither folder and no other tool gets its copies.
    assert "~/.claude/skills" not in _DECLARED
    assert "~/.claude/agents" not in _DECLARED


def test_the_codex_agents_folder_is_not_shared() -> None:
    # Grok Build's subagents page does not list the Codex folders (re-read
    # 2026-12-21), and no other tool documents loading it.
    assert "~/.codex/agents" not in _DECLARED


@pytest.mark.parametrize(
    ("path", "owner", "import_section"),
    [
        ("<project>/.cursor/rules/apothem-rules.mdc", "grok-build", "#cursor"),
        ("~/.claude/CLAUDE.md", "claude-code", "#claude-code"),
    ],
)
def test_windsurf_reads_the_rule_files_of_the_grok_build_and_claude_code_installs(
    path: str, owner: str, import_section: str
) -> None:
    # Devin's configuration import reads .cursor/rules/*.mdc and
    # ~/.claude/CLAUDE.md by default, and Devin Desktop's Local agent finds its
    # files the way the Devin CLI does.
    root = _DECLARED[path]
    assert root.owner == owner
    assert "windsurf" in root.readers
    assert "windsurf" not in root.reader_conditions
    assert (
        "https://docs.devin.ai/cli/reference/configuration/read-config-from.md"
        + import_section
    ) in root.evidence
    assert "https://docs.devin.ai/desktop/devin-local/customizations.md" in (
        root.evidence
    )


def test_hermes_reads_the_grok_build_rules_file_only_as_its_last_fallback() -> None:
    # Hermes loads one kind of project context per session, the first with a
    # non-empty file, and the Grok Build rules come after .hermes.md or HERMES.md,
    # the AGENTS.md chain (where AGENTS.override.md counts too) and CLAUDE.md.
    root = _DECLARED["<project>/.cursor/rules/apothem-rules.mdc"]
    assert root.readers == ("hermes", "windsurf")
    assert root.reader_conditions == {
        "hermes": "only when the project has no .hermes.md, HERMES.md, "
        "AGENTS.override.md, AGENTS.md or CLAUDE.md"
    }
    assert any("NousResearch/hermes-agent" in url for url in root.evidence)


def test_hermes_reads_the_project_agents_md_only_without_its_own_file() -> None:
    # A .hermes.md or HERMES.md comes first in Hermes's order, and an
    # AGENTS.override.md beside AGENTS.md is loaded instead of it.
    root = _DECLARED["<project>/AGENTS.md"]
    assert set(root.reader_conditions) == {
        "claude-code",
        "codebuddy",
        "codex",
        "hermes",
        "muse-code",
        "qwen-code",
        "zed",
    }
    assert root.reader_conditions["hermes"] == (
        "only when the project has no .hermes.md or HERMES.md and no "
        "AGENTS.override.md beside it"
    )


def test_muse_code_reads_the_project_agents_md_only_in_a_trusted_workspace() -> None:
    # Muse Code loads project instruction files only after the user trusts the
    # workspace (https://dev.meta.ai/docs/muse-code/configuration).
    root = _DECLARED["<project>/AGENTS.md"]
    assert root.reader_conditions["muse-code"] == (
        "only in a workspace the user trusts"
    )
    assert "https://dev.meta.ai/docs/muse-code/configuration" in root.evidence


def test_codex_reads_the_project_agents_md_only_without_an_override_beside_it() -> None:
    # In each folder Codex takes the first of AGENTS.override.md and AGENTS.md.
    root = _DECLARED["<project>/AGENTS.md"]
    assert root.reader_conditions["codex"] == (
        "only when the project has no AGENTS.override.md beside it"
    )
    assert "https://learn.chatgpt.com/docs/agent-configuration/agents-md" in (
        root.evidence
    )


def test_claude_code_reads_the_project_agents_md_only_without_a_claude_md() -> None:
    # From v2.1.277, under its default Project instructions setting, Claude Code
    # reads AGENTS.md only when no CLAUDE.md, .claude/CLAUDE.md or CLAUDE.local.md
    # is in the working folder or above it, or, for a project below the working
    # folder, in the project folder; ~/.claude/CLAUDE.md does not count.
    root = _DECLARED["<project>/AGENTS.md"]
    assert "claude-code" in root.readers
    assert root.reader_conditions["claude-code"] == (
        "only in v2.1.277 or later, not under the claude-md or managed-only "
        "Project instructions setting, and under the default setting only when "
        "no CLAUDE.md, .claude/CLAUDE.md or CLAUDE.local.md is in the project "
        "folder, the working folder or a folder above it, not counting "
        "~/.claude/CLAUDE.md"
    )
    assert "https://code.claude.com/docs/en/memory#agents-md" in root.evidence


def test_codebuddy_reads_the_project_agents_md_only_without_codebuddy_md() -> None:
    # CodeBuddy Code uses AGENTS.md as project memory when the project has no
    # CODEBUDDY.md.
    root = _DECLARED["<project>/AGENTS.md"]
    assert root.reader_conditions["codebuddy"] == (
        "only when the project has no CODEBUDDY.md"
    )
    assert "https://www.codebuddy.ai/docs/cli/memory" in root.evidence


# Zed's project instruction files, in its order; it loads only the first one the
# project has (https://zed.dev/docs/ai/instructions). The Zed install's own list
# is the source, so the registry conditions cannot drift from it.
_ZED_INSTRUCTION_ORDER = (".rules", *LOWER_PRIORITY_INSTRUCTION_FILES)


def test_zed_reads_each_shared_project_file_only_without_an_earlier_one() -> None:
    # Each shared file Zed reads carries the files ahead of it in Zed's list as
    # its condition.
    zed_roots = [root for root in SHARED_ROOTS if "zed" in root.readers]
    assert sorted(root.path for root in zed_roots) == [
        "<project>/.github/copilot-instructions.md",
        "<project>/AGENTS.md",
        "<project>/GEMINI.md",
    ]
    for root in zed_roots:
        name = root.path.removeprefix("<project>/")
        ahead = _ZED_INSTRUCTION_ORDER[: _ZED_INSTRUCTION_ORDER.index(name)]
        listed = ", ".join(ahead[:-1]) + " or " + ahead[-1]
        assert root.reader_conditions["zed"] == (
            f"only when the project has no {listed}"
        ), root.path
        assert "https://zed.dev/docs/ai/instructions" in root.evidence
    # The Zed install's own file heads the list, so it hides all three.
    zed = next(entry for entry in HARNESS_REGISTRY if entry.public_id == "zed")
    assert f"<project>/{_ZED_INSTRUCTION_ORDER[0]}" in zed.target_paths


def test_the_grok_build_rules_file_keeps_the_frontmatter_devin_loads_always() -> None:
    # Devin keeps an imported Grok Build rule active in every session only with
    # alwaysApply: true; with globs alone it applies to matching files.
    text = (
        _PACKAGE_ROOT / "harnesses/grok_build/templates/apothem-rules.mdc"
    ).read_text(encoding="utf-8")
    frontmatter = text.split("---", 2)[1]
    assert re.search(r"(?m)^alwaysApply: true$", frontmatter)
