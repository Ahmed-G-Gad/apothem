"""A skill and a command sharing a name resolve to the same body everywhere.

A name could ship both as a command (``commands/<name>.md``) and as a skill
(``skills/<name>/SKILL.md``). The Claude Code plugin ships each command as a
skill too, so a shared name keeps its native skill in the one
``skills/<name>/`` slot (Claude Code resolves a skill and a command that share
a name to the skill:
https://code.claude.com/docs/en/skills.md#resolve-skills-that-share-a-name).
An install that converts commands into skills writes both into one
``skills/<name>/`` slot, so it must keep the skill there too. ``apothem
install`` gives Claude Code the same plugin. These tests fail on any shared
name whose installed body differs from the body the plugin resolves, or from
the source skill. A name the tool uses for its own command or skill is left
out of a folder it reads, so it is not checked there.
"""

from __future__ import annotations

from pathlib import Path

import pytest

import apothem
from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver_shared import SHARED_EMISSION
from apothem.harnesses._shared.install_driver_skill_emission import (
    _native_skill_emission,
    claude_code_skill_text,
)
from apothem.harnesses.claude_code import plugin as claude_plugin
from apothem.lib.frontmatter import field_value
from apothem.lib.harness_builtin_names import reserved_names
from apothem.lib.plugin_tree import assemble_plugin_tree
from apothem.lib.propagation import load_manifest, resolve_target

_SRC = Path(apothem.__file__).resolve().parent

#: Names that ship both as a skill and as a command.
_SHARED_NAMES = sorted(
    {path.parent.name for path in (_SRC / "skills").glob("*/SKILL.md")}
    & {
        path.stem
        for path in (_SRC / "commands").glob("*.md")
        if path.name not in {"README.md", "AGENTS.md"}
    }
)

#: Harnesses whose command_skills entry targets the directory its skills/ tree
#: is installed into, so a shared name lands in one slot.
_FOLDING_HARNESSES = sorted(
    name
    for name, rules in load_manifest().items()
    if {
        entry.target.rstrip("/")
        for entry in rules.install
        if entry.mode == "command_skills"
    }
    & {
        entry.target.rstrip("/")
        for entry in rules.install
        if entry.source.rstrip("/") == "skills"
    }
)


def test_the_corpus_has_no_shared_names() -> None:
    # ADR 0007: one name is a skill or a command, never both. The checks below
    # stay so that a shared name, if one is ever allowed, is still held to one
    # body everywhere.
    assert _SHARED_NAMES == []
    assert _FOLDING_HARNESSES


@pytest.mark.parametrize("name", _SHARED_NAMES)
def test_shared_names_carry_one_description(name: str) -> None:
    # Installs that keep commands and skills apart list both entries, so the
    # routing text a model reads must not depend on which one it sees.
    # allowed-tools stays per kind: a command pre-approves only read tools.
    skill = _SRC / "skills" / name / "SKILL.md"
    command = _SRC / "commands" / f"{name}.md"
    assert field_value(command, "description") == field_value(skill, "description")


@pytest.fixture(scope="module")
def plugin_root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return assemble_plugin_tree(_SRC, tmp_path_factory.mktemp("plugin") / "claude-code")


@pytest.fixture(scope="module")
def claude_root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Return the plugin `apothem install` writes for Claude Code."""
    home = tmp_path_factory.mktemp("home")
    claude_plugin.stage(
        home / "marketplace", grants=None, harness_root=home / ".claude"
    )
    return home / "marketplace" / "apothem"


@pytest.mark.parametrize("name", _SHARED_NAMES)
def test_engine_and_plugin_resolve_the_same_body(
    name: str, plugin_root: Path, claude_root: Path
) -> None:
    # The plugin ships the command as a skill, and a shared name keeps its
    # native skill: there is no commands/ folder for the command to shadow it.
    assert not (plugin_root / "commands").exists()
    plugin_body = (plugin_root / "skills" / name / "SKILL.md").read_text("utf-8")
    engine_body = (claude_root / "skills" / name / "SKILL.md").read_text("utf-8")
    assert engine_body == plugin_body
    source = (_SRC / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
    assert engine_body == claude_code_skill_text(source)


@pytest.mark.parametrize("harness", _FOLDING_HARNESSES)
def test_every_folding_install_keeps_the_skill(harness: str, tmp_path: Path) -> None:
    rules = install_driver.load_rules(harness)
    project_scope = any("${PROJECT_ROOT}" in entry.target for entry in rules.install)
    harness_root = None if project_scope else tmp_path / "home" / f".{harness}"
    project_root = tmp_path / "project" if project_scope else None
    if project_root is not None:
        project_root.mkdir()
    install_driver.run_install(
        harness, harness_root=harness_root, project_root=project_root
    )
    command_entry = next(
        entry for entry in rules.install if entry.mode == "command_skills"
    )
    skills_dir = resolve_target(
        command_entry.target, harness_root=harness_root, project_root=project_root
    )
    left_out = reserved_names(harness, command_entry)
    for name in _SHARED_NAMES:
        if name in left_out:
            assert not (skills_dir / name).exists(), (harness, name)
            continue
        installed = (skills_dir / name / "SKILL.md").read_text(encoding="utf-8")
        source = (_SRC / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        if any(
            entry.mode == "command_skills" and entry.user_level
            for entry in rules.install
        ):
            # The folder in the user home is one copy for every writer.
            expected = _native_skill_emission(SHARED_EMISSION, source)[0]
        else:
            expected = source
        assert installed == expected, (harness, name)
