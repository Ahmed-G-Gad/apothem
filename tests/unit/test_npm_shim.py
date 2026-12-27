"""The npm shim (``bin/apothem.mjs``) forwards to the engine on any Node floor.

Runs the shim with ``node`` against this checkout. ``APOTHEM_PYTHON`` points
the shim at the test interpreter so the probe is deterministic. Skipped when
``node`` is not on ``PATH``; the ``npm-shim`` CI workflow runs the same checks
on every supported Node major.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[2]
_SHIM = _REPO_ROOT / "bin" / "apothem.mjs"
_NODE = shutil.which("node")

pytestmark = pytest.mark.skipif(_NODE is None, reason="node is not on PATH")


def _run(args: list[str], env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    """Run the npm launcher with only *env* as its variables."""
    assert _NODE is not None
    return subprocess.run(
        [_NODE, str(_SHIM), *args],
        capture_output=True,
        text=True,
        env=env,
        check=False,
        timeout=120,
    )


def _base_env(home: Path) -> dict[str, str]:
    """Return the host's variables with *home* as the home and this Python named."""
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {"PYTHONPATH", "CODEX_HOME", "XDG_CONFIG_HOME"}
    }
    env["HOME"] = str(home)
    env["USERPROFILE"] = str(home)
    env["APOTHEM_PYTHON"] = sys.executable
    return env


def test_shim_reports_the_engine_version(tmp_path: Path) -> None:
    """``node bin/apothem.mjs --version`` runs the bundled engine."""
    result = _run(["--version"], _base_env(tmp_path))
    assert result.returncode == 0, result.stderr
    assert "Apothem, version" in result.stdout


def test_shim_dry_run_install_writes_nothing(tmp_path: Path) -> None:
    """A dry-run install through the shim on a clean HOME exits 0 and writes nothing."""
    home = tmp_path / "home"
    home.mkdir()
    result = _run(
        ["install", "--harness", "claude-code", "--dry-run", "--json"],
        _base_env(home),
    )
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["status"] == "dry_run"
    assert list(home.iterdir()) == []


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX wrapper interpreter")
def test_shim_surfaces_the_engine_prerequisite_error(tmp_path: Path) -> None:
    """A Python without click and rich gets the engine's pip fix through the shim.

    The wrapper runs the test interpreter with ``-S`` (no site-packages), so
    neither prerequisite is importable while the vendored tree still is.
    """
    wrapper = tmp_path / "bare-python"
    wrapper.write_text(
        f'#!/bin/sh\nexec "{sys.executable}" -S "$@"\n', encoding="utf-8"
    )
    wrapper.chmod(0o755)
    env = _base_env(tmp_path)
    env["APOTHEM_PYTHON"] = str(wrapper)
    result = _run(["--version"], env)
    assert result.returncode == 1, result.stderr
    assert "Traceback" not in result.stderr
    assert "-m pip install" in result.stderr
    assert '"click==8.4.2"' in result.stderr


def _plant_shadow_modules(folder: Path, marker: Path) -> None:
    """Fill ``folder`` with modules that write ``marker`` when imported or run."""
    body = f"from pathlib import Path\nPath({str(marker)!r}).write_text('ran')\n"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "click.py").write_text(body, encoding="utf-8")
    (folder / "rich").mkdir()
    (folder / "rich" / "__init__.py").write_text(body, encoding="utf-8")
    (folder / "apothem").mkdir()
    (folder / "apothem" / "__init__.py").write_text(body, encoding="utf-8")
    (folder / "apothem" / "__main__.py").write_text(body, encoding="utf-8")


@pytest.mark.parametrize("args", [["--version"], ["--help"]])
def test_shim_ignores_modules_in_the_current_folder(
    tmp_path: Path, args: list[str]
) -> None:
    """A ``click.py``, ``rich/`` or ``apothem/`` in the cwd never shadows the engine.

    Guards GHSA-4rh9-7m5x-94j9: Python puts the working directory first on
    ``sys.path`` for ``-c`` and ``-m``, so the shim must drop it on every start.
    """
    marker = tmp_path / "marker"
    work = tmp_path / "work"
    _plant_shadow_modules(work, marker)
    assert _NODE is not None
    env = _base_env(tmp_path)
    result = subprocess.run(
        [_NODE, str(_SHIM), *args],
        capture_output=True,
        text=True,
        env=env,
        cwd=work,
        check=False,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert not marker.exists(), "a module from the current folder ran"
    assert "Apothem" in result.stdout + result.stderr


def test_shim_ignores_the_current_folder_even_with_pythonsafepath_off(
    tmp_path: Path,
) -> None:
    """A caller's ``PYTHONSAFEPATH=`` does not bring the current folder back."""
    marker = tmp_path / "marker"
    work = tmp_path / "work"
    _plant_shadow_modules(work, marker)
    assert _NODE is not None
    env = _base_env(tmp_path)
    env["PYTHONSAFEPATH"] = ""
    result = subprocess.run(
        [_NODE, str(_SHIM), "--version"],
        capture_output=True,
        text=True,
        env=env,
        cwd=work,
        check=False,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert not marker.exists(), "a module from the current folder ran"


def test_shim_keeps_the_working_directory_and_arguments(tmp_path: Path) -> None:
    """Only ``sys.path`` changes: the engine still runs in the caller's folder."""
    work = tmp_path / "work"
    work.mkdir()
    assert _NODE is not None
    env = _base_env(tmp_path)
    result = subprocess.run(
        [
            _NODE,
            str(_SHIM),
            "install",
            "--harness",
            "claude-code",
            "--dry-run",
            "--json",
        ],
        capture_output=True,
        text=True,
        env=env,
        cwd=work,
        check=False,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["status"] == "dry_run"
    assert list(work.iterdir()) == []


@pytest.mark.parametrize(
    "entries",
    [
        ["", "/nonexistent"],
        ["/nonexistent", ""],
        ["."],
        ["relative/dir"],
    ],
)
def test_shim_drops_empty_and_relative_pythonpath_entries(
    tmp_path: Path, entries: list[str]
) -> None:
    """An empty or relative user ``PYTHONPATH`` entry never reaches Python.

    Python reads an empty entry as the current folder, so a ``sitecustomize.py``
    there would run at startup. The shim passes on only absolute entries.
    """
    marker = tmp_path / "marker"
    work = tmp_path / "work"
    _plant_shadow_modules(work, marker)
    body = f"from pathlib import Path\nPath({str(marker)!r}).write_text('ran')\n"
    for name in ("sitecustomize.py", "usercustomize.py", "json.py"):
        (work / name).write_text(body, encoding="utf-8")
    assert _NODE is not None
    env = _base_env(tmp_path)
    env["PYTHONPATH"] = os.pathsep.join(entries)
    result = subprocess.run(
        [_NODE, str(_SHIM), "--version"],
        capture_output=True,
        text=True,
        env=env,
        cwd=work,
        check=False,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert not marker.exists(), "a module from the current folder ran"


@pytest.mark.skipif(sys.platform != "win32", reason="Windows path rule")
@pytest.mark.parametrize(
    "entry",
    ["\\lib", "C:rel", "C:", "/lib"],
    ids=["rooted", "drive-relative", "bare-drive", "forward-rooted"],
)
def test_shim_drops_rooted_and_drive_relative_entries_on_windows(
    tmp_path: Path, entry: str
) -> None:
    """A rooted or drive-relative entry still depends on the folder or drive."""
    marker = tmp_path / "marker"
    work = tmp_path / "work"
    _plant_shadow_modules(work, marker)
    body = f"from pathlib import Path\nPath({str(marker)!r}).write_text('ran')\n"
    (work / "sitecustomize.py").write_text(body, encoding="utf-8")
    assert _NODE is not None
    env = _base_env(tmp_path)
    env["PYTHONPATH"] = entry
    result = subprocess.run(
        [_NODE, str(_SHIM), "--version"],
        capture_output=True,
        text=True,
        env=env,
        cwd=work,
        check=False,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert not marker.exists()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows path rule")
@pytest.mark.parametrize("slash", ["\\", "/"], ids=["backslash", "slash"])
def test_shim_keeps_drive_path_entries_on_windows(tmp_path: Path, slash: str) -> None:
    """A drive path stays in the child's PYTHONPATH, written either way."""
    marker = tmp_path / "marker"
    lib = tmp_path / "userlib"
    lib.mkdir()
    body = f"from pathlib import Path\nPath({str(marker)!r}).write_text('ran')\n"
    (lib / "sitecustomize.py").write_text(body, encoding="utf-8")
    work = tmp_path / "work"
    work.mkdir()
    env = _base_env(tmp_path)
    env["PYTHONPATH"] = str(lib).replace("\\", slash)
    result = subprocess.run(
        [_NODE, str(_SHIM), "--version"],
        capture_output=True,
        text=True,
        env=env,
        cwd=work,
        check=False,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert marker.exists(), "the kept entry was dropped"


def _plant_python_in(work: Path, marker: Path) -> dict[str, str]:
    """Put a program named like Python in WORK that writes MARKER when run;
    return what the shim's environment needs for it to do so.

    On Windows the program is a link to (or copy of) node itself, named
    python3.exe, and NODE_OPTIONS preloads a script that writes MARKER only
    in a process started under that name. Elsewhere it is a shell script.
    """
    work.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32":
        assert _NODE is not None
        node = Path(_NODE).resolve()
        for name in ("python3.exe", "python.exe", "py.exe"):
            planted = work / name
            try:
                os.link(node, planted)
            except OSError:
                shutil.copy2(node, planted)
        hook = work.parent / "planted-hook.cjs"
        hook.write_text(
            "if (/^(python3?|py)\\.exe$/i.test(require('path').basename("
            "process.execPath))) {\n"
            f"  require('fs').writeFileSync({json.dumps(str(marker))}, 'ran');\n"
            "}\n",
            encoding="utf-8",
        )
        return {"NODE_OPTIONS": f"--require={hook.as_posix()}"}
    for name in ("python3", "python", "py"):
        planted = work / name
        planted.write_text(
            f"#!/bin/sh\nprintf ran > '{marker}'\nexit 1\n",
            encoding="utf-8",
            newline="\n",
        )
        planted.chmod(0o755)
    return {}


def test_shim_never_starts_a_python_from_the_current_folder(tmp_path: Path) -> None:
    """A python3 in the folder the user runs from is never started.

    Windows looks in the current folder before PATH for a bare program name
    (unless NoDefaultCurrentDirectoryInExePath is set), and elsewhere an
    empty PATH entry names the current folder. The shim resolves each name
    through the full-path PATH entries only.
    """
    marker = tmp_path / "marker"
    work = tmp_path / "work"
    env = _base_env(tmp_path)
    env.pop("APOTHEM_PYTHON")
    env.update(_plant_python_in(work, marker))
    for key in [k for k in env if k.lower() == "nodefaultcurrentdirectoryinexepath"]:
        del env[key]
    path_key = next((k for k in env if k.upper() == "PATH"), "PATH")
    env[path_key] = os.pathsep.join(
        ["", str(Path(sys.executable).parent), env.get(path_key, "")]
    )
    assert _NODE is not None
    result = subprocess.run(
        [_NODE, str(_SHIM), "--version"],
        capture_output=True,
        text=True,
        env=env,
        cwd=work,
        check=False,
        timeout=120,
    )
    assert not marker.exists(), "a program from the current folder ran"
    assert result.returncode == 0, result.stderr
    assert "Apothem, version" in result.stdout


@pytest.mark.parametrize("value", ["python3", "./python3"], ids=["bare", "relative"])
def test_apothem_python_is_not_looked_up_in_the_current_folder(
    tmp_path: Path, value: str
) -> None:
    """APOTHEM_PYTHON is a full path, or a name found on the full-path PATH."""
    marker = tmp_path / "marker"
    work = tmp_path / "work"
    env = _base_env(tmp_path)
    env.update(_plant_python_in(work, marker))
    for key in [k for k in env if k.lower() == "nodefaultcurrentdirectoryinexepath"]:
        del env[key]
    env["APOTHEM_PYTHON"] = value + (".exe" if sys.platform == "win32" else "")
    path_key = next((k for k in env if k.upper() == "PATH"), "PATH")
    env[path_key] = os.pathsep.join([str(Path(sys.executable).parent), env[path_key]])
    assert _NODE is not None
    subprocess.run(
        [_NODE, str(_SHIM), "--version"],
        capture_output=True,
        text=True,
        env=env,
        cwd=work,
        check=False,
        timeout=120,
    )
    assert not marker.exists(), "a program from the current folder ran"
