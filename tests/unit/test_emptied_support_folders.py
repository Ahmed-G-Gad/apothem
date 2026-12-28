"""A removal takes the support folders it emptied, up to the support folder itself.

:func:`remove_emptied_support_folders` runs after an install or update removes
a file or folder below ``<root>/.apothem/support/`` that it no longer writes.
"""

from __future__ import annotations

from pathlib import Path

from apothem.harnesses._shared.install_driver_retire import (
    remove_emptied_support_folders,
)


def _support(tmp_path: Path) -> Path:
    support = tmp_path / ".apothem" / "support"
    support.mkdir(parents=True)
    return support


def test_the_emptied_folders_go_and_the_support_folder_stays(tmp_path: Path) -> None:
    support = _support(tmp_path)
    hooks = support / "cursor" / "hooks"
    hooks.mkdir(parents=True)

    remove_emptied_support_folders(hooks / "dispatch.py")

    assert not (support / "cursor").exists()
    assert support.is_dir()


def test_a_folder_that_holds_a_file_stays(tmp_path: Path) -> None:
    support = _support(tmp_path)
    hooks = support / "cursor" / "hooks"
    hooks.mkdir(parents=True)
    kept = support / "cursor" / "notes.txt"
    kept.write_text("mine\n", encoding="utf-8")

    remove_emptied_support_folders(hooks / "dispatch.py")

    assert not hooks.exists()
    assert kept.is_file()


def test_a_folder_with_a_file_left_in_it_stays(tmp_path: Path) -> None:
    support = _support(tmp_path)
    hooks = support / "cursor" / "hooks"
    hooks.mkdir(parents=True)
    (hooks / "mine.py").write_text("pass\n", encoding="utf-8")

    remove_emptied_support_folders(hooks / "dispatch.py")

    assert (hooks / "mine.py").is_file()


def test_nothing_goes_while_the_target_is_there(tmp_path: Path) -> None:
    hooks = _support(tmp_path) / "cursor" / "hooks"
    hooks.mkdir(parents=True)
    target = hooks / "lib"
    target.mkdir()

    remove_emptied_support_folders(target)

    assert target.is_dir()


def test_a_target_outside_a_support_folder_is_left_alone(tmp_path: Path) -> None:
    agents = tmp_path / ".claude" / "agents"
    agents.mkdir(parents=True)

    remove_emptied_support_folders(agents / "helper.md")

    assert agents.is_dir()
