"""The text-only plugin edition for Claude's plugin directory.

It must keep the directory's rules, take every text from the full plugin, and
hold everything its own lists promise.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_REPO_ROOT / "scripts" / "dev"))

import check_directory_rules  # noqa: E402
import directory_edition  # noqa: E402

_FULL = _REPO_ROOT / "plugins" / "claude-code"
_EDITION = _REPO_ROOT / "plugins" / "claude-directory"


@pytest.fixture(scope="module")
def edition(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The edition as the generator writes it from the committed full plugin."""
    return directory_edition.build(
        _REPO_ROOT / "src" / "apothem",
        _FULL,
        tmp_path_factory.mktemp("edition") / "claude-directory",
    )


def _manifest(root: Path) -> dict[str, object]:
    text = (root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    return json.loads(text)


def test_the_committed_edition_breaks_no_directory_rule() -> None:
    assert check_directory_rules.check(_EDITION) == []


def test_the_committed_edition_matches_the_generator(edition: Path) -> None:
    def files(root: Path) -> dict[str, bytes]:
        return {
            path.relative_to(root).as_posix(): path.read_bytes()
            for path in root.rglob("*")
            if path.is_file()
        }

    assert files(edition) == files(_EDITION)


def test_it_holds_what_the_lists_name(edition: Path) -> None:
    assert tuple(sorted(p.name for p in (edition / "skills").iterdir())) == (
        directory_edition.SKILLS
    )
    assert tuple(sorted(p.stem for p in (edition / "agents").iterdir())) == (
        directory_edition.AGENTS
    )
    assert tuple(sorted(p.stem for p in (edition / "rules").iterdir())) == (
        directory_edition.RULES
    )


def test_it_shares_the_full_plugins_name_and_version(edition: Path) -> None:
    full, small = _manifest(_FULL), _manifest(edition)
    assert (small["name"], small["version"]) == (full["name"], full["version"])
    assert "hooks" not in small


def test_a_skill_keeps_its_text_but_for_the_four_changes(edition: Path) -> None:
    rel = Path("skills") / "decision-matrix" / "SKILL.md"
    full = (_FULL / rel).read_text(encoding="utf-8")
    small = (edition / rel).read_text(encoding="utf-8")
    assert 'allowed-tools: "Read, Glob, Grep, WebSearch"' in full
    assert 'allowed-tools: "Read, Glob, Grep"' in small
    assert "## Bindings" not in small
    restored = small.replace(directory_edition.NOTE + "\n", "", 1).replace(
        'allowed-tools: "Read, Glob, Grep"',
        'allowed-tools: "Read, Glob, Grep, WebSearch"',
        1,
    )
    assert full.split("## Bindings")[0].rstrip() == restored.rstrip()


def test_every_skill_and_agent_opens_with_the_note(edition: Path) -> None:
    entries = [*edition.glob("skills/*/SKILL.md"), *edition.glob("agents/*.md")]
    assert len(entries) == len(directory_edition.SKILLS) + len(directory_edition.AGENTS)
    for path in entries:
        body = path.read_text(encoding="utf-8").split("\n---\n", 1)[1]
        assert body.lstrip().startswith(directory_edition.NOTE), path


def test_every_reference_pointer_opens_a_file(edition: Path) -> None:
    """A skill's own ``references/`` files travel with it."""
    pointers = 0
    for skill in edition.glob("skills/*/SKILL.md"):
        text = skill.read_text(encoding="utf-8")
        for rel in re.findall(r"`(references/[\w./-]+\.md)`", text):
            assert (skill.parent / rel).is_file(), f"{skill.parent.name}: {rel}"
            pointers += 1
    assert pointers > len(directory_edition.SKILLS)


def test_the_readme_names_only_shipped_commands(edition: Path) -> None:
    text = (edition / "README.md").read_text(encoding="utf-8")
    named = set(re.findall(r"/apothem:([a-z0-9-]+)", text))
    assert named
    assert named <= set(directory_edition.SKILLS)
