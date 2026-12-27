"""The Claude Code adapter follows ``CLAUDE_CONFIG_DIR``.

An install writes into the folder the variable names, says which folder that is
and what set it, and leaves an install in another folder as it is, with a note.
The session-start hook, the conformity gate and ``resolve_root`` keep copies of
the lookup; they must agree with the engine's.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

from apothem.conformity import gate
from apothem.harnesses._shared.install_driver import (
    MaterializationError,
    MaterializationResult,
    MaterializationRun,
)
from apothem.harnesses._shared.install_driver_types import ADVISORY, NOTICE
from apothem.harnesses.claude_code import ClaudeCodeAdapter
from apothem.harnesses.claude_code.verify import recorded_marketplace
from apothem.hooks import session_start_bootstrap
from apothem.hooks.lib import resolve_root
from apothem.lib.claude_config_dir import (
    claude_config_dir,
    claude_config_dir_note,
    claude_config_dir_problem,
    claude_config_dir_source,
)

# The package attribute of the same name is the function.
claude_install = sys.modules[
    ClaudeCodeAdapter.install.__globals__["_install"].__module__
]

_VALUES = [None, "", "  ", "~/claude-two", " ~/claude-two ", "~", "absolute"]


def _tree_bytes(root: Path) -> dict[str, bytes]:
    """Return every file below *root* with its bytes."""
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def _set(monkeypatch: pytest.MonkeyPatch, value: str | None, folder: Path) -> None:
    """Set ``CLAUDE_CONFIG_DIR``: *folder* stands for ``absolute``, None unsets it."""
    if value is None:
        monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    else:
        monkeypatch.setenv(
            "CLAUDE_CONFIG_DIR", str(folder) if value == "absolute" else value
        )


@pytest.mark.parametrize("value", _VALUES)
def test_the_lookup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, value: str | None
) -> None:
    _set(monkeypatch, value, tmp_path / "work")
    home = Path.home()
    expected = {
        "absolute": tmp_path / "work",
        "~": home,
        "~/claude-two": home / "claude-two",
        "": home / ".claude",
    }[(value or "").strip()]

    assert claude_config_dir(home) == expected
    assert ClaudeCodeAdapter().output_path == expected / "settings.json"
    named = bool((value or "").strip())
    assert ("set by CLAUDE_CONFIG_DIR" in claude_config_dir_source()) is named


def test_a_relative_value_is_under_the_current_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", "claude-two")
    assert claude_config_dir(Path.home()) == tmp_path / "claude-two"
    note = claude_config_dir_note(Path.home())
    assert note is not None
    assert note.startswith("CLAUDE_CONFIG_DIR")
    assert str(tmp_path / "claude-two") in note
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", "~/claude-two")
    assert claude_config_dir_note(Path.home()) is None
    assert claude_config_dir_problem(Path.home()) is None


def test_an_install_recorded_in_the_home_folder_can_still_be_removed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A new install there is refused; one an earlier release made is not stuck."""
    home = Path.home()
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", "~")
    adapter = ClaudeCodeAdapter()
    with pytest.raises(MaterializationError, match="CLAUDE_CONFIG_DIR gives"):
        adapter.preview({})
    with monkeypatch.context() as patch:
        patch.setattr(claude_install, "claude_config_dir_problem", lambda home: None)
        adapter.install({})
    assert (home / "settings.json").is_file()
    with pytest.raises(MaterializationError, match="your home folder"):
        adapter.update({})

    assert adapter.is_installed()
    assert adapter.verify()
    adapter.uninstall()
    assert not adapter.is_installed()
    assert not (home / "settings.json").exists()


@pytest.mark.parametrize("value", _VALUES)
def test_every_copy_of_the_lookup_agrees(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, value: str | None
) -> None:
    monkeypatch.delenv(gate.SCOPE_ENV_VAR, raising=False)
    monkeypatch.setattr(gate, "_DEFAULT_CLAUDE_SCOPE", Path.home() / ".claude")
    _set(monkeypatch, value, tmp_path / "work")
    folder = claude_config_dir(Path.home())
    for name in ("hooks", "rules"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    outside = tmp_path / "outside"
    outside.mkdir()

    assert session_start_bootstrap._claude_config_dir() == folder
    assert gate._resolve_scopes()[0] == folder.resolve()
    real = os.path.normcase(os.path.realpath(folder))
    assert gate._hook_scope_roots()[0] == real
    strategy = resolve_root.ResolutionStrategy.for_mode(resolve_root.Mode.HOOKS)
    found = resolve_root._from_home(strategy, None, os.environ)
    assert found == folder.resolve()


def _folder_lines(run: MaterializationRun) -> list[MaterializationResult]:
    return [r for r in run.results if r.operation == "claude_config_dir"]


def test_an_install_follows_the_variable_and_leaves_the_other_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    adapter = ClaudeCodeAdapter()
    first = adapter.install({})
    default = Path.home() / ".claude"
    (line,) = _folder_lines(first)
    assert str(default) in line.detail[NOTICE]
    assert "CLAUDE_CONFIG_DIR is not set" in line.detail[NOTICE]
    before = _tree_bytes(default)

    other = tmp_path / "claude-two"
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(other))
    assert not adapter.is_installed()
    preview = adapter.preview({})
    assert not other.exists()
    second = adapter.install({})

    for run in (preview, second):
        line, advisory = _folder_lines(run)
        assert str(other) in line.detail[NOTICE]
        assert "set by CLAUDE_CONFIG_DIR" in line.detail[NOTICE]
        assert advisory.outcome == "warning"
        assert advisory.detail[ADVISORY] == "1"
        assert str(default) in advisory.message
    assert adapter.verify()
    for name in ("settings.json", "CLAUDE.md", "rules"):
        assert (other / name).exists(), name
    assert _tree_bytes(default) == before

    adapter.uninstall()
    assert not adapter.is_installed()
    assert _tree_bytes(default) == before
    monkeypatch.delenv("CLAUDE_CONFIG_DIR")
    assert adapter.is_installed()
    assert adapter.verify()


def test_two_installs_with_a_data_home_in_the_home_keep_their_own_plugin(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """With the ``user-home`` scope both data homes are one folder.

    The plugin's skills name the ``rules/`` folder of one Claude Code folder,
    so a shared copy would point the first install at the second one's rules.
    """
    profile = {"workspace": {"scope": "user-home", "directory_name": ".work"}}
    adapter = ClaudeCodeAdapter()
    default = Path.home() / ".claude"
    adapter.install(profile)
    assert adapter.verify()
    first = recorded_marketplace(default)
    assert first == Path.home() / ".work" / "plugins" / "claude-code"
    before = {**_tree_bytes(default), **_tree_bytes(first)}

    other = Path.home() / "claude-two"
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(other))
    adapter.install(profile)
    assert adapter.verify()
    second = recorded_marketplace(other)
    assert second.parent == first.parent
    assert second != first
    skills = "".join(
        path.read_text(encoding="utf-8") for path in second.rglob("SKILL.md")
    )
    assert f"{other.as_posix()}/rules/" in skills.replace("\\", "/")
    assert {**_tree_bytes(default), **_tree_bytes(first)} == before

    adapter.uninstall()
    assert not second.exists()
    assert {**_tree_bytes(default), **_tree_bytes(first)} == before
    monkeypatch.delenv("CLAUDE_CONFIG_DIR")
    assert adapter.verify()

    adapter.uninstall()
    assert not first.exists()


def test_a_folder_the_caller_names_gets_no_folder_line(tmp_path: Path) -> None:
    from apothem.harnesses.claude_code.install import install

    run = install(tmp_path / "elsewhere" / "settings.json", {})
    assert _folder_lines(run) == []
