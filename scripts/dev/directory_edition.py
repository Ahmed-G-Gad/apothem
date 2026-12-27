"""Build the edition of the Claude Code plugin that Claude's plugin directory lists.

The directory takes hooks, scripts, a program's source and pre-approved tools
other than ``Read``, ``Grep``, ``Glob`` and ``LS`` only from organizations it has
verified, and at most 500 KiB of files that are not images from anyone else
(https://code.claude.com/docs/en/plugins/publish,
https://claude.com/docs/plugins/pre-submission-checklist, retrieved
2026-12-27). The full plugin, ``plugins/claude-code/``, needs all of these.

This module derives a text-only edition from the assembled full plugin, so each
skill has one source. It copies the skills, helper agents and rules named below
and changes four things in them:

* The closing ``## Bindings`` section, which is for maintainers, goes.
* ``allowed-tools`` keeps only the tools the directory accepts. Claude Code asks
  the user before a skill uses any other tool.
* A note at the top says where the named folders are and what to do about a file
  that only the full plugin has. The full plugin's session-start hook does that
  job there.
* A rule loses its frontmatter, as in the full plugin.

To list more, add a name below. ``check_directory_rules.py`` fails when the
result breaks a limit.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Final

from apothem.lib.claude_skill_split import without_bindings
from apothem.lib.frontmatter import split_frontmatter
from apothem.lib.plugin_tree import (
    PLUGIN_AUTHOR,
    PLUGIN_DISPLAY_NAME,
    PLUGIN_HOMEPAGE,
    PLUGIN_ICON_REL,
    PLUGIN_LISTING_URLS,
    PLUGIN_NAME,
    PLUGIN_REPOSITORY,
)

#: The skills it ships. The nine review commands stay together, because
#: ``audit`` runs all of them.
SKILLS: Final[tuple[str, ...]] = (
    "a11y-audit",
    "architecture-review",
    "audit",
    "code-audit",
    "decision-matrix",
    "dependency-audit",
    "dev-toolkit",
    "diagram-authoring",
    "docs-review",
    "incident-runbook",
    "perspectives",
    "refactor-extract",
    "security-audit",
    "supply-chain-audit",
    "surgical-guard",
    "test-authoring",
    "test-suite",
    "threat-model-audit",
    "ux-review",
    "vuln-triage",
)

#: The helper agents those skills start.
AGENTS: Final[tuple[str, ...]] = (
    "dependency-auditor",
    "fact-checker",
    "quality-gate",
    "refactor-surgeon",
    "security-scanner",
)

#: The rules those skills cite most, as far as the size limit allows.
RULES: Final[tuple[str, ...]] = (
    "authority-inquiry",
    "canonical-layout",
    "cognitive-identity",
    "context-management-scratch",
    "disclosure-ledger",
    "host-discovery",
    "interactive-questions",
    "interactive-questions-canonical-shapes",
    "interactive-questions-detail",
    "large-files",
    "logic-vigilance",
    "pre-emission-gate",
    "pre-emission-gate-bars",
)

DESCRIPTION: Final[str] = (
    "Reviews a whole codebase for bugs, security, dependencies, docs and "
    "accessibility, and helps with tests, refactoring, debugging, diagrams and "
    "decisions. Text only: no hooks, scripts or servers."
)

#: It ships no third-party file, so it needs only the project's own license.
LICENSE: Final[str] = "MIT"

KEYWORDS: Final[tuple[str, ...]] = (
    "code-review",
    "audit",
    "security",
    "testing",
    "skills",
)

#: Tools a skill may pre-approve in the directory.
ACCEPTED_TOOLS: Final[tuple[str, ...]] = ("Read", "Grep", "Glob", "LS")

_ALLOWED_TOOLS = re.compile(r'^allowed-tools: "?([^"\n]*)"?$', re.MULTILINE)

#: The note each skill and agent opens with.
NOTE: Final[str] = (
    "> **Where things are.** `rules/`, `agents/` and `skills/` below are folders "
    "of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is "
    "`skills/<name>/SKILL.md`. This is Apothem's text-only edition. When a file, "
    "skill, agent, hook or Apothem program named below is not here, do that step "
    "yourself from what this text says, and go on. A setting named below has the "
    "default written beside it.\n"
)

README: Final[str] = """# Apothem

Review commands for a whole codebase, and skills for tests, refactoring,
debugging, diagrams and decisions.

## Try it

- `/apothem:code-audit` followed by a folder path
- `/apothem:security-audit` followed by a folder path
- `/apothem:audit` for all nine reviews in one run
- `/apothem:test-suite` to build and run a project's tests
- `/apothem:decision-matrix` followed by the choice you face

You can also describe the task, and Claude picks a skill that fits.

## What it holds

- **Reviews.** Code, architecture, security, dependencies, supply chain, threat
  model, documentation, accessibility and developer experience. Each one writes a
  report with the evidence for every finding and leaves your code as it is.
- **Engineering.** Tests, refactoring, small exact edits, debugging, incident
  runbooks and the triage of one security advisory.
- **Thinking.** A weighted decision matrix, a question argued from several
  sides, and diagrams.
- **Five helper agents** that these skills start for long searches and checks.

## What it runs

The plugin is text. It has no hook, script or server, and it changes no setting.
Claude does the work with its own tools, under your Claude Code permissions. The
skills pre-approve only reading and searching files.

- **Your project's own tools.** A review can run the linters, type checkers,
  tests and audit tools your project uses.
- **Files it writes.** Reports and working files go in the project's `.apothem/`
  folder. In a git project it can add a block to `.gitignore` that keeps private
  files there out of commits, and it tells you.
- **Files it changes.** Only the skills for tests, refactoring, debugging and
  small edits change your code, for the change you ask for.

## What it sends

The plugin sends nothing by itself.

- A package audit tool, such as `npm audit`, sends package names and versions to
  its service.
- Claude can look up standards and advisories on the web, with the search terms
  it needs for that.

## The full plugin

The full version adds planning, research, writing and design skills, all the
rules, hooks, and an engine that sets up the same profile in 20 AI coding tools.
Install it from its own marketplace:

```text
/plugin install apothem --marketplace ahmed-g-gad/apothem
```

[Documentation](https://apothem.ahmedgad.com/docs) ·
[Report a problem](https://github.com/ahmed-g-gad/apothem/issues)
"""


def _limit_tools(text: str) -> str:
    """Return *text* with ``allowed-tools`` cut to the tools the directory accepts."""

    def _cut(match: re.Match[str]) -> str:
        named = [tool.strip() for tool in match.group(1).split(",")]
        kept = [tool for tool in named if tool in ACCEPTED_TOOLS]
        return f'allowed-tools: "{", ".join(kept)}"'

    return _ALLOWED_TOOLS.sub(_cut, text, count=1)


def _with_note(text: str) -> str:
    """Return a skill or agent with the note as its first paragraph."""
    parts = split_frontmatter(text)
    if parts is None:
        raise ValueError("a skill or agent has no frontmatter")
    frontmatter, body = parts
    return f"{frontmatter}\n{NOTE}\n{body.lstrip()}"


def _write(path: Path, text: str) -> None:
    """Write *text* with ``\\n`` newlines, so the committed bytes match everywhere."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip("\n") + "\n", encoding="utf-8", newline="\n")


def _manifest(version: str) -> dict[str, object]:
    """Return ``plugin.json``. The default folders need no component field."""
    return {
        "name": PLUGIN_NAME,
        "displayName": PLUGIN_DISPLAY_NAME,
        "version": version,
        "description": DESCRIPTION,
        "author": dict(PLUGIN_AUTHOR),
        "homepage": PLUGIN_HOMEPAGE,
        "repository": PLUGIN_REPOSITORY,
        "license": LICENSE,
        "keywords": list(KEYWORDS),
        "icon": PLUGIN_ICON_REL,
        **PLUGIN_LISTING_URLS,
    }


def build(src_root: Path, full_plugin: Path, dest: Path) -> Path:
    """Write the edition to *dest*, replacing what is there.

    Args:
        src_root: The Apothem source package, which holds the rules.
        full_plugin: The assembled full plugin, which holds the skills, agents,
            version and icon.
        dest: The folder to write.

    Returns:
        *dest*.

    Raises:
        FileNotFoundError: A name in the lists above has no file.
    """
    if dest.exists():
        shutil.rmtree(dest)

    for name in SKILLS:
        source = full_plugin / "skills" / name
        entry = without_bindings((source / "SKILL.md").read_text(encoding="utf-8"))
        _write(dest / "skills" / name / "SKILL.md", _with_note(_limit_tools(entry)))
        for reference in sorted(source.rglob("*.md")):
            if reference != source / "SKILL.md":
                target = dest / "skills" / name / reference.relative_to(source)
                _write(target, reference.read_text(encoding="utf-8"))

    for name in AGENTS:
        text = (full_plugin / "agents" / f"{name}.md").read_text(encoding="utf-8")
        _write(dest / "agents" / f"{name}.md", _with_note(without_bindings(text)))

    for name in RULES:
        text = (src_root / "rules" / f"{name}.md").read_text(encoding="utf-8")
        parts = split_frontmatter(without_bindings(text))
        if parts is None:
            raise ValueError(f"rules/{name}.md has no frontmatter")
        _write(dest / "rules" / f"{name}.md", parts[1].lstrip("\n"))

    full_manifest = json.loads(
        (full_plugin / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    _write(
        dest / ".claude-plugin" / "plugin.json",
        json.dumps(_manifest(full_manifest["version"]), indent=2),
    )
    icon = PLUGIN_ICON_REL.removeprefix("./")
    shutil.copyfile(full_plugin / icon, dest / icon)
    _write(dest / "README.md", README)
    return dest
