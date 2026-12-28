"""``apothem doctor`` — health checks for the installed harnesses.

doctor judges what is installed, not what could be. An uninstalled harness is
informational. An installed harness must pass its adapter's ``verify``, and
every hook command its install registered that doctor can trust must start
with a no-op payload; a hook command it cannot trust, or whose install it
finds no record of, is reported as not checked, with the reason (see
:mod:`apothem.cli._doctor_hooks`). A
present profile must validate. Any failed check exits 1; a machine with one
healthy harness exits 0.
"""

from __future__ import annotations

import json
import os
import platform
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath

from rich.console import Console
from rich.markup import escape
from rich.table import Table

import apothem.cli as _pkg
from apothem.cli import (
    _VERSION,
    main,
)
from apothem.cli._common_flags import (
    common_options,
    get_console,
    resolve_format,
)
from apothem.cli._doctor_hook_text import RegisteredHooks
from apothem.cli._doctor_hooks import LedgerOpenError, probe_hooks, registered_hooks
from apothem.cli._epilogs import _EP_DOCTOR
from apothem.cli._helpers import (
    _EXIT_EXPECTED,
    _Adapter,
    _CliUserError,
    _emit_expected_error,
    _harness_roots,
    _invoke_with_project,
    _project_option,
    _resolve_profile_path,
    _resolve_project_root,
)
from apothem.cli._json_formatter import emit_json
from apothem.cli._ledger_state import missing_projects
from apothem.cli._missing_block_report import (
    missing_block_paths,
    missing_block_text,
)
from apothem.cli._stray_begin_report import (
    markers_to_fix_by_hand,
    record_lists,
    size_limited,
    stray_begin_note,
    stray_begin_paths,
)
from apothem.harnesses._shared.install_driver_datahome import stores_in_home
from apothem.harnesses._shared.install_driver_sharedlock import writes_user_level
from apothem.lib.error_text import error_text
from apothem.lib.harness_registry import HarnessRegistryEntry
from apothem.lib.install_ledger import LedgerError, ledger_path
from apothem.lib.next_command import inline_command
from apothem.lib.profile import ProfileValidationError, load_profile_file
from apothem.lib.shell_quote import shell_quoted
from apothem.lib.user_settings import USER_SETTINGS

_STATUS_STYLE = {
    "ok": "[green]ok[/]",
    "not_installed": "[dim]not installed[/]",
    "needs_project": "[dim]needs --project[/]",
    "verify_failed": "[red]verify failed[/]",
    "hook_failed": "[red]hook failed[/]",
    "error": "[red]error[/]",
}


def _check(
    code: str,
    status: str,
    message: str,
    *,
    harness: str | None = None,
    fix: str | None = None,
) -> dict[str, object]:
    """Return one doctor check record (``status`` is pass, fail, or info)."""
    return {
        "code": code,
        "status": status,
        "harness": harness,
        "message": message,
        "fix": fix,
    }


def _update_command(harness: str, project: Path | None = None) -> str | None:
    """Return the ``update`` command line; a project-scope harness names its root.

    The root is quoted for the user's shell (:func:`shell_quoted`, the
    helper every printed command uses). ``None`` when those quotes cannot
    carry it.
    """
    command = f"update --harness {harness}"
    if project is None:
        return command
    quoted = shell_quoted(str(project))
    return None if quoted is None else f"{command} --project {quoted}"


def _update_fix(
    harness: str,
    project: Path | None = None,
    *,
    lead: str = "Run",
    then: str = "then run doctor again",
    same_prefix: bool = True,
) -> str:
    """Return the fix that runs :func:`_update_command`: *lead*, then *then*.

    The command ends the fix, after a colon, with no quotes or punctuation of
    its own around it, so a quoted root ends where the line does. A root the
    quotes cannot carry ends the fix in its place, named as it is. With
    *same_prefix*, the fix says to run it as the install was run.
    """
    prefix = " with the same command prefix you installed with" if same_prefix else ""
    command = _update_command(harness, project)
    if command is None:
        return (
            f"{lead} update --harness {harness}{prefix} and this folder as "
            f"--project, {then}: {project}"
        )
    return f"{lead} this command{prefix}, {then}: {command}"


def _unchecked_fix(
    name: str, project: Path | None, hooks: RegisteredHooks, reason: str
) -> str:
    """Return the fix for the ``hook.unchecked`` line that says *reason*."""
    # A file too large or not a regular file, or a link or stray file in the
    # hook folder, keeps its own fix: an update keeps such a file as it is.
    if reason in hooks.fixes:
        return hooks.fixes[reason]
    # A link the user did not make is removed, then the update runs.
    if reason in hooks.update_leads:
        return _update_fix(name, project, lead=hooks.update_leads[reason])
    # Run under the same Python, an update would record that Python inside the
    # project again, and doctor starts no such one unless it runs under it.
    # The update runs from a folder outside the project, which the command
    # names by its absolute root: a `python -m apothem` run in the project
    # folder would import an `apothem` package committed there, whatever
    # prefix started it. An active project environment puts its Python first
    # on PATH, where the npx shim finds it unless APOTHEM_PYTHON names one.
    if reason in hooks.run_with:
        return _update_fix(
            name,
            project,
            lead="If the project's virtual environment is active, "
            "deactivate it. Then from a folder outside the project, "
            "with an Apothem that runs under a Python outside the "
            "project (not one installed into the project's own "
            "environment; for npx, set APOTHEM_PYTHON to that "
            "Python), run",
            same_prefix=False,
        )
    return _update_fix(
        name,
        project,
        lead="Check the hook command or file named here. If Apothem installed it, run",
    )


def _probe_harness(
    entry: HarnessRegistryEntry,
    project_root: Path | None,
    checks: list[dict[str, object]],
) -> dict[str, object]:
    """Check one harness, append its check records, and return its report row."""
    name = entry.public_id
    row: dict[str, object] = {"name": name, "installed": False, "verified": None}
    fix = _update_fix(name, project_root if entry.scope == "project" else None)
    try:
        adapter = _pkg._load_adapter_for_entry(entry)
    except Exception as exc:
        row.update(status="error", error=f"{type(exc).__name__}: {error_text(exc)}")
        checks.append(
            _check(
                "harness.load_failed",
                "fail",
                f"{name}: the adapter could not be loaded ({row['error']}).",
                harness=name,
                fix="Run the installer, then run doctor again.",
            )
        )
        return row
    if entry.scope == "project" and project_root is None:
        row["status"] = "needs_project"
        return row
    try:
        installed = bool(
            _invoke_with_project(adapter.is_installed, project=project_root)
        )
        row["installed"] = installed
        if not installed:
            row["status"] = "not_installed"
            return row
        verified = bool(_invoke_with_project(adapter.verify, project=project_root))
    except Exception as exc:
        row.update(status="error", error=f"{type(exc).__name__}: {error_text(exc)}")
        checks.append(
            _check(
                "harness.probe_failed",
                "fail",
                f"{name}: the install could not be checked ({row['error']}).",
                harness=name,
                fix=fix,
            )
        )
        return row
    row["verified"] = verified
    if not verified:
        _report_verify_failure(entry, adapter, project_root, row, checks)
        return row
    checks.append(_check("harness.verified", "pass", f"{name} verifies.", harness=name))
    row["status"] = "ok"
    _probe_install_hooks(entry, adapter, project_root, row, checks)
    return row


def _report_verify_failure(
    entry: HarnessRegistryEntry,
    adapter: _Adapter,
    project_root: Path | None,
    row: dict[str, object],
    checks: list[dict[str, object]],
) -> None:
    """Record why an installed harness does not verify, with the fix.

    A file that holds a BEGIN marker with no END marker, two or more whole
    blocks, or marker pairs no rule can place gets its own check, whose fix
    names each such file: an update keeps that marker, or leaves such a file
    as it is, so the generic "run update" fix would not clear it. Such a
    marker leaves the rest of the install in place, so the harness's hooks
    are still started; its status stays ``verify_failed``, and the Hooks
    column shows how they did. A file that lost Apothem's block is named in
    the generic check, since the update it gives writes the block back.
    """
    name = entry.public_id
    project = project_root if entry.scope == "project" else None
    row["status"] = "verify_failed"
    stray = stray_begin_paths(entry, adapter, project_root)
    if not stray:
        missing = missing_block_paths(entry, adapter, project_root)
        what = (
            missing_block_text(missing, entry, adapter, project_root)
            if missing
            else "managed files are missing or changed"
        )
        checks.append(
            _check(
                "harness.verify_failed",
                "fail",
                f"{name} is installed but does not verify: {what}.",
                harness=name,
                fix=_update_fix(name, project),
            )
        )
        return
    held = "a file holds" if len(stray) == 1 else f"{len(stray)} files hold"
    what = (
        "Apothem markers to fix by hand"
        if any(markers_to_fix_by_hand(path) for path in stray)
        else "an Apothem BEGIN marker with no END marker"
    )
    checks.append(
        _check(
            "harness.stray_begin",
            "fail",
            f"{name} is installed but does not verify: {held} {what}.",
            harness=name,
            fix=stray_begin_note(
                stray,
                then=_update_fix(name, project, lead="run"),
                listed=record_lists(entry, adapter, project_root),
                limited=size_limited(entry),
            ),
        )
    )
    _probe_install_hooks(entry, adapter, project_root, row, checks)
    row["status"] = "verify_failed"


def _probe_install_hooks(
    entry: HarnessRegistryEntry,
    adapter: _Adapter,
    project_root: Path | None,
    row: dict[str, object],
    checks: list[dict[str, object]],
) -> None:
    """Start the hooks of the install doctor examined; record the outcome on *row*.

    Its root is the one :func:`_harness_roots` resolves: the harness folder of a
    user-scope harness, the ``--project`` root of a project-scope one (see
    :func:`_probe_registered_hooks`).
    """
    harness_root, scoped_project = _harness_roots(entry, adapter, project_root)
    install_root = harness_root if harness_root is not None else scoped_project
    if install_root is None:  # pragma: no cover - a project scope needs --project
        return
    _probe_registered_hooks(entry, install_root, row, checks)


def _probe_registered_hooks(
    entry: HarnessRegistryEntry,
    install_root: Path,
    row: dict[str, object],
    checks: list[dict[str, object]],
) -> None:
    """Start the hooks the install at *install_root* registered; record the outcome.

    *install_root* is the root doctor examined: the harness folder of a
    user-scope harness, the ``--project`` root of a project-scope one. Runs for
    a harness that verifies, and for one a stray BEGIN marker fails (see
    :func:`_report_verify_failure`). A ledger that cannot be read, damaged or
    not opened, is reported as ``ledger.unreadable`` (see
    :func:`_ledger_unreadable`).
    """
    name = entry.public_id
    project = install_root if entry.scope == "project" else None
    fix = _update_fix(name, project)
    try:
        hooks = registered_hooks(
            entry.package_key, root=install_root, project=project is not None
        )
    except LedgerError as exc:
        row.update(status="error", hooks=None)
        checks.append(_ledger_unreadable(entry, project, exc))
        return
    except LedgerOpenError as exc:
        row.update(status="error", hooks=None)
        cause = exc.__cause__
        checks.append(
            _ledger_unreadable(
                entry, project, cause if isinstance(cause, Exception) else exc
            )
        )
        return
    except OSError as exc:
        # Not the ledger: a lookup failed while doctor checked the hook
        # commands (a path, the project root or the interpreter), so they go
        # unchecked rather than blamed on the ledger.
        row["hooks"] = None
        checks.append(
            _check(
                "hook.unchecked",
                "info",
                f"{name}: doctor could not finish checking the hook commands "
                f"({error_text(exc)}), so they were not checked.",
                harness=name,
                fix=f"Make {exc.filename} readable, then run doctor again."
                if exc.filename
                else "Fix the error named here, then run doctor again.",
            )
        )
        return
    if hooks is None:
        row["hooks"] = None
        checks.append(
            _check(
                "hook.unchecked",
                "info",
                f"{name}: no install record for {install_root}, so its hook "
                "commands were not checked.",
                harness=name,
                fix=_update_fix(name, project, then="to record the install"),
            )
        )
        return
    for reason in hooks.unchecked:
        checks.append(
            _check(
                "hook.unchecked",
                "info",
                f"{name}: {reason}.",
                harness=name,
                fix=_unchecked_fix(name, project, hooks, reason),
            )
        )
    probes = [*hooks.unstartable, *probe_hooks(hooks.argvs)]
    failed = [probe for probe in probes if not probe.ok]
    row["hooks"] = {
        "probed": len(probes),
        "failed": [{"command": p.command, "detail": p.detail} for p in failed],
    }
    for probe in failed:
        checks.append(
            _check(
                "hook.start_failed",
                "fail",
                f"{name}: a registered hook command cannot start: {probe.command} "
                f"({probe.detail}).",
                harness=name,
                fix=_update_fix(
                    name,
                    project,
                    then="to put the hook scripts back, then run doctor again",
                )
                if probe.detail == "the hook script does not exist"
                else "Check that the interpreter in the hook command exists and "
                f"runs, then {fix[0].lower()}{fix[1:]}",
            )
        )
    if failed:
        row["status"] = "hook_failed"
    elif probes:
        checks.append(
            _check(
                "hook.started",
                "pass",
                f"{name}: {len(probes)} hook command(s) start.",
                harness=name,
            )
        )


def _ledger_unreadable(
    entry: HarnessRegistryEntry, project: Path | None, exc: Exception
) -> dict[str, object]:
    """Return the ``ledger.unreadable`` check for *exc*, with the fix that suits it.

    A damaged ledger (:class:`LedgerError`) is moved aside, and an update
    records a fresh install. A ledger the system will not open (another
    program holds it open without read sharing, or a permission is missing)
    is not damaged: the fix names the file and says to make it readable.
    """
    name = entry.public_id
    if isinstance(exc, LedgerError):
        fix = _update_fix(
            name,
            project,
            lead="Move the damaged ledger file aside, then run",
            then="to record a fresh install",
        )
    else:
        fix = (
            f"Make {ledger_path(entry.package_key)} readable (close any program "
            "that holds it open, or give your account read access to it), then "
            "run doctor again."
        )
    return _check(
        "ledger.unreadable",
        "fail",
        f"{name}: the install ledger cannot be read ({error_text(exc)}).",
        harness=name,
        fix=fix,
    )


def _check_missing_projects(
    entry: HarnessRegistryEntry, checks: list[dict[str, object]]
) -> None:
    """Name each install whose project folder is gone while its home files stay.

    Only one that also wrote in the user's home, which some harnesses always do and
    any does when the profile puts the data stores there. The folder can be on a
    drive that is not connected, so this is information.
    """
    key = entry.package_key
    always = writes_user_level(key) or key in USER_SETTINGS
    name = entry.public_id
    for folder in missing_projects(entry):
        if not always and not stores_in_home(key, folder):
            continue
        command = inline_command("uninstall", harness=name, project=folder)
        checks.append(
            _check(
                "harness.project_missing",
                "info",
                f"{name}: {folder}, where it is installed, is not there. What that "
                "install put in your home folder may still be.",
                harness=name,
                fix=f"If you deleted that folder, run {command}.",
            )
        )


@dataclass(frozen=True)
class _ProfileCheck:
    """What doctor found out about the shared profile.

    Attributes:
        path: The profile file.
        exists: Whether it is there.
        valid: Whether it can be used; None when it is not there.
        error: Why it cannot be used.
        error_code: The code of that problem.
    """

    path: Path
    exists: bool
    valid: bool | None = None
    error: str | None = None
    error_code: str | None = None


def _check_profile(checks: list[dict[str, object]]) -> _ProfileCheck:
    """Validate the default shared profile when present; append its check record."""
    profile_path = _resolve_profile_path(None)
    if not profile_path.exists():
        checks.append(
            _check(
                "profile.missing",
                "info",
                f"No shared profile at {profile_path}; install creates one.",
            )
        )
        return _ProfileCheck(path=profile_path, exists=False)
    try:
        load_profile_file(profile_path)
    except ProfileValidationError as exc:
        checks.append(
            _check(
                exc.diagnostic.code,
                "fail",
                f"The shared profile does not validate: {exc.diagnostic.reason}",
                fix=exc.diagnostic.fix,
            )
        )
        return _ProfileCheck(
            path=profile_path,
            exists=True,
            valid=False,
            error=str(exc),
            error_code=exc.diagnostic.code,
        )
    checks.append(_check("profile.valid", "pass", "The shared profile validates."))
    return _ProfileCheck(path=profile_path, exists=True, valid=True)


#: Where Git for Windows puts the bash that Claude Code runs hooks in, when it
#: is not on PATH. Claude Code also honors ``CLAUDE_CODE_GIT_BASH_PATH``.
_GIT_BASH_ENV = "CLAUDE_CODE_GIT_BASH_PATH"
_GIT_BASH_DEFAULTS = (
    Path("C:/Program Files/Git/bin/bash.exe"),
    Path("C:/Program Files (x86)/Git/bin/bash.exe"),
)


def _claude_plugin_enabled(config_dir: Path) -> bool:
    """Return True when Claude Code's user settings turn an Apothem plugin on."""
    try:
        settings = json.loads(
            (config_dir / "settings.json").read_text(encoding="utf-8")
        )
    except (OSError, ValueError):
        return False
    plugins = settings.get("enabledPlugins") if isinstance(settings, dict) else None
    if not isinstance(plugins, dict):
        return False
    return any(
        isinstance(name, str) and name.split("@", 1)[0] == "apothem" and value is True
        for name, value in plugins.items()
    )


def _is_wsl_launcher(found: str) -> bool:
    """Return True for the ``bash.exe`` Windows ships to start WSL.

    That launcher sits in the Windows system folder (or the WindowsApps alias
    folder) and starts a Linux shell, not Git Bash, so it cannot run the
    plugin's hooks and does not count as a bash.
    """
    folder = PureWindowsPath(found).parent
    parts = {part.casefold() for part in folder.parts}
    return "windowsapps" in parts or (
        folder.name.casefold() in {"system32", "sysnative"}
        and any(part == "windows" for part in parts)
    )


def _bash_available() -> bool:
    """Return True when a bash Claude Code can run hooks in is on this machine."""
    found = shutil.which("bash")
    if found is not None and not _is_wsl_launcher(found):
        return True
    override = os.environ.get(_GIT_BASH_ENV, "").strip()
    candidates = [Path(override)] if override else []
    candidates.extend(_GIT_BASH_DEFAULTS)
    return any(candidate.is_file() for candidate in candidates)


def _check_plugin_hook_shell(
    checks: list[dict[str, object]],
    *,
    windows: bool | None = None,
    config_dir: Path | None = None,
) -> None:
    """Report a Windows machine whose Apothem plugin hooks have no bash to run in.

    The plugin's hook commands start with ``bash``. On Windows, Claude Code
    runs them in Git Bash; without Git for Windows every plugin hook fails
    before Apothem's own code starts, so no fallback inside the hook can help.
    The check names the two fixes: install Git for Windows, or use the CLI
    install, whose hooks name the interpreter directly and need no shell.
    """
    on_windows = os.name == "nt" if windows is None else windows
    if not on_windows:
        return
    if config_dir is None:
        override = os.environ.get("CLAUDE_CONFIG_DIR", "").strip()
        config_dir = (
            Path(override).expanduser() if override else Path.home() / ".claude"
        )
    if not _claude_plugin_enabled(config_dir) or _bash_available():
        return
    checks.append(
        _check(
            "hook.plugin_shell_missing",
            "info",
            "The Apothem Claude Code plugin is turned on, but no bash was found, "
            "so its hooks cannot start on this Windows machine.",
            harness="claude-code",
            fix=(
                "Install Git for Windows (or set CLAUDE_CODE_GIT_BASH_PATH to its "
                "bash.exe), or run 'apothem install --harness claude-code', whose "
                "hooks need no shell."
            ),
        )
    )


@main.command(epilog=_EP_DOCTOR)
@_project_option
@common_options
def doctor(
    project: str | None,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Check the installed harnesses and the shared profile.

    For each installed harness, doctor checks its files and starts every hook
    command the install registered, with an empty payload. It also checks the
    shared profile and reports the Apothem, Python and platform versions. It
    exits 1 when a check fails. A harness that is not installed is listed, not
    failed. Pass --project to check project-scope harnesses too.
    """
    fmt = resolve_format(output_format, json_flag)
    con = get_console(no_color=no_color, quiet=quiet)
    try:
        project_root = _resolve_project_root(project)
    except _CliUserError as exc:
        _emit_expected_error(command="doctor", fmt=fmt, error=exc.to_dict())
        return

    checks: list[dict[str, object]] = []
    profile = _check_profile(checks)
    _check_plugin_hook_shell(checks)

    # Entries and adapters resolve through the apothem.cli package so the test
    # seams (patching apothem.cli.iter_harness_entries / _load_adapter_for_entry)
    # land here as they do for the other sweeps.
    harness_rows = [
        _probe_harness(entry, project_root, checks)
        for entry in _pkg.iter_harness_entries()
    ]
    for entry in _pkg.iter_harness_entries():
        _check_missing_projects(entry, checks)
    all_ok = not any(check["status"] == "fail" for check in checks)

    if fmt == "json":
        payload: dict[str, object] = {
            "version": _VERSION,
            "python": sys.version.split()[0],
            "platform": f"{platform.system()} {platform.release()}",
            "profile_path": str(profile.path),
            "profile_exists": profile.exists,
            "profile_valid": profile.valid,
            "project": str(project_root) if project_root is not None else None,
            "harnesses": harness_rows,
            "checks": checks,
            "all_ok": all_ok,
        }
        if profile.error is not None:
            payload["profile_error"] = profile.error
            payload["profile_error_code"] = profile.error_code
        emit_json(payload)
        if not all_ok:
            sys.exit(_EXIT_EXPECTED)
        return

    _render_doctor_report(con, profile, harness_rows, checks)
    if all_ok:
        _print_summary(con, harness_rows, checks)
        return
    sys.exit(_EXIT_EXPECTED)


def _print_summary(
    con: Console, harness_rows: list[dict[str, object]], checks: list[dict[str, object]]
) -> None:
    """Print the last line of a plain report in which no check failed.

    A hook check that was not run is named there, so the line never says
    every check passed when one did not run.
    """
    installed_count = sum(1 for row in harness_rows if row["installed"])
    # A harness can carry several unchecked reasons; it is named once.
    unchecked = list(
        dict.fromkeys(
            str(c["harness"]) for c in checks if c["code"] == "hook.unchecked"
        )
    )
    if unchecked:
        # "some" where the harness also started hook commands that passed.
        started: set[str] = set()
        for row in harness_rows:
            hooks = row.get("hooks")
            if isinstance(hooks, dict) and hooks.get("probed"):
                started.add(str(row["name"]))
        named = ", ".join(
            f"some hook commands of {harness}"
            if harness in started
            else f"the hook commands of {harness}"
            for harness in unchecked
        )
        con.print(
            f"[yellow]No check failed[/] ({installed_count} installed), but "
            f"{named} were not checked."
        )
    elif installed_count:
        con.print(f"[green]All checks passed[/] ({installed_count} installed).")
    else:
        con.print(
            "[green]All checks passed.[/] No harness is installed yet; "
            "install one with 'apothem install --harness <name>'."
        )


def _render_doctor_report(
    con: Console,
    profile: _ProfileCheck,
    harness_rows: list[dict[str, object]],
    checks: list[dict[str, object]],
) -> None:
    """Print the plain-mode report: environment, profile, harness table, failures."""
    con.print("[bold]Apothem Doctor[/]")
    con.print(f"  Version:   Apothem v{_VERSION}")
    con.print(f"  Python:    {sys.version.split()[0]}")
    con.print(f"  Platform:  {platform.system()} {platform.release()}")
    if not profile.exists:
        profile_note = "[yellow]missing[/]"
    elif profile.valid:
        profile_note = "[green]found, valid[/]"
    else:
        profile_note = "[red]found, invalid[/]"
    con.print(f"  Profile:   {escape(str(profile.path))} [{profile_note}]")
    if profile.valid is False and profile.error:
        con.print(f"             [red]{escape(profile.error)}[/]")

    table = Table(title="Harness Status", show_header=True, header_style="bold cyan")
    table.add_column("Harness", style="cyan")
    table.add_column("Status")
    table.add_column("Hooks", justify="right")
    for row in harness_rows:
        table.add_row(
            str(row["name"]), _STATUS_STYLE.get(str(row["status"]), ""), _hook_cell(row)
        )
    con.print(table)

    for check in checks:
        if check["status"] == "info" and check["fix"]:
            con.print(f"[yellow]![/] {escape(str(check['message']))}")
        elif check["status"] == "fail":
            con.print(f"[red]✗[/] {escape(str(check['message']))}")
        else:
            continue
        if check["fix"]:
            con.print(f"  Fix: {escape(str(check['fix']))}")


def _hook_cell(row: dict[str, object]) -> str:
    """Return the harness table's Hooks cell for one report row."""
    hooks = row.get("hooks")
    if hooks is None and "hooks" in row and row.get("status") == "ok":
        return "[yellow]not checked[/]"
    if not isinstance(hooks, dict):
        return ""
    failed = hooks.get("failed")
    failed_count = len(failed) if isinstance(failed, list) else 0
    if failed_count:
        return f"[red]{failed_count} failed[/]"
    return f"{hooks.get('probed', 0)} started"
