"""A rollback puts back a removed folder around whatever is there now.

A pass lists what it removed, with a backup, in its install record. Since then
the user may have put a file, a link or a folder at the path. A rollback restores
only what is missing, replaces nothing, and says what it left alone; see
:mod:`apothem.harnesses._shared.install_driver_removed`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver_types import RESTORE_REMOVED
from apothem.lib import install_ledger
from apothem.lib.install_ledger import LedgerRecord, LedgerTarget

_STAMP = "20261001T000000Z"

#: What can stand at the path of a removed folder: the kind, and the words the
#: message uses for it.
_IN_THE_WAY = [
    ("file", "a file"),
    ("symlink", "a link"),
    # A junction is not is_symlink(), but it is a link all the same.
    *([("junction", "a link")] if sys.platform == "win32" else []),
]


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return an empty home folder."""
    folder = tmp_path / "home"
    folder.mkdir()
    monkeypatch.setenv("HOME", str(folder))
    monkeypatch.setenv("USERPROFILE", str(folder))
    return folder


@pytest.fixture
def backups(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return the folder that holds the backup sets."""
    folder = tmp_path / "backups"
    monkeypatch.setattr(install_driver, "BACKUP_ROOT", folder)
    return folder


def _removed_skill(
    home: Path, backups: Path, *, left: dict[str, str] | None = None
) -> LedgerRecord:
    """Record an install that removed ``~/.claude/skills/old``, which held two files.

    Args:
        home: The home folder.
        backups: The folder that holds the backup sets.
        left: The digests of the files the pass left in the folder, when it left it
            there.

    Returns:
        The record.
    """
    copy = backups / _STAMP / "claude_code" / ".claude" / "skills" / "old"
    copy.mkdir(parents=True)
    (copy / "SKILL.md").write_text("the skill\n", "utf-8")
    (copy / "notes.md").write_text("the notes\n", "utf-8")
    record = LedgerRecord.create(
        harness="claude_code",
        root=home / ".claude",
        kind="install",
        removed=(
            LedgerTarget(
                str(_skill(home)),
                "native_skills",
                "apothem-owned",
                backup_ref=str(copy),
                files=left,
                outcome="updated",
            ),
        ),
    )
    install_ledger.append_record(record)
    return record


def _skill(home: Path) -> Path:
    return home / ".claude" / "skills" / "old"


def _rollback(record: LedgerRecord, home: Path) -> list:  # type: ignore[type-arg]
    return install_driver.rollback_install(
        record, harness_name="claude_code", harness_root=home / ".claude"
    )


def _put_in_the_way(kind: str, home: Path) -> None:
    """Put a file or a link of the user's at the path of the removed folder."""
    skill = _skill(home)
    skill.parent.mkdir(parents=True, exist_ok=True)
    if kind == "file":
        skill.write_text("now a file\n", "utf-8")
        return
    elsewhere = home / "my-skill"
    elsewhere.mkdir()
    if kind == "junction":
        import _winapi

        _winapi.CreateJunction(str(elsewhere), str(skill))
        return
    try:
        skill.symlink_to(elsewhere, target_is_directory=True)
    except OSError as exc:  # pragma: no cover - Windows without symlink rights
        pytest.skip(f"symlinks unavailable: {exc}")


def test_a_folder_that_is_gone_comes_back(home: Path, backups: Path) -> None:
    record = _removed_skill(home, backups)

    results = _rollback(record, home)

    skill = _skill(home)
    assert (skill / "SKILL.md").read_text("utf-8") == "the skill\n"
    assert (skill / "notes.md").read_text("utf-8") == "the notes\n"
    [row] = [r for r in results if r.operation == RESTORE_REMOVED]
    assert row.backup_path is not None


def test_a_file_that_is_there_now_is_not_replaced(home: Path, backups: Path) -> None:
    record = _removed_skill(home, backups, left={})
    skill = _skill(home)
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("my newer skill\n", "utf-8")
    (skill / "added-later.md").write_text("added later\n", "utf-8")

    _rollback(record, home)

    assert (skill / "SKILL.md").read_text("utf-8") == "my newer skill\n"
    assert (skill / "added-later.md").read_text("utf-8") == "added later\n"
    assert (skill / "notes.md").read_text("utf-8") == "the notes\n"


@pytest.mark.parametrize(("kind", "words"), _IN_THE_WAY)
def test_what_stands_in_the_way_is_left_in_place(
    kind: str, words: str, home: Path, backups: Path
) -> None:
    record = _removed_skill(home, backups)
    _put_in_the_way(kind, home)

    results = _rollback(record, home)

    if kind == "file":
        assert _skill(home).read_text("utf-8") == "now a file\n"
    else:
        assert not list((home / "my-skill").iterdir())
    [row] = [r for r in results if r.operation == "restore_backup"]
    assert row.outcome == "skipped"
    assert row.backup_path is not None
    assert f"is now {words}" in row.message


@pytest.mark.parametrize(("kind", "words"), _IN_THE_WAY)
def test_a_path_left_in_place_is_a_plain_warning(
    kind: str, words: str, home: Path, backups: Path
) -> None:
    # Nothing failed, so the rollback says so in words and in JSON, and exits 0.
    _removed_skill(home, backups)
    _put_in_the_way(kind, home)

    outcome = CliRunner().invoke(
        main, ["rollback", "--harness", "claude-code", "--yes", "--json"]
    )

    assert outcome.exit_code == 0, outcome.output
    payload = json.loads(outcome.output)
    assert payload["status"] == "success"
    [warning] = payload["warnings"]
    assert warning["outcome"] == "advisory"
    assert warning["operation"] == "rollback"
    assert warning["path"] == str(_skill(home))
    assert "nothing was restored there" in warning["message"]
    assert _STAMP in warning["message"]


@pytest.mark.parametrize(("kind", "words"), _IN_THE_WAY)
def test_a_path_left_in_place_warns_in_plain_output(
    kind: str, words: str, home: Path, backups: Path
) -> None:
    _removed_skill(home, backups)
    _put_in_the_way(kind, home)

    outcome = CliRunner().invoke(
        main, ["rollback", "--harness", "claude-code", "--yes", "--no-color"]
    )

    assert outcome.exit_code == 0, outcome.output
    assert "Warning:" in outcome.output
    assert "nothing was restored there" in " ".join(outcome.output.split())


def _with_a_blocked_file(home: Path, backups: Path) -> LedgerRecord:
    """Record a removal whose backup has a folder where a file now stands."""
    record = _removed_skill(home, backups, left={})
    nested = Path(str((record.removed or ())[0].backup_ref)) / "sub" / "deep.md"
    nested.parent.mkdir()
    nested.write_text("nested\n", "utf-8")
    skill = _skill(home)
    skill.mkdir(parents=True)
    (skill / "sub").write_text("a file now\n", "utf-8")
    return record


def test_a_rollback_fails_and_lists_a_file_it_cannot_write(
    home: Path, backups: Path
) -> None:
    record = _with_a_blocked_file(home, backups)

    results = _rollback(record, home)

    skill = _skill(home)
    rows = [r for r in results if r.operation == "restore_backup"]
    [row] = [r for r in rows if r.outcome == "error"]
    assert str(skill / "sub" / "deep.md") in row.message
    assert row.backup_path is not None
    assert {Path(r.path).name for r in rows if r.outcome == "created"} == {
        "SKILL.md",
        "notes.md",
    }
    assert (skill / "SKILL.md").read_text("utf-8") == "the skill\n"
    assert (skill / "sub").read_text("utf-8") == "a file now\n"


def test_a_partly_failed_restore_is_a_partial_rollback(
    home: Path, backups: Path
) -> None:
    # Exit 2 (partial), not 1 ("nothing was rolled back"), naming what it wrote.
    _with_a_blocked_file(home, backups)

    outcome = CliRunner().invoke(
        main, ["rollback", "--harness", "claude-code", "--yes", "--json"]
    )

    assert outcome.exit_code == 2, outcome.output
    payload = json.loads(outcome.output)
    written = {Path(path).name for path in payload["files_written"]}
    assert {"SKILL.md", "notes.md"} <= written
    assert "deep.md" not in written


def test_a_backup_file_that_cannot_be_read_is_listed(
    home: Path, backups: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    record = _removed_skill(home, backups, left={})
    skill = _skill(home)
    skill.mkdir(parents=True)
    unreadable = Path(str((record.removed or ())[0].backup_ref)) / "notes.md"
    real_read = Path.read_bytes

    def read_bytes(self: Path) -> bytes:
        if self == unreadable:
            raise PermissionError(13, "denied", str(self))
        return real_read(self)

    monkeypatch.setattr(Path, "read_bytes", read_bytes)

    results = _rollback(record, home)

    [row] = [r for r in results if r.outcome == "error"]
    assert str(skill / "notes.md") in row.message
    assert (skill / "SKILL.md").read_text("utf-8") == "the skill\n"
    assert not (skill / "notes.md").exists()


def test_a_file_backup_never_lands_on_a_folder(home: Path, backups: Path) -> None:
    copy = backups / _STAMP / "hermes" / ".hermes" / "agents" / "old.md"
    copy.parent.mkdir(parents=True)
    copy.write_text("the agent\n", "utf-8")
    target = home / ".hermes" / "agents" / "old.md"
    target.mkdir(parents=True)
    record = LedgerRecord.create(
        harness="hermes",
        root=home / ".hermes",
        kind="install",
        removed=(
            LedgerTarget(
                str(target),
                "markdown_agents",
                "apothem-owned",
                backup_ref=str(copy),
                outcome="updated",
            ),
        ),
    )
    install_ledger.append_record(record)

    results = install_driver.rollback_install(
        record, harness_name="hermes", harness_root=home / ".hermes"
    )

    [row] = [r for r in results if r.operation == "restore_backup"]
    assert row.outcome == "skipped"
    assert "is now a folder" in row.message
    assert target.is_dir()
