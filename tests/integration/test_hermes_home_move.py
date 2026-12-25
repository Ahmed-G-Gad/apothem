"""An install in a ``~/.hermes`` Hermes never reads moves to the Hermes home.

On native Windows with ``HERMES_HOME`` unset, Hermes reads only
``%LOCALAPPDATA%\\hermes``. An update removes an install the ledger records in
``~/.hermes`` there and copies its memory, contexts and learning files to the
folder Hermes reads. An install stays when ``~/.hermes`` holds anything else,
which a home Hermes uses does, and anywhere else ``~/.hermes`` can be a home the
operator chose, so it stays too. The platform is a stand-in, so every platform runs these tests.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml
from click.testing import CliRunner

from apothem.cli import main
from apothem.harnesses._shared.install_driver import (
    MaterializationError,
    MaterializationRun,
)
from apothem.harnesses._shared.install_driver_types import NOTICE
from apothem.harnesses.hermes import HermesAdapter, retire
from apothem.harnesses.hermes import uninstall as hermes_uninstall
from apothem.harnesses.hermes.install import install as adapter_install
from apothem.harnesses.hermes.materializer import DISCIPLINES_SKILL, SKILLS_DIRECTORY
from apothem.lib import hermes_home, install_ledger
from apothem.lib.data_home import DataHome
from apothem.lib.memory import MemoryRecord, MemoryStore
from apothem.schemas import profile_minimal_path

_CHECKOUT = Path(__file__).resolve().parents[2]
_OPERATOR = {
    "model": {"default": "operator-model"},
    "skills": {"external_dirs": ["~/team-skills"]},
}
_SENTINEL_VARIABLES = ("HERMES_HOME", "CLAUDE_CONFIG_DIR", "LOCALAPPDATA")


def _platform(monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    """Make the Hermes home lookup see the platform *name*."""
    monkeypatch.setattr(hermes_home, "sys", SimpleNamespace(platform=name))


def _load(config: Path) -> dict[str, object]:
    return yaml.safe_load(config.read_text(encoding="utf-8"))


def _tree_bytes(root: Path) -> dict[str, bytes]:
    """Return every file below *root* with its bytes."""
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def _last_kind(root: Path) -> str | None:
    """Return the kind of the newest record at *root*."""
    kinds = [
        record.kind
        for record in install_ledger.read_records("hermes")
        if record.root == str(root)
    ]
    return kinds[-1] if kinds else None


def _profile(tmp_path: Path) -> str:
    """Return the path of a minimal profile."""
    profile = tmp_path / "profile.yaml"
    profile.write_bytes(profile_minimal_path().read_bytes())
    return str(profile)


def _cli(*args: str) -> dict[str, object]:
    result = CliRunner().invoke(main, [*args, "--format", "json"])
    assert result.exit_code == 0, result.output
    return json.loads(result.output)


@pytest.fixture
def old(monkeypatch: pytest.MonkeyPatch) -> Path:
    """An install in ``~/.hermes``, which holds nothing else, then Windows."""
    local = Path.home() / "AppData" / "Local"
    monkeypatch.setenv("LOCALAPPDATA", str(local))
    _platform(monkeypatch, "linux")
    root = Path.home() / ".hermes"
    HermesAdapter().install({"mcp_servers": {"fs": {"command": "npx"}}})
    doc = _load(root / "config.yaml")
    assert doc["skills"] == {
        "external_dirs": [SKILLS_DIRECTORY],
        "auto_load": [DISCIPLINES_SKILL],
    }
    _platform(monkeypatch, "win32")
    return root


def _assert_removed(old: Path) -> None:
    assert _tree_bytes(old) == {}
    assert _last_kind(old) == "uninstall"


def test_update_moves_the_install_and_the_lifecycle_runs_at_the_new_home(
    old: Path, tmp_path: Path
) -> None:
    new = Path.home() / "AppData" / "Local" / "hermes"
    update = ("update", "--harness", "hermes", "--profile", _profile(tmp_path))

    _cli(*update)

    _assert_removed(old)
    (entry,) = _load(new / "config.yaml")["skills"]["external_dirs"]  # type: ignore[index]
    assert Path(entry) == new / ".apothem" / "support" / "skills"
    assert any(Path(entry).glob("*/SKILL.md"))
    assert _last_kind(old) == "uninstall"
    assert _last_kind(new) == "install"
    _cli("verify", "--harness", "hermes")

    _cli("rollback", "--harness", "hermes", "--yes")
    assert not (new / "config.yaml").exists()
    assert _last_kind(new) == "rollback"
    # Nobody wrote to the stores the install created, so they go too.
    assert not (new / ".apothem").exists()

    _cli(*update)
    _cli("verify", "--harness", "hermes")
    _cli("uninstall", "--harness", "hermes", "--yes")
    assert not (new / "config.yaml").exists()
    assert not HermesAdapter().is_installed()
    assert _last_kind(new) == "uninstall"
    _assert_removed(old)


def test_that_lifecycle_leaves_a_developers_own_folders_alone(tmp_path: Path) -> None:
    """Run the test above in a child pytest that starts with the variables set.

    They name sentinel folders outside the child's temporary tree, so the child
    changes them unless its isolation moves every one.
    """
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith(("PYTEST_XDIST_", "PYTEST_CURRENT_TEST"))
    }
    sentinels = tmp_path / "developer"
    for name in _SENTINEL_VARIABLES:
        folder = sentinels / name
        for held in (folder, folder / "hermes"):
            held.mkdir(parents=True)
            (held / "config.yaml").write_text("model: mine\n", encoding="utf-8")
            (held / "settings.json").write_text("{}\n", encoding="utf-8")
        env[name] = str(folder)
    before = _tree_bytes(sentinels)
    test = test_update_moves_the_install_and_the_lifecycle_runs_at_the_new_home
    done = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            f"{Path(__file__).resolve()}::{test.__name__}",
            "-n",
            "0",
            "-p",
            "no:cacheprovider",
            "-q",
            "--basetemp",
            str(tmp_path / "child-basetemp"),
        ],
        cwd=_CHECKOUT,
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=600,
        check=False,
    )
    report = f"{done.stdout}\n{done.stderr}"
    assert done.returncode == 0, report
    assert "1 passed" in done.stdout, report
    assert _tree_bytes(sentinels) == before


def test_a_dry_run_says_what_it_would_remove_and_changes_nothing(old: Path) -> None:
    before = _tree_bytes(Path.home())

    run = HermesAdapter().preview({})

    lines = [r.detail[NOTICE] for r in run.results if NOTICE in r.detail]
    assert any(line.startswith("Would remove") and str(old) in line for line in lines)
    assert _tree_bytes(Path.home()) == before
    assert _last_kind(old) == "install"


_NOTES = ("memory/note.md", "contexts/deep/note.md", "learning/note.md")


def _write_notes(root: Path) -> None:
    """Put a file of the operator's in each data store of the install at *root*."""
    for name in _NOTES:
        note = root / ".apothem" / name
        note.parent.mkdir(parents=True, exist_ok=True)
        note.write_text(f"mine: {name}\n", encoding="utf-8")


def _notes(root: Path) -> list[str]:
    return [name for name in _NOTES if (root / ".apothem" / name).is_file()]


def test_the_data_stores_move_to_the_new_home(old: Path) -> None:
    _write_notes(old)
    records = old / ".apothem" / "memory" / "records.json"
    stored = b'[{"id": "one"}]'
    records.write_bytes(stored)
    plan = old / ".apothem" / "plans" / "mine" / "plan.md"
    plan.parent.mkdir(parents=True)
    plan.write_text("a plan\n", encoding="utf-8")
    new = Path.home() / "AppData" / "Local" / "hermes"

    preview = HermesAdapter().preview({})
    (line,) = [
        r.detail[NOTICE]
        for r in preview.results
        if "would move to" in r.detail.get(NOTICE, "")
    ]
    assert str(plan.parents[1]) in line
    assert _notes(old) == list(_NOTES)
    run = HermesAdapter().update({})

    for name in _NOTES:
        moved = new / ".apothem" / name
        assert moved.read_text(encoding="utf-8") == f"mine: {name}\n"
    # The empty file the new install created is not one the operator wrote.
    assert (new / ".apothem" / "memory" / "records.json").read_bytes() == stored
    lines = [r.detail[NOTICE] for r in run.results if NOTICE in r.detail]
    (line,) = [line for line in lines if f"are now in {new / '.apothem'}" in line]
    assert str(plan.parents[1]) in line
    # The plans are neither moved nor removed.
    assert _tree_bytes(old) == {".apothem/plans/mine/plan.md": plan.read_bytes()}
    assert _last_kind(old) == "uninstall"
    assert HermesAdapter().verify()


def test_a_rollback_after_the_move_keeps_what_moved(old: Path, tmp_path: Path) -> None:
    """The moved files stay for the next install; an untouched store goes."""
    data = old / ".apothem"
    MemoryStore(DataHome.from_root(data)).add(
        MemoryRecord("one", "Team lead", "Ada", "fact", "2026-12-01T00:00:00Z")
    )
    records = (data / "memory" / "records.json").read_bytes()
    note = data / "contexts" / "note.md"
    note.write_text("mine\n", encoding="utf-8")
    new = Path.home() / "AppData" / "Local" / "hermes" / ".apothem"
    update = ("update", "--harness", "hermes", "--profile", _profile(tmp_path))
    _cli(*update)

    envelope = _cli("rollback", "--harness", "hermes", "--yes")

    assert (new / "memory" / "records.json").read_bytes() == records
    assert (new / "contexts" / "note.md").read_text(encoding="utf-8") == "mine\n"
    assert not (new / "learning").exists()
    (warning,) = envelope["warnings"]  # type: ignore[misc]
    assert "memory, contexts" in warning["message"]
    assert str(new) in warning["message"]

    _cli(*update)
    (record,) = MemoryStore(DataHome.from_root(new)).records()
    assert record.body == "Ada"
    assert (new / "contexts" / "note.md").read_text(encoding="utf-8") == "mine\n"


@pytest.mark.parametrize("both", [False, True], ids=["old-only", "both-homes"])
def test_uninstall_removes_the_recorded_install_and_keeps_the_users_files(
    old: Path, both: bool
) -> None:
    """With no update in between, the uninstall finds the old install itself."""
    config = old / "config.yaml"
    config.write_bytes(config.read_bytes() + b"model:\n  default: mine\n")
    (old / ".env").write_bytes(b"KEY=1\n")
    new = Path.home() / "AppData" / "Local" / "hermes"
    if both:
        HermesAdapter().install({})  # .env keeps the old install in place
        assert _last_kind(old) == "install"
    assert HermesAdapter().is_installed()

    envelope = _cli("uninstall", "--harness", "hermes", "--yes")

    (row,) = envelope["results"]  # type: ignore[misc]
    assert row["outcome"] == "updated"
    named = [w for w in envelope["warnings"] if w["path"] == str(old)]  # type: ignore[attr-defined]
    (warning,) = named
    assert f"recorded in {old}" in warning["message"]
    assert _load(config) == {"model": {"default": "mine"}}
    assert (old / ".env").read_bytes() == b"KEY=1\n"
    assert not (old / ".apothem" / "support").exists()
    assert _last_kind(old) == "uninstall"
    assert not (new / "config.yaml").exists()
    assert _last_kind(new) == ("uninstall" if both else None)
    assert not HermesAdapter().is_installed()


def test_uninstall_reports_what_is_gone_when_the_old_install_is_refused(
    old: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (old / ".env").write_bytes(b"")
    HermesAdapter().install({})
    shared = hermes_uninstall._uninstall

    def refuse_old(output_path: Path) -> MaterializationRun:
        if output_path.parent == old:
            raise MaterializationError(
                "refused", MaterializationRun("hermes", False, ())
            )
        return shared(output_path)

    monkeypatch.setattr(hermes_uninstall, "_uninstall", refuse_old)
    with pytest.raises(MaterializationError, match="refused") as caught:
        HermesAdapter().uninstall()

    assert any(r.outcome == "updated" for r in caught.value.run.results)
    assert _last_kind(old) == "install"
    assert HermesAdapter().is_installed()


def test_signs_that_hermes_uses_the_folder_keep_the_whole_install(old: Path) -> None:
    """Hermes may be started with ``HERMES_HOME`` set where Apothem is not."""
    _write_notes(old)
    config = old / "config.yaml"
    written = config.read_bytes()
    records = install_ledger.active_install_records("hermes", root=old)

    def signs() -> list[str]:
        found = retire._signs_of_use(old, records, old / ".apothem")
        return [path.relative_to(old).as_posix() for path in found]

    assert signs() == []
    config.write_bytes(written + b"model:\n  default: mine\n")
    assert signs() == ["config.yaml"]
    config.write_bytes(written + b"# mine\n")
    assert signs() == ["config.yaml"]
    config.write_bytes(written)
    (old / "apothem" / "mine.md").write_bytes(b"mine\n")
    (old / "sessions").mkdir()
    (old / ".env").write_bytes(b"")
    assert set(signs()) == {"apothem/mine.md", "sessions", ".env"}
    before = _tree_bytes(old)

    for dry_run in (True, False):
        adapter = HermesAdapter()
        run = adapter.preview({}) if dry_run else adapter.install({})
        (warning,) = [r for r in run.warnings if r.operation == "retire_unread_home"]
        assert "HERMES_HOME" in warning.message
        assert ".env" in warning.message
        assert str(old) in warning.message
    assert _tree_bytes(old) == before
    assert _last_kind(old) == "install"
    assert _notes(Path.home() / "AppData" / "Local" / "hermes") == []


def test_an_install_into_a_folder_the_caller_names_leaves_the_old_one(
    old: Path, tmp_path: Path
) -> None:
    before = _tree_bytes(old)

    run = adapter_install(tmp_path / "named" / "config.yaml", {})

    assert (tmp_path / "named" / "config.yaml").is_file()
    assert not [r for r in run.results if NOTICE in r.detail]
    assert _tree_bytes(old) == before
    assert _last_kind(old) == "install"


@pytest.mark.parametrize("case", ["differs", "cannot be written", "link loop"])
def test_a_store_that_cannot_move_stays_with_a_warning(
    old: Path, monkeypatch: pytest.MonkeyPatch, case: str
) -> None:
    _write_notes(old)
    before = _tree_bytes(old)
    new = Path.home() / "AppData" / "Local" / "hermes"
    theirs = new / ".apothem" / "memory" / "note.md"
    with monkeypatch.context() as patch:
        if case == "differs":
            theirs.parent.mkdir(parents=True)
            theirs.write_text("theirs\n", encoding="utf-8")
        else:

            def refuse(path: Path, data: bytes) -> None:
                if case == "link loop":
                    raise RuntimeError(f"Symlink loop from {path}")
                raise PermissionError(f"refused: {path}")

            patch.setattr(retire, "write_bytes_atomically", refuse)
        run = HermesAdapter().install({})

    (warning,) = [r for r in run.warnings if r.operation == "retire_unread_home"]
    assert "note.md" in warning.message
    assert _tree_bytes(old) == before
    assert _last_kind(old) == "install"
    assert HermesAdapter().verify()
    if case == "differs":
        assert theirs.read_text(encoding="utf-8") == "theirs\n"
        theirs.write_bytes(before[".apothem/memory/note.md"])

    HermesAdapter().update({})
    assert _notes(new) == list(_NOTES)
    _assert_removed(old)


def test_a_failed_install_leaves_the_old_one(
    old: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_notes(old)
    before = _tree_bytes(old)
    adapter = HermesAdapter()
    planned = adapter.preview({})

    def refuse(*args: object, **kwargs: object) -> object:
        raise MaterializationError("install refused", planned)

    monkeypatch.setattr(
        sys.modules[adapter_install.__module__], "_base_install", refuse
    )
    with pytest.raises(MaterializationError):
        adapter.install({})

    assert _tree_bytes(old) == before
    assert _last_kind(old) == "install"


@pytest.mark.parametrize("case", ["another platform", "HERMES_HOME"])
def test_a_home_the_operator_may_have_chosen_stays(
    old: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: str
) -> None:
    before = _tree_bytes(old)
    if case == "HERMES_HOME":
        monkeypatch.setenv("HERMES_HOME", str(tmp_path / "team"))
        HermesAdapter().install({})
        assert (tmp_path / "team" / "config.yaml").is_file()
        assert _tree_bytes(old) == before
    else:
        _platform(monkeypatch, "linux")
        HermesAdapter().install({})
    assert _last_kind(old) == "install"
    assert (old / ".apothem" / "support" / "skills").is_dir()


def test_a_removal_that_fails_is_a_warning_and_is_tried_again(
    old: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    adapter = HermesAdapter()
    planned = adapter.preview({})

    def refuse(output_path: Path) -> object:
        raise MaterializationError(f"uninstall refused: {output_path}", planned)

    with monkeypatch.context() as patch:
        patch.setattr(retire, "uninstall", refuse)
        run = adapter.install({})
    assert any(
        r.operation == "retire_unread_home" and "next update tries again" in r.message
        for r in run.warnings
    )
    assert adapter.verify()
    assert _last_kind(old) == "install"

    adapter.update({})
    _assert_removed(old)


@pytest.mark.parametrize("owned", [True, False], ids=["recorded", "before-ownership"])
def test_uninstall_removes_the_entry_the_install_at_that_root_wrote(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, owned: bool
) -> None:
    """The recorded entry goes; without one, the entry rendered for that root.

    A record from before ownership tracking lists no entries, so the uninstall
    renders what the install wrote: it has to name this root's folder.
    """
    if not owned:
        original = install_ledger.LedgerRecord.create

        def without_owned(**fields: object) -> install_ledger.LedgerRecord:
            from dataclasses import replace

            record = original(**fields)  # type: ignore[arg-type]
            targets = tuple(replace(t, owned=None) for t in record.targets)
            return replace(record, targets=targets)

        monkeypatch.setattr(install_ledger.LedgerRecord, "create", without_owned)
    root = tmp_path / "team"
    root.mkdir()
    config = root / "config.yaml"
    config.write_text(yaml.safe_dump(_OPERATOR, sort_keys=False), encoding="utf-8")
    monkeypatch.setenv("HERMES_HOME", str(root))
    adapter = HermesAdapter()
    adapter.install({})
    entry = (root / ".apothem" / "support" / "skills").as_posix()
    assert _load(config)["skills"] == {
        "external_dirs": ["~/team-skills", entry],
        "auto_load": [DISCIPLINES_SKILL],
    }

    adapter.uninstall()

    assert _load(config) == _OPERATOR


def test_the_install_names_the_folder_and_what_set_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HERMES_HOME", str(tmp_path / "team"))
    (line,) = [
        r.detail[NOTICE]
        for r in HermesAdapter().install({}).results
        if NOTICE in r.detail
    ]
    assert str(tmp_path / "team") in line
    assert "set by HERMES_HOME" in line
