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
from apothem.lib.harness_materializer import APOTHEM_BLOCK_END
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


def _verify(harness: str, project: Path) -> int:
    profile = Path.home() / ".config" / "apothem" / "profile.yaml"
    tool = ("--harness", harness, "--project", str(project))
    result = CliRunner().invoke(main, ["verify", *tool, "--profile", str(profile)])
    return result.exit_code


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


def test_the_line_ends_of_the_users_own_file_stay(
    harness: str, source: Path, project: Path
) -> None:
    del source
    path = _file(harness)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"One.\r\nTwo.\r\n")
    _run("install", harness, project, "--include-absent")
    written = path.read_bytes()
    assert _WORDS.encode() in written
    assert written.count(b"\n") == written.count(b"\r\n")
    assert _verify(harness, project) == 0
    _run("update", harness, project)
    assert path.read_bytes() == written
    _run("uninstall", harness, project, "--yes")
    assert path.read_bytes() == b"One.\r\nTwo.\r\n"


@pytest.mark.parametrize("how", ["emptied", "withheld", "off"])
def test_text_the_user_withdraws_leaves_the_tool(
    harness: str, source: Path, project: Path, how: str
) -> None:
    _run("install", harness, project, "--include-absent")
    profile = source.with_name("profile.yaml")
    if how == "emptied":
        source.write_text("\n", encoding="utf-8")
    else:
        value = "file: null" if how == "off" else "only_for: {Style: [codex]}"
        with profile.open("a", encoding="utf-8") as file:
            file.write(f"instructions:\n  {value}\n")
    assert _verify(harness, project) != 0
    _run("update", harness, project, "--dry-run")
    assert _file(harness).exists()
    _run("update", harness, project)
    assert not _file(harness).exists()
    assert not _record(harness).exists()
    assert _verify(harness, project) == 0


def test_a_copy_that_lost_its_end_line_is_not_written_twice(
    harness: str, source: Path, project: Path
) -> None:
    _run("install", harness, project, "--include-absent")
    path = _file(harness)
    broken = path.read_text(encoding="utf-8").replace(APOTHEM_BLOCK_END, "")
    path.write_text(broken, encoding="utf-8")
    source.write_text("New words.\n", encoding="utf-8")
    output = _run("update", harness, project)
    assert "marker lines" in " ".join(output.split())
    assert path.read_text(encoding="utf-8") == broken
    assert _verify(harness, project) != 0
    _run("uninstall", harness, project, "--yes")
    assert path.read_text(encoding="utf-8") == broken
    assert _record(harness).exists()


def test_an_edit_inside_the_block_is_reported_and_replaced(
    harness: str, source: Path, project: Path
) -> None:
    del source
    _run("install", harness, project, "--include-absent")
    path = _file(harness)
    written = path.read_text(encoding="utf-8")
    edited = written.replace(APOTHEM_BLOCK_END, f"Slipped in.\n{APOTHEM_BLOCK_END}")
    path.write_text(edited, encoding="utf-8")
    assert _verify(harness, project) != 0
    _run("update", harness, project)
    assert path.read_text(encoding="utf-8") == written


@pytest.mark.parametrize("where", ["in the project", "relative", "another project"])
def test_no_copy_is_written_where_it_could_be_committed(
    source: Path,
    project: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    where: str,
) -> None:
    del source
    before = tmp_path / "before"
    before.mkdir()
    monkeypatch.setenv("COPILOT_HOME", str(before))
    _run("install", "github-copilot", project, "--include-absent")
    old = before / "copilot-instructions.md"
    assert _WORDS in old.read_text(encoding="utf-8")
    other = tmp_path / "other"
    (other / ".copilot").mkdir(parents=True)
    (project / ".copilot").mkdir()
    monkeypatch.chdir(project)
    folder = {
        "in the project": project / ".copilot",
        "relative": Path(".copilot"),
        "another project": project / ".copilot",
    }[where]
    monkeypatch.setenv("COPILOT_HOME", str(folder))
    target = other if where == "another project" else project
    assert _verify("github-copilot", project) != 0
    output = _run("install", "github-copilot", target, "--include-absent")
    assert "gets no copy" in " ".join(output.split())
    assert not old.exists()
    for path in (*project.rglob("*"), *other.rglob("*")):
        assert not path.is_file() or _WORDS.encode() not in path.read_bytes(), path
    assert _verify("github-copilot", target) == 0


def test_a_file_two_tools_read_keeps_one_block(source: Path, project: Path) -> None:
    """Gemini CLI and Antigravity both read ~/.gemini/GEMINI.md."""
    shared = _file("gemini-cli")
    shared.parent.mkdir(parents=True, exist_ok=True)
    _run("install", "gemini-cli", project, "--include-absent")
    assert _WORDS in shared.read_text(encoding="utf-8")
    _run("install", "antigravity", project, "--include-absent")
    written = shared.read_text(encoding="utf-8")
    assert written.count(_WORDS) == written.count(APOTHEM_BLOCK_END) == 1
    output = _run("update", "gemini-cli", project)
    assert "another tool's Apothem install" in " ".join(output.split())
    assert shared.read_text(encoding="utf-8") == written
    assert _verify("gemini-cli", project) == _verify("antigravity", project) == 0
    source.write_text("New words.\n", encoding="utf-8")
    _run("uninstall", "gemini-cli", project, "--yes")
    assert shared.read_text(encoding="utf-8") == written


#: A tool per way of carrying the text, native config and profile document.
_CANARY_TOOLS = ("claude-code", "codex", "hermes", "opencode", "kimi-code", "zed")


@pytest.mark.parametrize("harness_id", _CANARY_TOOLS)
def test_no_command_prints_the_text(
    harness_id: str, source: Path, project: Path
) -> None:
    INSTRUCTION_FILES[harness_id].tool_folder().mkdir(parents=True, exist_ok=True)
    tool = ("--harness", harness_id, "--project", str(project))
    profile = ("--profile", str(source.with_name("profile.yaml")))
    lifecycle = [
        ("install", *tool, "--include-absent", "--dry-run"),
        ("install", *tool, "--include-absent"),
        ("update", *tool, "--dry-run"),
        ("diff", *tool),
        ("update", *tool),
        ("verify", *tool, *profile),
        ("status",),
        ("doctor",),
        ("backups", "prune", "--dry-run"),
        ("harnesses", "list"),
        ("profile", "show"),
        ("profile", "instructions"),
        ("rollback", *tool, "--yes"),
        ("install", *tool, "--include-absent"),
        ("uninstall", *tool, "--yes"),
    ]
    for form in ((), ("--json",)):
        for number, args in enumerate(lifecycle):
            source.write_text(f"# Style\n{_WORDS}\nVersion {number}.\n")
            result = CliRunner().invoke(main, [*args, *form])
            assert result.exit_code != 64, (args, result.output)
            assert "violet" not in result.output, (args, form)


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


def test_an_unclear_copy_in_the_earlier_folder_is_not_forgotten(
    source: Path, project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    del source
    first, second = tmp_path / "one", tmp_path / "two"
    for folder in (first, second):
        folder.mkdir()
    monkeypatch.setenv("KIMI_CODE_HOME", str(first))
    _run("install", "kimi-code", project, "--include-absent")
    copy = first / "AGENTS.md"
    whole = copy.read_text(encoding="utf-8")
    copy.write_text(whole.replace(APOTHEM_BLOCK_END, ""), encoding="utf-8")
    monkeypatch.setenv("KIMI_CODE_HOME", str(second))
    output = _run("update", "kimi-code", project)
    assert "marker lines" in " ".join(output.split())
    assert str(first) in _record("kimi-code").read_text(encoding="utf-8")
    copy.write_text(whole, encoding="utf-8")
    _run("update", "kimi-code", project)
    assert not copy.exists()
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
