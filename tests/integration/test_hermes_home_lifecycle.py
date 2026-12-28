"""The whole lifecycle runs in the Hermes home that the platform or a variable names.

On native Windows with ``HERMES_HOME`` unset, Hermes reads
``%LOCALAPPDATA%\\hermes``. The platform is a stand-in, so every platform runs
these tests.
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
from apothem.harnesses._shared.install_driver_types import NOTICE
from apothem.harnesses.hermes import HermesAdapter
from apothem.harnesses.hermes.materializer import DISCIPLINES_SKILL
from apothem.lib import hermes_home, install_ledger
from apothem.schemas import profile_minimal_path

_CHECKOUT = Path(__file__).resolve().parents[2]
_OPERATOR = {
    "model": {"default": "operator-model"},
    "skills": {"external_dirs": ["~/team-skills"]},
}
_SENTINEL_VARIABLES = ("HERMES_HOME", "CLAUDE_CONFIG_DIR", "LOCALAPPDATA")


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


def test_the_lifecycle_runs_in_the_windows_default_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    local = Path.home() / "AppData" / "Local"
    monkeypatch.setenv("LOCALAPPDATA", str(local))
    monkeypatch.setattr(hermes_home, "sys", SimpleNamespace(platform="win32"))
    root = local / "hermes"
    install = ("install", "--harness", "hermes", "--profile", _profile(tmp_path))

    _cli(*install)

    (entry,) = _load(root / "config.yaml")["skills"]["external_dirs"]  # type: ignore[index]
    assert Path(entry) == root / ".apothem" / "support" / "skills"
    assert any(Path(entry).glob("*/SKILL.md"))
    assert _last_kind(root) == "install"
    assert not (Path.home() / ".hermes").exists()
    _cli("verify", "--harness", "hermes")

    _cli("rollback", "--harness", "hermes", "--yes")
    assert not (root / "config.yaml").exists()
    assert _last_kind(root) == "rollback"
    # Nobody wrote to the stores the install created, so they go too.
    assert not (root / ".apothem").exists()

    _cli(*install)
    _cli("verify", "--harness", "hermes")
    _cli("uninstall", "--harness", "hermes", "--yes")
    assert not (root / "config.yaml").exists()
    assert not HermesAdapter().is_installed()
    assert _last_kind(root) == "uninstall"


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
    test = test_the_lifecycle_runs_in_the_windows_default_folder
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


def test_uninstall_removes_the_entry_the_install_at_that_root_wrote(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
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
