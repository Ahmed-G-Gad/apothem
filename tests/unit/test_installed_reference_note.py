"""The Installed Reference Paths note names only directories the install wrote.

Every command an install wraps as a skill carries a note telling the model
where repository-style references such as ``rules/...`` and ``templates/...``
resolve. The note is derived from the propagation manifest, so after a fixture
install every directory it names must exist.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver_layout import REFERENCE_NOTE_HEADING
from apothem.lib.propagation import load_manifest, resolve_target, user_home

#: A backticked span of the note.
_SPAN = re.compile(r"`([^`]+)`")

#: The citation forms the note explains, which are not locations themselves.
_CITATION = re.compile(r"^(?:rules|templates|schemas|agents|hooks|conformity)/")


def _named_paths(section: str, root: Path) -> list[Path]:
    """Return every location a note section names, resolved against *root*.

    A span such as ``/home/u/.claude/rules/<path>`` names its directory; a
    citation form such as ``rules/<path>`` or ``templates/...`` names none.
    """
    paths: list[Path] = []
    for span in _SPAN.findall(section):
        if _CITATION.match(span) or "..." in span:
            continue
        paths.append(_location(span.removesuffix("/<path>"), root))
    return paths


def _location(shown: str, root: Path) -> Path:
    """Return the directory a note shows: ``~/...`` is the user home, a relative
    path is relative to *root*, an absolute path is itself."""
    if shown.startswith("~/"):
        return user_home() / shown[2:]
    path = Path(shown)
    return path if path.is_absolute() else root / path


_COMMAND_SKILL_HARNESSES = sorted(
    name
    for name, rules in load_manifest().items()
    if any(entry.mode == "command_skills" for entry in rules.install)
)


def _install(harness: str, tmp_path: Path) -> tuple[Path, Path | None, Path | None]:
    """Install *harness* into *tmp_path*; return (root, harness_root, project_root)."""
    rules = install_driver.load_rules(harness)
    if any("${PROJECT_ROOT}" in entry.target for entry in rules.install):
        project = tmp_path / "project"
        project.mkdir()
        install_driver.run_install(harness, project_root=project)
        return project, None, project
    harness_root = tmp_path / "home" / f".{harness}"
    install_driver.run_install(harness, harness_root=harness_root)
    return harness_root, harness_root, None


def test_every_command_skill_harness_is_covered() -> None:
    assert {"codex", "hermes", "kimi_code", "open_claw"} <= set(
        _COMMAND_SKILL_HARNESSES
    )


def test_the_claude_code_plugin_note_names_folders_the_install_wrote(
    tmp_path: Path,
) -> None:
    # Claude Code gets its command skills in the Apothem plugin the install
    # writes and registers; their note names the folders under ~/.claude.
    from apothem.harnesses.claude_code import install as claude_install
    from apothem.harnesses.claude_code import plugin as claude_plugin
    from apothem.lib.data_home import resolve_install_data_home

    root = tmp_path / ".claude"
    root.mkdir()
    claude_install.install(root / "settings.json", {})
    data_home = resolve_install_data_home(root, profile=None).root
    skills = claude_plugin.plugin_root(data_home) / "skills"
    notes = [
        text
        for skill_md in sorted(skills.glob("*/SKILL.md"))
        if REFERENCE_NOTE_HEADING in (text := skill_md.read_text(encoding="utf-8"))
    ]
    assert notes
    named: set[Path] = set()
    for note in notes:
        named.update(_named_paths(note.split(REFERENCE_NOTE_HEADING, 1)[1], root))
    assert named
    assert sorted(str(path) for path in named if not path.is_dir()) == []


@pytest.mark.parametrize("harness", _COMMAND_SKILL_HARNESSES)
def test_every_path_a_note_names_exists_after_install(
    harness: str, tmp_path: Path
) -> None:
    root, harness_root, project_root = _install(harness, tmp_path)
    rules = install_driver.load_rules(harness)
    skill_roots = {
        resolve_target(
            entry.target, harness_root=harness_root, project_root=project_root
        )
        for entry in rules.install
        if entry.mode == "command_skills"
    }
    notes = [
        skill_md.read_text(encoding="utf-8")
        for skill_root in skill_roots
        for skill_md in sorted(skill_root.glob("*/SKILL.md"))
        if REFERENCE_NOTE_HEADING in skill_md.read_text(encoding="utf-8")
    ]
    assert notes, f"{harness}: no generated command skill carries the note"

    named: set[Path] = set()
    for note in notes:
        section = note.split(REFERENCE_NOTE_HEADING, 1)[1]
        paths = _named_paths(section, root)
        assert paths, f"{harness}: the note names no directory"
        named.update(paths)
    missing = sorted(str(path) for path in named if not path.is_dir())
    assert missing == []


#: A bullet of the note: ``- `rules/<path>` is `<dir>/<path>```.
_BULLET = re.compile(r"^- `([a-z]+)/<path>` is `(.+)/<path>`$", re.MULTILINE)


def _sample_citation(prefix: str) -> str:
    """Return a real corpus file under *prefix* as a repository-style citation."""
    source = install_driver.APOTHEM_SRC / prefix
    sample = next(
        path
        for path in sorted(source.rglob("*"))
        if path.is_file()
        and path.name not in {"README.md", "AGENTS.md"}
        and "__pycache__" not in path.parts
    )
    return sample.relative_to(install_driver.APOTHEM_SRC).as_posix()


@pytest.mark.parametrize("harness", _COMMAND_SKILL_HARNESSES)
def test_note_bullets_resolve_real_corpus_files(harness: str, tmp_path: Path) -> None:
    root, harness_root, project_root = _install(harness, tmp_path)
    rules = install_driver.load_rules(harness)
    skill_root = next(
        resolve_target(
            entry.target, harness_root=harness_root, project_root=project_root
        )
        for entry in rules.install
        if entry.mode == "command_skills"
    )
    note = next(
        text
        for skill_md in sorted(skill_root.glob("*/SKILL.md"))
        if REFERENCE_NOTE_HEADING in (text := skill_md.read_text(encoding="utf-8"))
    )
    bullets = _BULLET.findall(note.split(REFERENCE_NOTE_HEADING, 1)[1])
    # The skills folder in the user home is one copy for every writer, so its
    # note names only the user-level corpus folders every writer installs.
    shared = any(
        entry.mode == "command_skills" and entry.user_level for entry in rules.install
    )
    wanted = {"rules", "templates"} if shared else {"rules", "templates", "hooks"}
    assert {prefix for prefix, _ in bullets} >= wanted
    for prefix, shown in bullets:
        base = _location(shown, root)
        citation = _sample_citation(prefix)
        resolved = base / citation.split("/", 1)[1]
        assert resolved.is_file(), (harness, citation, resolved)
