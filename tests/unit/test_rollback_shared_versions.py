"""A rollback puts back the version of a shared path the installs left record.

Several tools write one folder in the home (``~/.agents/skills``). An update of
two of them changes a skill there once: the first writes it and holds the
backup, the second finds it current. So the rollback that lets go of the new
version last can be the one without the backup.
"""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.harnesses._shared import install_driver
from apothem.lib import install_ledger

_SKILL = "optimize"


@pytest.fixture
def earlier(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return an earlier release's source: one skill has other text and one file more."""
    monkeypatch.setattr(install_driver, "BACKUP_ROOT", tmp_path / "backups")
    source = tmp_path / "earlier" / "apothem"
    shutil.copytree(
        install_driver.APOTHEM_SRC,
        source,
        ignore=shutil.ignore_patterns("__pycache__", "_vendor"),
    )
    skill = source / "skills" / _SKILL
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    (skill / "SKILL.md").write_text(text + "\nearlier\n", encoding="utf-8")
    (skill / "scripts").mkdir(exist_ok=True)
    (skill / "scripts" / "earlier.py").write_text("earlier\n", encoding="utf-8")
    return source


class _Machine:
    """A home with Codex and one Windsurf project, both able to use ~/.agents/skills."""

    def __init__(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self._patch = monkeypatch
        self.project = tmp_path / "project"
        self.project.mkdir()
        self.skill = Path.home() / ".agents" / "skills" / _SKILL

    def install(self, harness: str, source: Path | None = None) -> None:
        """Install *harness*, from the *source* tree when one is given."""
        root = Path.home() / ".codex" if harness == "codex" else self.project
        where = "harness_root" if harness == "codex" else "project_root"
        with self._patch.context() as patch, install_driver.backup_session():
            if source is not None:
                patch.setattr(install_driver, "APOTHEM_SRC", source)
            run = install_driver.run_install(harness, **{where: root})
            install_driver.finalize_install(run, root=root)

    def rollback(self, harness: str, *extra: str) -> str:
        """Roll *harness* back through the CLI; return its output on one line."""
        args = ["rollback", "--harness", harness, "--project", str(self.project)]
        result = CliRunner().invoke(main, [*args, "--yes", *extra])
        assert result.exit_code == 0, result.output
        return result.output.replace("\n", " ") if not extra else result.output

    @staticmethod
    def snapshot() -> dict[str, str]:
        """Map each installed file in the home to its SHA-256."""
        home = Path.home()
        return {
            path.relative_to(home).as_posix(): hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
            for path in home.rglob("*")
            if path.is_file() and ".apothem/" not in path.as_posix()
        }


@pytest.fixture
def machine(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, earlier: Path) -> _Machine:
    """Return a machine where the earlier release is installed for both tools."""
    made = _Machine(tmp_path, monkeypatch)
    for harness in ("codex", "windsurf"):
        made.install(harness, earlier)
    return made


_ORDERS = [("codex", "windsurf"), ("windsurf", "codex")]


@pytest.mark.parametrize("back", _ORDERS, ids="-".join)
@pytest.mark.parametrize("updated", _ORDERS, ids="-".join)
def test_rolling_both_updates_back_restores_the_shared_skill(
    machine: _Machine, updated: tuple[str, str], back: tuple[str, str]
) -> None:
    before = machine.snapshot()
    for harness in updated:
        machine.install(harness)
    assert machine.snapshot() != before

    first = machine.rollback(back[0])
    assert machine.skill.joinpath("scripts").exists() is False
    assert f"{_SKILL} keeps the version the update wrote" in first
    assert "Roll that install back too" in first
    last = machine.rollback(back[1])

    assert machine.snapshot() == before
    assert "Warning" not in last


@pytest.mark.parametrize("back", _ORDERS, ids="-".join)
def test_the_restored_skill_goes_with_the_last_install(
    machine: _Machine, back: tuple[str, str]
) -> None:
    for harness in ("codex", "windsurf"):
        machine.install(harness)
    for harness in (*back, *back):
        machine.rollback(harness)

    assert machine.snapshot() == {}
    assert not machine.skill.exists()


def test_an_update_of_one_tool_gives_the_other_its_version_back(
    machine: _Machine,
) -> None:
    before = machine.snapshot()
    machine.install("codex")

    output = machine.rollback("codex")

    assert machine.snapshot() == before
    assert "Warning" not in output


def test_a_new_install_gives_the_other_tool_its_version_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, earlier: Path
) -> None:
    machine = _Machine(tmp_path, monkeypatch)
    machine.install("windsurf", earlier)
    before = machine.snapshot()
    machine.install("codex")

    machine.rollback("codex")

    assert machine.snapshot() == before


def test_one_run_over_both_tools_warns_of_nothing(machine: _Machine) -> None:
    before = machine.snapshot()
    for harness in ("codex", "windsurf"):
        machine.install(harness)

    result = CliRunner().invoke(
        main,
        ["rollback", "--harness", "all", "--project", str(machine.project), "--yes"],
    )

    assert machine.snapshot() == before
    assert "Warning" not in result.output
    assert "Rolled back codex to the state before install" in result.output
    assert "Rolled back windsurf" in result.output


def test_the_json_warning_lists_every_path_that_stays(machine: _Machine) -> None:
    for harness in ("codex", "windsurf"):
        machine.install(harness)

    envelope = json.loads(machine.rollback("codex", "--json"))

    (warning,) = envelope["warnings"]
    assert warning["files"] == [str(machine.skill)]
    assert warning["message"].startswith("keeps the version the update wrote, because")
    assert "windsurf" in warning["message"]


def test_a_missing_backup_leaves_the_skill_with_a_warning(machine: _Machine) -> None:
    for harness in ("codex", "windsurf"):
        machine.install(harness)
    current = machine.snapshot()
    machine.rollback("codex")
    shutil.rmtree(install_driver.BACKUP_ROOT)

    output = machine.rollback("windsurf")

    shared = f".agents/skills/{_SKILL}/SKILL.md"
    assert machine.snapshot()[shared] == current[shared]
    assert "no backup of the earlier version was found" in output


def test_a_skill_edited_since_stays_with_a_warning(machine: _Machine) -> None:
    for harness in ("codex", "windsurf"):
        machine.install(harness)
    machine.rollback("codex")
    text = machine.skill / "SKILL.md"
    text.write_text("mine\n", encoding="utf-8")

    output = machine.rollback("windsurf")

    assert text.read_text(encoding="utf-8") == "mine\n"
    assert "left in place" in output


def test_a_tool_whose_record_has_no_digests_keeps_the_version_there(
    machine: _Machine,
) -> None:
    machine.install("codex")
    current = machine.snapshot()
    path = install_ledger.ledger_path("windsurf")
    lines = [json.loads(line) for line in path.read_text("utf-8").splitlines()]
    for target in lines[-1]["targets"]:
        target.pop("files", None)
        target.pop("digest", None)
    path.write_text("".join(json.dumps(line) + "\n" for line in lines), "utf-8")

    machine.rollback("codex")

    shared = f".agents/skills/{_SKILL}/SKILL.md"
    assert machine.snapshot()[shared] == current[shared]
