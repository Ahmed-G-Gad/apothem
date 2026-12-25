"""The Grok Build marketplace file points at a plugin that exists.

Grok Build reads ``.cursor-plugin/marketplace.json`` at the repository root,
then ``.cursor-plugin/plugin.json`` inside each plugin's folder. Names are
lowercase kebab-case, and every path is relative with no ``..``.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
_NAME = re.compile(r"[a-z0-9]+(?:[.-][a-z0-9]+)*")


def _load(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def test_each_marketplace_entry_resolves_to_a_complete_plugin() -> None:
    marketplace = _load(_REPO_ROOT / ".cursor-plugin" / "marketplace.json")
    assert _NAME.fullmatch(marketplace["name"])
    assert marketplace["plugins"]
    for entry in marketplace["plugins"]:
        source = Path(entry["source"])
        assert not source.is_absolute()
        assert ".." not in source.parts
        root = _REPO_ROOT / source
        manifest = _load(root / ".cursor-plugin" / "plugin.json")
        assert _NAME.fullmatch(manifest["name"])
        assert manifest["name"] == entry["name"]
        assert manifest["description"] == entry["description"]
        assert (root / manifest["logo"]).is_file()
        assert list((root / manifest["skills"]).glob("*/SKILL.md"))
        assert (root / "README.md").is_file()
