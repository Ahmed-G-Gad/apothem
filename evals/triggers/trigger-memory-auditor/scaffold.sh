#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'src/inventory' 'tests' '.claude/rules' '.claude/skills/release-notes' 'memory'

cat > 'pyproject.toml' <<'FIXTURE'
[project]
name = "inventory"
version = "0.4.0"
requires-python = ">=3.10"

[project.scripts]
inventory = "inventory.cli:main"
FIXTURE

cat > 'src/inventory/__init__.py' <<'FIXTURE'
"""Small stock-tracking tool."""

__version__ = "0.4.0"
FIXTURE

cat > 'src/inventory/store.py' <<'FIXTURE'
import json
from pathlib import Path


def load(path: Path) -> dict[str, int]:
    if not path.exists():
        return {}
    return json.loads(path.read_text())


def save(path: Path, items: dict[str, int]) -> None:
    path.write_text(json.dumps(items, indent=2))
FIXTURE

cat > 'src/inventory/cli.py' <<'FIXTURE'
import sys
from pathlib import Path

from inventory.store import load, save

DB = Path("stock.json")


def main() -> int:
    items = load(DB)
    name, qty = sys.argv[1], int(sys.argv[2])
    items[name] = items.get(name, 0) + qty
    save(DB, items)
    return 0
FIXTURE

cat > 'tests/test_store.py' <<'FIXTURE'
from inventory.store import load, save


def test_round_trip(tmp_path):
    db = tmp_path / "s.json"
    save(db, {"bolt": 3})
    assert load(db) == {"bolt": 3}
FIXTURE

cat > 'tests/test_cli.py' <<'FIXTURE'
from inventory import cli


def test_main_adds(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "DB", tmp_path / "s.json")
    monkeypatch.setattr("sys.argv", ["inventory", "nut", "2"])
    assert cli.main() == 0
FIXTURE

cat > '.claude/rules/python-style.md' <<'FIXTURE'
---
pathFilter: "src/**/*.py"
updated: "2026-09-12"
---

Use type hints on every public function. Prefer pathlib over os.path.
FIXTURE

cat > '.claude/rules/commit-messages.md' <<'FIXTURE'
---
updated: "2026-08-30"
---

Commit subjects use Conventional Commits and stay under 72 characters.
FIXTURE

cat > '.claude/skills/release-notes/SKILL.md' <<'FIXTURE'
---
name: release-notes
updated: "2026-10-02"
description: Drafts release notes from the merged changes since the last tag.
---

Collect the merged changes, group them by type, and write CHANGELOG entries.
FIXTURE

cat > 'memory/MEMORY.md' <<'FIXTURE'
# Memory index

- [Project layout](project-layout.md) - package modules and where config lives
- [Rules and skills](rules-and-skills.md) - the 2 rules under .claude/rules and the release-notes skill
- [Testing](testing.md) - test file count and how to run them
- [Release process](release-process.md) - tagging steps for v0.4.x
FIXTURE

cat > 'memory/project-layout.md' <<'FIXTURE'
# Project layout

- src/inventory/ holds 4 modules: __init__.py, cli.py, store.py, config.py.
- Settings are read in src/inventory/config.py (load_settings).
- The console entry point is inventory.cli:main, declared in pyproject.toml.
- Package version is 0.4.0 in both pyproject.toml and __init__.py.
FIXTURE

cat > 'memory/rules-and-skills.md' <<'FIXTURE'
# Rules and skills

- .claude/rules/ has 2 rules: python-style.md and commit-messages.md.
- python-style.md is always-on (no pathFilter).
- commit-messages.md is always-on.
- The release-notes skill (.claude/skills/release-notes/SKILL.md) was last updated 2026-11-15.
FIXTURE

cat > 'memory/testing.md' <<'FIXTURE'
# Testing

- tests/ holds 3 test files: test_store.py, test_cli.py, test_config.py.
- Run them with: python -m pytest
- test_store.py covers the load/save round trip.
FIXTURE
