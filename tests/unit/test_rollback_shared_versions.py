"""A rollback puts back the version of a shared path the installs left record.

Several tools write one folder in the home (``~/.agents/skills``). An update of
two of them changes a skill there once: the first writes it and holds the
backup, the second finds it current. So the rollback that lets go of the new
version last can be the one without the backup.
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import shutil
from pathlib import Path

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver_sharedback import kept_version_warning
from apothem.harnesses._shared.install_driver_types import (
    RESTORE_REMOVED,
    RESTORE_SHARED,
)
from apothem.lib import install_ledger

_SKILL = "optimize"


def _release(base: Path, name: str) -> Path:
    """Return the source of a release *name*: one skill has other text and a file more."""
    source = base / name / "apothem"
    shutil.copytree(
        install_driver.APOTHEM_SRC,
        source,
        ignore=shutil.ignore_patterns("__pycache__", "_vendor"),
    )
    skill = source / "skills" / _SKILL
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    (skill / "SKILL.md").write_text(f"{text}\n{name}\n", encoding="utf-8")
    (skill / "scripts").mkdir(exist_ok=True)
    (skill / "scripts" / f"{name}.py").write_text(f"{name}\n", encoding="utf-8")
    return source


@pytest.fixture(scope="module")
def releases(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path]:
    """Return the sources of two releases before this one, the older first."""
    base = tmp_path_factory.mktemp("releases")
    return _release(base, "earlier"), _release(base, "middle")


@pytest.fixture
def earlier(
    releases: tuple[Path, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Path:
    """Return the older source, with the backups in a folder of the test's own."""
    monkeypatch.setattr(install_driver, "BACKUP_ROOT", tmp_path / "backups")
    return releases[0]


class _Machine:
    """A home with Codex and one project, both able to use ~/.agents/skills."""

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
        # With "all", the tools that have no install here fail one by one.
        assert result.exit_code == (2 if harness == "all" else 0), result.output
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


@pytest.mark.parametrize("back", [*_ORDERS, ("all",)], ids="-".join)
def test_a_skill_the_user_edited_comes_back(
    machine: _Machine, back: tuple[str, ...]
) -> None:
    """The first update backs the edit up; no install records what it holds."""
    machine.skill.joinpath("SKILL.md").write_text("mine\n", encoding="utf-8")
    machine.skill.joinpath("notes.md").write_text("notes\n", encoding="utf-8")
    before = machine.snapshot()
    for harness in ("codex", "windsurf"):
        machine.install(harness)
    assert machine.snapshot() != before

    outputs = [machine.rollback(harness) for harness in back]

    assert machine.snapshot() == before
    assert "Warning" not in outputs[-1]


@pytest.mark.parametrize("back", _ORDERS, ids="-".join)
def test_a_version_whose_install_is_reversed_is_passed_over(
    machine: _Machine, releases: tuple[Path, Path], back: tuple[str, str]
) -> None:
    before = machine.snapshot()
    machine.install("codex", releases[1])
    machine.install("windsurf")

    for harness in back:
        output = machine.rollback(harness)

    assert machine.snapshot() == before
    assert "Warning" not in output


@pytest.mark.parametrize("back", _ORDERS, ids="-".join)
def test_first_installs_leave_nothing_in_either_order(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    earlier: Path,
    back: tuple[str, str],
) -> None:
    """Codex creates every shared path; Windsurf finds them in place."""
    machine = _Machine(tmp_path, monkeypatch)
    for harness in ("codex", "windsurf"):
        machine.install(harness, earlier)

    for harness in back:
        output = machine.rollback(harness)

    assert machine.snapshot() == {}
    assert "Warning" not in output


def test_a_skill_apothem_found_in_place_stays_with_a_warning(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, earlier: Path
) -> None:
    """The same files were there before any install, so they may be the user's."""
    machine = _Machine(tmp_path, monkeypatch)
    machine.install("codex", earlier)
    # The copy stays while the record that Apothem made it goes.
    kept = tmp_path / "kept"
    shutil.copytree(machine.skill, kept)
    machine.rollback("codex")
    shutil.copytree(kept, machine.skill)
    machine.install("windsurf", earlier)

    output = machine.rollback("windsurf")

    assert machine.skill.is_dir()
    assert "stays, though no install uses it now" in output
    assert "Delete it if you do not want it" in output


@pytest.mark.parametrize("gone", ["deleted", "linked"])
def test_a_shared_skill_that_is_gone_gets_no_advice_about_its_version(
    machine: _Machine, tmp_path: Path, gone: str
) -> None:
    """The path no longer holds the update's version, so nothing keeps it."""
    for harness in ("codex", "windsurf"):
        machine.install(harness)
    shutil.rmtree(machine.skill)
    if gone == "linked":
        elsewhere = tmp_path / "elsewhere"
        elsewhere.mkdir()
        machine.skill.symlink_to(elsewhere, target_is_directory=True)

    output = machine.rollback("codex")

    assert "keeps the version the update wrote" not in output


@pytest.mark.parametrize(
    ("users", "said"),
    [
        (["a"], "because a uses it. Roll that install back too"),
        (["a", "b"], "because a and b use it. Roll those installs back too"),
        (["a", "b", "c"], "because a, b and c use it. Roll those installs back too"),
        (["a", "b", "c", "d", "e"], "because a, b, c and 2 more use it."),
    ],
    ids=["one", "two", "three", "five"],
)
def test_the_warning_names_the_installs_in_a_sentence(
    users: list[str], said: str
) -> None:
    row = kept_version_warning(["/home/me/skill"], users)

    assert row is not None
    assert said in row.message


def test_the_ledger_knows_each_way_a_rollback_puts_a_path_back() -> None:
    """The ledger names the modes itself, because it may not import the driver."""
    assert {RESTORE_REMOVED, RESTORE_SHARED} == install_ledger.PUT_BACK_MODES


@pytest.mark.parametrize("seed", range(8))
def test_reversing_a_run_of_installs_restores_what_was_there(
    seed: int,
    releases: tuple[Path, Path],
    earlier: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Whatever installs a seed draws, their rollbacks in any order undo them all."""
    draw = random.Random(seed)  # noqa: S311 - a repeatable choice, not a secret
    machine = _Machine(tmp_path, monkeypatch)
    tools = ("codex", "windsurf", "zed")
    for harness in draw.choices(tools, k=draw.randint(0, 2)):
        machine.install(harness, earlier)
    if machine.skill.is_dir() and draw.random() < 0.6:
        machine.skill.joinpath("SKILL.md").write_text("mine\n", encoding="utf-8")
    before = machine.snapshot()
    updates = draw.choices(tools, k=draw.randint(1, 3))
    for harness, source in zip(updates, (releases[1], None, None), strict=False):
        machine.install(harness, source)
    draw.shuffle(updates)

    for harness in updates:
        output = machine.rollback(harness)

    assert machine.snapshot() == before
    assert "Warning" not in output


def test_a_shared_folder_apothem_may_not_open_stops_the_rollback_first(
    machine: _Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = machine.snapshot()
    skills = machine.skill.parent
    real = os.scandir

    def scandir(path: str | os.PathLike[str] = ".") -> object:
        if Path(path) == skills:
            raise PermissionError(13, "Permission denied", str(path))
        return real(path)

    with monkeypatch.context() as patch:
        patch.setattr(os, "scandir", scandir)
        args = ["rollback", "--harness", "codex", "--yes"]
        stopped = CliRunner().invoke(main, args)

    assert stopped.exit_code == 1, stopped.output
    said = stopped.output.replace("\n", " ")
    assert str(skills) in said
    assert "nothing was changed" in said
    assert machine.snapshot() == before
    # The install stays recorded, so the command works once the folder opens.
    machine.rollback("codex")
