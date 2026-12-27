"""The installers and updaters refuse to move APOTHEM_HOME to an older release.

``install.sh``, ``install.ps1``, ``update.sh`` and ``update.ps1`` read the
version the installed tree's ``pyproject.toml`` declares and stop, before
anything is fetched, when the release they resolved (the newest tag the
remote lists) or were pinned to (``APOTHEM_REF``) is older. A remote that
hides newer tags, or an ``APOTHEM_REF`` set in a shared environment, would
otherwise roll an install back to an older signed release with known bugs.
``--allow-downgrade`` (``-AllowDowngrade``) or ``APOTHEM_ALLOW_DOWNGRADE=1``
lets a user go back on purpose.

Every run gets its own HOME, USERPROFILE, APPDATA, LOCALAPPDATA and git
global config, and a remote that is a local folder (or does not exist, for
runs that should stop before any fetch). The scripts run on this test's
interpreter: its folder leads PATH, and a ``python3`` shim leads it for the
sh scripts.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from tests._shared.bash_resolver import SKIP_REASON, find_test_bash
from tests._shared.git_env import hermetic_git_env
from tests._shared.python_shim import write_python_shim

REPO_ROOT = Path(__file__).resolve().parents[2]
INSTALLER = REPO_ROOT / "scripts" / "installer"
RUN_TIMEOUT_SECONDS = 180
REFUSED = "refusing to downgrade"
# Lines each script prints once it is past the check and fetching.
FETCHING = (
    "Cloning ",
    "Updating clone at ",
    "Updating existing clone at ",
    "Switching the release-archive install",
)
_ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")

Runner = Callable[[dict[str, str], list[str]], subprocess.CompletedProcess[str]]


def _plain(output: str) -> str:
    """Script output as single-spaced words; PowerShell wraps its errors."""
    words = _ANSI_ESCAPE.sub("", output).split()
    return " ".join(word for word in words if word != "|")


def _git(args: list[str], cwd: Path) -> None:
    """Run git in *cwd* without the host's settings; a failure stops the test."""
    result = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        env=hermetic_git_env(),
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr


def _installed(home: Path, version: str, *, clone: bool) -> None:
    """An earlier install of VERSION at HOME: an archive tree, or a clone."""
    (home / "src" / "apothem").mkdir(parents=True)
    (home / "src" / "apothem" / "__init__.py").write_text(
        '"""Fake engine package."""\n', encoding="utf-8"
    )
    (home / "pyproject.toml").write_text(
        f'[project]\nname = "apothem"\nversion = "{version}"\n',
        encoding="utf-8",
        newline="\n",
    )
    if clone:
        _git(["init", "--quiet"], home)
        _git(["add", "-A"], home)
        _git(
            [
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "-c",
                "commit.gpgsign=false",
                "commit",
                "--quiet",
                "-m",
                "installed",
            ],
            home,
        )


def _remote_with_tag(root: Path, tag: str) -> Path:
    """A local repository whose newest release tag is TAG."""
    remote = root / "remote"
    remote.mkdir()
    (remote / "README").write_text("remote\n", encoding="utf-8")
    _git(["init", "--quiet"], remote)
    _git(["add", "README"], remote)
    _git(
        [
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "--quiet",
            "-m",
            "remote",
        ],
        remote,
    )
    _git(["tag", tag], remote)
    return remote


def _env(tmp_path: Path, home: Path, ref: str | None, repo: Path) -> dict[str, str]:
    """Return the environment of an install into *home* from *repo* at *ref*."""
    user = tmp_path / "user"
    user.mkdir(exist_ok=True)
    gitconfig = tmp_path / "gitconfig"
    gitconfig.write_text("", encoding="utf-8")
    env = hermetic_git_env()
    for key in [k for k in env if k.startswith(("APOTHEM_", "XDG_", "PIP_"))]:
        del env[key]
    env.pop("PYTHONPATH", None)
    path_key = next((k for k in env if k.upper() == "PATH"), "PATH")
    env[path_key] = os.pathsep.join(
        [str(Path(sys.executable).parent), env.get(path_key, "")]
    )
    env.update(
        {
            "HOME": str(user),
            "USERPROFILE": str(user),
            "APPDATA": str(user / "AppData" / "Roaming"),
            "LOCALAPPDATA": str(user / "AppData" / "Local"),
            "GIT_CONFIG_GLOBAL": str(gitconfig),
            "PIP_NO_INDEX": "1",
            "PIP_CONFIG_FILE": os.devnull,
            "APOTHEM_HOME": str(home),
            "APOTHEM_REPO": str(repo),
            "APOTHEM_VERIFY": "signature",
            "APOTHEM_SKIP_VERIFY": "1",
        }
    )
    if ref is not None:
        env["APOTHEM_REF"] = ref
    return env


def _staged(name: str, tmp_path: Path) -> Path:
    """A copy of the script outside this checkout, so it fetches its source."""
    staging = tmp_path / "staged"
    staging.mkdir(exist_ok=True)
    copy = staging / name
    shutil.copy2(INSTALLER / name, copy)
    return copy


def _sh(name: str) -> Runner:
    """Return a runner for a shell script; without bash it skips the test."""

    def run(env: dict[str, str], args: list[str]) -> subprocess.CompletedProcess[str]:
        bash = find_test_bash()
        if bash is None:
            pytest.skip(SKIP_REASON)
        script = _staged(name, Path(env["HOME"]).parent)
        if name == "install.sh":
            args = ["--yes", *args]
        # The sh scripts run the first python3 on PATH: this test's one.
        shim_dir = script.parent / "shim"
        shim_dir.mkdir(exist_ok=True)
        write_python_shim(shim_dir / "python3")
        path_key = next((k for k in env if k.upper() == "PATH"), "PATH")
        env = {**env, path_key: os.pathsep.join([str(shim_dir), env[path_key]])}
        return subprocess.run(
            [bash, str(script), *args],
            cwd=str(script.parent),
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=RUN_TIMEOUT_SECONDS,
            check=False,
        )

    return run


def _ps1(name: str) -> Runner:
    """Return a runner for a PowerShell script; without pwsh it skips the test."""

    def run(env: dict[str, str], args: list[str]) -> subprocess.CompletedProcess[str]:
        pwsh = shutil.which("pwsh")
        if pwsh is None:
            pytest.skip("pwsh is not on PATH")
        script = _staged(name, Path(env["HOME"]).parent)
        flags = ["-AllowDowngrade" if a == "--allow-downgrade" else a for a in args]
        if name == "install.ps1":
            flags = ["-Yes", *flags]
        return subprocess.run(
            [
                pwsh,
                "-NoProfile",
                "-NonInteractive",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(script),
                *flags,
            ],
            cwd=str(script.parent),
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=RUN_TIMEOUT_SECONDS,
            check=False,
        )

    return run


# (runner, whether APOTHEM_HOME is a clone). The installers are run on both
# kinds of earlier install; an updater updates only a clone.
SCRIPTS = [
    pytest.param(_sh("install.sh"), False, id="install.sh-archive"),
    pytest.param(_sh("install.sh"), True, id="install.sh-clone"),
    pytest.param(_ps1("install.ps1"), False, id="install.ps1-archive"),
    pytest.param(_ps1("install.ps1"), True, id="install.ps1-clone"),
    pytest.param(_sh("update.sh"), True, id="update.sh"),
    pytest.param(_ps1("update.ps1"), True, id="update.ps1"),
]


@pytest.fixture(autouse=True)
def _needs_git() -> None:
    if shutil.which("git") is None:
        pytest.skip("git is not on PATH")


@pytest.mark.parametrize(("run", "clone"), SCRIPTS)
@pytest.mark.parametrize(
    ("installed", "pinned"),
    [("2.0.0", "v1.9.9"), ("10.0.0", "v9.9.9"), ("1.6.0", "v1.5.0")],
)
def test_a_pinned_older_release_is_refused(
    tmp_path: Path, run: Runner, clone: bool, installed: str, pinned: str
) -> None:
    home = tmp_path / "apothem-home"
    _installed(home, installed, clone=clone)
    env = _env(tmp_path, home, pinned, tmp_path / "no-such-remote")
    result = run(env, [])
    combined = _plain(result.stdout + result.stderr)
    assert result.returncode != 0, combined
    assert REFUSED in combined, combined
    assert f"{pinned} is older than Apothem {installed}" in combined, combined
    assert (
        (home / "pyproject.toml")
        .read_text(encoding="utf-8")
        .endswith(f'version = "{installed}"\n')
    )


@pytest.mark.parametrize(("run", "clone"), SCRIPTS)
def test_an_older_latest_tag_is_refused(
    tmp_path: Path, run: Runner, clone: bool
) -> None:
    """With APOTHEM_REF unset, a remote whose newest tag is older is refused."""
    home = tmp_path / "apothem-home"
    _installed(home, "1.6.0", clone=clone)
    env = _env(tmp_path, home, None, _remote_with_tag(tmp_path, "v1.5.0"))
    result = run(env, [])
    combined = _plain(result.stdout + result.stderr)
    assert result.returncode != 0, combined
    assert "v1.5.0 is older than Apothem 1.6.0" in combined, combined
    assert REFUSED in combined, combined


@pytest.mark.parametrize(("run", "clone"), SCRIPTS)
@pytest.mark.parametrize("how", ["flag", "variable"])
def test_a_downgrade_can_be_allowed(
    tmp_path: Path, run: Runner, clone: bool, how: str
) -> None:
    """The run goes past the check (and then stops at the missing remote)."""
    home = tmp_path / "apothem-home"
    _installed(home, "2.0.0", clone=clone)
    env = _env(tmp_path, home, "v1.9.9", tmp_path / "no-such-remote")
    args: list[str] = []
    if how == "flag":
        args = ["--allow-downgrade"]
    else:
        env["APOTHEM_ALLOW_DOWNGRADE"] = "1"
    result = run(env, args)
    combined = _plain(result.stdout + result.stderr)
    assert REFUSED not in combined, combined
    assert any(line in combined for line in FETCHING), combined
    assert result.returncode != 0, combined


@pytest.mark.parametrize(("run", "clone"), SCRIPTS)
@pytest.mark.parametrize("pinned", ["v2.0.0", "v2.0.1", "v10.0.0"])
def test_the_same_or_a_newer_release_is_not_refused(
    tmp_path: Path, run: Runner, clone: bool, pinned: str
) -> None:
    home = tmp_path / "apothem-home"
    _installed(home, "2.0.0", clone=clone)
    env = _env(tmp_path, home, pinned, tmp_path / "no-such-remote")
    result = run(env, [])
    combined = _plain(result.stdout + result.stderr)
    assert REFUSED not in combined, combined
    assert any(line in combined for line in FETCHING), combined


def test_the_sh_scripts_share_one_check() -> None:
    """update.sh carries install.sh's refuse_downgrade unchanged."""

    def body(text: str) -> str:
        start = text.index("refuse_downgrade() {")
        return text[start : text.index("\n}\n", start)]

    install = (INSTALLER / "install.sh").read_text(encoding="utf-8")
    update = (INSTALLER / "update.sh").read_text(encoding="utf-8")
    assert body(install) == body(update)
    assert "--allow-downgrade) ALLOW_DOWNGRADE=1 ;;" in install
    assert "--allow-downgrade) ALLOW_DOWNGRADE=1 ;;" in update
