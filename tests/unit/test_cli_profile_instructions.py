"""``apothem profile instructions``: save the text, then show who has it."""

from __future__ import annotations

import importlib
import json
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner

from apothem.cli import main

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
    assert _report()["tools"] == []


def test_saved_text_reaches_a_tool_with_the_next_update(folder: Path) -> None:
    _run("install", "--harness", "codex", "--include-absent")
    output = _run("profile", "instructions", "--from", "-", text=f"# Style\n{_LONG}")
    assert (folder / "user-instructions.md").read_text() == f"# Style\n{_LONG}\n"
    assert "Need an update: Codex" in output
    assert "apothem update" in output
    _run("update", "--harness", "codex")
    states = _states()
    assert states["codex"] == "current"
    assert states["zed"] == "not-installed"


def test_a_section_for_other_tools_only_is_reported(folder: Path) -> None:
    (folder / "user-instructions.md").write_text(f"# Style\n{_LONG}\n")
    with (folder / "profile.yaml").open("a") as profile:
        profile.write("instructions:\n  only_for:\n    Style: [zed]\n    Gone: [zed]\n")
    _run("install", "--harness", "codex", "--include-absent")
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
