"""An uninstall after the user deleted the folder Apothem was installed in.

The folder takes the install's own files with it. What the install put
elsewhere in the home (skills, rules, templates, one tool setting) is known only
from the install record, so the uninstall and doctor go by that.
"""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.cli._ledger_state import missing_projects
from apothem.lib import install_ledger
from apothem.lib.harness_registry import get_harness_entry, iter_harness_entries
from apothem.lib.user_settings import USER_SETTINGS

_PROJECT_TOOLS = sorted(
    entry.public_id for entry in iter_harness_entries() if entry.scope == "project"
)


@pytest.fixture
def home() -> Path:
    """Return the test's home, with a profile, so an install adds none."""
    assert _run("profile", "init").exit_code == 0
    for setting in USER_SETTINGS.values():
        setting.file().parent.mkdir(parents=True, exist_ok=True)
    return Path.home()


def _run(*args: str):  # type: ignore[no-untyped-def]
    return CliRunner().invoke(main, list(args))


def _files(home: Path) -> set[str]:
    """Return the files in *home* outside Apothem's own records and backups."""
    kept = {".apothem/state", ".apothem/backups"}
    names = {p.relative_to(home).as_posix() for p in home.rglob("*") if p.is_file()}
    return {name for name in names if "/".join(name.split("/")[:2]) not in kept}


def _installed(tool: str, project: Path) -> None:
    project.mkdir()
    result = _run("install", "--harness", tool, "--project", str(project), "--yes")
    assert result.exit_code == 0, result.output


@pytest.mark.parametrize("folder", ["gone", "made-again"])
@pytest.mark.parametrize("tool", _PROJECT_TOOLS)
def test_an_uninstall_clears_the_home_after_its_project_was_deleted(
    tool: str, folder: str, home: Path, tmp_path: Path
) -> None:
    before = _files(home)
    project = tmp_path / "project"
    _installed(tool, project)
    shutil.rmtree(project)
    if folder == "made-again":
        project.mkdir()

    result = _run("uninstall", "--harness", tool, "--project", str(project), "--yes")

    assert result.exit_code == 0, result.output
    assert f"Uninstalled {tool}" in result.output
    assert _files(home) == before
    assert project.exists() is (folder == "made-again")
    assert not install_ledger.installed_roots(get_harness_entry(tool).package_key)


def test_an_uninstall_clears_the_home_after_the_tools_own_folder_was_deleted(
    home: Path,
) -> None:
    before = _files(home)
    assert _run("install", "--harness", "codex", "--yes").exit_code == 0
    shutil.rmtree(home / ".codex")
    assert _files(home) != before

    result = _run("uninstall", "--harness", "codex", "--yes")

    assert result.exit_code == 0, result.output
    assert _files(home) == before


def test_a_folder_nothing_was_installed_in_is_still_an_error(tmp_path: Path) -> None:
    missing = tmp_path / "typo"
    result = _run("uninstall", "--harness", "kiro", "--project", str(missing), "--yes")
    assert result.exit_code == 1
    assert "The project folder does not exist." in result.output


def test_a_second_uninstall_finds_nothing(home: Path, tmp_path: Path) -> None:
    project = tmp_path / "project"
    _installed("kiro", project)
    shutil.rmtree(project)
    project.mkdir()
    again = ("uninstall", "--harness", "kiro", "--project", str(project), "--yes")
    assert _run(*again).exit_code == 0

    result = _run(*again)

    assert result.exit_code == 0
    assert "kiro is not installed; nothing to remove." in result.output


def _uninstall(tool: str, project: Path):  # type: ignore[no-untyped-def]
    return _run("uninstall", "--harness", tool, "--project", str(project), "--yes")


def test_a_note_in_a_folder_made_again_stays(home: Path, tmp_path: Path) -> None:
    project = tmp_path / "project"
    _installed("kiro", project)
    shutil.rmtree(project)
    note = project / ".apothem" / "memory" / "MEMORY.md"
    note.parent.mkdir(parents=True)
    note.write_text("mine\n", encoding="utf-8")

    result = _uninstall("kiro", project)

    assert result.exit_code == 0, result.output
    assert note.read_text(encoding="utf-8") == "mine\n"
    assert "kept your entries in" in " ".join(result.output.split())


def test_an_uninstall_with_its_files_in_place_removes_the_stores(
    home: Path, tmp_path: Path
) -> None:
    project = tmp_path / "project"
    _installed("kiro", project)
    note = project / ".apothem" / "memory" / "MEMORY.md"
    note.write_text("mine\n", encoding="utf-8")

    assert _uninstall("kiro", project).exit_code == 0

    assert not note.parent.exists()


def _stores_in_home() -> None:
    result = _run("profile", "set", "workspace.scope", "user-home")
    assert result.exit_code == 0, result.output


def test_a_note_in_the_home_stays_after_its_project_was_deleted(
    home: Path, tmp_path: Path
) -> None:
    _stores_in_home()
    project = tmp_path / "project"
    _installed("gemini-cli", project)
    note = home / ".apothem" / "memory" / "mine.md"
    note.write_text("mine\n", encoding="utf-8")
    shutil.rmtree(project)
    (check,) = _missing(json.loads(_run("doctor", "--json").output))
    assert check["harness"] == "gemini-cli"

    result = _uninstall("gemini-cli", project)

    assert result.exit_code == 0, result.output
    assert note.read_text(encoding="utf-8") == "mine\n"
    assert not (home / ".apothem" / "contexts").exists()
    assert _missing(json.loads(_run("doctor", "--json").output)) == []


@pytest.mark.skipif(
    not hasattr(os, "geteuid") or os.geteuid() == 0,
    reason="needs a folder this account may not open",
)
def test_a_project_the_system_will_not_open_is_not_called_deleted(
    home: Path, tmp_path: Path
) -> None:
    project = tmp_path / "closed" / "project"
    project.parent.mkdir()
    _installed("kiro", project)
    project.parent.chmod(0)
    try:
        assert _run("doctor", "--json").exit_code == 0
        typo = _uninstall("kiro", tmp_path / "typo")
    finally:
        project.parent.chmod(0o755)
    assert "The project folder does not exist." in typo.output


@pytest.mark.parametrize("error", [PermissionError(13, "x"), OSError(5, "x")])
def test_a_folder_that_cannot_be_looked_at_is_not_missing(
    error: OSError, home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = tmp_path / "project"
    _installed("kiro", project)
    shutil.rmtree(project)
    entry = get_harness_entry("kiro")
    assert missing_projects(entry) == [project]
    stat = Path.stat

    def refuse(path: Path, **kwargs: bool) -> os.stat_result:
        if path == project:
            raise error
        return stat(path, **kwargs)

    monkeypatch.setattr(Path, "stat", refuse)

    assert missing_projects(entry) == []


@pytest.mark.skipif(os.name == "nt", reason="making a link needs a permission there")
def test_a_deleted_project_is_found_after_its_parent_became_a_link(
    home: Path, tmp_path: Path
) -> None:
    parent = tmp_path / "parent"
    parent.mkdir()
    project = parent / "project"
    _installed("kiro", project)
    parent.rename(tmp_path / "moved")
    parent.symlink_to(tmp_path / "moved")
    shutil.rmtree(tmp_path / "moved" / "project")

    result = _uninstall("kiro", project)

    assert result.exit_code == 0, result.output
    assert not install_ledger.installed_roots("kiro")


def test_a_damaged_record_is_not_reported_as_nothing_installed(
    home: Path, tmp_path: Path
) -> None:
    project = tmp_path / "project"
    _installed("kiro", project)
    install_ledger.ledger_path("kiro").write_text("not a record\n", encoding="utf-8")
    shutil.rmtree(project)
    project.mkdir()

    result = _uninstall("kiro", project)

    assert result.exit_code == 1
    assert "is not installed" not in result.output


def _missing(payload: dict[str, list[dict[str, str]]]) -> list[dict[str, str]]:
    return [c for c in payload["checks"] if c["code"] == "harness.project_missing"]


@pytest.mark.parametrize("tool", ["codebuddy", "windsurf"])
def test_doctor_names_an_install_whose_project_is_gone(
    tool: str, home: Path, tmp_path: Path
) -> None:
    project = tmp_path / "project"
    _installed(tool, project)
    assert _missing(json.loads(_run("doctor", "--json").output)) == []
    shutil.rmtree(project)

    result = _run("doctor", "--json")

    assert result.exit_code == 0, result.output
    (check,) = _missing(json.loads(result.output))
    assert check["status"] == "info"
    assert check["harness"] == tool
    assert str(project) in check["message"]
    assert f"apothem uninstall --harness {tool} --project" in check["fix"]

    done = _run("uninstall", "--harness", tool, "--project", str(project), "--yes")
    assert done.exit_code == 0, done.output
    assert _missing(json.loads(_run("doctor", "--json").output)) == []
