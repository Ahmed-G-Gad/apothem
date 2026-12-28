"""The POSIX installers never take code from the folder they run in.

Two classes of fault are covered, each on ``scripts/installer/install.sh``
and, where it applies, ``scripts/installer/update.sh``:

- **A local tree from the current folder.** The documented one-liner pipes
  install.sh into ``sh``, so ``$0`` is the shell's name, not the script. An
  installer that fell back to the current folder then would source
  ``<cwd>/../../src/apothem/hooks/lib/find-python.sh``, look in the parent
  folders for an Apothem-shaped tree, and install and run it unverified. A
  local tree is used only when ``APOTHEM_SOURCE`` names it or when the script
  runs by path from its own checkout.
- **Modules from the current folder.** ``python -c`` puts ``''`` first on
  ``sys.path`` and ``python -m`` puts the working directory there, so a
  ``click.py`` or an ``apothem/`` package in the current folder would run
  instead of the real one in the dependency probe, the engine runs, the
  installed ``apothem`` shim, update.sh, uninstall.sh and the pip start of the
  dependency auto-install. Each start sets ``PYTHONSAFEPATH=1`` and drops
  a leading ``''`` itself, and keeps only the absolute entries of the user's
  ``PYTHONPATH``: an empty or relative entry is the current folder too.
- **A git repository around the current folder.** ``git ls-remote`` and
  ``git clone`` read the config of a repository they run inside, and that
  config can make git run a program. They run from an empty folder.

Every planted file writes a marker when it runs; each test asserts that no
marker appears. A fake checkout carries a fake engine
(``src/apothem/__main__.py``) that records the arguments and the working
directory it was started with, so the tests also show that the engine sees
the user's arguments and folder unchanged.

The fetched path uses the fixtures of ``test_installer_release_mode.py``: a
``file://`` release, a stub cosign and a stub gpg, in a dry run. The scripts
run on the interpreter running these tests (``tests._shared.python_shim``),
which must import click and rich.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import cast

import pytest

from tests._shared.git_env import hermetic_git_env
from tests._shared.python_shim import write_python_shim
from tests._shared.release_fixture import (
    MAINTAINER_FINGERPRINT,
    good_signature_status,
    write_stub_gpg,
)
from tests.integration.test_installer_release_mode import (
    COSIGN_OK_MARKER,
    TAG,
    TAG_OK_MARKER,
    _release,
    _stub_cosign,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
INSTALLER = REPO_ROOT / "scripts" / "installer" / "install.sh"
UPDATER = REPO_ROOT / "scripts" / "installer" / "update.sh"
UNINSTALLER = REPO_ROOT / "scripts" / "installer" / "uninstall.sh"

LOCAL_CHECKOUT_MARKER = "Using local checkout"
SHIM_FULL_PATH_MARKER = "Until then, run the apothem command by its full path:"
SAFE_FORM_MARKER = (
    "Run the engine from the bundled source (self-contained — no package"
    " installation; the current folder is kept off sys.path):"
)
# The user PYTHONPATH values each module-shadowing test runs under: unset, a
# leading empty entry, a trailing empty entry, and a relative entry. Python
# turns each of the last three into the current folder.
USER_PYTHONPATHS = [
    pytest.param(None, id="pythonpath-unset"),
    pytest.param(":/nonexistent", id="pythonpath-leading-empty"),
    pytest.param("/nonexistent:", id="pythonpath-trailing-empty"),
    pytest.param(".", id="pythonpath-relative"),
]
EXPLICIT_SOURCE_MARKER = "Using explicit source"
BARE_NAME_NOTE = (
    "Not using a checkout: to install from one, run this script as ./install.sh"
    " or by its full path, or set APOTHEM_SOURCE."
)
RUN_TIMEOUT_SECONDS = 120

pytestmark = pytest.mark.skipif(
    shutil.which("sh") is None
    or shutil.which("curl") is None
    or sys.platform == "win32",
    reason="exercises the POSIX install.sh and update.sh; the ps1 counterparts cover Windows",
)

# A find-python.sh locator that records that it was sourced.
_LOCATOR = """\
touch '{marker}'
find_real_python() {{ touch '{marker}'; return 1; }}
"""

# A Python module that records that it ran.
_MARKER_MODULE = """\
from pathlib import Path
Path({marker!r}).write_text("ran", encoding="utf-8")
"""

# The fake engine: records sys.argv and the working directory. It imports
# click and json, two of the names the current folder plants.
_FAKE_ENGINE = """\
import json
import os
import sys

import click  # noqa: F401
with open(os.environ["FAKE_ENGINE_RECORD"], "a", encoding="utf-8") as record:
    record.write(json.dumps({"argv": sys.argv[1:], "cwd": os.getcwd()}) + "\\n")
"""


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _plant_tree(root: Path, marker: Path) -> Path:
    """Make ROOT an Apothem-shaped tree whose locator and engine mark MARKER."""
    _write(root / "pyproject.toml", '[project]\nname = "planted"\n')
    _write(
        root / "src" / "apothem" / "hooks" / "lib" / "find-python.sh",
        _LOCATOR.format(marker=marker),
    )
    _write(root / "src" / "apothem" / "__init__.py", "")
    _write(
        root / "src" / "apothem" / "__main__.py",
        _MARKER_MODULE.format(marker=str(marker)),
    )
    return root


def _plant_modules(folder: Path, marker: Path) -> Path:
    """Put modules in FOLDER that mark MARKER when imported: the site hooks
    (sitecustomize, usercustomize), json, click, rich, apothem and pip.

    sitecustomize.py runs only when the folder is on sys.path while Python
    starts, so it catches an empty or relative PYTHONPATH entry that a ``-c``
    program's own sys.path fix comes too late for.
    """
    module = _MARKER_MODULE.format(marker=str(marker))
    for name in ("sitecustomize.py", "usercustomize.py", "json.py", "click.py"):
        _write(folder / name, module)
    for package in ("rich", "apothem", "pip"):
        _write(folder / package / "__init__.py", module)
        _write(folder / package / "__main__.py", module)
    return folder


def _fake_checkout(root: Path, *, locator_marker: Path | None = None) -> Path:
    """A checkout with install.sh in place and a fake engine."""
    _write(root / "pyproject.toml", '[project]\nname = "fake-checkout"\n')
    installer = root / "scripts" / "installer" / "install.sh"
    installer.parent.mkdir(parents=True)
    shutil.copy2(INSTALLER, installer)
    _write(root / "src" / "apothem" / "__init__.py", "")
    _write(root / "src" / "apothem" / "__main__.py", _FAKE_ENGINE)
    _write(
        root / "src" / "apothem" / "schemas" / "profile.example.yaml",
        "identity: {}\n",
    )
    if locator_marker is not None:
        # A locator that marks it was used, then finds the test's interpreter.
        _write(
            root / "src" / "apothem" / "hooks" / "lib" / "find-python.sh",
            f"find_real_python() {{ touch '{locator_marker}'; command -v python3; }}\n",
        )
    return root


def _env(
    tmp_path: Path, *, pythonpath: str | None = None, **extra: str
) -> dict[str, str]:
    """An environment with an isolated HOME, no pip index, a python3 that is
    the test's interpreter, and PYTHONPATH set to PYTHONPATH when given."""
    home = tmp_path / "home"
    home.mkdir(exist_ok=True)
    (tmp_path / "temp").mkdir(exist_ok=True)
    shim_dir = tmp_path / "python-shim"
    shim_dir.mkdir(exist_ok=True)
    write_python_shim(shim_dir / "python3")
    env = {k: v for k, v in hermetic_git_env().items() if not k.startswith("APOTHEM_")}
    for key in [k for k in env if k.startswith(("PIP_", "PYTHON"))]:
        del env[key]
    env.pop("XDG_CONFIG_HOME", None)
    env.update(
        {
            "HOME": str(home),
            "TMPDIR": str(tmp_path / "temp"),
            "PIP_NO_INDEX": "1",
            "PIP_CONFIG_FILE": os.devnull,
            "PATH": f"{shim_dir}{os.pathsep}{env.get('PATH', os.defpath)}",
            "APOTHEM_HOME": str(tmp_path / "apothem-home"),
            "APOTHEM_BIN_DIR": str(tmp_path / "bin"),
            "FAKE_ENGINE_RECORD": str(tmp_path / "engine-record.jsonl"),
        }
    )
    if pythonpath is not None:
        env["PYTHONPATH"] = pythonpath
    env.update(extra)
    return env


def _engine_calls(tmp_path: Path) -> list[dict[str, object]]:
    """Each engine run, without the ``harnesses detect`` tool check the
    installer makes before an install."""
    record = tmp_path / "engine-record.jsonl"
    if not record.exists():
        return []
    calls = [
        json.loads(line) for line in record.read_text(encoding="utf-8").splitlines()
    ]
    return [call for call in calls if call["argv"][:2] != ["harnesses", "detect"]]


def _run(
    args: list[str],
    *,
    cwd: Path,
    env: dict[str, str],
    stdin_file: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run a script with an empty standard input, or with *stdin_file* on it."""
    if stdin_file is None:
        return subprocess.run(
            args,
            cwd=str(cwd),
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=RUN_TIMEOUT_SECONDS,
            check=False,
        )
    with stdin_file.open("rb") as script:
        return subprocess.run(
            args,
            cwd=str(cwd),
            env=env,
            stdin=script,
            capture_output=True,
            text=True,
            timeout=RUN_TIMEOUT_SECONDS,
            check=False,
        )


@pytest.fixture(autouse=True)
def _require_click_and_rich() -> None:
    """Skip when the interpreter lacks the two packages the installer needs."""
    probe = subprocess.run(
        [sys.executable, "-c", "import click, rich"],
        capture_output=True,
        text=True,
        check=False,
    )
    if probe.returncode != 0:
        pytest.skip(f"{sys.executable} cannot import click and rich")


# A local tree from the current folder (GHSA-799g-h543-w5gg)


def _piped_release_env(tmp_path: Path) -> dict[str, str]:
    """The environment for a piped dry run against the fixture release."""
    base = _release(
        tmp_path,
        extra={
            "src/apothem/__main__.py": _FAKE_ENGINE.encode("utf-8"),
            "src/apothem/schemas/profile.example.yaml": b"identity: {}\n",
        },
    )
    cosign_dir = _stub_cosign(tmp_path)
    env = _env(
        tmp_path,
        APOTHEM_RELEASE_BASE=base.as_uri(),
        APOTHEM_REF=TAG,
        APOTHEM_REPO=str(tmp_path / "fixture-repo"),
        APOTHEM_VERIFY="release",
    )
    # The installer clears GIT_CONFIG_GLOBAL, so the stub gpg is named in the
    # isolated HOME's own .gitconfig (GIT_CONFIG_GLOBAL names it too).
    gitconfig = Path(env["HOME"]) / ".gitconfig"
    shutil.copyfile(
        write_stub_gpg(
            tmp_path / "stub-gpg", good_signature_status(MAINTAINER_FINGERPRINT)
        ),
        gitconfig,
    )
    env["GIT_CONFIG_GLOBAL"] = str(gitconfig)
    env["PATH"] = f"{cosign_dir}{os.pathsep}{env['PATH']}"
    return env


@pytest.mark.parametrize(
    "where",
    [
        pytest.param(("scripts", "installer"), id="locator-two-levels-up"),
        pytest.param(("work",), id="tree-in-a-parent-folder"),
        pytest.param((), id="tree-is-the-current-folder"),
    ],
)
def test_a_piped_install_ignores_a_tree_around_the_current_folder(
    tmp_path: Path, where: tuple[str, ...]
) -> None:
    """``sh < install.sh`` from inside a planted tree neither sources its
    locator nor installs it: the run takes the fetched, verified path."""
    marker = tmp_path / "planted-ran"
    planted = _plant_tree(tmp_path / "planted", marker)
    cwd = planted.joinpath(*where)
    cwd.mkdir(parents=True, exist_ok=True)
    env = _piped_release_env(tmp_path)

    result = _run(
        ["sh", "-s", "--", "--dry-run", "--yes"],
        cwd=cwd,
        env=env,
        stdin_file=INSTALLER,
    )

    combined = result.stdout + result.stderr
    assert not marker.exists(), combined
    assert LOCAL_CHECKOUT_MARKER not in combined, combined
    assert TAG_OK_MARKER in combined, combined
    assert COSIGN_OK_MARKER in combined, combined
    assert result.returncode == 0, combined


def test_running_by_path_from_a_checkout_uses_that_checkout(tmp_path: Path) -> None:
    """``sh <checkout>/scripts/installer/install.sh`` still installs from its
    own checkout, with that checkout's locator, from any folder."""
    locator_marker = tmp_path / "own-locator-used"
    checkout = _fake_checkout(tmp_path / "checkout", locator_marker=locator_marker)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()

    result = _run(
        ["sh", str(checkout / "scripts" / "installer" / "install.sh"), "--dry-run"],
        cwd=elsewhere,
        env=_env(tmp_path),
    )

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert f"{LOCAL_CHECKOUT_MARKER}: {checkout.resolve()}" in combined, combined
    assert locator_marker.exists(), combined
    calls = _engine_calls(tmp_path)
    assert [call["argv"][:1] for call in calls] == [["install"]], calls


def test_running_by_a_relative_path_inside_the_checkout_uses_it(tmp_path: Path) -> None:
    """``sh ./install.sh`` from the checkout's scripts/installer folder uses it."""
    checkout = _fake_checkout(tmp_path / "checkout")
    folder = checkout / "scripts" / "installer"

    result = _run(["sh", "./install.sh", "--dry-run"], cwd=folder, env=_env(tmp_path))

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert f"{LOCAL_CHECKOUT_MARKER}: {checkout.resolve()}" in combined, combined


def test_a_copy_outside_a_checkout_is_not_a_checkout(tmp_path: Path) -> None:
    """install.sh copied into an Apothem-shaped folder that is not its own
    scripts/installer folder does not adopt the folder around it."""
    marker = tmp_path / "planted-ran"
    planted = _plant_tree(tmp_path / "planted", marker)
    copy = planted / "install.sh"
    shutil.copy2(INSTALLER, copy)
    env = _piped_release_env(tmp_path)

    result = _run(["sh", str(copy), "--dry-run", "--yes"], cwd=planted, env=env)

    combined = result.stdout + result.stderr
    assert not marker.exists(), combined
    assert LOCAL_CHECKOUT_MARKER not in combined, combined
    assert TAG_OK_MARKER in combined, combined


def test_apothem_source_still_names_a_local_tree_for_a_piped_run(
    tmp_path: Path,
) -> None:
    """A piped run with APOTHEM_SOURCE installs that tree, skipping the fetch."""
    checkout = _fake_checkout(tmp_path / "checkout")
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()

    result = _run(
        ["sh", "-s", "--", "--dry-run"],
        cwd=elsewhere,
        env=_env(tmp_path, APOTHEM_SOURCE=str(checkout)),
        stdin_file=INSTALLER,
    )

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert f"{EXPLICIT_SOURCE_MARKER}: {checkout.resolve()}" in combined, combined
    assert [call["argv"][:1] for call in _engine_calls(tmp_path)] == [["install"]]


# Modules from the current folder (GHSA-4rh9-7m5x-94j9)


@pytest.mark.parametrize("pythonpath", USER_PYTHONPATHS)
def test_install_probe_engine_and_shim_ignore_modules_in_the_current_folder(
    tmp_path: Path, pythonpath: str | None
) -> None:
    """The dependency probe, the engine's install and verify runs, and the
    installed shim all run with the planted modules in the current folder,
    and none of them runs, whatever the user's PYTHONPATH; the engine sees the
    user's arguments and folder."""
    marker = tmp_path / "shadow-ran"
    workdir = _plant_modules(tmp_path / "workdir", marker)
    checkout = _fake_checkout(tmp_path / "checkout")
    env = _env(tmp_path, pythonpath=pythonpath, APOTHEM_SOURCE=str(checkout))

    result = _run(["sh", str(INSTALLER)], cwd=workdir, env=env)

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert not marker.exists(), combined
    calls = _engine_calls(tmp_path)
    assert [call["argv"][:1] for call in calls] == [["install"], ["verify"]], calls
    assert all(call["cwd"] == str(workdir.resolve()) for call in calls), calls

    shim = tmp_path / "bin" / "apothem"
    assert shim.is_file(), combined
    shim_result = _run([str(shim), "doctor", "--json", "a b", ""], cwd=workdir, env=env)

    assert shim_result.returncode == 0, shim_result.stderr
    assert not marker.exists(), shim_result.stdout + shim_result.stderr
    last = _engine_calls(tmp_path)[-1]
    assert last == {
        "argv": ["doctor", "--json", "a b", ""],
        "cwd": str(workdir.resolve()),
    }


@pytest.mark.parametrize("pythonpath", USER_PYTHONPATHS)
def test_update_ignores_modules_in_the_current_folder(
    tmp_path: Path, pythonpath: str | None
) -> None:
    """update.sh's dependency probe and engine run ignore the planted modules
    in the current folder, whatever the user's PYTHONPATH."""
    marker = tmp_path / "shadow-ran"
    workdir = _plant_modules(tmp_path / "workdir", marker)
    checkout = _fake_checkout(tmp_path / "checkout")
    profile = tmp_path / "profile.yaml"
    profile.write_text("identity: {}\n", encoding="utf-8")
    env = _env(
        tmp_path,
        pythonpath=pythonpath,
        APOTHEM_SOURCE=str(checkout),
        APOTHEM_PROFILE=str(profile),
    )

    result = _run(["sh", str(UPDATER)], cwd=workdir, env=env)

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert not marker.exists(), combined
    calls = _engine_calls(tmp_path)
    assert [call["argv"][:1] for call in calls] == [["update"]], calls
    assert calls[0]["cwd"] == str(workdir.resolve()), calls


@pytest.mark.parametrize("pythonpath", USER_PYTHONPATHS)
def test_uninstall_ignores_modules_in_the_current_folder(
    tmp_path: Path, pythonpath: str | None
) -> None:
    """uninstall.sh's engine run ignores the planted modules in the current
    folder, whatever the user's PYTHONPATH, and sees the user's folder."""
    marker = tmp_path / "shadow-ran"
    workdir = _plant_modules(tmp_path / "workdir", marker)
    checkout = _fake_checkout(tmp_path / "checkout")
    env = _env(tmp_path, pythonpath=pythonpath, APOTHEM_SOURCE=str(checkout))

    result = _run(["sh", str(UNINSTALLER), "--yes"], cwd=workdir, env=env)

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert not marker.exists(), combined
    calls = _engine_calls(tmp_path)
    assert [call["argv"] for call in calls] == [
        ["uninstall", "--harness", "claude-code", "--yes"]
    ], calls
    assert calls[0]["cwd"] == str(workdir.resolve()), calls


@pytest.mark.parametrize("pythonpath", USER_PYTHONPATHS[1:])
def test_the_installed_shim_drops_empty_and_relative_pythonpath_entries(
    tmp_path: Path, pythonpath: str
) -> None:
    """The shim filters the user's PYTHONPATH when it runs, not when it is
    written: installed with PYTHONPATH unset, it is later run under a
    PYTHONPATH with an empty or relative entry, and nothing in the current
    folder runs."""
    marker = tmp_path / "shadow-ran"
    workdir = _plant_modules(tmp_path / "workdir", marker)
    checkout = _fake_checkout(tmp_path / "checkout")
    install = _run(
        ["sh", str(INSTALLER)],
        cwd=tmp_path,
        env=_env(tmp_path, APOTHEM_SOURCE=str(checkout)),
    )
    assert install.returncode == 0, install.stdout + install.stderr

    shim = tmp_path / "bin" / "apothem"
    result = _run(
        [str(shim), "doctor"],
        cwd=workdir,
        env=_env(tmp_path, pythonpath=pythonpath),
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert not marker.exists(), result.stdout + result.stderr
    assert _engine_calls(tmp_path)[-1] == {
        "argv": ["doctor"],
        "cwd": str(workdir.resolve()),
    }


def test_the_shim_keeps_absolute_pythonpath_entries_after_the_engine(
    tmp_path: Path,
) -> None:
    """An absolute entry of the user's PYTHONPATH still reaches the engine,
    after the engine's own paths."""
    checkout = _fake_checkout(tmp_path / "checkout")
    install = _run(
        ["sh", str(INSTALLER)],
        cwd=tmp_path,
        env=_env(tmp_path, APOTHEM_SOURCE=str(checkout)),
    )
    assert install.returncode == 0, install.stdout + install.stderr
    extra = tmp_path / "user-site"
    _write(extra / "apothem_user_probe.py", "")
    probe = tmp_path / "probe"
    probe.mkdir()
    shim = (tmp_path / "bin" / "apothem").read_text(encoding="utf-8")
    # Make the shim print sys.path and stop before it starts the engine.
    (probe / "apothem").write_text(
        shim.replace(
            "import runpy;",
            "print(chr(10).join(sys.path)); raise SystemExit(0);",
        ),
        encoding="utf-8",
        newline="\n",
    )
    (probe / "apothem").chmod(0o755)

    result = _run(
        [str(probe / "apothem")],
        cwd=tmp_path,
        env=_env(tmp_path, pythonpath=f":{extra}:relative:"),
    )

    assert result.returncode == 0, result.stderr
    path = result.stdout.splitlines()
    engine_src = str(checkout.resolve() / "src")
    assert engine_src in path, (engine_src, path)
    assert str(extra) in path, (extra, path)
    assert path.index(engine_src) < path.index(str(extra)), path
    assert "" not in path, path
    assert not any(entry.endswith("/relative") for entry in path), path
    assert str(tmp_path) not in path, path


def test_the_pip_start_ignores_a_pip_package_in_the_current_folder(
    tmp_path: Path,
) -> None:
    """The dependency auto-install starts pip from the interpreter's own
    site-packages, never a pip/ package in the current folder.

    click is made unimportable by a python3 wrapper that puts a folder whose
    click.py raises ImportError first on PYTHONPATH, so --yes reaches pip,
    which has no index and fails; the planted pip must not run."""
    marker = tmp_path / "shadow-ran"
    workdir = _plant_modules(tmp_path / "workdir", marker)
    checkout = _fake_checkout(tmp_path / "checkout")
    blocker = tmp_path / "no-click"
    _write(blocker / "click.py", "raise ImportError('click hidden by the test')\n")
    env = _env(tmp_path, APOTHEM_SOURCE=str(checkout))
    wrapper_dir = tmp_path / "python-wrapper"
    wrapper_dir.mkdir()
    real = Path(sys.executable).as_posix()
    (wrapper_dir / "python3").write_text(
        "#!/bin/sh\n"
        f'PYTHONPATH="{blocker}${{PYTHONPATH:+:${{PYTHONPATH}}}}" exec "{real}" "$@"\n',
        encoding="utf-8",
        newline="\n",
    )
    (wrapper_dir / "python3").chmod(0o755)
    env["PATH"] = f"{wrapper_dir}{os.pathsep}{env['PATH']}"

    result = _run(["sh", str(INSTALLER), "--yes"], cwd=workdir, env=env)

    combined = result.stdout + result.stderr
    assert "Missing Python prerequisites" in combined, combined
    assert "Installing click==" in combined or "pip is unavailable" in combined, (
        combined
    )
    assert not marker.exists(), combined
    assert result.returncode != 0, combined


def _poison_git_config(folder: Path, marker: Path, repo: Path) -> None:
    """Make FOLDER a git repository whose config rewrites REPO to an ext::
    command that writes MARKER."""
    folder.mkdir(parents=True, exist_ok=True)
    env = hermetic_git_env()
    for args in (
        ["init", "--quiet"],
        ["config", "protocol.ext.allow", "always"],
        ["config", f"url.ext::sh -c touch% {marker}% #.insteadOf", str(repo)],
    ):
        subprocess.run(
            ["git", *args],
            cwd=str(folder),
            env=env,
            check=True,
            capture_output=True,
        )


def test_git_ignores_a_repository_around_the_current_folder(
    tmp_path: Path,
) -> None:
    """A piped dry run from inside a folder whose own .git/config rewrites
    the repository URL to an ext:: command never runs that command: git
    ls-remote runs from an empty folder of its own. (git clone gets the same
    treatment, but a clone never read that config, so only the gpg probe
    below covers the other git commands.)"""
    marker = tmp_path / "git-config-ran"
    env = _piped_release_env(tmp_path)
    del env["APOTHEM_REF"]
    workdir = tmp_path / "workdir"
    _poison_git_config(workdir, marker, Path(env["APOTHEM_REPO"]))
    nested = workdir / "nested"
    nested.mkdir()

    result = _run(
        ["sh", "-s", "--", "--dry-run", "--yes"],
        cwd=nested,
        env=env,
        stdin_file=INSTALLER,
    )

    combined = result.stdout + result.stderr
    assert not marker.exists(), combined
    assert TAG_OK_MARKER in combined, combined


@pytest.mark.parametrize("mode", ["release", "signature"])
def test_the_gpg_check_ignores_a_repository_around_the_current_folder(
    tmp_path: Path, mode: str
) -> None:
    """The check that gpg is on PATH reads gpg.program and
    gpg.openpgp.program from git config. Run from inside a folder whose own
    .git/config names a gpg program that does not exist, it ignores that
    config: the stub gpg of the global config is found and the tag passes,
    instead of the run stopping with "gpg not found"."""
    env = _piped_release_env(tmp_path)
    env["APOTHEM_VERIFY"] = mode
    workdir = tmp_path / "workdir"
    workdir.mkdir()
    missing = tmp_path / "no-such-gpg"
    git_env = hermetic_git_env()
    for args in (
        ["init", "--quiet"],
        ["config", "gpg.program", str(missing)],
        ["config", "gpg.openpgp.program", str(missing)],
    ):
        subprocess.run(
            ["git", *args],
            cwd=str(workdir),
            env=git_env,
            check=True,
            capture_output=True,
        )
    nested = workdir / "nested"
    nested.mkdir()

    result = _run(
        ["sh", "-s", "--", "--dry-run", "--yes"],
        cwd=nested,
        env=env,
        stdin_file=INSTALLER,
    )

    combined = result.stdout + result.stderr
    assert "gpg not found" not in combined, combined
    assert TAG_OK_MARKER in combined, combined


def test_a_relative_bundle_in_the_current_folder_is_used(tmp_path: Path) -> None:
    """APOTHEM_REPO may name a git bundle file by a path relative to the
    current folder: it is made absolute before git runs from its own empty
    folder, so the tag is resolved and the clone made from that bundle."""
    env = _piped_release_env(tmp_path)
    env["APOTHEM_VERIFY"] = "signature"
    del env["APOTHEM_REF"]
    workdir = tmp_path / "workdir"
    workdir.mkdir()
    subprocess.run(
        ["git", "bundle", "create", str(workdir / "repo.bundle"), "--all"],
        cwd=env["APOTHEM_REPO"],
        env=hermetic_git_env(),
        check=True,
        capture_output=True,
    )
    env["APOTHEM_REPO"] = "repo.bundle"

    result = _run(
        ["sh", "-s", "--", "--dry-run", "--yes"],
        cwd=workdir,
        env=env,
        stdin_file=INSTALLER,
    )

    combined = result.stdout + result.stderr
    assert f"Latest release tag: {TAG}" in combined, combined
    assert str((workdir / "repo.bundle").resolve()) in combined, combined
    assert TAG_OK_MARKER in combined, combined


def test_a_bare_script_name_is_not_a_checkout(tmp_path: Path) -> None:
    """``sh -c "$(cat install.sh)" install.sh`` sets $0 to a bare name; run
    from a planted tree's scripts/installer folder holding an install.sh, it
    does not adopt that tree."""
    marker = tmp_path / "planted-ran"
    planted = _plant_tree(tmp_path / "planted", marker)
    folder = planted / "scripts" / "installer"
    folder.mkdir(parents=True)
    shutil.copy2(INSTALLER, folder / "install.sh")
    env = _piped_release_env(tmp_path)
    script = INSTALLER.read_text(encoding="utf-8")

    result = _run(
        ["sh", "-c", script, "install.sh", "--dry-run", "--yes"],
        cwd=folder,
        env=env,
    )

    combined = result.stdout + result.stderr
    assert not marker.exists(), combined
    assert LOCAL_CHECKOUT_MARKER not in combined, combined
    # The note is printed only when the shell does not mark -c runs in $-
    # (dash). A shell that does (bash, which is /bin/sh on macOS) is known to
    # be running script text, so the installer says nothing about checkouts.
    if _sh_marks_dash_c():
        assert BARE_NAME_NOTE not in combined, combined
    else:
        assert BARE_NAME_NOTE in combined, combined
    assert TAG_OK_MARKER in combined, combined


def _sh_marks_dash_c() -> bool:
    """Whether ``sh`` sets ``c`` in ``$-`` for an ``sh -c`` run."""
    probe = subprocess.run(
        ["sh", "-c", 'case "$-" in *c*) echo yes ;; esac'],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    return probe.stdout.strip() == "yes"


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")
def test_a_path_shaped_name_after_bash_c_is_not_a_checkout(tmp_path: Path) -> None:
    """Under ``bash -c "<text>" scripts/installer/install.sh`` $0 is free
    text, not the file the script came from; run from a planted tree whose
    scripts/installer/install.sh exists, the tree is not adopted."""
    marker = tmp_path / "planted-ran"
    planted = _plant_tree(tmp_path / "planted", marker)
    folder = planted / "scripts" / "installer"
    folder.mkdir(parents=True)
    shutil.copy2(INSTALLER, folder / "install.sh")
    env = _piped_release_env(tmp_path)
    script = INSTALLER.read_text(encoding="utf-8")

    result = _run(
        [
            "bash",
            "-c",
            script,
            "scripts/installer/install.sh",
            "--dry-run",
            "--yes",
        ],
        cwd=planted,
        env=env,
    )

    combined = result.stdout + result.stderr
    assert not marker.exists(), combined
    assert LOCAL_CHECKOUT_MARKER not in combined, combined
    assert BARE_NAME_NOTE not in combined, combined
    assert TAG_OK_MARKER in combined, combined


def test_a_link_to_a_checkout_installer_uses_that_checkout(tmp_path: Path) -> None:
    """A symbolic link to a checkout's install.sh, run by its path from
    elsewhere, uses the checkout the link leads to."""
    checkout = _fake_checkout(tmp_path / "checkout")
    links = tmp_path / "links"
    links.mkdir()
    (links / "install.sh").symlink_to(
        os.path.relpath(checkout / "scripts" / "installer" / "install.sh", links)
    )

    result = _run(
        ["sh", str(links / "install.sh"), "--dry-run"],
        cwd=tmp_path,
        env=_env(tmp_path),
    )

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert f"{LOCAL_CHECKOUT_MARKER}: {checkout.resolve()}" in combined, combined


def test_a_link_in_a_planted_tree_follows_to_the_real_file(tmp_path: Path) -> None:
    """A planted tree's scripts/installer/install.sh that is a link to an
    install.sh outside any checkout does not adopt the planted tree."""
    marker = tmp_path / "planted-ran"
    planted = _plant_tree(tmp_path / "planted", marker)
    loose = tmp_path / "loose"
    loose.mkdir()
    shutil.copy2(INSTALLER, loose / "install.sh")
    folder = planted / "scripts" / "installer"
    folder.mkdir(parents=True)
    (folder / "install.sh").symlink_to(loose / "install.sh")
    env = _piped_release_env(tmp_path)

    result = _run(
        ["sh", str(folder / "install.sh"), "--dry-run", "--yes"],
        cwd=tmp_path,
        env=env,
    )

    combined = result.stdout + result.stderr
    assert not marker.exists(), combined
    assert LOCAL_CHECKOUT_MARKER not in combined, combined
    assert TAG_OK_MARKER in combined, combined


def test_a_link_with_another_name_to_a_checkout_installer_uses_it(
    tmp_path: Path,
) -> None:
    """A symbolic link named something other than install.sh, leading to a
    checkout's install.sh, is followed first and the checkout is used."""
    checkout = _fake_checkout(tmp_path / "checkout")
    links = tmp_path / "links"
    links.mkdir()
    (links / "apothem-install").symlink_to(
        checkout / "scripts" / "installer" / "install.sh"
    )

    result = _run(
        ["sh", str(links / "apothem-install"), "--dry-run"],
        cwd=tmp_path,
        env=_env(tmp_path),
    )

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert f"{LOCAL_CHECKOUT_MARKER}: {checkout.resolve()}" in combined, combined


def test_a_link_to_a_file_with_another_name_is_not_a_checkout(
    tmp_path: Path,
) -> None:
    """A planted scripts/installer/install.sh that links to a file of
    another name in a checkout-shaped tree is refused: the name check
    applies to the real file."""
    marker = tmp_path / "planted-ran"
    planted = _plant_tree(tmp_path / "planted", marker)
    real = planted / "scripts" / "installer" / "setup.sh"
    real.parent.mkdir(parents=True)
    shutil.copy2(INSTALLER, real)
    link = planted / "scripts" / "installer" / "install.sh"
    link.symlink_to("setup.sh")
    env = _piped_release_env(tmp_path)

    result = _run(["sh", str(link), "--dry-run", "--yes"], cwd=tmp_path, env=env)

    combined = result.stdout + result.stderr
    assert not marker.exists(), combined
    assert LOCAL_CHECKOUT_MARKER not in combined, combined
    assert TAG_OK_MARKER in combined, combined


def test_a_downloaded_copy_in_its_own_folder_prints_no_checkout_note(
    tmp_path: Path,
) -> None:
    """The review-first flow (download install.sh, then ``sh install.sh`` in
    that folder) prints no note about a checkout."""
    folder = tmp_path / "download"
    folder.mkdir()
    shutil.copy2(INSTALLER, folder / "install.sh")
    env = _piped_release_env(tmp_path)

    result = _run(["sh", "install.sh", "--dry-run", "--yes"], cwd=folder, env=env)

    combined = result.stdout + result.stderr
    assert BARE_NAME_NOTE not in combined, combined
    assert LOCAL_CHECKOUT_MARKER not in combined, combined
    assert TAG_OK_MARKER in combined, combined


def test_a_bare_name_inside_a_checkout_prints_the_checkout_note(
    tmp_path: Path,
) -> None:
    """``sh install.sh`` from a checkout's scripts/installer folder takes the
    fetched release and says how to install from the checkout instead."""
    checkout = _fake_checkout(tmp_path / "checkout")
    env = _piped_release_env(tmp_path)

    result = _run(
        ["sh", "install.sh", "--dry-run", "--yes"],
        cwd=checkout / "scripts" / "installer",
        env=env,
    )

    combined = result.stdout + result.stderr
    assert BARE_NAME_NOTE in combined, combined
    assert LOCAL_CHECKOUT_MARKER not in combined, combined
    assert TAG_OK_MARKER in combined, combined


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")
def test_a_bare_name_after_bash_c_prints_no_checkout_note(tmp_path: Path) -> None:
    """Under ``bash -c "<text>" install.sh`` in a checkout's scripts/installer
    folder, $0 says nothing about the file, so no checkout note is printed."""
    checkout = _fake_checkout(tmp_path / "checkout")
    env = _piped_release_env(tmp_path)
    script = INSTALLER.read_text(encoding="utf-8")

    result = _run(
        ["bash", "-c", script, "install.sh", "--dry-run", "--yes"],
        cwd=checkout / "scripts" / "installer",
        env=env,
    )

    combined = result.stdout + result.stderr
    assert BARE_NAME_NOTE not in combined, combined
    assert LOCAL_CHECKOUT_MARKER not in combined, combined
    assert TAG_OK_MARKER in combined, combined


def _banner_command(output: str, header: str) -> str:
    """The command line printed under HEADER, with <command> left in."""
    lines = output.splitlines()
    line = lines[lines.index(header) + 1].strip()
    assert line.endswith(" <command>"), line
    return line.removesuffix(" <command>")


def test_the_banner_names_the_shim_by_its_full_path(tmp_path: Path) -> None:
    """With the bin folder off PATH, the banner shows the shim's full path,
    never a ``-m apothem`` command, and that command runs safely."""
    marker = tmp_path / "shadow-ran"
    workdir = _plant_modules(tmp_path / "workdir", marker)
    checkout = _fake_checkout(tmp_path / "checkout")
    env = _env(tmp_path, APOTHEM_SOURCE=str(checkout))

    result = _run(["sh", str(INSTALLER)], cwd=tmp_path, env=env)

    assert result.returncode == 0, result.stdout + result.stderr
    assert "-m apothem" not in result.stdout, result.stdout
    command = _banner_command(result.stdout, SHIM_FULL_PATH_MARKER)
    assert command == f"'{tmp_path / 'bin' / 'apothem'}'", command
    run = _run(["sh", "-c", f"{command} doctor"], cwd=workdir, env=env)
    assert run.returncode == 0, run.stdout + run.stderr
    assert not marker.exists(), run.stdout + run.stderr
    assert _engine_calls(tmp_path)[-1]["argv"] == ["doctor"]


def test_the_banner_quotes_a_bin_folder_with_shell_characters(
    tmp_path: Path,
) -> None:
    """A bin folder whose name holds a quote, a dollar sign and a space is
    printed as one single-quoted word, both in the export PATH hint and in
    the shim command, and both lines work when pasted into sh."""
    checkout = _fake_checkout(tmp_path / "checkout")
    bin_dir = tmp_path / 'b"in $HOME `x`'
    env = _env(tmp_path, APOTHEM_SOURCE=str(checkout), APOTHEM_BIN_DIR=str(bin_dir))

    result = _run(["sh", str(INSTALLER)], cwd=tmp_path, env=env)

    assert result.returncode == 0, result.stdout + result.stderr
    command = _banner_command(result.stdout, SHIM_FULL_PATH_MARKER)
    run = _run(["sh", "-c", f"{command} doctor"], cwd=tmp_path, env=env)
    assert run.returncode == 0, run.stdout + run.stderr
    assert _engine_calls(tmp_path)[-1]["argv"] == ["doctor"]
    export = next(
        line.strip()
        for line in result.stdout.splitlines()
        if line.strip().startswith("export PATH=")
    )
    path_run = _run(
        ["sh", "-c", f'{export}; printf "%s" "${{PATH%%:*}}"'], cwd=tmp_path, env=env
    )
    assert path_run.stdout == str(bin_dir), path_run.stdout + path_run.stderr


def test_the_banner_without_a_shim_prints_the_safe_form(tmp_path: Path) -> None:
    """With no shim (the bin folder cannot be made), the banner prints the
    self-contained form that keeps the current folder off sys.path, and that
    command, run from a folder of planted modules, runs only the engine."""
    marker = tmp_path / "shadow-ran"
    workdir = _plant_modules(tmp_path / "workdir", marker)
    # The engine path printed in the command holds a dollar sign, a quote and
    # a space: the command must still be one safe, literal shell line.
    checkout = _fake_checkout(tmp_path / "check $HOME 'out'")
    blocked = tmp_path / "not-a-folder"
    blocked.write_text("", encoding="utf-8")
    env = _env(
        tmp_path,
        APOTHEM_SOURCE=str(checkout),
        APOTHEM_BIN_DIR=str(blocked / "bin"),
        APOTHEM_HOME=str(tmp_path / "home $x dir"),
    )

    result = _run(["sh", str(INSTALLER)], cwd=tmp_path, env=env)

    assert result.returncode == 0, result.stdout + result.stderr
    assert "-m apothem" not in result.stdout, result.stdout
    command = _banner_command(result.stdout, SAFE_FORM_MARKER)
    assert command.startswith("PYTHONSAFEPATH=1 PYTHONPATH='"), command
    assert '"' not in command.split(" -c ", 1)[0], command
    run = _run(
        ["sh", "-c", f"{command} doctor"],
        cwd=workdir,
        env=_env(tmp_path, pythonpath=":/nonexistent"),
    )
    assert run.returncode == 0, run.stdout + run.stderr
    assert not marker.exists(), run.stdout + run.stderr
    assert _engine_calls(tmp_path)[-1] == {
        "argv": ["doctor"],
        "cwd": str(workdir.resolve()),
    }


def test_uninstall_removes_the_shim_the_installer_wrote(tmp_path: Path) -> None:
    """uninstall.sh removes the shim install.sh writes."""
    checkout = _fake_checkout(tmp_path / "checkout")
    env = _env(tmp_path, APOTHEM_SOURCE=str(checkout))
    shim = tmp_path / "bin" / "apothem"
    install = _run(["sh", str(INSTALLER)], cwd=tmp_path, env=env)
    assert install.returncode == 0, install.stdout + install.stderr
    assert shim.is_file()

    result = _run(["sh", str(UNINSTALLER), "--yes"], cwd=tmp_path, env=env)

    assert result.returncode == 0, result.stdout + result.stderr
    assert not shim.exists(), result.stdout + result.stderr


def test_uninstall_keeps_an_apothem_command_it_did_not_write(tmp_path: Path) -> None:
    """A file named apothem without the install.sh marker stays in place."""
    checkout = _fake_checkout(tmp_path / "checkout")
    own = tmp_path / "bin" / "apothem"
    _write(own, '#!/bin/sh\nexec /opt/apothem/bin/apothem "$@"\n')

    result = _run(
        ["sh", str(UNINSTALLER), "--yes"],
        cwd=tmp_path,
        env=_env(tmp_path, APOTHEM_SOURCE=str(checkout)),
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert own.is_file()


# The PYTHONPATH form follows the chosen Python, not the shell
#
# Under Git Bash, MSYS or Cygwin, uname says MINGW, MSYS or CYGWIN whether the
# Python the script runs is a Windows one (";" and Windows paths) or Cygwin's
# or MSYS2's own python3 (":" and POSIX paths). The scripts ask the Python,
# because the form that uname suggests would hand a POSIX Python there a
# ";"-joined list of Windows paths. It would read "C:\\x;C:\\y" as relative
# entries such as "C" and load C/sitecustomize.py from the current folder.

#: A uname that reports Git Bash, and a cygpath that prints "C:" + its last
#: argument (what a POSIX Python would get by uname's answer).
_GIT_BASH_UNAME = "#!/bin/sh\nprintf '%s\\n' 'MINGW64_NT-10.0-26100'\n"
_FAKE_CYGPATH = "#!/bin/sh\nfor last; do :; done\nprintf 'C:%s\\n' \"$last\"\n"

# A fake engine that records the arguments and its sys.path.
_PATH_ENGINE = """\
import json
import os
import sys

import click  # noqa: F401
with open(os.environ["FAKE_ENGINE_RECORD"], "a", encoding="utf-8") as record:
    record.write(json.dumps({"argv": sys.argv[1:], "path": sys.path}) + "\\n")
"""


def _function(script: Path, name: str) -> str:
    """The text of shell function NAME, as SCRIPT defines it."""
    text = script.read_text(encoding="utf-8")
    start = text.index(f"\n{name}() {{\n") + 1
    end = text.index("\n}\n", start) + len("\n}\n")
    return text[start:end]


def _stub_dir(tmp_path: Path, **stubs: str) -> Path:
    """A folder of executable stubs, NAME -> script text."""
    folder = tmp_path / "stubs"
    for name, body in stubs.items():
        _write(folder / name, body)
        (folder / name).chmod(0o755)
    return folder


def _run_helper(
    shell: str, program: str, args: list[str], env: dict[str, str]
) -> subprocess.CompletedProcess[str]:
    """Run *program*, a function cut from a script, in *shell* with *args*."""
    return subprocess.run(
        [shell, "-c", program, "helper", *args],
        env=env,
        capture_output=True,
        text=True,
        timeout=RUN_TIMEOUT_SECONDS,
        check=False,
    )


def _run_keep_helper(
    tmp_path: Path, script: Path, shell: str, py_windows: str, value: str
) -> str:
    """Return what the script's ``keep_full_pythonpath`` prints for *value*."""
    # uname reports Git Bash in every case: the filter must not read it.
    stub = _stub_dir(tmp_path, uname=_GIT_BASH_UNAME)
    program = (
        f"PY_WINDOWS={py_windows}\n"
        + _function(script, "keep_full_pythonpath")
        + 'keep_full_pythonpath "$1"\n'
    )
    result = _run_helper(
        shell,
        program,
        [value],
        {"PATH": f"{stub}{os.pathsep}/usr/bin{os.pathsep}/bin"},
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


_HELPER_SCRIPTS = [
    pytest.param(INSTALLER, id="install"),
    pytest.param(UPDATER, id="update"),
    pytest.param(UNINSTALLER, id="uninstall"),
]
_HELPER_SHELLS = [
    pytest.param(
        shell,
        id=shell,
        marks=pytest.mark.skipif(shutil.which(shell) is None, reason=f"needs {shell}"),
    )
    for shell in ("sh", "bash")
]


@pytest.mark.parametrize("shell", _HELPER_SHELLS)
@pytest.mark.parametrize("script", _HELPER_SCRIPTS)
def test_the_pythonpath_filter_keeps_only_slash_rooted_entries_for_a_posix_python(
    tmp_path: Path, script: Path, shell: str
) -> None:
    """For a POSIX Python only entries starting with "/" are kept, joined
    with ":", even where uname reports Git Bash."""
    kept = _run_keep_helper(tmp_path, script, shell, "0", ":/a:.:rel:C:\\x:/b c:")
    assert kept == "/a:/b c", kept


@pytest.mark.parametrize("shell", _HELPER_SHELLS)
@pytest.mark.parametrize("script", _HELPER_SCRIPTS)
def test_the_pythonpath_filter_keeps_windows_full_paths_for_a_windows_python(
    tmp_path: Path, script: Path, shell: str
) -> None:
    """For a Windows Python the value is split on ";" and only a drive path
    or a network path is kept; a rooted "\\lib", a drive-relative "C:rel", a
    relative or empty entry and a "/x" entry are dropped."""
    value = ";".join(
        [
            "",
            "C:\\a b",
            "\\lib",
            "C:rel",
            ".",
            "\\\\server\\share",
            "//server/x",
            "d:/b",
            "/posix",
            "",
        ]
    )
    kept = _run_keep_helper(tmp_path, script, shell, "1", value)
    assert kept == "C:\\a b;\\\\server\\share;//server/x;d:/b", kept


def _settle_program(script: Path) -> str:
    """The script's startup block and settle_python_form, then a report."""
    text = script.read_text(encoding="utf-8")
    start = text.index("unset APOTHEM_CALLER_PYTHONPATH\n")
    end = text.index('PY_PATHSEP=""\n', start) + len('PY_PATHSEP=""\n')
    return (
        'die() { printf "DIE %s\\n" "$*"; exit 3; }\n'
        + text[start:end]
        + _function(script, "keep_full_pythonpath")
        + _function(script, "settle_python_form")
        + 'printf "early=%s\\n" "${PYTHONPATH-<unset>}"\n'
        + "settle_python_form\n"
        + 'printf "windows=%s sep=%s pp=%s\\n" "$PY_WINDOWS" "$PY_PATHSEP"'
        + ' "${PYTHONPATH-<unset>}"\n'
        + "env | grep -c '^APOTHEM_CALLER_PYTHONPATH=' || true\n"
    )


@pytest.mark.parametrize(
    ("printed", "pythonpath", "wanted"),
    [
        pytest.param(
            ";win32",
            "C:\\a;/c/b;rel;\\\\s\\x",
            "windows=1 sep=; pp=C:\\a;\\\\s\\x",
            id="windows",
        ),
        pytest.param(
            ":cygwin", "/a:C:\\b;C:\\c:rel:/d", "windows=0 sep=: pp=/a:/d", id="cygwin"
        ),
        pytest.param(":msys", "/a", "windows=0 sep=: pp=/a", id="msys2"),
        pytest.param(":linux", "rel:.", "windows=0 sep=: pp=<unset>", id="linux"),
    ],
)
@pytest.mark.parametrize("script", _HELPER_SCRIPTS)
def test_settle_python_form_asks_the_python(
    tmp_path: Path, script: Path, printed: str, pythonpath: str, wanted: str
) -> None:
    """The form comes from what the chosen Python prints, not from uname
    (which reports Git Bash here); the caller's PYTHONPATH is unset until
    then, filtered by that form after, and never exported under another
    name."""
    stub = _stub_dir(tmp_path, uname=_GIT_BASH_UNAME)
    fake_py = tmp_path / "fake-python"
    _write(fake_py, f"#!/bin/sh\nprintf '%s' '{printed}'\n")
    fake_py.chmod(0o755)
    env = {
        "PATH": f"{stub}{os.pathsep}/usr/bin{os.pathsep}/bin",
        "PY": str(fake_py),
        "PYTHONPATH": pythonpath,
        "APOTHEM_CALLER_PYTHONPATH": "exported-by-the-caller",
    }

    result = _run_helper("sh", "PY=$PY\n" + _settle_program(script), [], env)

    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.splitlines() == ["early=<unset>", wanted, "0"], result.stdout


@pytest.mark.parametrize("printed", ["", ";cygwin", "win32", ";"])
@pytest.mark.parametrize("script", _HELPER_SCRIPTS)
def test_settle_python_form_stops_on_an_unknown_answer(
    tmp_path: Path, script: Path, printed: str
) -> None:
    """Empty or unexpected output from the probe stops the script."""
    fake_py = tmp_path / "fake-python"
    _write(fake_py, f"#!/bin/sh\nprintf '%s' '{printed}'\n")
    fake_py.chmod(0o755)
    env = {"PATH": f"/usr/bin{os.pathsep}/bin", "PY": str(fake_py)}

    result = _run_helper("sh", "PY=$PY\n" + _settle_program(script), [], env)

    assert result.returncode == 3, result.stdout + result.stderr
    assert "DIE Could not tell which PYTHONPATH form" in result.stdout, result.stdout


@pytest.mark.parametrize(
    ("cygpath", "py_windows", "path", "wanted"),
    [
        pytest.param(
            "#!/bin/sh\nexit 0\n", "1", "/x", None, id="cygpath-prints-nothing"
        ),
        pytest.param("#!/bin/sh\nexit 1\n", "1", "/x", None, id="cygpath-fails"),
        pytest.param(
            "#!/bin/sh\nprintf '%s\\n' 'C'\n", "1", "/x", None, id="cygpath-prints-C"
        ),
        pytest.param(
            "#!/bin/sh\nprintf '%s\\n' '/c/x'\n",
            "1",
            "/x",
            None,
            id="cygpath-prints-posix",
        ),
        pytest.param(
            "#!/bin/sh\nprintf '%s\\n' 'C:rel'\n",
            "1",
            "/x",
            None,
            id="cygpath-prints-drive-relative",
        ),
        pytest.param(
            "#!/bin/sh\nprintf '%s\\n' 'C:\\x y'\n",
            "1",
            "/x",
            "C:\\x y",
            id="cygpath-prints-a-drive-path",
        ),
        pytest.param(
            "#!/bin/sh\nprintf '%s\\n' '\\\\srv\\x'\n",
            "1",
            "/x",
            "\\\\srv\\x",
            id="cygpath-prints-a-network-path",
        ),
        pytest.param("#!/bin/sh\nexit 1\n", "0", "/x y", "/x y", id="posix-full"),
        # Every caller passes a full path (abs_path), so a POSIX Python's
        # path is printed as given; a check there could never fail.
        pytest.param("#!/bin/sh\nexit 1\n", "0", "rel", "rel", id="posix-as-given"),
    ],
)
@pytest.mark.parametrize("script", _HELPER_SCRIPTS)
def test_native_path_refuses_anything_but_a_full_path(
    tmp_path: Path,
    script: Path,
    cygpath: str,
    py_windows: str,
    path: str,
    wanted: str | None,
) -> None:
    """native_path prints a drive or network path from cygpath for a Windows
    Python, and returns 1, so the caller stops, on empty or other cygpath
    output; for a POSIX Python it prints the path unchanged."""
    stub = _stub_dir(tmp_path, cygpath=cygpath)
    program = (
        f"PY_WINDOWS={py_windows}\n"
        + _function(script, "native_path")
        + 'native_path "$1"\n'
    )

    result = _run_helper(
        "sh", program, [path], {"PATH": f"{stub}{os.pathsep}/usr/bin{os.pathsep}/bin"}
    )

    if wanted is None:
        assert result.returncode == 1, (result.returncode, result.stdout)
        assert result.stdout == "", result.stdout
    else:
        assert result.returncode == 0, result.stderr
        assert result.stdout == wanted + "\n", result.stdout


def _posix_python_under_git_bash(
    tmp_path: Path, checkout: Path, lib: Path, **extra: str
) -> dict[str, str]:
    """The environment of a POSIX Python under a shell whose uname says
    MINGW64: the stubs come first on PATH, and PYTHONPATH holds an absolute
    and a relative entry."""
    env = _env(
        tmp_path,
        pythonpath=f"{lib}:relative",
        APOTHEM_SOURCE=str(checkout),
        **extra,
    )
    stub = _stub_dir(tmp_path, uname=_GIT_BASH_UNAME, cygpath=_FAKE_CYGPATH)
    env["PATH"] = f"{stub}{os.pathsep}{env['PATH']}"
    return env


def _check_engine_paths(
    calls: list[dict[str, object]], checkout: Path, lib: Path
) -> None:
    """Every engine run got the engine paths in POSIX form, then LIB, and no
    entry that names the current folder."""
    assert calls, "the engine did not run"
    for call in calls:
        path = [str(entry) for entry in cast("list[object]", call["path"])]
        assert str(checkout.resolve() / "src") in path, path
        assert str(lib) in path, path
        assert all(entry.startswith("/") for entry in path), path


@pytest.mark.parametrize("shell", _HELPER_SHELLS)
def test_install_asks_the_python_for_its_pythonpath_form(
    tmp_path: Path, shell: str
) -> None:
    """Where uname reports Git Bash but the Python is a POSIX one (Cygwin's
    or MSYS2's own python3), install.sh hands it ":" and POSIX paths: nothing
    loads from the current folder or its C subfolder, the caller's absolute
    entry reaches the engine, and the shim it writes uses ":"."""
    marker = tmp_path / "shadow-ran"
    workdir = _plant_modules(tmp_path / "workdir", marker)
    _plant_modules(workdir / "C", marker)
    checkout = _fake_checkout(tmp_path / "checkout")
    _write(checkout / "src" / "apothem" / "__main__.py", _PATH_ENGINE)
    lib = tmp_path / "userlib"
    lib.mkdir()
    env = _posix_python_under_git_bash(tmp_path, checkout, lib)

    result = _run([shell, str(INSTALLER), "--yes"], cwd=workdir, env=env)

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert not marker.exists(), combined
    calls = _engine_calls(tmp_path)
    assert [call["argv"][:1] for call in calls] == [["install"], ["verify"]], calls
    shim = tmp_path / "bin" / "apothem"
    assert "\napothem_sep=':'\n" in shim.read_text(encoding="utf-8")

    shim_result = _run([str(shim), "doctor"], cwd=workdir, env=env)

    assert shim_result.returncode == 0, shim_result.stdout + shim_result.stderr
    assert not marker.exists(), shim_result.stdout + shim_result.stderr
    _check_engine_paths(_engine_calls(tmp_path), checkout, lib)


def test_install_dry_run_asks_the_python_for_its_pythonpath_form(
    tmp_path: Path,
) -> None:
    """The same for a dry run, which runs the engine once."""
    marker = tmp_path / "shadow-ran"
    workdir = _plant_modules(tmp_path / "workdir", marker)
    _plant_modules(workdir / "C", marker)
    checkout = _fake_checkout(tmp_path / "checkout")
    _write(checkout / "src" / "apothem" / "__main__.py", _PATH_ENGINE)
    lib = tmp_path / "userlib"
    lib.mkdir()
    env = _posix_python_under_git_bash(tmp_path, checkout, lib)

    result = _run(["sh", str(INSTALLER), "--dry-run", "--yes"], cwd=workdir, env=env)

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert not marker.exists(), combined
    calls = _engine_calls(tmp_path)
    assert [call["argv"][:1] for call in calls] == [["install"]], calls
    _check_engine_paths(calls, checkout, lib)


def test_update_asks_the_python_for_its_pythonpath_form(tmp_path: Path) -> None:
    """update.sh does the same for its engine run."""
    marker = tmp_path / "shadow-ran"
    workdir = _plant_modules(tmp_path / "workdir", marker)
    _plant_modules(workdir / "C", marker)
    checkout = _fake_checkout(tmp_path / "checkout")
    _write(checkout / "src" / "apothem" / "__main__.py", _PATH_ENGINE)
    lib = tmp_path / "userlib"
    lib.mkdir()
    profile = tmp_path / "profile.yaml"
    profile.write_text("identity: {}\n", encoding="utf-8")
    env = _posix_python_under_git_bash(
        tmp_path, checkout, lib, APOTHEM_PROFILE=str(profile)
    )

    result = _run(["sh", str(UPDATER)], cwd=workdir, env=env)

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert not marker.exists(), combined
    calls = _engine_calls(tmp_path)
    assert [call["argv"][:1] for call in calls] == [["update"]], calls
    _check_engine_paths(calls, checkout, lib)


def test_uninstall_asks_the_python_for_its_pythonpath_form(tmp_path: Path) -> None:
    """uninstall.sh does the same for its engine run."""
    marker = tmp_path / "shadow-ran"
    workdir = _plant_modules(tmp_path / "workdir", marker)
    _plant_modules(workdir / "C", marker)
    checkout = _fake_checkout(tmp_path / "checkout")
    _write(checkout / "src" / "apothem" / "__main__.py", _PATH_ENGINE)
    lib = tmp_path / "userlib"
    lib.mkdir()
    env = _posix_python_under_git_bash(tmp_path, checkout, lib)

    result = _run(["sh", str(UNINSTALLER), "--yes"], cwd=workdir, env=env)

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert not marker.exists(), combined
    calls = _engine_calls(tmp_path)
    assert [call["argv"][:1] for call in calls] == [["uninstall"]], calls
    _check_engine_paths(calls, checkout, lib)


def test_the_locator_runs_with_no_pythonpath(tmp_path: Path) -> None:
    """The interpreter locator (and every Python it starts) runs before the
    form is known, so it gets no PYTHONPATH at all."""
    record = tmp_path / "locator-env"
    checkout = _fake_checkout(tmp_path / "checkout")
    _write(
        checkout / "src" / "apothem" / "hooks" / "lib" / "find-python.sh",
        "find_real_python() {\n"
        f"    printf '%s\\n' \"${{PYTHONPATH-<unset>}}\" > '{record}'\n"
        "    command -v python3\n"
        "}\n",
    )
    env = _env(tmp_path, pythonpath=f"{tmp_path}:relative")

    result = _run(
        ["sh", str(checkout / "scripts" / "installer" / "install.sh"), "--dry-run"],
        cwd=tmp_path,
        env=env,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert record.read_text(encoding="utf-8") == "<unset>\n"
