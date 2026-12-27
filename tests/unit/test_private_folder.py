"""Which folders are a project's, where the user's own text is never written."""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.lib.private_folder import active_roots, project_around


@pytest.mark.parametrize("marker", [".git", ".hg", ".jj", ".svn"])
def test_a_folder_under_version_control_is_in_a_project(
    tmp_path: Path, marker: str
) -> None:
    folder = tmp_path / "project" / "a" / "b"
    assert project_around(folder) is None
    (tmp_path / "project").mkdir()
    # A worktree or submodule has a file there, not a folder.
    (tmp_path / "project" / marker).write_text("gitdir: x")
    assert project_around(folder) == tmp_path / "project"
    assert project_around(tmp_path / "project") == tmp_path / "project"
    assert project_around(tmp_path / "beside") is None


def test_a_link_counts_where_it_leads(tmp_path: Path) -> None:
    project = tmp_path / "project"
    (project / ".git").mkdir(parents=True)
    link = tmp_path / "link"
    link.symlink_to(project, target_is_directory=True)
    assert project_around(link / "tool") == project


def test_the_home_under_version_control_is_the_users_own() -> None:
    home = Path.home()
    (home / ".git").mkdir()
    assert project_around(home / ".tool") is None
    assert project_around(home) is None
    (home / "work" / ".git").mkdir(parents=True)
    assert project_around(home / "work" / "tool") == home / "work"


def test_a_folder_a_tool_was_installed_in_is_a_project(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    args = ["--harness", "zed", "--project", str(project)]
    assert project_around(project / "tool") is None
    assert (
        not CliRunner().invoke(main, ["install", *args, "--include-absent"]).exit_code
    )
    assert active_roots("zed") == [project]
    assert project_around(project / "tool") == project
    assert not CliRunner().invoke(main, ["uninstall", *args, "--yes"]).exit_code
    assert active_roots("zed") == []
    assert project_around(project / "tool") is None
