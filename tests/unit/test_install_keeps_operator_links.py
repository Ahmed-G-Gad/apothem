"""An install that replaces a folder goes around a link the user put in it.

Also covers two neighbors on the same paths: an Apothem-owned or merged file
that is not UTF-8 text, and the warnings a native-config install passes on.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared import install_driver_pathsafety as pathsafety
from apothem.harnesses._shared import install_driver_treeops as treeops
from apothem.harnesses._shared.install_driver_apply import apply_merge_tree_entries
from apothem.harnesses._shared.install_driver_keptlinks import kept_link_warnings
from apothem.harnesses._shared.install_driver_merge import write_text_safely
from apothem.harnesses._shared.install_driver_planvalidation import make_ignore
from apothem.harnesses._shared.install_driver_removal import (
    surgically_remove_materialized_config,
)
from apothem.harnesses.qwen_code import install as qwen_install
from apothem.lib.propagation import InstallEntry

_IGNORE = make_ignore([], [])


def _link_folder(link: Path, target: Path) -> None:
    """Make *link* lead to *target*: a symbolic link, or a junction on Windows."""
    target.mkdir(parents=True, exist_ok=True)
    try:
        link.symlink_to(target, target_is_directory=True)
    except OSError:
        if sys.platform != "win32":
            pytest.skip("this host cannot create a folder link")
        import _winapi  # Windows only; a junction needs no privilege

        _winapi.CreateJunction(str(target), str(link))


@pytest.fixture
def linked(tmp_path: Path) -> tuple[Path, Path, Path]:
    """An installed folder holding an old file and a link, and what the link leads to."""
    root = tmp_path / "home" / ".tool"
    old = root / "support" / "alpha"
    old.mkdir(parents=True)
    (old / "old.md").write_text("old\n", "utf-8")
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "mine.md").write_text("mine\n", "utf-8")
    _link_folder(old / "notes", outside)
    return root, old, outside


def _assert_link_untouched(old: Path, outside: Path) -> None:
    assert (old / "notes" / "mine.md").read_text("utf-8") == "mine\n"
    assert [path.name for path in outside.iterdir()] == ["mine.md"]
    assert not (old / "old.md").exists()


def test_a_changed_support_folder_is_copied_around_a_link(
    linked: tuple[Path, Path, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root, old, outside = linked
    package = tmp_path / "package"
    source = package / "support" / "alpha"
    (source / "notes").mkdir(parents=True)
    (source / "new.md").write_text("new\n", "utf-8")
    (source / "notes" / "ours.md").write_text("ours\n", "utf-8")
    monkeypatch.setattr(install_driver, "APOTHEM_SRC", package)
    entry = InstallEntry("support/", "${HARNESS_ROOT}/support/", "merge_tree_entries")
    results = apply_merge_tree_entries(entry, _IGNORE, [], harness_root=root)
    assert [result.outcome for result in results] == ["updated"]
    assert (old / "new.md").read_text("utf-8") == "new\n"
    _assert_link_untouched(old, outside)
    assert [Path(note.path) for note in kept_link_warnings(results)] == [old / "notes"]


@pytest.mark.parametrize("staged", [False, True])
def test_a_generated_folder_is_written_around_a_link(
    linked: tuple[Path, Path, Path], staged: bool
) -> None:
    root, old, outside = linked
    result = treeops._write_generated_directory(
        old,
        {"SKILL.md": b"new\n", "notes/ours.md": b"ours\n"},
        root=root,
        harness_name="manual",
        operation="native_skills",
        source=root,
        allowed_root=root.parent,
        staged=staged,
    )
    assert result.outcome == "updated", result.message
    assert (old / "SKILL.md").read_bytes() == b"new\n"
    _assert_link_untouched(old, outside)
    assert [Path(note.path) for note in kept_link_warnings([result])] == [old / "notes"]
    assert [path.name for path in old.parent.iterdir()] == ["alpha"]


@pytest.mark.parametrize("staged", [False, True])
def test_a_link_whose_name_differs_only_in_case_is_not_written_through(
    linked: tuple[Path, Path, Path], staged: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    """macOS ignores case on disk, and ``os.path.normcase`` there does not."""
    root, old, outside = linked
    if not (old / "NOTES").exists():
        pytest.skip("this volume tells case apart")
    monkeypatch.setattr(pathsafety, "_lexical_key", lambda path: os.path.normpath(path))
    result = treeops._write_generated_directory(
        old,
        {"SKILL.md": b"new\n", "NOTES/ours.md": b"ours\n"},
        root=root,
        harness_name="manual",
        operation="native_skills",
        source=root,
        allowed_root=root.parent,
        staged=staged,
    )
    assert result.outcome == "updated", result.message
    assert (old / "SKILL.md").read_bytes() == b"new\n"
    _assert_link_untouched(old, outside)


def test_an_owned_json_file_that_is_not_utf8_is_backed_up_and_replaced(
    tmp_path: Path,
) -> None:
    target = tmp_path / "home" / ".tool" / "plugin.json"
    target.parent.mkdir(parents=True)
    old = '{"name": "x"}'.encode("utf-16")
    target.write_bytes(old)
    result = write_text_safely(
        target,
        '{"name": "apothem"}',
        install_root=target.parent,
        harness_name="manual",
        allowed_root=target.parent.parent,
    )
    assert result.outcome == "updated"
    assert json.loads(target.read_text("utf-8")) == {"name": "apothem"}
    assert result.backup_path is not None
    assert Path(result.backup_path).read_bytes() == old


def test_an_uninstall_reports_a_config_that_is_not_utf8(tmp_path: Path) -> None:
    target = tmp_path / "home" / ".tool" / "opencode.json"
    target.parent.mkdir(parents=True)
    old = '{"model": "x"}'.encode("utf-16")
    target.write_bytes(old)
    result = surgically_remove_materialized_config(
        target,
        "{}",
        install_root=target.parent,
        harness_name="opencode",
        allowed_root=target.parent.parent,
        relocated=lambda _owned, _text: (),
    )
    assert result is not None
    assert "UTF-8" in result.message
    assert target.read_bytes() == old


def test_a_native_config_install_passes_on_the_warning_about_a_kept_link(
    tmp_path: Path,
) -> None:
    config = tmp_path / "home" / ".tool" / "settings.json"
    qwen_install.install(config, {})
    link = config.parent / "skills" / "plan-suite" / "notes"
    skill = link.parent / "SKILL.md"
    skill.write_text("edited\n", encoding="utf-8")  # so the folder is written again
    _link_folder(link, tmp_path / "outside")
    run = qwen_install.install(config, {})
    assert str(link) in [note.path for note in run.warnings]
    # The capability warnings the support pass repeats are listed once.
    rows = [(note.operation, note.path, note.message) for note in run.warnings]
    assert len(rows) == len(set(rows))
