"""Every kind of shipped piece keeps to its pillar (ADR 0007).

A skill is reusable know-how loaded on demand: a folder under ``skills/``
whose ``SKILL.md`` names, in a ``## Detection Signal`` section, the requests it
matches. A command is a workflow the user starts on purpose: a file under
``commands/`` that declares its arguments. One name is one or the other, never
both. The only skills nobody invokes are the reference templates, which their
pipeline's commands read by path. The other kinds (agents, hooks, output
styles, templates) keep the file format their vendors document.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from apothem.lib.frontmatter import field_value

_SRC = Path(__file__).resolve().parents[2] / "src" / "apothem"
_REPO = _SRC.parents[1]

#: Skills that hold a pipeline's shared template and references, read by path.
_REFERENCE_TEMPLATES = frozenset({"plan-suite", "research-suite"})

_SKILLS = sorted(path.parent.name for path in (_SRC / "skills").glob("*/SKILL.md"))
_COMMANDS = sorted(
    path.stem for path in (_SRC / "commands").glob("*.md") if path.name != "README.md"
)

#: Limits of the Agent Skills format: https://agentskills.io/specification
_MAX_DESCRIPTION_CHARS = 1024
_MAX_SKILL_LINES = 500

#: Frontmatter Claude Code ignores on an agent that a plugin ships.
_IGNORED_AGENT_FIELDS = ("hooks", "mcpServers", "permissionMode", "initialPrompt")


def _pieces(folder: str) -> list[Path]:
    """Return the shipped Markdown pieces of one flat folder."""
    return sorted(p for p in (_SRC / folder).glob("*.md") if p.name != "README.md")


def _skill_md(name: str) -> Path:
    return _SRC / "skills" / name / "SKILL.md"


def _invocable(name: str) -> bool:
    path = _skill_md(name)
    user = field_value(path, "userInvocable") or field_value(path, "user-invocable")
    model_off = field_value(path, "disable-model-invocation") == "true"
    return user != "false" or not model_off


def test_the_catalog_is_not_empty() -> None:
    assert _SKILLS
    assert _COMMANDS


def test_no_name_is_both_a_skill_and_a_command() -> None:
    assert set(_SKILLS).isdisjoint(_COMMANDS)


def test_only_reference_templates_are_uninvocable() -> None:
    uninvocable = {name for name in _SKILLS if not _invocable(name)}
    assert uninvocable == _REFERENCE_TEMPLATES


@pytest.mark.parametrize("name", sorted(_REFERENCE_TEMPLATES))
def test_reference_templates_are_read_by_their_commands(name: str) -> None:
    readers = [
        command
        for command in _COMMANDS
        if f"skills/{name}/"
        in (_SRC / "commands" / f"{command}.md").read_text(encoding="utf-8")
    ]
    assert readers, f"no command reads skills/{name}/ by path"


@pytest.mark.parametrize(
    "name", [name for name in _SKILLS if name not in _REFERENCE_TEMPLATES]
)
def test_every_invocable_skill_states_what_it_matches(name: str) -> None:
    text = _skill_md(name).read_text(encoding="utf-8")
    assert re.search(r"^## Detection Signal\b", text, re.MULTILINE), name


@pytest.mark.parametrize("name", _COMMANDS)
def test_every_command_declares_its_arguments(name: str) -> None:
    assert field_value(_SRC / "commands" / f"{name}.md", "argument-hint"), name


@pytest.mark.parametrize("name", _SKILLS)
def test_every_skill_keeps_the_skill_format(name: str) -> None:
    path = _skill_md(name)
    assert field_value(path, "name") == name
    description = field_value(path, "description")
    assert description
    assert len(description) <= _MAX_DESCRIPTION_CHARS
    assert len(path.read_text(encoding="utf-8").splitlines()) <= _MAX_SKILL_LINES
    nested = [
        page.relative_to(path.parent).as_posix()
        for page in path.parent.rglob("*.md")
        if len(page.relative_to(path.parent).parts) > 2
    ]
    assert nested == []


@pytest.mark.parametrize("path", _pieces("agents"), ids=lambda path: path.stem)
def test_every_agent_keeps_the_agent_format(path: Path) -> None:
    assert field_value(path, "name") == path.stem
    assert field_value(path, "description")
    ignored = [key for key in _IGNORED_AGENT_FIELDS if field_value(path, key)]
    assert ignored == []


def test_every_blocking_hook_handler_sets_its_timeout() -> None:
    config = json.loads((_SRC / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    handlers = [
        handler
        for groups in config["hooks"].values()
        for group in groups
        for handler in group["hooks"]
    ]
    assert handlers
    for handler in handlers:
        assert handler["type"] == "command"
        assert handler.get("async") is True or handler["timeout"] > 0


@pytest.mark.parametrize("path", _pieces("output-styles"), ids=lambda path: path.stem)
def test_every_output_style_keeps_the_coding_instructions(path: Path) -> None:
    assert field_value(path, "name")
    assert field_value(path, "description")
    assert field_value(path, "keep-coding-instructions") == "true"


@pytest.mark.parametrize("path", _pieces("templates"), ids=lambda path: path.stem)
def test_every_template_has_a_reader(path: Path) -> None:
    readers = [
        page
        for folder in ("commands", "skills", "rules")
        for page in (_SRC / folder).rglob("*.md")
        if path.name in page.read_text(encoding="utf-8")
    ]
    assert readers, f"no command, skill or rule names {path.name}"


def test_the_decision_record_exists() -> None:
    adr = _REPO / "site" / "content" / "docs" / "adr" / "0007-skill-command-pillars.mdx"
    assert adr.is_file()
    text = adr.read_text(encoding="utf-8")
    for name in _REFERENCE_TEMPLATES:
        assert name in text, name
    kinds = (
        "skill",
        "command",
        "rule",
        "subagent",
        "hook",
        "output style",
        "template",
        "statusline",
    )
    for kind in kinds:
        assert re.search(rf"An? \*\*{kind}\*\*", text), kind
