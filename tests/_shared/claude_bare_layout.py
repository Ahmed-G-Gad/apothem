"""Install Claude Code with its skills, agents and output styles as plain folders.

The Claude Code install puts them in the Apothem plugin. Tests of the uninstall
record and its safety rules write them straight into ``~/.claude/skills/``,
``~/.claude/agents/`` and ``~/.claude/output-styles/`` instead: that gives them
folders of Apothem files under the harness root, next to the user's own.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from apothem.harnesses._shared import install_driver
from apothem.lib import harness_builtin_names
from apothem.lib.propagation import HarnessRules, InstallEntry, load_manifest

_BARE_ENTRIES = tuple(
    InstallEntry(source=source, target=f"${{HARNESS_ROOT}}/{folder}/", mode=mode)
    for source, folder, mode in (
        ("agents/", "agents", "claude_agents"),
        ("commands/", "skills", "command_skills"),
        ("skills/", "skills", "native_skills"),
        ("output-styles/", "output-styles", "merge_tree_entries"),
    )
)


def bare_claude_rules() -> HarnessRules:
    """Return the Claude Code rules with the bare folders installed too.

    Their entries come before the ``rules/`` entry, so an install and an
    uninstall walk the folders in that order.
    """
    current = load_manifest()["claude_code"]
    install = list(current.install)
    at = next(i for i, entry in enumerate(install) if entry.source == "rules/")
    install[at:at] = _BARE_ENTRIES
    return replace(current, install=install)


def use_bare_claude_layout(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every Claude Code install and uninstall in this test use the bare layout.

    The names Claude Code uses for its own commands are cleared too, so the
    folders hold every command and skill.
    """
    bare = bare_claude_rules()
    monkeypatch.setitem(
        harness_builtin_names._BUILTIN_NAMES, "claude_code", frozenset()
    )
    monkeypatch.setattr(
        install_driver,
        "load_rules",
        lambda name: bare if name == "claude_code" else load_manifest()[name],
    )
