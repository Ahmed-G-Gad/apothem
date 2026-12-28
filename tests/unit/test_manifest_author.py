"""Every published manifest credits the same author.

Why this guard exists. Only the Claude Code plugin manifest is generated from
``plugin_tree.PLUGIN_AUTHOR``. The other tools' manifests and the package files
are written by hand, and each directory shows the name it finds there, so one
file with another name would put a different publisher on that listing.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

from apothem.lib.plugin_tree import PLUGIN_AUTHOR

_ROOT = Path(__file__).resolve().parents[2]
_NAME = PLUGIN_AUTHOR["name"]

#: Each manifest, with the path of every field that names its author or owner.
_FIELDS = (
    (".claude-plugin/marketplace.json", ("owner", "name")),
    (".claude-plugin/marketplace.json", ("plugins", 0, "author", "name")),
    ("plugins/claude-code/.claude-plugin/plugin.json", ("author", "name")),
    ("plugins/apothem/plugin.json", ("author", "name")),
    ("plugins/apothem/.codex-plugin/plugin.json", ("author", "name")),
    ("plugins/apothem/.codex-plugin/plugin.json", ("interface", "developerName")),
    (".cursor-plugin/marketplace.json", ("owner", "name")),
    (".grok-plugin/marketplace.json", ("owner", "name")),
    ("plugins/apothem/.cursor-plugin/plugin.json", ("author", "name")),
    ("gemini-extension.json", ("author", "name")),
    ("qwen-extension.json", ("author", "name")),
    ("src/apothem/harnesses/antigravity/templates/plugin.json", ("author", "name")),
)


@pytest.mark.parametrize(("manifest", "field"), _FIELDS)
def test_manifest_names_the_author(manifest: str, field: tuple[str | int, ...]) -> None:
    """The field holds the one author name."""
    value: Any = json.loads((_ROOT / manifest).read_text(encoding="utf-8"))
    for key in field:
        value = value[key]
    assert value == _NAME


def test_package_files_name_the_author() -> None:
    """The npm and Python packages credit the same author."""
    npm = json.loads((_ROOT / "package.json").read_text(encoding="utf-8"))["author"]
    assert npm.startswith(f"{_NAME} <")
    project = (_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    for key in ("authors", "maintainers"):
        block = re.search(rf"^{key} = \[(.*?)^\]", project, re.DOTALL | re.MULTILINE)
        assert block is not None
        assert re.findall(r'name = "([^"]+)"', block.group(1)) == [_NAME]
