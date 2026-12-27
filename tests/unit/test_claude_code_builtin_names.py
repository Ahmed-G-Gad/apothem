"""No install takes a command or skill name a harness uses for its own feature.

Claude Code runs a personal skill in ``~/.claude/skills/<name>/`` in place of a
bundled skill with the same name, and in a local terminal session in place of
a built-in command with the same name
(https://code.claude.com/docs/en/skills#resolve-skills-that-share-a-name,
retrieved 2026-12-19). Both Claude Code install paths therefore load Apothem
from the plugin, where every name is ``/apothem:<name>``, and the CLI install
writes no personal skill. Other harnesses resolve a clash their own way, so
every install that writes bare names leaves such a name out (see
:mod:`apothem.lib.harness_builtin_names`), and each tool's own commands, such
as Claude Code's ``/plan`` and ``/goal``, stay reachable.
These tests read the rendered installs the behavior-diff corpus records, so a
new command or skill that takes a harness's name fails here.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import apothem
from apothem.harnesses._shared.install_driver_types import names_left_out
from apothem.lib.harness_builtin_names import (
    BUILTIN_NAMES,
    builtin_names,
    reserved_names,
    writes_bare_names,
)
from apothem.lib.harness_registry import SUPPORTED_PACKAGE_KEYS
from apothem.lib.propagation import InstallEntry, load_manifest
from tests._shared.golden_bundle import read_bundle

_SRC = Path(apothem.__file__).resolve().parent
_REPO = Path(__file__).resolve().parents[2]
_PAGE = _REPO / "site" / "content" / "docs" / "harnesses" / "claude-code.mdx"
_CORPUS = _REPO / "tests" / "fixtures" / "behavior-diff" / "install_driver"

#: The install modes that write commands or skills under their bare names.
_NAMED_MODES = frozenset(
    {
        "command_skills",
        "native_skills",
        "merge_tree_entries",
        "gemini_commands",
        "markdown_commands",
    }
)

#: Built-in commands and bundled skills in the table of
#: https://code.claude.com/docs/en/commands (retrieved 2026-12-19).
CLAUDE_CODE_COMMANDS: frozenset[str] = frozenset(
    {
        "add-dir",
        "advisor",
        "agents",
        "artifact-capabilities",
        "artifact-diagramming",
        "artifacts",
        "auto-mode-setup",
        "autocompact",
        "autofix-pr",
        "background",
        "batch",
        "branch",
        "btw",
        "bug",
        "cd",
        "chrome",
        "claude-api",
        "claude-approvals",
        "claude-in-chrome",
        "clear",
        "code-review",
        "color",
        "compact",
        "config",
        "context",
        "copy",
        "cost",
        "dataviz",
        "debug",
        "deep-research",
        "design",
        "design-login",
        "design-sync",
        "desktop",
        "diff",
        "doctor",
        "effort",
        "exit",
        "export",
        "fast",
        "feedback",
        "fewer-permission-prompts",
        "focus",
        "fork",
        "goal",
        "heapdump",
        "help",
        "hooks",
        "ide",
        "import",
        "init",
        "insights",
        "install-github-app",
        "install-slack-app",
        "keybindings",
        "list-agents",
        "login",
        "logout",
        "loop",
        "mcp",
        "memory",
        "mobile",
        "model",
        "motion",
        "output-style",
        "passes",
        "permissions",
        "plan",
        "plugin",
        "plugin-authoring",
        "powerup",
        "pr-comments",
        "privacy-settings",
        "radio",
        "rate-limit-options",
        "recap",
        "release-notes",
        "reload-plugins",
        "reload-skills",
        "remote-control",
        "remote-env",
        "rename",
        "restart",
        "resume",
        "review",
        "rewind",
        "run",
        "run-skill-generator",
        "sandbox",
        "schedule",
        "scroll-speed",
        "security-review",
        "setup-bedrock",
        "setup-vertex",
        "ship",
        "simplify",
        "skill-doctor",
        "skills",
        "slides",
        "stats",
        "status",
        "statusline",
        "steward",
        "stickers",
        "stop",
        "subtask",
        "tasks",
        "team-onboarding",
        "teleport",
        "terminal-setup",
        "theme",
        "tui",
        "ultraplan",
        "ultrareview",
        "update-config",
        "upgrade",
        "usage",
        "usage-credits",
        "verify",
        "vim",
        "voice",
        "web-setup",
        "whiteboard",
        "workflow-authoring",
        "workflows",
    }
)

#: The clashes Apothem keeps: none. Every built-in stays reachable.
KEPT_CLASHES: frozenset[str] = frozenset()

#: The Apothem names Claude Code uses, which both install paths offer only as
#: ``/apothem:<name>``.
CLAUDE_CODE_SKIPPED: frozenset[str] = frozenset({"goal", "plan"})


def _catalog_names() -> set[str]:
    """Return the name of every skill and command that Claude Code would load."""
    # Every skill folder is written, a reference template that is not
    # user-invocable among them, and a personal skill shadows a bundled one of
    # the same name whatever its flags, so none is left out.
    names = {path.parent.name for path in (_SRC / "skills").glob("*/SKILL.md")}
    names |= {
        path.stem
        for path in (_SRC / "commands").glob("*.md")
        if path.name not in {"README.md", "AGENTS.md"}
    }
    return names


def _section() -> str:
    page = _PAGE.read_text(encoding="utf-8")
    return page.split("### Names Claude Code already uses", 1)[1].split("\n## ", 1)[0]


def _entries(harness: str) -> list[InstallEntry]:
    rules = load_manifest().get(harness)
    return [] if rules is None else list(rules.install)


def _emitted_names(harness: str) -> set[str]:
    """Return the command and skill names *harness*'s recorded install wrote."""
    names: set[str] = set()
    ledger = _CORPUS / "ledger" / f"{harness}.jsonl"
    for line in ledger.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        for target in json.loads(line).get("targets", []):
            path = Path(target["path"])
            if target["mode"] not in _NAMED_MODES:
                continue
            if path.parent.name not in {"skills", "commands"}:
                continue
            names.add(path.stem if path.suffix in {".md", ".toml"} else path.name)
    return names


def test_the_claude_code_list_is_in_the_shared_data() -> None:
    assert builtin_names("claude_code") >= CLAUDE_CODE_COMMANDS


def test_the_rendered_install_writes_no_personal_skill() -> None:
    # The rendered Claude Code install is the record of what lands in
    # ~/.claude; the skills load from the Apothem plugin instead
    # (test_claude_code_plugin_install.py), so no personal skill is written.
    rendered = read_bundle(_CORPUS / "rendered" / "claude_code.txt")
    assert any(path.startswith("rules/") for path in rendered)
    assert [path for path in rendered if path.startswith("skills/")] == []
    assert not _emitted_names("claude_code") & CLAUDE_CODE_COMMANDS - KEPT_CLASHES


def test_the_catalog_clashes_are_exactly_the_skipped_names() -> None:
    assert _catalog_names() & CLAUDE_CODE_COMMANDS == CLAUDE_CODE_SKIPPED


def test_every_registered_harness_has_a_list() -> None:
    assert set(BUILTIN_NAMES) == set(SUPPORTED_PACKAGE_KEYS)


@pytest.mark.parametrize("harness", sorted(BUILTIN_NAMES))
def test_no_install_writes_a_name_its_harness_uses(harness: str) -> None:
    emitted = _emitted_names(harness)
    writes = any(writes_bare_names(entry) for entry in _entries(harness))
    assert bool(emitted) == writes, harness
    assert emitted & builtin_names(harness) == set()


@pytest.mark.parametrize("harness", sorted(BUILTIN_NAMES))
def test_every_entry_that_writes_names_uses_a_mode_that_skips(harness: str) -> None:
    for entry in _entries(harness):
        if writes_bare_names(entry):
            assert entry.mode in _NAMED_MODES, (harness, entry)


@pytest.mark.parametrize("harness", sorted(BUILTIN_NAMES))
def test_each_entry_leaves_out_its_harness_names(harness: str) -> None:
    rules = load_manifest().get(harness)
    if rules is None:
        return
    for entry in rules.install:
        if writes_bare_names(entry):
            assert builtin_names(harness) <= names_left_out(entry, rules, harness)


def test_a_shared_user_folder_leaves_out_every_reader_name() -> None:
    manifest = load_manifest()
    writers = {
        name
        for name, rules in manifest.items()
        for entry in rules.install
        if entry.user_level
        and writes_bare_names(entry)
        and entry.target.rstrip("/") == "${USER_HOME}/.agents/skills"
    }
    assert {"codex", "github_copilot", "grok_build", "windsurf", "zed"} <= writers
    union = frozenset().union(*(builtin_names(name) for name in writers))
    for name in writers:
        for entry in manifest[name].install:
            if entry.user_level and writes_bare_names(entry):
                assert reserved_names(name, entry) == union


@pytest.mark.parametrize("name", sorted(CLAUDE_CODE_SKIPPED))
def test_the_claude_code_page_names_each_skipped_name(name: str) -> None:
    section = _section()
    assert f"`/{name}`" in section
    assert f"`/apothem:{name}`" in section


def test_the_page_says_the_stage_commands_still_install() -> None:
    assert "`/plan-spec`" in _section()
