"""The installers and updaters refuse to move to an older release.

install.sh, update.sh and their PowerShell counterparts read the version from the
``pyproject.toml`` of the Apothem tree in APOTHEM_HOME. When the release tag
they are about to install is older, they stop before anything is fetched,
unless the user passes ``--allow-downgrade`` (``-AllowDowngrade``) or sets
``APOTHEM_ALLOW_DOWNGRADE=1``. A ref that is not a release tag, a home that
holds no Apothem tree, and a version that is not a plain release are not
compared. ``apothem rollback`` restores earlier harness files and does not
run these scripts, so it keeps working whatever the versions.

The functions are run as the scripts define them, with ``die`` and
``Write-Fail`` stubbed to print the message and exit 1.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
INSTALLER = REPO_ROOT / "scripts" / "installer"
SCRIPTS = {
    name: (INSTALLER / name).read_bytes().decode("utf-8").replace("\r\n", "\n")
    for name in ("install.sh", "update.sh", "install.ps1", "update.ps1")
}
SH_NAMES = ("install.sh", "update.sh")
PS1_NAMES = ("install.ps1", "update.ps1")
MESSAGE = "is older than Apothem"


def _posix_sh() -> str | None:
    """Return a POSIX shell: the one on ``PATH``, or Git's own on Windows."""
    if sys.platform != "win32":
        return shutil.which("sh")
    git = shutil.which("git")
    if git is None:
        return None
    for root in Path(git).resolve().parents[:3]:
        for candidate in (root / "usr" / "bin" / "sh.exe", root / "bin" / "sh.exe"):
            if candidate.is_file():
                return str(candidate)
    return None


_SH = _posix_sh()
_PWSH = shutil.which("pwsh") or shutil.which("powershell")
requires_sh = pytest.mark.skipif(_SH is None, reason="no POSIX sh on this host")
requires_pwsh = pytest.mark.skipif(_PWSH is None, reason="no PowerShell on this host")


def _sh_function(script: str, name: str) -> str:
    match = re.search(rf"^{name}\(\) \{{\n.*?^\}}$", script, re.MULTILINE | re.DOTALL)
    assert match, f"no {name}() definition found"
    return match.group(0)


def _ps1_function(script: str, name: str) -> str:
    match = re.search(
        rf"^function {re.escape(name)} \{{\n.*?^\}}$", script, re.MULTILINE | re.DOTALL
    )
    assert match, f"no function {name} definition found"
    return match.group(0)


def _manifest(home: Path, text: str | None, *, crlf: bool = False) -> Path:
    home.mkdir(parents=True, exist_ok=True)
    if text is not None:
        body = text.replace("\n", "\r\n") if crlf else text
        (home / "pyproject.toml").write_bytes(body.encode("utf-8"))
    return home


def _apothem(version: str) -> str:
    return f'[project]\nname = "apothem"\nversion = "{version}"\n'


#: (installed manifest, ref, allowed, refused?)
CASES: tuple[tuple[str | None, str, bool, bool], ...] = (
    (_apothem("1.6.0"), "v1.5.0", False, True),
    (_apothem("1.6.0"), "v1.5.9", False, True),
    (_apothem("1.10.0"), "v1.9.9", False, True),
    (_apothem("2.0.0"), "v1.99.99", False, True),
    (_apothem("1.6.0"), "v1.6.0", False, False),
    (_apothem("1.6.0"), "v1.6.1", False, False),
    (_apothem("1.6.0"), "v1.10.0", False, False),
    (_apothem("1.6.0"), "v1.5.0", True, False),
    (_apothem("1.6.0"), "main", False, False),
    (_apothem("1.7.0rc1"), "v1.6.0", False, False),
    ('[project]\nname = "other"\nversion = "9.0.0"\n', "v1.6.0", False, False),
    (None, "v1.0.0", False, False),
)


def _case_id(case: tuple[str | None, str, bool, bool]) -> str:
    """Name a case by the installed version, the wanted one and what must happen."""
    manifest, ref, allowed, refused = case
    have = re.search(r'version = "([^"]+)"', manifest or "")
    name = "apothem" if manifest and "apothem" in manifest else "none"
    return (
        f"{name}-{have.group(1) if have else 'none'}-{ref}"
        f"{'-allowed' if allowed else ''}-{'refused' if refused else 'passes'}"
    )


def _run_sh(
    sh_name: str, home: Path, ref: str, allow: str
) -> subprocess.CompletedProcess[str]:
    """Run the downgrade check of a shell script alone, with *home* and *ref*."""
    script = SCRIPTS[sh_name]
    program = (
        "die() { printf '%s\\n' \"$*\" >&2; exit 1; }\n"
        + _sh_function(script, "is_release_tag")
        + "\n"
        + _sh_function(script, "refuse_downgrade")
        + '\nrefuse_downgrade "$1"\necho passed\n'
    )
    assert _SH is not None
    env = dict(os.environ, APOTHEM_HOME=home.as_posix(), ALLOW_DOWNGRADE=allow)
    if sys.platform == "win32":
        env["PATH"] = str(Path(_SH).parent) + os.pathsep + env.get("PATH", "")
    return subprocess.run(
        [_SH, "-c", program, "sh", ref],
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )


@requires_sh
@pytest.mark.parametrize("sh_name", SH_NAMES)
@pytest.mark.parametrize("case", CASES, ids=_case_id)
def test_sh_refuses_only_an_older_release(
    tmp_path: Path, sh_name: str, case: tuple[str | None, str, bool, bool]
) -> None:
    manifest, ref, allowed, refused = case
    home = _manifest(tmp_path / "home", manifest)
    result = _run_sh(sh_name, home, ref, "1" if allowed else "0")
    if refused:
        assert result.returncode == 1, result.stdout
        assert MESSAGE in result.stderr
        assert "--allow-downgrade" in result.stderr
        assert "APOTHEM_ALLOW_DOWNGRADE=1" in result.stderr
    else:
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == "passed"


@requires_sh
@pytest.mark.parametrize("sh_name", SH_NAMES)
def test_sh_reads_a_manifest_with_crlf_line_ends(tmp_path: Path, sh_name: str) -> None:
    home = _manifest(tmp_path / "home", _apothem("1.6.0"), crlf=True)
    result = _run_sh(sh_name, home, "v1.5.0", "0")
    assert result.returncode == 1
    assert MESSAGE in result.stderr


@requires_sh
@pytest.mark.parametrize("sh_name", SH_NAMES)
@pytest.mark.parametrize(
    ("have", "ref", "refused"),
    [
        ("1.6.99999999999999999999", "v1.6.1", True),
        ("1.6.99999999999999999999", "v1.6.99999999999999999998", True),
        ("1.6.99999999999999999998", "v1.6.99999999999999999999", False),
        ("1.6.0", "v1.6.00", False),
        ("1.6.010", "v1.6.9", True),
    ],
)
def test_sh_compares_parts_too_large_for_a_number(
    tmp_path: Path, sh_name: str, have: str, ref: str, refused: bool
) -> None:
    # awk reads a number as a double, which cannot tell these parts apart;
    # the parts are compared as digit strings, as the PowerShell counterpart does.
    home = _manifest(tmp_path / "home", _apothem(have))
    result = _run_sh(sh_name, home, ref, "0")
    if refused:
        assert result.returncode == 1, result.stdout
        assert MESSAGE in result.stderr
    else:
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == "passed"


def _run_ps1(
    ps1_name: str, home: Path, ref: str, *, switch: bool, env_allow: str
) -> subprocess.CompletedProcess[str]:
    """Run the downgrade check of a PowerShell script alone, with *home* and *ref*."""
    script = SCRIPTS[ps1_name]
    program = "\n".join(
        (
            "Set-StrictMode -Version Latest",
            "$ErrorActionPreference = 'Stop'",
            "function Write-Fail { param([string]$Msg) "
            "[Console]::Error.WriteLine($Msg); exit 1 }",
            _ps1_function(script, "Test-ReleaseTag"),
            _ps1_function(script, "Assert-NoDowngrade"),
            "$ApothemHome = $env:DG_HOME",
            "$ApothemRepo = 'https://example.invalid/apothem'",
            "$AllowDowngrade = $env:DG_SWITCH -eq '1'",
            "Assert-NoDowngrade $env:DG_REF",
            "'passed'",
        )
    )
    assert _PWSH is not None
    env = dict(
        os.environ,
        DG_HOME=str(home),
        DG_REF=ref,
        DG_SWITCH="1" if switch else "0",
        APOTHEM_ALLOW_DOWNGRADE=env_allow,
        NO_COLOR="1",
        POWERSHELL_TELEMETRY_OPTOUT="1",
    )
    return subprocess.run(
        [
            _PWSH,
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-Command",
            program,
        ],
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )


@requires_pwsh
@pytest.mark.parametrize("ps1_name", PS1_NAMES)
@pytest.mark.parametrize("case", CASES, ids=_case_id)
def test_ps1_refuses_only_an_older_release(
    tmp_path: Path, ps1_name: str, case: tuple[str | None, str, bool, bool]
) -> None:
    manifest, ref, allowed, refused = case
    home = _manifest(tmp_path / "home", manifest, crlf=True)
    result = _run_ps1(ps1_name, home, ref, switch=allowed, env_allow="")
    if refused:
        assert result.returncode == 1, result.stdout
        assert MESSAGE in result.stderr
        assert "-AllowDowngrade" in result.stderr
        assert "APOTHEM_ALLOW_DOWNGRADE=1" in result.stderr
    else:
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == "passed"


@requires_pwsh
@pytest.mark.parametrize("ps1_name", PS1_NAMES)
def test_ps1_takes_the_environment_variable_too(tmp_path: Path, ps1_name: str) -> None:
    home = _manifest(tmp_path / "home", _apothem("1.6.0"))
    result = _run_ps1(ps1_name, home, "v1.5.0", switch=False, env_allow="1")
    assert result.returncode == 0, result.stderr


@requires_pwsh
@pytest.mark.parametrize("ps1_name", PS1_NAMES)
def test_ps1_compares_parts_too_large_for_an_integer(
    tmp_path: Path, ps1_name: str
) -> None:
    home = _manifest(tmp_path / "home", _apothem("1.6.99999999999999999999"))
    result = _run_ps1(ps1_name, home, "v1.6.1", switch=False, env_allow="")
    assert result.returncode == 1, result.stdout
    assert MESSAGE in result.stderr


def test_each_pair_carries_one_definition() -> None:
    assert _sh_function(SCRIPTS["install.sh"], "refuse_downgrade") == _sh_function(
        SCRIPTS["update.sh"], "refuse_downgrade"
    )
    assert _ps1_function(SCRIPTS["install.ps1"], "Assert-NoDowngrade") == _ps1_function(
        SCRIPTS["update.ps1"], "Assert-NoDowngrade"
    )


#: Where each script first fetches or downloads: the check must come before.
_FIRST_FETCH = {
    "install.sh": (
        'curl -fsSL $CURL_PROTO "${APOTHEM_RELEASE_BASE}',
        'check_fetched_ref "$APOTHEM_HOME"',
    ),
    "update.sh": ('cgit -C "$APOTHEM_HOME" fetch --quiet --tags origin',),
    "install.ps1": (
        'Save-Download "$ApothemReleaseBase',
        "Assert-FetchedRef $ApothemHome",
    ),
    "update.ps1": ("-C $ApothemHome fetch --quiet --tags origin",),
}
_CALL = {
    "install.sh": 'refuse_downgrade "$APOTHEM_REF"',
    "update.sh": 'refuse_downgrade "$APOTHEM_REF"',
    "install.ps1": "Assert-NoDowngrade $ApothemRef",
    "update.ps1": "Assert-NoDowngrade $ApothemRef",
}


@pytest.mark.parametrize("name", list(_FIRST_FETCH))
def test_the_check_runs_before_anything_is_fetched(name: str) -> None:
    script = SCRIPTS[name]
    calls = [m.start() for m in re.finditer(re.escape(_CALL[name]), script)]
    assert calls, f"{name} never checks for a downgrade"
    for marker in _FIRST_FETCH[name]:
        at = script.index(marker)
        assert any(call < at for call in calls), (name, marker)


def test_the_flags_reach_every_script() -> None:
    assert "--allow-downgrade) ALLOW_DOWNGRADE=1 ;;" in SCRIPTS["install.sh"]
    assert "--allow-downgrade) ALLOW_DOWNGRADE=1 ;;" in SCRIPTS["update.sh"]
    for name in SH_NAMES:
        assert 'ALLOW_DOWNGRADE="${APOTHEM_ALLOW_DOWNGRADE:-0}"' in SCRIPTS[name]
    for name in PS1_NAMES:
        assert re.search(r"param\([^)]*\[switch\]\$AllowDowngrade", SCRIPTS[name], re.S)
    for name in ("install.bat", "update.bat"):
        bat = (INSTALLER / name).read_text(encoding="utf-8")
        assert '"--allow-downgrade" set "OUT=-AllowDowngrade"' in bat


@requires_sh
def test_install_sh_help_names_the_flag(tmp_path: Path) -> None:
    assert _SH is not None
    result = subprocess.run(
        [_SH, str(INSTALLER / "install.sh"), "--help"],
        env=dict(os.environ, HOME=str(tmp_path), APOTHEM_HOME=str(tmp_path / "home")),
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "--allow-downgrade" in result.stdout


@requires_sh
@pytest.mark.parametrize(
    ("args", "allowed", "warned"),
    [
        ([], "0", ""),
        (["--allow-downgrade"], "1", ""),
        (["--yes", "--allow-downgrade"], "1", "--yes"),
        (["--yes"], "0", "--yes"),
    ],
)
def test_update_sh_takes_the_flag_and_ignores_other_arguments(
    args: list[str], allowed: str, warned: str
) -> None:
    # Earlier releases ignored every argument, and callers pass --yes out of
    # habit, so an unknown argument is ignored with a warning, not refused.
    loop = re.search(
        r'^for _arg in "\$@"; do\n.*?^done$', SCRIPTS["update.sh"], re.M | re.S
    )
    assert loop
    program = (
        "warn() { printf '%s\\n' \"$*\"; }\n"
        "die() { printf '%s\\n' \"$*\" >&2; exit 1; }\n"
        "ALLOW_DOWNGRADE=0\n" + loop.group(0) + '\necho "allow=$ALLOW_DOWNGRADE"\n'
    )
    assert _SH is not None
    result = subprocess.run(
        [_SH, "-c", program, "sh", *args],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines()[-1] == f"allow={allowed}"
    if warned:
        assert f"Ignoring the argument {warned}" in result.stdout
    else:
        assert "Ignoring" not in result.stdout


@requires_pwsh
@pytest.mark.parametrize(
    ("args", "allowed", "warned"),
    [
        ([], "False", []),
        (["-AllowDowngrade"], "True", []),
        (["-Yes", "-AllowDowngrade"], "True", ["-Yes"]),
        (["-Yes", "--force"], "False", ["-Yes", "--force"]),
    ],
)
def test_update_ps1_takes_the_switch_and_warns_on_other_arguments(
    tmp_path: Path, args: list[str], allowed: str, warned: list[str]
) -> None:
    # The PowerShell counterpart of the update.sh test above: the script is run with
    # -File, as update.bat runs it, so the param block binds the switch and
    # leaves every other argument in $args.
    script = SCRIPTS["update.ps1"]
    loop = re.search(
        r"^foreach \(\$IgnoredArg in \$args\) \{\n.*?^\}$", script, re.M | re.S
    )
    assert loop, "update.ps1 never reads the arguments its param block leaves"
    probe = tmp_path / "probe.ps1"
    probe.write_bytes(
        "\n".join(
            (
                "param([switch]$AllowDowngrade)",
                "function Write-Warn { param([string]$Msg) Write-Output $Msg }",
                loop.group(0),
                '"allow=$AllowDowngrade"',
                "",
            )
        ).encode("utf-8")
    )
    assert _PWSH is not None
    result = subprocess.run(
        [
            _PWSH,
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(probe),
            *args,
        ],
        env=dict(os.environ, NO_COLOR="1", POWERSHELL_TELEMETRY_OPTOUT="1"),
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    lines = result.stdout.splitlines()
    assert lines[-1] == f"allow={allowed}"
    tail = ": the update takes only -AllowDowngrade; set everything else in the environment."
    assert [line for line in lines if line.startswith("Ignoring")] == [
        f"Ignoring the argument {arg}{tail}" for arg in warned
    ]


def test_the_docs_name_the_flag_and_the_variable() -> None:
    docs = REPO_ROOT / "site" / "content" / "docs"
    variables = (docs / "how-to" / "installer-environment-variables.mdx").read_text(
        "utf-8"
    )
    assert "| `APOTHEM_ALLOW_DOWNGRADE` |" in variables
    assert "--allow-downgrade" in variables
    assert "apothem rollback" in variables
