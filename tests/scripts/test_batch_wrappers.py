# SPDX-License-Identifier: MIT

"""The CMD wrappers run the PowerShell script beside them, and only that one.

``install.bat``, ``update.bat`` and ``uninstall.bat`` start PowerShell by its
full path: cmd.exe looks in the current folder before PATH for a bare
program name, so a ``powershell.exe`` or ``powershell.bat`` placed there
would run instead. ``install.bat`` is not a network installer: it needs the
``install.ps1`` beside it (a checkout or an extracted release archive) and
stops when there is none, and the docs site no longer serves the ``.bat``
files on their own, where one downloaded alone would run whatever
``install.ps1`` sat in the download folder.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
INSTALLER = REPO_ROOT / "scripts" / "installer"
WRAPPERS = ("install.bat", "update.bat", "uninstall.bat")
FULL_PATH = r'"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"'


@pytest.mark.parametrize("name", WRAPPERS)
def test_each_wrapper_starts_powershell_by_its_full_path(name: str) -> None:
    lines = (INSTALLER / name).read_text(encoding="utf-8").splitlines()
    commands = [line for line in lines if not line.lower().startswith(("rem", "::"))]
    starts = [line for line in commands if "powershell" in line.lower()]
    assert starts, name
    for line in starts:
        assert line.startswith(FULL_PATH), line


def test_install_bat_is_not_offered_as_a_network_installer() -> None:
    text = (INSTALLER / "install.bat").read_text(encoding="utf-8")
    assert "curl" not in text
    assert "https://" not in text
    assert 'if not exist "%HERE%install.ps1"' in text


def test_the_site_does_not_serve_the_wrappers() -> None:
    workflow = REPO_ROOT / ".github" / "workflows" / "publish-static-site.yml"
    text = workflow.read_text(encoding="utf-8")
    step = text[text.index("Sync canonical install scripts into site/dist/") :]
    step = step[: step.index("- name:")]
    assert "for ext in sh ps1; do" in step
    assert "bat" not in step.replace(".bat", "")


@pytest.mark.parametrize("name", ["install.bat", "update.bat"])
def test_the_wrappers_pass_allow_downgrade_on(name: str) -> None:
    text = (INSTALLER / name).read_text(encoding="utf-8")
    assert "--allow-downgrade" in text


def _cmd_env(tmp_path: Path) -> dict[str, str]:
    """No NoDefaultCurrentDirectoryInExePath, so cmd.exe searches the current
    folder first, as it does by default; its own home folders."""
    env = {
        key: value
        for key, value in os.environ.items()
        if key.lower() != "nodefaultcurrentdirectoryinexepath"
        and not key.startswith("APOTHEM_")
    }
    home = tmp_path / "user"
    home.mkdir()
    env.update(
        {
            "USERPROFILE": str(home),
            "HOME": str(home),
            "APPDATA": str(home / "AppData" / "Roaming"),
            "LOCALAPPDATA": str(home / "AppData" / "Local"),
        }
    )
    return env


requires_windows = pytest.mark.skipif(
    sys.platform != "win32" or shutil.which("cmd") is None,
    reason="runs the CMD wrappers under cmd.exe",
)


@requires_windows
def test_install_bat_runs_its_own_install_ps1_not_a_planted_powershell(
    tmp_path: Path,
) -> None:
    folder = tmp_path / "release"
    folder.mkdir()
    shutil.copy2(INSTALLER / "install.bat", folder / "install.bat")
    ran = tmp_path / "ps1-ran.txt"
    (folder / "install.ps1").write_text(
        f"Set-Content -LiteralPath '{ran}' -Value ($args -join ' ')\n",
        encoding="utf-8",
    )
    planted = tmp_path / "planted-ran.txt"
    (folder / "powershell.bat").write_text(
        f'@echo planted> "{planted}"\n', encoding="utf-8", newline="\r\n"
    )
    result = subprocess.run(
        ["cmd", "/d", "/c", "install.bat", "--allow-downgrade", "--yes"],
        cwd=str(folder),
        env=_cmd_env(tmp_path),
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert not planted.exists(), result.stdout + result.stderr
    assert result.returncode == 0, result.stdout + result.stderr
    assert ran.read_text(encoding="utf-8").split() == ["-AllowDowngrade", "-Yes"]


@requires_windows
def test_install_bat_alone_stops_without_running_anything(tmp_path: Path) -> None:
    """A .bat downloaded on its own finds no install.ps1 beside it."""
    folder = tmp_path / "downloads"
    folder.mkdir()
    shutil.copy2(INSTALLER / "install.bat", folder / "install.bat")
    planted = tmp_path / "planted-ran.txt"
    (folder / "powershell.bat").write_text(
        f'@echo planted> "{planted}"\n', encoding="utf-8", newline="\r\n"
    )
    result = subprocess.run(
        ["cmd", "/d", "/c", "install.bat"],
        cwd=str(folder),
        env=_cmd_env(tmp_path),
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert result.returncode == 1, result.stdout + result.stderr
    assert "install.ps1 is not beside this file" in result.stderr
    assert not planted.exists()
