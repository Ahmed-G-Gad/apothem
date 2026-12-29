"""The plugin edition for Claude's plugin directory.

It must keep the directory's rules, take every text from the full plugin, and
leave out what its lists name and nothing else. ``tests/hooks/`` runs its hooks.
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

from apothem.lib.claude_skill_split import body_without_bindings  # noqa: E402

_SOURCE = _REPO_ROOT / "src" / "apothem"
_FULL = _REPO_ROOT / "plugins" / "claude-code"
_EDITION = _REPO_ROOT / "plugins" / "claude-directory"


@pytest.fixture(scope="module")
def edition(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The edition as the generator writes it from the committed full plugin."""
    return directory_edition.build(
        _SOURCE,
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


@pytest.mark.parametrize("folder", ["skills", "agents", "rules", "output-styles"])
def test_only_the_named_parts_are_left_out(edition: Path, folder: str) -> None:
    def names(root: Path) -> set[str]:
        return {p.stem for p in (root / folder).iterdir()} - {"README"}

    source = _SOURCE if folder == "rules" else _FULL
    left_out = set(directory_edition.LEFT_OUT.get(folder, ()))
    assert left_out <= names(source)
    assert names(edition) == names(source) - left_out


def test_no_text_names_a_part_that_is_left_out(edition: Path) -> None:
    parts = [
        name
        for folder in ("skills", "agents", "rules")
        for name in directory_edition.LEFT_OUT[folder]
    ]
    for path in edition.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        assert not [name for name in parts if name in text], path


def test_it_shares_the_full_plugins_name_and_version(edition: Path) -> None:
    full, small = _manifest(_FULL), _manifest(edition)
    assert (small["name"], small["version"]) == (full["name"], full["version"])
    assert "hooks" not in small


def test_a_skill_keeps_its_text_but_for_the_note(edition: Path) -> None:
    rel = Path("skills") / "decision-matrix" / "SKILL.md"
    full = (_FULL / rel).read_text(encoding="utf-8")
    small = (edition / rel).read_text(encoding="utf-8")
    assert "## Bindings" not in small
    restored = small.replace(directory_edition.NOTE + "\n", "", 1)
    assert full.split("## Bindings")[0].rstrip() == restored.rstrip()


def test_every_skill_and_agent_opens_with_the_note(edition: Path) -> None:
    entries = [*edition.glob("skills/*/SKILL.md"), *edition.glob("agents/*.md")]
    assert entries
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
    assert pointers > 100


def test_files_read_at_the_same_moment_are_joined() -> None:
    def pointer(name: str, trigger: str) -> str:
        return f"> Full text in `references/{name}.md`. Read it {trigger}."

    entry = "\n".join(
        [
            pointer("scope", "before the first step"),
            pointer("terms", "before the first step"),
            pointer("long", "before the first step"),
            pointer("mode-check", "when the mode is check"),
            pointer("mode-ship", "when the mode is ship"),
        ]
    )
    texts = {
        "references/scope.md": "# Scope\n\nSee `references/terms.md`.\n",
        "references/terms.md": "# Terms\n",
        "references/long.md": "x" * directory_edition.JOIN_BYTES,
        "references/mode-check.md": "# Check\n",
        "references/mode-ship.md": "# Ship\n",
    }
    joined = "references/scope-and-1-more.md"
    text, files = directory_edition._joined(entry, texts)
    assert files == {
        joined: f"# Scope\n\nSee `{joined}`.\n\n# Terms\n",
        "references/long.md": texts["references/long.md"],
        "references/mode-check.md": "# Check\n",
        "references/mode-ship.md": "# Ship\n",
    }
    assert text.count(f"`{joined}`") == 2
    assert "terms.md" not in text


def test_joining_loses_no_text(edition: Path) -> None:
    """Each line of a skill without edits is still in one of its files."""
    edited = {
        name.split("/")[1]
        for name, *_ in directory_edition.EDITS + directory_edition.REWORDED
        if name.startswith("skills/")
    }

    def lines(root: Path) -> set[str]:
        found: set[str] = set()
        for path in root.rglob("*.md"):
            text = body_without_bindings(path.read_text(encoding="utf-8"))
            # A pointer names the joined file, so file names don't count.
            text = re.sub(r"`references/[^`]+`", "", text)
            found.update(text.replace(*directory_edition._EVAL_SKILL).splitlines())
        return found

    joined = 0
    for skill in sorted((edition / "skills").iterdir()):
        if skill.name in edited:
            continue
        assert lines(_FULL / "skills" / skill.name) <= lines(skill), skill.name
        joined += len(list(skill.rglob("*-more.md")))
    assert joined > 10


@pytest.mark.parametrize("changes", ["EDITS", "REWORDED"])
def test_an_edit_whose_passage_changed_stops_the_build(changes: str) -> None:
    name, start, _until, _new = getattr(directory_edition, changes)[0]
    text = (_SOURCE / name).read_text(encoding="utf-8")
    assert directory_edition._edited(name, text) != text
    with pytest.raises(ValueError, match="not there exactly once"):
        directory_edition._edited(name, text.replace(start, ""))


def test_every_edit_names_a_file_that_ships() -> None:
    """An edit of a file that is gone would never be applied, or missed."""
    for name, *_ in directory_edition.EDITS + directory_edition.REWORDED:
        root = _SOURCE if name.startswith("rules/") else _FULL
        assert (root / name).is_file(), name


def test_the_readme_names_only_shipped_commands(edition: Path) -> None:
    text = (edition / "README.md").read_text(encoding="utf-8")
    named = set(re.findall(r"/apothem:([a-z0-9-]+)", text))
    # The directory asks for three working examples or more.
    assert len(named) >= 3
    assert named <= {path.name for path in (edition / "skills").iterdir()}
