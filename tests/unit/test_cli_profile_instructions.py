"""``apothem profile instructions``: save the text, then show who has it."""

from __future__ import annotations

import importlib
import json
import shlex
import shutil
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.lib import install_ledger
from apothem.lib.harness_instruction_files import INSTRUCTION_FILES
from apothem.lib.harness_materializer import APOTHEM_BLOCK_END, remove_managed_block
from apothem.lib.user_instructions import CUT_MARK, HEADING, size

_LONG = "Write in plain and complete sentences, and always lead with the answer."


@pytest.fixture
def folder() -> Path:
    path = Path.home() / ".config" / "apothem"
    path.mkdir(parents=True, exist_ok=True)
    (path / "profile.yaml").write_text("identity:\n  name: Ada\n", encoding="utf-8")
    return path


def _run(*args: str, code: int = 0, text: str | None = None) -> str:
    result = CliRunner().invoke(main, list(args), input=text)
    assert result.exit_code == code, result.output
    return result.output


def _report() -> dict[str, Any]:
    return dict(json.loads(_run("profile", "instructions", "--json")))


def _states() -> dict[str, str]:
    return {tool["harness"]: tool["state"] for tool in _report()["tools"]}


def test_with_no_text_it_says_how_to_save_one(folder: Path) -> None:
    del folder
    assert "--from FILE" in _run("profile", "instructions")
    assert set(_states().values()) == {"not-installed"}


def test_saved_text_reaches_a_tool_with_the_next_update(folder: Path) -> None:
    _run("install", "--harness", "codex", "--include-absent")
    output = _run("profile", "instructions", "--from", "-", text=f"# Style\n{_LONG}")
    assert (folder / "user-instructions.md").read_text() == f"# Style\n{_LONG}\n"
    assert "Need an update: Codex" in output
    assert "apothem update --harness codex" in output
    _run("update", "--harness", "codex")
    states = _states()
    assert states["codex"] == "current"
    assert states["zed"] == "not-installed"


@pytest.mark.parametrize("own_profile", [False, True])
def test_the_commands_it_names_bring_every_tool_up_to_date(
    folder: Path, tmp_path: Path, own_profile: bool
) -> None:
    profile = folder / "profile.yaml"
    if own_profile:
        profile = tmp_path / "other" / "profile.yaml"
        profile.parent.mkdir()
        profile.write_text("identity:\n  name: Bo\n", encoding="utf-8")
    extra = ("--profile", str(profile)) if own_profile else ()
    INSTRUCTION_FILES["zed"].tool_folder().mkdir(parents=True, exist_ok=True)
    projects = [tmp_path / "one", tmp_path / "the second"]
    for project in projects:
        project.mkdir()
        for harness in ("codex", "zed", "muse-code"):
            args = ("--harness", harness, "--project", str(project), *extra)
            _run("install", *args, "--include-absent")
    _run("profile", "instructions", "--from", "-", *extra, text=f"# Style\n{_LONG}")
    report = json.loads(_run("profile", "instructions", "--json", *extra))
    tools = {tool["harness"]: tool for tool in report["tools"]}
    assert {tools[name]["state"] for name in ("codex", "zed", "muse-code")} == {"old"}
    commands = [command for tool in report["tools"] for command in tool["update"]]
    assert len(commands) == 5  # once for Codex, twice for each tool in a project
    for command in commands:
        _run(*shlex.split(command)[1:])
    report = json.loads(_run("profile", "instructions", "--json", *extra))
    tools = {tool["harness"]: tool for tool in report["tools"]}
    states = [tools[name]["state"] for name in ("codex", "zed", "muse-code")]
    assert states == ["current", "current", "pointer"]
    assert not any(tool["update"] for tool in report["tools"])


def test_each_project_without_the_line_is_named(folder: Path, tmp_path: Path) -> None:
    (folder / "user-instructions.md").write_text(f"# Style\n{_LONG}\n")
    INSTRUCTION_FILES["zed"].tool_folder().mkdir(parents=True, exist_ok=True)
    first, second = tmp_path / "one", tmp_path / "two"
    for project in (first, second):
        project.mkdir()
        args = ("--harness", "zed", "--project", str(project))
        _run("install", *args, "--include-absent")
    assert _states()["zed"] == "current"
    rules = first / ".rules"
    rules.write_text(rules.read_text().replace(HEADING, "Another heading"))
    row = next(tool for tool in _report()["tools"] if tool["harness"] == "zed")
    assert (row["state"], len(row["update"])) == ("old", 1)
    assert str(first) in row["update"][0]


def test_text_that_ends_in_a_space_is_current_after_an_update(folder: Path) -> None:
    del folder
    _run("install", "--harness", "codex", "--include-absent")
    for end in (" ", "\u00a0"):
        _run("profile", "instructions", "--from", "-", text=f"{_LONG}\nEnd.{end}")
        assert _states()["codex"] == "old"
        _run("update", "--harness", "codex")
        assert _states()["codex"] == "current"


def test_text_added_below_the_users_is_reported(folder: Path) -> None:
    (folder / "user-instructions.md").write_text(f"# Style\n{_LONG}\n")
    for harness in ("codex", "claude-code", "hermes"):
        _run("install", "--harness", harness, "--include-absent")
        anchor = INSTRUCTION_FILES[harness].file()
        whole = anchor.read_text()
        assert _states()[harness] == "current"
        below = "## Apothem support files" if harness != "codex" else APOTHEM_BLOCK_END
        assert whole.count(below) == 1
        anchor.write_text(whole.replace(below, f"Slipped in.\n{below}"))
        assert _states()[harness] == "old"
        _run("update", "--harness", harness)
        assert anchor.read_text() == whole


def test_a_copy_without_an_install_is_reported_with_the_command_that_removes_it(
    folder: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (folder / "user-instructions.md").write_text(f"# Style\n{_LONG}\n")
    copy = INSTRUCTION_FILES["zed"].file()
    copy.parent.mkdir(parents=True, exist_ok=True)
    project = tmp_path / "project"
    project.mkdir()
    _run("install", "--harness", "zed", "--project", str(project), "--include-absent")
    shutil.rmtree(project)
    monkeypatch.chdir(tmp_path)
    row = next(tool for tool in _report()["tools"] if tool["harness"] == "zed")
    assert (row["state"], row["files"]) == ("leftover", [str(copy)])
    _run(*shlex.split(row["update"][0])[1:], "--yes")
    assert not copy.exists()
    assert _states()["zed"] == "not-installed"


def test_a_damaged_install_record_is_named_and_the_copy_stays(
    folder: Path, tmp_path: Path
) -> None:
    (folder / "user-instructions.md").write_text(f"# Style\n{_LONG}\n")
    copy = INSTRUCTION_FILES["zed"].file()
    copy.parent.mkdir(parents=True, exist_ok=True)
    args = ("--harness", "zed", "--project", str(tmp_path))
    _run("install", *args, "--include-absent")
    ledger = install_ledger.ledger_path("zed")
    ledger.write_text("{bad\n" + ledger.read_text())
    report = _report()
    row = next(tool for tool in report["tools"] if tool["harness"] == "zed")
    assert (row["state"], row["update"]) == ("not-installed", [])
    [note] = report["warnings"]
    assert "whether Zed has your text" in note
    assert "ledger.jsonl" in note
    _run("uninstall", *args, "--yes", code=1)
    assert _LONG in copy.read_text()


def test_openclaw_without_a_workspace_loads_none_of_it(
    folder: Path, tmp_path: Path
) -> None:
    (folder / "user-instructions.md").write_text(f"# Style\n{_LONG}\n")
    args = ("--harness", "open-claw", "--project", str(tmp_path))
    _run("install", *args, "--include-absent")
    assert _states()["open-claw"] == "unread"
    (Path.home() / ".openclaw" / "workspace").mkdir(parents=True)
    _run("update", *args)
    assert _states()["open-claw"] == "current"


def test_a_moved_tool_folder_is_named_with_its_command(
    folder: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    moved = tmp_path / "codex"
    moved.mkdir()
    monkeypatch.setenv("CODEX_HOME", str(moved))
    _run("install", "--harness", "codex", "--include-absent")
    (folder / "user-instructions.md").write_text(f"# Style\n{_LONG}\n")
    monkeypatch.delenv("CODEX_HOME")
    row = next(tool for tool in _report()["tools"] if tool["harness"] == "codex")
    said = ["apothem update --harness codex", f"with CODEX_HOME set to {moved}"]
    assert row["update"] == [" ".join(said)]


def test_instructions_that_are_off_are_said_to_be_off(folder: Path) -> None:
    (folder / "user-instructions.md").write_text(f"# Style\n{_LONG}\n")
    _run("profile", "set", "instructions.file", "null")
    output = " ".join(_run("profile", "instructions").split())
    assert "are off" in output
    assert "profile set instructions.file user-instructions.md" in output
    assert "--from FILE" not in output


def test_text_the_user_withdrew_is_reported_until_it_is_gone(folder: Path) -> None:
    source = folder / "user-instructions.md"
    source.write_text(f"# Style\n{_LONG}\n")
    _run("install", "--harness", "codex", "--include-absent")
    for text, extra in (("\n", ""), (None, "  only_for: {Style: [zed]}\n")):
        if text is not None:
            source.write_text(text)
        else:
            source.write_text(f"# Style\n{_LONG}\n")
            _run("update", "--harness", "codex")
            with (folder / "profile.yaml").open("a") as profile:
                profile.write(f"instructions:\n{extra}")
        assert _states()["codex"] == "old"
        assert "apothem update --harness codex" in _run("profile", "instructions")
        _run("update", "--harness", "codex")
        assert _LONG not in (Path.home() / ".codex" / "AGENTS.md").read_text()
        assert _states()["codex"] == "none"


def test_an_edit_inside_the_block_makes_the_copy_old(folder: Path) -> None:
    (folder / "user-instructions.md").write_text(f"# Style\n{_LONG}\n")
    _run("install", "--harness", "codex", "--include-absent")
    anchor = Path.home() / ".codex" / "AGENTS.md"
    anchor.write_text(anchor.read_text().replace(_LONG, "Something else."))
    assert _states()["codex"] == "old"


@pytest.mark.parametrize(
    "harness", [name for name, entry in INSTRUCTION_FILES.items() if entry.limit]
)
@pytest.mark.parametrize("line_end", ["\n", "\r\n"])
def test_the_users_own_text_counts_toward_the_size_limit(
    folder: Path, tmp_path: Path, harness: str, line_end: str
) -> None:
    entry = INSTRUCTION_FILES[harness]
    long_text = "\n\n".join(f"# Part {n}\n\n{_LONG} é" for n in range(1_000))
    (folder / "user-instructions.md").write_text(long_text, encoding="utf-8")
    path = entry.file()
    path.parent.mkdir(parents=True, exist_ok=True)
    own = "My own line, é.\n" * 400
    path.write_text(own, encoding="utf-8", newline=line_end)
    args = ("--harness", harness, "--project", str(tmp_path))
    _run("install", *args, "--include-absent")
    written = path.read_text(encoding="utf-8")
    assert own in written
    whole = path.read_bytes().decode("utf-8")
    assert ("\r\n" in whole) == (line_end == "\r\n")
    assert size(whole, entry.unit) <= (entry.limit or 0)
    assert size(written, entry.unit) > (entry.limit or 0) / 2
    assert written.index(CUT_MARK) < written.index("Part 0")
    profile = str(folder / "profile.yaml")
    assert _run("verify", *args, "--profile", profile)
    before = remove_managed_block(written)
    _run("update", *args)
    assert path.read_text(encoding="utf-8") == written
    assert remove_managed_block(path.read_text(encoding="utf-8")) == before


def test_a_section_for_other_tools_only_is_reported(folder: Path) -> None:
    (folder / "user-instructions.md").write_text(f"# Style\n{_LONG}\n")
    with (folder / "profile.yaml").open("a") as profile:
        profile.write("instructions:\n  only_for:\n    Style: [zed]\n    Gone: [zed]\n")
    installed = _run("install", "--harness", "codex", "--include-absent", "--json")
    notes = [item["message"] for item in json.loads(installed)["warnings"]]
    assert ["Gone" in note for note in notes if "only_for" in note] == [True]
    report = _report()
    assert _states()["codex"] == "none"
    assert ["Gone" in note for note in report["warnings"]] == [True]
    assert _run("verify", "--harness", "codex")


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        (b"  \n", "empty"),
        (b"caf\xe9", "UTF-8"),
        (b"<!-- BEGIN APOTHEM MANAGED BLOCK -->\nx", "marker"),
    ],
)
def test_text_that_cannot_be_used_is_not_saved(
    folder: Path, tmp_path: Path, text: bytes, reason: str
) -> None:
    source = tmp_path / "source.md"
    source.write_bytes(text)
    output = _run("profile", "instructions", "--from", str(source), code=1)
    assert reason in output
    assert not (folder / "user-instructions.md").exists()


@pytest.mark.parametrize(
    "profile", [b"identity: [", b"- a\n- b\n", b"identity:\n  name: \xff\n", None]
)
def test_nothing_is_saved_beside_a_profile_that_cannot_be_used(
    folder: Path, profile: bytes | None
) -> None:
    path = folder / "profile.yaml"
    path.unlink()
    if profile is not None:
        path.write_bytes(profile)
    args = ("profile", "instructions", "--from", "-", "--json")
    error = json.loads(_run(*args, code=1, text=_LONG))["error"]
    assert error["code"].startswith("profile.")
    assert not (folder / "user-instructions.md").exists()


def test_the_first_text_may_go_to_a_file_the_profile_names(folder: Path) -> None:
    with (folder / "profile.yaml").open("a") as profile:
        profile.write("instructions:\n  file: ~/notes/me.md\n")
    _run("profile", "instructions", "--from", "-", text=_LONG)
    assert (Path.home() / "notes" / "me.md").read_text() == f"{_LONG}\n"


def test_a_failed_save_speaks_of_the_instructions_file(folder: Path) -> None:
    (folder / "user-instructions.md").mkdir()
    args = ("profile", "instructions", "--from", "-", "--json")
    error = json.loads(_run(*args, code=1, text=_LONG))["error"]
    assert error["code"] == "instructions.not_saved"
    assert "user-instructions.md" in error["fix"]
    assert "--profile" not in error["fix"]


def test_a_token_in_the_text_is_pointed_out(folder: Path) -> None:
    del folder
    token = "ghp_" + "a1B2" * 9
    output = _run("profile", "instructions", "--from", "-", text=f"Use {token}.")
    assert "access token" in output
    assert token not in output


def test_the_profile_document_leaves_the_text_out(folder: Path) -> None:
    (folder / "user-instructions.md").write_text(_LONG)
    shown = json.loads(_run("profile", "show", "--json"))
    assert shown["instructions"] == {"file": "user-instructions.md", "only_for": {}}


def test_an_older_pasted_copy_is_pointed_out(folder: Path) -> None:
    (folder / "user-instructions.md").write_text(f"# Style\n\n{_LONG}\n")
    claude = Path.home() / ".claude" / "CLAUDE.md"
    claude.parent.mkdir(parents=True, exist_ok=True)
    claude.write_text(f"# Mine\n\n{_LONG}\n")
    args = ("install", "--harness", "claude-code", "--include-absent", "--json")
    warnings = json.loads(_run(*args))["warnings"]
    notes = [item for item in warnings if item["operation"] == "repeated_instructions"]
    assert len(notes) == 1
    assert claude.read_text().startswith(f"# Mine\n\n{_LONG}\n")


def test_a_text_that_cannot_be_written_back_names_its_copy(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (folder / "user-instructions.md").write_text(f"{_LONG}\n")
    phase = importlib.import_module("apothem.cli._clean_slate_phase")
    write = phase.write_bytes_atomically

    def full_disk(path: Path, content: bytes) -> None:
        if path == folder / "user-instructions.md":
            raise OSError("disk full")
        write(path, content)

    monkeypatch.setattr(phase, "write_bytes_atomically", full_disk)
    args = ("install", "--harness", "codex", "--include-absent", "--clean", "--yes")
    error = json.loads(_run(*args, "--json", code=1))["error"]
    assert error["code"] == "clean_slate.instructions_restore_failed"
    assert error["reason"] == "disk full"
    copy = Path(error["fix"].split('"')[1])
    assert copy.read_text() == f"{_LONG}\n"
    assert (folder / "profile.yaml").is_file()


def test_a_clean_slate_keeps_the_text(folder: Path) -> None:
    source = folder / "user-instructions.md"
    source.write_text(f"{_LONG}\n")
    args = ("install", "--harness", "codex", "--include-absent", "--clean", "--yes")
    _run(*args)
    assert source.read_text() == f"{_LONG}\n"
    assert _LONG in (Path.home() / ".codex" / "AGENTS.md").read_text()


def test_a_clean_slate_keeps_text_the_profile_turned_off(folder: Path) -> None:
    source = folder / "user-instructions.md"
    source.write_text(f"{_LONG}\n")
    with (folder / "profile.yaml").open("a") as profile:
        profile.write("instructions:\n  file: null\n")
    args = ("install", "--harness", "codex", "--include-absent", "--clean", "--yes")
    _run(*args)
    assert source.read_text() == f"{_LONG}\n"
    assert _LONG not in (Path.home() / ".codex" / "AGENTS.md").read_text()


def test_a_clean_slate_keeps_a_linked_file_a_link(folder: Path) -> None:
    real = Path.home() / "dotfiles" / "me.md"
    real.parent.mkdir(exist_ok=True)
    real.write_text(f"{_LONG}\n")
    source = folder / "user-instructions.md"
    source.symlink_to(real)
    args = ("install", "--harness", "codex", "--include-absent", "--clean", "--yes")
    _run(*args)
    assert source.is_symlink()
    assert source.read_text() == real.read_text() == f"{_LONG}\n"
