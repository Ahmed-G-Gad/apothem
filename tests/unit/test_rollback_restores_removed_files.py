"""A rollback puts back what the update it reverses removed.

An update takes out what an earlier release wrote and this one does not. The
install record lists each such path under ``removed`` with its backup, apart
from ``targets`` (what is installed), and ``rollback_install`` restores it. A
record from release 2.0.0 or earlier has no ``removed`` list, so the paths are
worked out from the install before it and the backup set of the pass.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import shutil
import time
from pathlib import Path

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.harnesses._shared import install_driver, install_driver_retire
from apothem.harnesses._shared.install_driver_retention import apply_retention
from apothem.harnesses._shared.install_driver_reversal import (
    LEFT_IN_PLACE,
    rollback_install,
)
from apothem.lib import install_ledger
from apothem.lib.install_ledger import LedgerRecord, LedgerTarget

_HARNESS = "codex"
_SKILL = "retired-skill"
_AGENT = "retired-agent"
_RULE = "retired-rule.md"


@pytest.fixture
def earlier_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return an earlier release's source: it ships a skill, agent and rule more.

    The list of retired names has the three, as the current release's would.
    """
    monkeypatch.setattr(install_driver, "BACKUP_ROOT", tmp_path / "backups")
    source = tmp_path / "earlier" / "apothem"
    shutil.copytree(
        install_driver.APOTHEM_SRC,
        source,
        ignore=shutil.ignore_patterns("__pycache__", "_vendor"),
    )
    skill = source / "skills" / _SKILL
    (skill / "scripts").mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        f"---\nname: {_SKILL}\ndescription: Old skill.\n---\nold\n", encoding="utf-8"
    )
    (skill / "scripts" / "run.sh").write_text("#!/bin/sh\n", encoding="utf-8")
    (source / "agents" / f"{_AGENT}.md").write_text(
        f"---\nname: {_AGENT}\ndescription: Old agent.\n---\nold\n", encoding="utf-8"
    )
    (source / "rules" / _RULE).write_text(
        "---\ndescription: Old rule.\n---\nold\n", encoding="utf-8"
    )
    retired = {
        "skills": (_SKILL,),
        "agents": (f"{_AGENT}.md",),
        "rules": (_RULE,),
    }
    monkeypatch.setattr(install_driver_retire, "load_retired_names", lambda: retired)
    return source


@pytest.fixture
def root(earlier_source: Path) -> Path:
    """Return a Codex root an earlier release installed, one update from now."""
    base = Path.home() / ".codex"
    _install(base, source=earlier_source)
    return base


@install_driver.backup_session()
def _install(
    base: Path,
    harness: str = _HARNESS,
    *,
    project: bool = False,
    source: Path | None = None,
) -> None:
    """Install *harness* at *base*, from the *source* tree when one is given."""
    where = "project_root" if project else "harness_root"
    with pytest.MonkeyPatch.context() as patch:
        if source is not None:
            patch.setattr(install_driver, "APOTHEM_SRC", source)
        run = install_driver.run_install(harness, **{where: base})
        install_driver.finalize_install(run, root=base)


def _removed_paths(base: Path) -> tuple[Path, Path, Path]:
    """Return the skill, the agent and the rule that the update removes."""
    home = Path.home()
    return (
        home / ".agents" / "skills" / _SKILL,
        base / "agents" / f"{_AGENT}.toml",
        home / ".config" / "apothem" / "rules" / _RULE,
    )


def _snapshot() -> dict[str, str]:
    """Map each file the install writes in the home to its SHA-256."""
    home = Path.home()
    return {
        path.relative_to(home).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in home.rglob("*")
        if path.is_file() and ".apothem/state" not in path.as_posix()
    }


def _current(base: Path) -> LedgerRecord:
    record = install_ledger.current_install_record(_HARNESS, root=base)
    assert record is not None
    return record


def _forget_removed(harness: str = _HARNESS) -> None:
    """Rewrite the ledger as release 2.0.0 wrote it: no ``removed`` list."""
    path = install_ledger.ledger_path(harness)
    lines = [json.loads(line) for line in path.read_text("utf-8").splitlines()]
    for line in lines:
        line.pop("removed", None)
    path.write_text(
        "".join(json.dumps(line, sort_keys=True) + "\n" for line in lines), "utf-8"
    )


@pytest.mark.parametrize("recorded", [True, False], ids=["recorded", "from-2.0.0"])
def test_a_rollback_restores_what_the_update_removed(
    root: Path, recorded: bool
) -> None:
    before = _snapshot()
    _install(root)
    for path in _removed_paths(root):
        assert not path.exists(), path
    if not recorded:
        _forget_removed()

    result = CliRunner().invoke(
        main, ["rollback", "--harness", "codex", "--yes", "--json"]
    )

    assert result.exit_code == 0, result.output
    assert _snapshot() == before
    envelope = json.loads(result.output)
    assert {str(path) for path in _removed_paths(root)} <= set(
        envelope["files_written"]
    )
    assert envelope["warnings"] == []


def test_the_record_lists_removals_apart_from_what_is_installed(root: Path) -> None:
    _install(root)

    record = _current(root)
    assert record.removed is not None
    removed = {target.path for target in record.removed}
    assert removed == {str(path) for path in _removed_paths(root)}
    assert not removed & {target.path for target in record.targets}
    for target in record.removed:
        assert target.backup_ref is not None
        assert Path(target.backup_ref).exists()


def test_a_second_rollback_takes_the_restored_files_out_again(root: Path) -> None:
    _install(root)
    for there in (True, False):
        result = CliRunner().invoke(main, ["rollback", "--harness", "codex", "--yes"])
        assert result.exit_code == 0, result.output
        for path in _removed_paths(root):
            assert path.exists() is there, path


def test_a_file_put_at_the_path_since_stays_with_a_warning(root: Path) -> None:
    _install(root)
    agent = _removed_paths(root)[1]
    agent.write_text("mine\n", encoding="utf-8")

    result = CliRunner().invoke(main, ["rollback", "--harness", "codex", "--yes"])

    assert result.exit_code == 0, result.output
    assert agent.read_text(encoding="utf-8") == "mine\n"
    assert "Warning:" in result.output
    assert "left in place" in result.output.replace("\n", " ")


def test_a_folder_that_kept_a_file_of_the_users_gets_the_rest_back(root: Path) -> None:
    skill = _removed_paths(root)[0]
    (skill / "notes.md").write_text("mine\n", encoding="utf-8")
    _install(root)
    assert [path.name for path in skill.iterdir()] == ["notes.md"]
    (skill / "notes.md").write_text("mine, edited since\n", encoding="utf-8")

    rollback_install(_current(root), harness_name=_HARNESS, harness_root=root)

    assert (skill / "SKILL.md").is_file()
    assert (skill / "scripts" / "run.sh").is_file()
    assert (skill / "notes.md").read_text(encoding="utf-8") == "mine, edited since\n"


def test_a_missing_backup_is_an_error_and_the_rest_come_back(root: Path) -> None:
    _install(root)
    skill, agent, rule = _removed_paths(root)
    lost = next(t for t in _current(root).removed or () if t.path == str(agent))
    Path(str(lost.backup_ref)).unlink()

    result = CliRunner().invoke(main, ["rollback", "--harness", "codex", "--yes"])

    assert result.exit_code != 0
    assert "restore failed" in result.output
    assert "Rolled back" not in result.output
    assert skill.is_dir()
    assert rule.is_file()


def test_a_failed_restore_does_not_hide_what_was_left_in_place(root: Path) -> None:
    _install(root)
    _, agent, rule = _removed_paths(root)
    lost = next(t for t in _current(root).removed or () if t.path == str(agent))
    Path(str(lost.backup_ref)).unlink()
    rule.write_text("mine\n", encoding="utf-8")

    result = CliRunner().invoke(main, ["rollback", "--harness", "codex", "--yes"])

    assert "restore failed" in result.output
    assert "left in place" in result.output.replace("\n", " ")


def test_a_skill_the_user_made_at_the_path_since_is_not_mixed(root: Path) -> None:
    _install(root)
    skill = _removed_paths(root)[0]
    skill.mkdir()
    (skill / "SKILL.md").write_text("mine\n", encoding="utf-8")

    results = rollback_install(_current(root), harness_name=_HARNESS, harness_root=root)

    assert [path.name for path in skill.iterdir()] == ["SKILL.md"]
    assert [r.path for r in results if LEFT_IN_PLACE in r.detail] == [str(skill)]


def test_a_2_0_0_record_with_no_backup_says_what_did_not_come_back(root: Path) -> None:
    _install(root)
    agent = _removed_paths(root)[1]
    lost = next(t for t in _current(root).removed or () if t.path == str(agent))
    Path(str(lost.backup_ref)).unlink()
    _forget_removed()

    result = CliRunner().invoke(main, ["rollback", "--harness", "codex", "--yes"])

    assert result.exit_code == 0, result.output
    assert "not restored" in result.output.replace("\n", " ")
    assert agent.name in result.output.replace("\n", "")


def test_retention_keeps_a_backup_set_only_a_removal_references(root: Path) -> None:
    _install(root)
    record = _current(root)
    pinned = {Path(str(t.backup_ref)) for t in record.removed or ()}
    # Leave the removals as the only reference to the set.
    path = install_ledger.ledger_path(_HARNESS)
    lines = [json.loads(line) for line in path.read_text("utf-8").splitlines()]
    for target in lines[-1]["targets"]:
        target.pop("backup_ref", None)
    path.write_text("".join(json.dumps(line) + "\n" for line in lines), "utf-8")
    for year in range(2030, 2045):  # newer sets than retention keeps
        (install_driver.BACKUP_ROOT / f"{year}0101T000000Z" / _HARNESS).mkdir(
            parents=True
        )

    apply_retention(_HARNESS)

    assert all(path.exists() for path in pinned)


def test_the_removed_list_round_trips_and_moves_with_the_root(tmp_path: Path) -> None:
    old, new = tmp_path / "old", tmp_path / "new"
    gone = LedgerTarget(
        path=str(old / "agents" / "a.md"),
        mode="retire_entry",
        ownership_class="apothem-owned",
        backup_ref=str(tmp_path / "backups" / "a.md"),
    )
    record = LedgerRecord.create(
        harness=_HARNESS, root=old, kind="install", removed=(gone,)
    )

    read = LedgerRecord.from_dict(json.loads(record.to_json_line()))
    moved = install_ledger._rebased(record, str(old), new)

    assert read == record
    assert moved.removed == (
        dataclasses.replace(gone, path=str(new / "agents" / "a.md")),
    )
    without = LedgerRecord.create(harness=_HARNESS, root=old, kind="install")
    assert "removed" not in json.loads(without.to_json_line())
    assert LedgerRecord.from_dict(json.loads(without.to_json_line())).removed is None


def test_a_file_whose_block_the_pass_took_out_gets_it_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(install_driver, "BACKUP_ROOT", tmp_path / "backups")
    base = Path.home() / ".codex"
    base.mkdir(parents=True)
    kept, edited = base / "kept.md", base / "edited.md"
    targets = []
    for path in (kept, edited):
        path.write_text("mine\n", encoding="utf-8")
        backup = tmp_path / "backups" / "1" / _HARNESS / path.name
        backup.parent.mkdir(parents=True, exist_ok=True)
        backup.write_text("mine\nblock\n", encoding="utf-8")
        targets.append(
            LedgerTarget(
                path=str(path),
                mode="retire_anchor",
                ownership_class="apothem-owned",
                backup_ref=str(backup),
                digest=hashlib.sha256(path.read_bytes()).hexdigest(),
            )
        )
    edited.write_text("mine, edited\n", encoding="utf-8")
    record = LedgerRecord.create(
        harness=_HARNESS, root=base, kind="install", removed=tuple(targets)
    )

    results = rollback_install(record, harness_name=_HARNESS, harness_root=base)

    assert kept.read_text(encoding="utf-8") == "mine\nblock\n"
    assert edited.read_text(encoding="utf-8") == "mine, edited\n"
    assert [r.path for r in results if LEFT_IN_PLACE in r.detail] == [str(edited)]


def _rollback(harness: str, project: Path) -> str:
    result = CliRunner().invoke(
        main, ["rollback", "--harness", harness, "--project", str(project), "--yes"]
    )
    assert result.exit_code == 0, result.output
    return result.output.replace("\n", " ")


def test_a_skill_two_tools_share_comes_back_and_goes_with_the_last(
    root: Path, earlier_source: Path, tmp_path: Path
) -> None:
    project = tmp_path / "project"
    project.mkdir()
    _install(project, "windsurf", project=True, source=earlier_source)
    skill = _removed_paths(root)[0]
    _install(root)
    assert skill.is_dir()  # the other tool still lists it
    _install(project, "windsurf", project=True)
    assert not skill.exists()  # so only the second update removed it

    # The first rollback has no backup of it, and says so.
    assert "not restored" in _rollback("codex", project)
    assert "not restored" not in _rollback("windsurf", project)
    assert (skill / "SKILL.md").is_file()

    _rollback("codex", project)
    assert skill.is_dir()
    _rollback("windsurf", project)
    assert not skill.exists()


def test_an_old_record_does_not_take_another_projects_backup(
    earlier_source: Path, tmp_path: Path
) -> None:
    first, second = tmp_path / "first", tmp_path / "second"
    for project in (first, second):
        project.mkdir()
        _install(project, "github_copilot", project=True, source=earlier_source)
    agent = first / ".github" / "agents" / f"{_AGENT}.agent.md"
    agent.unlink()  # by hand, so the update of this project has no backup of it
    # A backup folder is stamped to the second. The repeat pass, a second after
    # the update of the other project, is what dates that project's backup.
    for project in (second, second, first):
        _install(project, "github_copilot", project=True)
        time.sleep(1.1)
    _forget_removed("github_copilot")

    output = _rollback("github-copilot", first)

    assert not agent.exists()
    assert "not restored" in output
