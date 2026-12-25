"""The Hermes home lookup takes ``HERMES_HOME`` the way Hermes does.

Hermes strips the value, treats a blank one as unset, expands variable
references and a leading ``~``, and defaults to ``%LOCALAPPDATA%\\hermes`` on
native Windows and ``~/.hermes`` elsewhere (``get_process_hermes_home`` in
``hermes_constants.py``). The adapter must agree, or an install writes to a
folder Hermes never reads.
"""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import click
import pytest

from apothem.harnesses._shared.install_driver import MaterializationError
from apothem.harnesses.hermes import HermesAdapter
from apothem.lib import hermes_home as module
from apothem.lib.hermes_home import (
    hermes_home,
    hermes_home_note,
    hermes_home_problem,
    hermes_home_source,
    unread_hermes_home,
)


@pytest.fixture(params=["win32", "linux", "darwin"])
def platform(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> str:
    """Stand in for the platform the lookup reads, and clear the variable."""
    monkeypatch.setattr(module, "sys", SimpleNamespace(platform=request.param))
    monkeypatch.delenv("HERMES_HOME", raising=False)
    return str(request.param)


@pytest.mark.parametrize("blank", [None, "", "   "])
def test_an_unset_or_blank_variable_gives_the_platform_default(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    platform: str,
    blank: str | None,
) -> None:
    if blank is not None:
        monkeypatch.setenv("HERMES_HOME", blank)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    windows = platform == "win32"

    expected = tmp_path / "local" / "hermes" if windows else tmp_path / ".hermes"
    assert hermes_home(tmp_path) == expected
    assert "HERMES_HOME is not set" in hermes_home_source()
    assert unread_hermes_home(tmp_path) == (tmp_path / ".hermes" if windows else None)


@pytest.mark.parametrize("platform", ["win32"], indirect=True)
def test_a_blank_localappdata_falls_back_to_the_folder_in_the_home(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, platform: str
) -> None:
    del platform
    monkeypatch.setenv("LOCALAPPDATA", " ")
    assert hermes_home(tmp_path) == tmp_path / "AppData" / "Local" / "hermes"


@pytest.mark.parametrize(
    "value", ["~/team", " ~/team ", "${APOTHEM_TEST_BASE}/team", "home/../team"]
)
def test_a_set_variable_wins_on_every_platform(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, platform: str, value: str
) -> None:
    del platform
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("APOTHEM_TEST_BASE", str(tmp_path))
    monkeypatch.setenv("HERMES_HOME", value)

    assert hermes_home(tmp_path) == tmp_path / "team"
    assert hermes_home_source() == "set by HERMES_HOME"
    assert unread_hermes_home(tmp_path) is None


def test_a_bare_tilde_is_the_home(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, platform: str
) -> None:
    del platform
    monkeypatch.setenv("HERMES_HOME", "~")
    assert hermes_home(tmp_path) == tmp_path


@pytest.mark.parametrize("platform", ["win32"], indirect=True)
@pytest.mark.parametrize("variable", ["HERMES_HOME", "LOCALAPPDATA"])
def test_a_relative_value_gives_a_full_path_and_a_warning(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, platform: str, variable: str
) -> None:
    del platform
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    assert hermes_home_note(tmp_path) is None
    monkeypatch.setenv(variable, "tools")

    folder = tmp_path / "tools"
    expected = folder if variable == "HERMES_HOME" else folder / "hermes"
    assert hermes_home(tmp_path) == expected
    note = hermes_home_note(tmp_path)
    assert note is not None
    assert note.startswith(variable)
    assert str(folder) in note


def test_a_home_as_wide_as_the_home_folder_is_a_problem(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, platform: str
) -> None:
    del platform
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    assert hermes_home_problem(tmp_path) is None
    for wide in ("~", str(tmp_path.parent), tmp_path.anchor):
        monkeypatch.setenv("HERMES_HOME", wide)
        problem = hermes_home_problem(tmp_path)
        assert problem is not None, wide
        assert problem.startswith("HERMES_HOME")
    for fine in ("~/team", str(tmp_path.parent / "other")):
        monkeypatch.setenv("HERMES_HOME", fine)
        assert hermes_home_problem(tmp_path) is None


def test_the_install_refuses_the_home_folder_and_warns_of_a_relative_value(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = sorted(Path.home().iterdir())
    monkeypatch.setenv("HERMES_HOME", "~")
    with pytest.raises(
        MaterializationError, match=r"HERMES_HOME gives .* home folder"
    ) as refused:
        HermesAdapter().install({})
    assert str(refused.value).endswith("apothem uninstall --harness hermes")
    assert sorted(Path.home().iterdir()) == before

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HERMES_HOME", "team")
    for run in (HermesAdapter().install({}), HermesAdapter().uninstall()):
        (warning,) = [r for r in run.warnings if r.operation == "hermes_home"]
        assert warning.message.startswith("HERMES_HOME is a relative path")


def test_the_adapter_writes_config_yaml_in_that_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HERMES_HOME", str(tmp_path / "team"))
    assert HermesAdapter().output_path == tmp_path / "team" / "config.yaml"


def test_the_uninstall_question_names_each_folder_it_cleans(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from apothem.cli import _cmd_uninstall
    from apothem.harnesses.hermes import uninstall as hermes_uninstall

    home = Path.home() / "hermes-home"
    old = Path.home() / ".hermes"
    monkeypatch.setenv("HERMES_HOME", str(home))
    HermesAdapter().install({})
    adapter = HermesAdapter()
    assert adapter.uninstall_paths() == [home / "config.yaml"]

    monkeypatch.setattr(hermes_uninstall, "recorded_unread_install", lambda _root: old)
    questions: list[str] = []

    def decline(question: str, *, abort: bool) -> None:
        questions.append(question)
        raise click.Abort

    monkeypatch.setattr(click, "confirm", decline)
    with pytest.raises(click.Abort):
        _cmd_uninstall._refuse_or_confirm(
            "hermes", adapter, adapter.output_path, yes=False
        )

    assert questions == [
        f"Remove hermes configuration at {home / 'config.yaml'} and "
        f"{old / 'config.yaml'}?"
    ]
    assert (home / "config.yaml").is_file()
