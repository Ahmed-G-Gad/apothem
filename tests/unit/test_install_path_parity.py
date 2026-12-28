"""Both install paths give a tool the same Apothem names, none of them a built-in.

A tool with a plugin or extension form gets Apothem through its plugin manager
or through ``apothem install``. Each case below pins that the two leave the
same command and skill names in front of the tool:

* Claude Code: the CLI install writes the Apothem plugin and registers it, so
  its names are the published plugin's, all under ``/apothem:``.
* Gemini CLI, Qwen Code and Codex: the extension or plugin carries one
  ``apothem`` bootstrap command or skill that runs the CLI install, so after
  either path the catalog names are the CLI install's.
* Antigravity: the CLI install writes the plugin folder itself.

Every tool without such a form keeps its bare names; no install writes a name
the tool uses itself (``test_claude_code_builtin_names.py`` checks every
recorded install).
"""

from __future__ import annotations

import json
from pathlib import Path, PurePosixPath

import pytest

import apothem
from apothem.cli import reference_export
from apothem.harnesses.claude_code import plugin as claude_plugin
from apothem.lib.harness_builtin_names import builtin_names
from tests._shared.golden_bundle import read_bundle

_SRC = Path(apothem.__file__).resolve().parent
_REPO = _SRC.parents[1]
_CORPUS = _REPO / "tests" / "fixtures" / "behavior-diff" / "install_driver"
_PUBLISHED = _REPO / "plugins" / "claude-code"


def _catalog() -> set[str]:
    """Return the name of every shipped skill and command."""
    names = {path.parent.name for path in (_SRC / "skills").glob("*/SKILL.md")}
    names |= {
        path.stem
        for path in (_SRC / "commands").glob("*.md")
        if path.name not in {"README.md", "AGENTS.md"}
    }
    return names


def _folder_names(root: Path) -> dict[str, set[str]]:
    return {
        "skills": {path.parent.name for path in root.glob("skills/*/SKILL.md")},
        "agents": {path.stem for path in root.glob("agents/*.md")},
        "output-styles": {path.stem for path in root.glob("output-styles/*.md")},
    }


def test_claude_code_cli_install_has_the_published_plugin_names(
    tmp_path: Path,
) -> None:
    marketplace = tmp_path / "marketplace"
    assert claude_plugin.stage(
        marketplace, grants=None, harness_root=tmp_path / ".claude"
    ) == ("created", None)
    installed = _folder_names(marketplace / "apothem")
    assert installed == _folder_names(_PUBLISHED)
    # Every catalog name is there, Claude Code's own names included, because
    # each one is /apothem:<name> and never the bare name.
    assert installed["skills"] == _catalog()
    manifest = json.loads(
        (marketplace / ".claude-plugin" / "marketplace.json").read_text(
            encoding="utf-8"
        )
    )
    assert manifest["name"] == claude_plugin.MARKETPLACE_NAME
    assert [entry["name"] for entry in manifest["plugins"]] == ["apothem"]


@pytest.mark.parametrize(
    ("harness", "bootstrap"),
    [
        ("gemini_cli", _REPO / "commands" / "apothem.toml"),
        ("qwen_code", _REPO / "qwen-commands" / "apothem.md"),
        ("codex", _REPO / "plugins" / "apothem" / "skills" / "apothem" / "SKILL.md"),
    ],
)
def test_an_extension_adds_only_its_bootstrap(harness: str, bootstrap: Path) -> None:
    # The extension's one entry runs the CLI install, so the catalog names a
    # user ends with are the CLI install's whichever path they took.
    assert bootstrap.is_file()
    folder = bootstrap.parent if bootstrap.name != "SKILL.md" else bootstrap.parents[1]
    entries = {path.stem for path in folder.glob("*.*")} | {
        path.parent.name for path in folder.glob("*/SKILL.md")
    }
    assert entries == {"apothem"}
    assert "apothem" not in _catalog()
    assert "apothem" not in builtin_names(harness)


@pytest.mark.parametrize("name", ["commands/apothem.toml", "qwen-commands/apothem.md"])
def test_an_extension_command_passes_the_words_on_through_the_shell_tool(
    name: str,
) -> None:
    """A shell block makes one argument of ``{{args}}``, so it takes no such block.

    ``install --harness gemini-cli`` in ``!{...}`` reached the launcher as one word,
    which it answers with "No such command".
    """
    text = (_REPO / name).read_text(encoding="utf-8")
    assert "!{" not in text
    assert "run_shell_command" in text
    version = json.loads((_REPO / "package.json").read_text(encoding="utf-8"))[
        "version"
    ]
    assert f"npx @ahmed-g-gad/apothem@{version} {{{{args}}}}" in text


def test_antigravity_cli_install_writes_its_plugin_folder() -> None:
    skill = "config/plugins/apothem/skills/*/SKILL.md"
    rendered = read_bundle(_CORPUS / "rendered" / "antigravity.txt")
    paths = [PurePosixPath(path) for path in rendered]
    names = {path.parent.name for path in paths if path.match(skill)}
    assert names
    assert not names & builtin_names("antigravity")


def test_the_builtin_names_export_names_no_claude_code_install() -> None:
    # Claude Code writes only /apothem:<name>, so it leaves no name out.
    left_out = reference_export.export_builtin_names()["left_out"]
    assert isinstance(left_out, dict)
    assert all("Claude Code" not in tools for tools in left_out.values())
    assert "Gemini CLI" in left_out["plan"]
    assert "goal" not in left_out or "Gemini CLI" not in left_out["goal"]


def _registry_page_rows() -> dict[str, list[str]]:
    """Return the page's table of command names, one row per tool."""
    page = _REPO / "site" / "content" / "docs" / "reference" / "harness-registry.mdx"
    section = page.read_text(encoding="utf-8").split(
        "## Command names on each install path", 1
    )[1]
    rows: dict[str, list[str]] = {}
    for line in section.split("\n## ", 1)[0].splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 5 and cells[0] not in {"Tool", ""} and "---" not in cells[0]:
            rows[cells[0]] = cells
    return rows


def test_the_registry_table_lists_what_each_install_leaves_out() -> None:
    rows = _registry_page_rows()
    left_out = reference_export.export_builtin_names()["left_out"]
    assert isinstance(left_out, dict)
    catalog = _catalog()
    tools = {
        entry["display_name"]
        for entry in reference_export.export_harnesses()["harnesses"]
    }
    assert set(rows) == tools
    for tool, cells in rows.items():
        expected = sorted(
            name for name, by in left_out.items() if tool in by and name in catalog
        )
        listed = (
            []
            if cells[4] == "None"
            else [name.strip().strip("`") for name in cells[4].split(",")]
        )
        assert listed == expected, tool
