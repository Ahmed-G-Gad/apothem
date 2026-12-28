"""The credit settings an install adds to a tool's own user settings file.

CodeBuddy and Devin add their own name to commits and pull requests unless the
user's settings file says otherwise. These tests run the adapters' own install
and uninstall, and the rollback command, in an isolated home.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.harnesses._shared import user_setting
from apothem.harnesses._shared.install_driver import (
    MaterializationResult,
    MaterializationRun,
)
from apothem.harnesses._shared.install_driver_types import ADVISORY, NOTICE
from apothem.harnesses.codebuddy import CodeBuddyAdapter
from apothem.harnesses.windsurf import WindsurfAdapter
from apothem.lib import install_ledger
from apothem.lib.user_settings import HOME_PATHS, USER_SETTINGS

_ADAPTERS: dict[str, Callable[[], Any]] = {
    "codebuddy": CodeBuddyAdapter,
    "windsurf": WindsurfAdapter,
}


@pytest.fixture(params=sorted(_ADAPTERS))
def harness(request: pytest.FixtureRequest) -> str:
    name = str(request.param)
    USER_SETTINGS[name].file().parent.mkdir(parents=True, exist_ok=True)
    return name


@pytest.fixture
def project(tmp_path: Path) -> Path:
    folder = tmp_path / "project"
    folder.mkdir()
    return folder


def _file(harness: str) -> Path:
    return USER_SETTINGS[harness].file()


def _load(harness: str) -> object:
    return json.loads(_file(harness).read_text(encoding="utf-8"))


def _own(harness: str) -> dict[str, bool]:
    return {USER_SETTINGS[harness].key: False}


def _setting_results(run: MaterializationRun) -> list[MaterializationResult]:
    return [item for item in run.results if item.operation == "user_setting"]


def test_a_fresh_install_adds_the_setting_and_uninstall_removes_the_file(
    harness: str, project: Path
) -> None:
    adapter = _ADAPTERS[harness]()
    adapter.install({}, project=project)
    assert _load(harness) == _own(harness)
    adapter.uninstall(project=project)
    assert not _file(harness).exists()
    assert not user_setting._record_path(harness).exists()


def test_the_users_other_settings_and_line_ends_stay(
    harness: str, project: Path
) -> None:
    _file(harness).write_bytes(b'{\r\n  "theme": "dark"\r\n}\r\n')
    adapter = _ADAPTERS[harness]()
    adapter.install({}, project=project)
    assert _load(harness) == {"theme": "dark", **_own(harness)}
    adapter.uninstall(project=project)
    assert _file(harness).read_bytes() == b'{\r\n  "theme": "dark"\r\n}\r\n'


@pytest.mark.parametrize("value", [True, False, None])
def test_a_value_the_user_set_is_never_changed(
    harness: str, project: Path, value: bool | None
) -> None:
    before = json.dumps({USER_SETTINGS[harness].key: value})
    _file(harness).write_text(before, encoding="utf-8")
    adapter = _ADAPTERS[harness]()
    adapter.install({}, project=project)
    adapter.uninstall(project=project)
    assert _file(harness).read_text(encoding="utf-8") == before


def test_a_change_made_after_the_install_stays(harness: str, project: Path) -> None:
    adapter = _ADAPTERS[harness]()
    adapter.install({}, project=project)
    changed = {USER_SETTINGS[harness].key: True}
    _file(harness).write_text(json.dumps(changed), encoding="utf-8")
    adapter.update({}, project=project)
    adapter.uninstall(project=project)
    assert _load(harness) == changed


def test_the_setting_stays_until_the_last_project_is_uninstalled(
    harness: str, project: Path, tmp_path: Path
) -> None:
    other = tmp_path / "other"
    other.mkdir()
    adapter = _ADAPTERS[harness]()
    adapter.install({}, project=project)
    adapter.install({}, project=other)
    adapter.uninstall(project=project)
    assert _load(harness) == _own(harness)
    adapter.uninstall(project=other)
    assert not _file(harness).exists()


def test_a_file_with_comments_is_left_alone_with_a_note(
    harness: str, project: Path
) -> None:
    before = '{\n  // mine\n  "theme": "dark"\n}\n'
    _file(harness).write_text(before, encoding="utf-8")
    run = _ADAPTERS[harness]().install({}, project=project)
    assert _file(harness).read_text(encoding="utf-8") == before
    (result,) = _setting_results(run)
    assert result.outcome == "unchanged"
    assert f'"{USER_SETTINGS[harness].key}": false' in result.detail[NOTICE]
    assert not user_setting._record_path(harness).exists()


def test_comments_added_after_the_install_keep_the_file_and_the_record(
    harness: str, project: Path
) -> None:
    adapter = _ADAPTERS[harness]()
    adapter.install({}, project=project)
    text = "// mine\n" + _file(harness).read_text(encoding="utf-8")
    _file(harness).write_text(text, encoding="utf-8")
    run = adapter.uninstall(project=project)
    assert _file(harness).read_text(encoding="utf-8") == text
    (result,) = _setting_results(run)
    assert (result.outcome, result.detail[ADVISORY]) == ("warning", "1")
    assert user_setting._record_path(harness).exists()


def test_a_preview_writes_nothing(harness: str, project: Path) -> None:
    run = _ADAPTERS[harness]().preview({}, project=project)
    (result,) = _setting_results(run)
    assert result.outcome == "created"
    assert not _file(harness).exists()
    assert not user_setting._record_path(harness).exists()


def test_devins_folder_is_never_made(project: Path) -> None:
    # The folder tells Apothem that Devin is installed, so making it would
    # turn a later sweep on for a tool that is not there.
    assert USER_SETTINGS["windsurf"].needs_folder
    folder = _file("windsurf").parent
    run = WindsurfAdapter().install({}, project=project)
    (result,) = _setting_results(run)
    assert '"attribution": false' in result.detail[NOTICE]
    assert not folder.exists()


def test_a_write_the_system_refuses_does_not_fail_the_install(
    harness: str, project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(*_args: object, **_kwargs: object) -> None:
        raise PermissionError("no")

    monkeypatch.setattr(user_setting, "write_bytes_safely", refuse)
    adapter = _ADAPTERS[harness]()
    run = adapter.install({}, project=project)
    (result,) = _setting_results(run)
    assert (result.outcome, result.detail[ADVISORY]) == ("warning", "1")
    assert adapter.is_installed(project=project)


def test_a_record_of_a_write_that_never_happened_removes_nothing(
    harness: str, project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def stop(*_args: object, **_kwargs: object) -> None:
        raise OSError("stopped")

    adapter = _ADAPTERS[harness]()
    with monkeypatch.context() as patch:
        patch.setattr(user_setting, "write_bytes_safely", stop)
        adapter.install({}, project=project)
    _file(harness).write_text('{"theme": "dark"}', encoding="utf-8")
    adapter.uninstall(project=project)
    assert _file(harness).read_text(encoding="utf-8") == '{"theme": "dark"}'


def test_a_damaged_ledger_keeps_the_setting(
    harness: str, project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _ADAPTERS[harness]().install({}, project=project)

    def damaged(_harness: str, **_: object) -> list[install_ledger.LedgerRecord]:
        raise install_ledger.LedgerError("damaged")

    monkeypatch.setattr(user_setting.install_ledger, "read_records", damaged)
    assert user_setting.remove_user_setting(harness) == ()
    assert _load(harness) == _own(harness)


def test_rolling_back_the_only_install_removes_the_setting(
    harness: str, project: Path
) -> None:
    runner = CliRunner()
    scope = ["--harness", harness, "--project", str(project)]
    installed = runner.invoke(main, ["install", *scope])
    assert installed.exit_code == 0, installed.output
    assert _load(harness) == _own(harness)
    rolled = runner.invoke(main, ["rollback", *scope, "--yes"])
    assert rolled.exit_code == 0, rolled.output
    assert not _file(harness).exists()


def test_a_harness_without_a_setting_does_nothing() -> None:
    assert user_setting.add_user_setting("zed") == ()
    assert user_setting.remove_user_setting("zed") == ()


def test_the_guarded_paths_are_the_files_in_the_table(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("APPDATA", raising=False)
    home = Path.home()
    files = {
        "~/" + setting.file(windows=windows).relative_to(home).as_posix()
        for setting in USER_SETTINGS.values()
        for windows in (False, True)
    }
    assert files == set(HOME_PATHS)
