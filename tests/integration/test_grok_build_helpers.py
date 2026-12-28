"""A Grok Build install writes each helper twice, once for each Grok Build app.

``.cursor/agents/`` is for the desktop app and ``.grok/agents/`` for the terminal
app; both hold the same bytes, and an uninstall removes both.
"""

from __future__ import annotations

from pathlib import Path

from apothem.lib.harness_registry import get_harness_entry, load_adapter_class


def _adapter():  # the adapter classes are generated
    return load_adapter_class(get_harness_entry("grok-build"))()


def _project(tmp_path: Path) -> Path:
    project = tmp_path / "project"
    project.mkdir()
    return project


def test_each_helper_is_written_for_both_apps(tmp_path: Path) -> None:
    project = _project(tmp_path)
    _adapter().install({}, project=project)

    desktop = project / ".cursor" / "agents"
    terminal = project / ".grok" / "agents"
    names = sorted(path.name for path in desktop.glob("*.md"))
    assert names
    assert sorted(path.name for path in terminal.glob("*.md")) == names
    for name in names:
        assert (terminal / name).read_bytes() == (desktop / name).read_bytes(), name


def test_the_uninstall_removes_both_helper_folders(tmp_path: Path) -> None:
    project = _project(tmp_path)
    _adapter().install({}, project=project)
    _adapter().uninstall(project=project)

    assert not (project / ".cursor" / "agents").exists()
    assert not (project / ".grok" / "agents").exists()
