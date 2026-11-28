# SPDX-License-Identifier: MIT

"""Engine-installed skills that take the name of a Claude Code command.

The Claude Code install writes every command and skill to
``~/.claude/skills/<name>/``. Claude Code runs such a personal skill in place
of a bundled skill with the same name, and in a local terminal session in place
of a built-in command with the same name; the aliases keep their built-in
target (https://code.claude.com/docs/en/skills#resolve-skills-that-share-a-name,
retrieved 2026-11-28). Apothem keeps the clashing names on purpose and the
Claude Code page says how to reach the built-in versions. These tests fail when
a new skill takes another Claude Code name, so the choice is made again on
purpose instead of by accident.
"""

from __future__ import annotations

from pathlib import Path

import pytest

import apothem

_SRC = Path(apothem.__file__).resolve().parent
_PAGE = (
    Path(__file__).resolve().parents[2]
    / "site"
    / "content"
    / "docs"
    / "harnesses"
    / "claude-code.mdx"
)

_RENDERED_SKILLS = (
    Path(__file__).resolve().parents[2]
    / "tests"
    / "fixtures"
    / "behavior-diff"
    / "install_driver"
    / "rendered"
    / "claude_code"
    / "skills"
)

#: Built-in commands and bundled skills in the table of
#: https://code.claude.com/docs/en/commands (retrieved 2026-11-28).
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

#: The clashes Apothem keeps, each documented on the Claude Code page.
KEPT_CLASHES: frozenset[str] = frozenset({"code-review", "plan"})


def _installed_names() -> set[str]:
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


def test_the_scan_names_every_skill_the_install_writes() -> None:
    # The rendered Claude Code install is the record of what lands in
    # ~/.claude/skills/; the names checked against Claude Code's own must be
    # exactly those.
    rendered = _RENDERED_SKILLS
    assert rendered.is_dir(), rendered
    assert _installed_names() == {path.name for path in rendered.iterdir()}


def test_only_the_documented_names_clash() -> None:
    assert _installed_names() & CLAUDE_CODE_COMMANDS == KEPT_CLASHES


@pytest.mark.parametrize("name", sorted(KEPT_CLASHES))
def test_the_claude_code_page_names_each_clash(name: str) -> None:
    page = _PAGE.read_text(encoding="utf-8")
    section = page.split("### Names Claude Code already uses", 1)[1].split("\n## ", 1)[
        0
    ]
    assert f"`/{name}`" in section
    assert f"`/apothem:{name}`" in section


def test_the_page_names_the_way_back_to_each_built_in() -> None:
    page = _PAGE.read_text(encoding="utf-8")
    section = page.split("### Names Claude Code already uses", 1)[1].split("\n## ", 1)[
        0
    ]
    assert "--permission-mode plan" in section
    assert "`/review`" in section
