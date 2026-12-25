"""The ``agents.max_turns`` setting reaches the agent files that have a turn limit."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from apothem.harnesses._shared.install_driver_agent_comma_tools import (
    codebuddy_agent_text,
    trae_agent_text,
)
from apothem.harnesses._shared.install_driver_converters import _gemini_agent_text
from apothem.harnesses.claude_code import install as claude_install
from apothem.harnesses.codebuddy import install as codebuddy_install
from apothem.harnesses.gemini_cli import install as gemini_install
from apothem.lib.agent_turns import (
    agent_turn_limits,
    profile_turn_limits,
    unknown_agent_problems,
)
from apothem.lib.claude_agent_mcp import claude_agent_text
from apothem.lib.profile import ProfileValidationError, validate_profile

_AGENTS = Path(__file__).resolve().parents[2] / "src" / "apothem" / "agents"
_GATE = _AGENTS / "quality-gate.md"


def _profile(**turns: object) -> dict[str, Any]:
    return {"identity": {"name": "Ada"}, "agents": {"max_turns": turns}}


def test_an_entry_replaces_only_the_turn_line() -> None:
    source = _GATE.read_text(encoding="utf-8")
    with agent_turn_limits({"quality-gate": 30}):
        rendered = claude_agent_text(_GATE)
        assert "\nmaxTurns: 30\n" in codebuddy_agent_text(_GATE)
        assert "\nmax_turns: 30\n" in _gemini_agent_text(_GATE)
        assert "30" not in trae_agent_text(_GATE).split("---")[1]
        other = _AGENTS / "fact-checker.md"
        assert claude_agent_text(other) == other.read_text(encoding="utf-8")
    assert rendered == source.replace("\nmaxTurns: 15\n", "\nmaxTurns: 30\n", 1)


def test_an_empty_map_leaves_every_agent_as_shipped() -> None:
    sources = [path for path in _AGENTS.glob("*.md") if path.name != "README.md"]
    assert len(sources) == 12
    with agent_turn_limits({}):
        for path in sources:
            assert claude_agent_text(path) == path.read_text(encoding="utf-8")


def test_every_agent_names_the_setting_with_its_own_number() -> None:
    for path in _AGENTS.glob("*.md"):
        if path.name == "README.md":
            continue
        text = path.read_text(encoding="utf-8")
        limit = text.split("\nmaxTurns: ", 1)[1].split("\n", 1)[0]
        assert f"`agents.max_turns` setting (default {limit})" in text, path.name


def test_the_profile_names_the_limits_an_install_renders() -> None:
    for turns in ({}, {"quality-gate": 30}):
        resolved = validate_profile(_profile(**turns)).for_harness("claude-code")
        assert profile_turn_limits(resolved) == turns


@pytest.mark.parametrize("turns", [{"quality-gate": 0}, {"Quality Gate": 5}])
def test_the_schema_refuses_a_bad_entry(turns: dict[str, int]) -> None:
    with pytest.raises(ProfileValidationError):
        validate_profile(_profile(**turns))


def test_an_unknown_agent_is_reported() -> None:
    [message] = unknown_agent_problems(_AGENTS, {"quality-gate": 9, "nobody": 9})
    assert "'nobody'" in message


@pytest.mark.parametrize(
    ("install", "folder", "line"),
    [
        (gemini_install.install, ".gemini/agents", "max_turns: 30"),
        (codebuddy_install.install, ".codebuddy/agents", "maxTurns: 30"),
    ],
)
def test_a_project_install_writes_the_limit(
    install: Callable[..., Any], folder: str, line: str, tmp_path: Path
) -> None:
    project = tmp_path / "project"
    project.mkdir()
    run = install(
        project / "unused",
        _profile(**{"quality-gate": 30, "nobody": 5}),
        project=project,
    )
    text = (project / folder / "quality-gate.md").read_text(encoding="utf-8")
    assert f"\n{line}\n" in text
    assert any("unknown agent 'nobody'" in result.message for result in run.results)


def test_a_claude_code_install_writes_the_limit(tmp_path: Path) -> None:
    root = tmp_path / ".claude"
    root.mkdir()
    run = claude_install.install(
        root / "settings.json", _profile(**{"quality-gate": 30, "nobody": 5})
    )
    [agent] = [
        path
        for path in tmp_path.rglob("quality-gate.md")
        if path.parent.name == "agents" and "support" not in path.parts
    ]
    assert "\nmaxTurns: 30\n" in agent.read_text(encoding="utf-8")
    assert any("unknown agent 'nobody'" in result.message for result in run.results)
