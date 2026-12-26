"""The private copy a tool installed per project gets of the instructions.

These tests run the CLI's own install, update, verify, rollback and uninstall in
an isolated home, for every tool whose vendor documents a personal file.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.harnesses._shared import user_instructions_copy
from apothem.lib.harness_instruction_files import (
    HOME_PATHS,
    INSTRUCTION_FILES,
    copies,
)
from apothem.lib.harness_registry import SUPPORTED_HARNESS_IDS, get_harness_entry
from apothem.lib.user_instructions import digest, digest_in

_WORDS = "Prefer the violet teapot."


@pytest.fixture(params=sorted(copies()))
def harness(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> str:
    entry = INSTRUCTION_FILES[str(request.param)]
    if entry.root_variable:
        monkeypatch.delenv(entry.root_variable, raising=False)
    entry.tool_folder().mkdir(parents=True, exist_ok=True)
    return str(request.param)


@pytest.fixture
def source() -> Path:
    folder = Path.home() / ".config" / "apothem"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "profile.yaml").write_text("identity:\n  name: Ada\n", encoding="utf-8")
    path = folder / "user-instructions.md"
    path.write_text(f"# Style\n{_WORDS}\n", encoding="utf-8")
    return path


@pytest.fixture
def project(tmp_path: Path) -> Path:
    folder = tmp_path / "project"
    folder.mkdir()
    return folder


def _file(harness: str) -> Path:
    return INSTRUCTION_FILES[harness].file()


def _record(harness: str) -> Path:
    return user_instructions_copy._record_path(get_harness_entry(harness).package_key)


def _run(command: str, harness: str, project: Path, *more: str) -> str:
    result = CliRunner().invoke(
        main, [command, "--harness", harness, "--project", str(project), *more]
    )
    assert result.exit_code == 0, result.output
    return result.output


def test_the_text_reaches_the_home_and_never_the_project(
    harness: str, source: Path, project: Path
) -> None:
    _run("install", harness, project, "--include-absent")
    entry = INSTRUCTION_FILES[harness]
    text = _file(harness).read_text(encoding="utf-8")
    assert text.startswith(entry.front_matter or "<!-- BEGIN APOTHEM")
    assert _WORDS in text
    assert digest_in(text) == digest(source.read_text(encoding="utf-8"))
    for path in project.rglob("*"):
        if path.is_file():
            assert _WORDS.encode() not in path.read_bytes(), path


def test_an_uninstall_takes_the_copy_and_its_folders_away(
    harness: str, source: Path, project: Path
) -> None:
    del source
    _run("install", harness, project, "--include-absent")
    _run("uninstall", harness, project, "--yes")
    assert not _file(harness).exists()
    assert not _record(harness).exists()
    assert INSTRUCTION_FILES[harness].tool_folder().is_dir() or harness == "windsurf"


def test_an_update_follows_the_users_file(
    harness: str, source: Path, project: Path
) -> None:
    _run("install", harness, project, "--include-absent")
    source.write_text("Now the green one.\n", encoding="utf-8")
    drifted = CliRunner().invoke(
        main,
        [
            *("verify", "--harness", harness, "--project", str(project)),
            *("--profile", str(source.with_name("profile.yaml"))),
        ],
    )
    assert drifted.exit_code != 0, drifted.output
    _run("update", harness, project)
    text = _file(harness).read_text(encoding="utf-8")
    assert "Now the green one." in text
    assert _WORDS not in text
    _run("verify", harness, project, "--profile", str(source.with_name("profile.yaml")))
    source.unlink()
    _run("update", harness, project)
    assert not _file(harness).exists()


def test_the_users_own_text_in_the_file_stays(
    harness: str, source: Path, project: Path
) -> None:
    del source
    path = _file(harness)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"My own line.\n")
    _run("install", harness, project, "--include-absent")
    written = path.read_bytes()
    assert b"My own line.\n" in written
    assert _WORDS.encode() in written
    path.write_bytes(written + b"\nAdded later.\n")
    _run("update", harness, project)
    assert b"Added later." in path.read_bytes()
    _run("uninstall", harness, project, "--yes")
    left = path.read_bytes()
    assert b"My own line." in left
    assert b"Added later." in left
    assert _WORDS.encode() not in left


def test_the_copy_stays_until_the_last_project_lets_go(
    harness: str, source: Path, project: Path, tmp_path: Path
) -> None:
    del source
    second = tmp_path / "second"
    second.mkdir()
    _run("install", harness, project, "--include-absent")
    _run("install", harness, second, "--include-absent")
    _run("uninstall", harness, project, "--yes")
    assert _file(harness).exists()
    _run("rollback", harness, second, "--yes")
    assert not _file(harness).exists()


def test_a_preview_writes_nothing(harness: str, source: Path, project: Path) -> None:
    del source
    output = _run(
        "install", harness, project, "--include-absent", "--dry-run", "--json"
    )
    assert not _file(harness).exists()
    assert not _record(harness).exists()
    assert _file(harness).name in output


def test_another_profile_without_instructions_leaves_the_copy(
    harness: str, source: Path, project: Path, tmp_path: Path
) -> None:
    del source
    _run("install", harness, project, "--include-absent")
    other = tmp_path / "other"
    other.mkdir()
    (other / "profile.yaml").write_text("identity:\n  name: Bo\n", encoding="utf-8")
    _run("update", harness, project, "--profile", str(other / "profile.yaml"))
    assert _WORDS in _file(harness).read_text(encoding="utf-8")


def test_a_tool_that_is_not_set_up_gets_no_folder(source: Path, project: Path) -> None:
    del source
    output = _run("install", "grok-build", project, "--include-absent")
    assert not (Path.home() / ".grok").exists()
    assert "no folder at" in output


def test_a_moved_tool_folder_moves_the_copy(
    source: Path, project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    del source
    first, second = tmp_path / "one", tmp_path / "two"
    for folder in (first, second):
        folder.mkdir()
    monkeypatch.setenv("KIMI_CODE_HOME", str(first))
    _run("install", "kimi-code", project, "--include-absent")
    assert _WORDS in (first / "AGENTS.md").read_text(encoding="utf-8")
    monkeypatch.setenv("KIMI_CODE_HOME", str(second))
    _run("update", "kimi-code", project)
    assert not (first / "AGENTS.md").exists()
    assert _WORDS in (second / "AGENTS.md").read_text(encoding="utf-8")


def test_a_file_that_is_not_text_is_left_alone(source: Path, project: Path) -> None:
    del source
    path = _file("zed")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"caf\xe9")
    output = _run("install", "zed", project, "--include-absent")
    assert path.read_bytes() == b"caf\xe9"
    assert str(path) in output.replace("\n", "")


def test_every_harness_that_reads_instructions_is_in_the_table() -> None:
    assert set(INSTRUCTION_FILES) == set(SUPPORTED_HARNESS_IDS) - {"glm"}
    for harness_id, entry in INSTRUCTION_FILES.items():
        scope = get_harness_entry(harness_id).scope
        assert (entry.carrier == "anchor") == (scope == "user"), harness_id


def test_the_guarded_paths_are_the_files_in_the_table(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for name in ("APPDATA", "COPILOT_HOME", "KIMI_CODE_HOME"):
        monkeypatch.delenv(name, raising=False)
    files = {
        "~/" + entry.file(windows=windows).relative_to(Path.home()).as_posix()
        for entry in copies().values()
        for windows in (False, True)
    }
    assert files == set(HOME_PATHS)
