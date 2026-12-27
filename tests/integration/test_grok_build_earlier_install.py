"""A Grok Build update or uninstall finishes an install an earlier release recorded.

An earlier release recorded its installs for this tool under the name
``cursor``: its install ledger is ``~/.apothem/state/cursor/ledger.jsonl``, its
hook scripts sit under ``<project>/.apothem/support/cursor/hooks/`` and its
hook entry in ``.cursor/hooks.json`` runs that dispatcher with
``--contract cursor``. Such an install is simulated by installing with the
current release and then moving those three things back to the earlier
names, the bytes unchanged. An update through ``grok-build`` must replace the
hook entry, remove the earlier scripts and fold the earlier ledger into its
own; an uninstall must remove everything the earlier install wrote.

The install also writes each helper twice, once for each Grok Build app:
``.cursor/agents/`` for the desktop app and ``.grok/agents/`` for the terminal
app, with the same bytes.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from apothem.lib import install_ledger
from apothem.lib.harness_registry import get_harness_entry, load_adapter_class

_EARLIER = "cursor"
_HARNESS = "grok_build"


def _adapter():  # the adapter classes are generated
    return load_adapter_class(get_harness_entry("grok-build"))()


def _project(tmp_path: Path) -> Path:
    project = tmp_path / "project"
    project.mkdir()
    return project


def _support(project: Path, name: str) -> Path:
    return project / ".apothem" / "support" / name / "hooks"


def _hook_file(project: Path) -> Path:
    return project / ".cursor" / "hooks.json"


def _commands(project: Path) -> list[str]:
    """Return the command of every Apothem hook in the project's hook file."""
    doc = json.loads(_hook_file(project).read_text(encoding="utf-8"))
    return [
        str(hook["command"])
        for listed in doc["hooks"].values()
        for hook in listed
        if "dispatch.py" in str(hook["command"])
    ]


def _as_earlier_install(project: Path) -> None:
    """Move a current install at *project* back to the earlier release's names."""
    shutil.move(str(_support(project, "grok-build")), str(_support(project, _EARLIER)))
    hook_file = _hook_file(project)
    hook_file.write_text(
        hook_file.read_text(encoding="utf-8")
        .replace("/support/grok-build/hooks/", f"/support/{_EARLIER}/hooks/")
        .replace("--contract grok-build", f"--contract {_EARLIER}"),
        encoding="utf-8",
    )
    current = install_ledger.ledger_path(_HARNESS)
    text = (
        current.read_text(encoding="utf-8")
        .replace(f'"harness":"{_HARNESS}"', f'"harness":"{_EARLIER}"')
        .replace(f'"harness": "{_HARNESS}"', f'"harness": "{_EARLIER}"')
        .replace("grok-build", _EARLIER)
    )
    assert f'"{_EARLIER}"' in text
    earlier = install_ledger.ledger_path(_EARLIER)
    earlier.parent.mkdir(parents=True, exist_ok=True)
    earlier.write_text(text, encoding="utf-8")
    current.unlink()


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


def test_the_earlier_install_is_read_as_a_grok_build_install(tmp_path: Path) -> None:
    project = _project(tmp_path)
    _adapter().install({}, project=project)
    _as_earlier_install(project)

    record = install_ledger.latest_record(_HARNESS, root=project.resolve())
    if record is None:
        record = install_ledger.latest_record(_HARNESS, root=project)
    assert record is not None
    assert record.harness == _HARNESS
    assert any(
        f"/support/{_EARLIER}/hooks" in t.path.replace("\\", "/")
        for t in record.targets
    )


def test_an_update_replaces_what_the_earlier_install_wrote(tmp_path: Path) -> None:
    project = _project(tmp_path)
    _adapter().install({}, project=project)
    _as_earlier_install(project)
    assert _support(project, _EARLIER).is_dir()

    _adapter().update({}, project=project)

    # Every file the earlier install wrote there is gone, and so are the
    # folders that held them; the support folder itself stays.
    assert not _support(project, _EARLIER).exists()
    assert not _support(project, _EARLIER).parent.exists()
    assert (project / ".apothem" / "support").is_dir()
    assert (_support(project, "grok-build") / "dispatch.py").is_file()
    [command] = _commands(project)
    assert "/support/grok-build/hooks/dispatch.py" in command
    assert "--contract grok-build" in command
    # The earlier ledger is folded into this harness's own.
    assert not install_ledger.ledger_path(_EARLIER).exists()
    records = install_ledger.read_records(_HARNESS)
    assert len(records) >= 2
    assert {record.harness for record in records} == {_HARNESS}


def test_an_uninstall_removes_what_the_earlier_install_wrote(tmp_path: Path) -> None:
    project = _project(tmp_path)
    _adapter().install({}, project=project)
    _as_earlier_install(project)

    _adapter().uninstall(project=project)

    assert not _support(project, _EARLIER).exists()
    assert not _hook_file(project).exists()
    assert not (project / ".cursor" / "agents").exists()
    assert not (project / ".grok" / "agents").exists()
    rules = project / ".cursor" / "rules" / "apothem-rules.mdc"
    assert not rules.exists() or "APOTHEM MANAGED BLOCK" not in rules.read_text(
        encoding="utf-8"
    )
