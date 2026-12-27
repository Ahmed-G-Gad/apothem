"""``apothem status`` — install/verify/drift sweep across every harness."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.markup import escape

import apothem.cli as _pkg
from apothem.cli import main
from apothem.cli._common_flags import (
    common_options,
    get_console,
    get_error_console,
    resolve_format,
)
from apothem.cli._epilogs import _EP_STATUS
from apothem.cli._helpers import (
    _EXIT_PARTIAL,
    _Adapter,
    _adapter_failure_result,
    _baseline_unavailable_entry,
    _CliUserError,
    _drift_state,
    _emit_expected_error,
    _invoke_with_project,
    _lifecycle_envelope,
    _load_profile,
    _profile_error,
    _profile_option,
    _project_option,
    _resolve_profile_path,
    _resolve_project_root,
    _run_step,
)
from apothem.cli._json_formatter import emit_json
from apothem.lib.error_text import error_text
from apothem.lib.harness_registry import HarnessRegistryEntry, iter_harness_entries
from apothem.lib.profile import ProfileValidationError

_DRIFT_STYLE = {
    "in-sync": "[green]matches the profile[/]",
    "drift": "[yellow]drifted from the profile[/]",
    "unknown": "[dim]drift unknown[/]",
}


@main.command(epilog=_EP_STATUS)
@_profile_option
@_project_option
@common_options
def status(
    profile: str | None,
    project: str | None,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Show what is installed, verified and drifted."""
    fmt = resolve_format(output_format, json_flag)
    con = get_console(no_color=no_color, quiet=quiet)
    try:
        project_root = _resolve_project_root(project)
    except _CliUserError as exc:
        _emit_expected_error(command="status", fmt=fmt, error=exc.to_dict())
        return
    profile_path = _resolve_profile_path(profile)
    baseline_warning: dict[str, object] | None = None
    try:
        shared_profile = _load_profile(profile_path)
    except ProfileValidationError as exc:
        # An explicit --profile names the drift baseline the operator wants
        # compared against; an unreadable one is a user error surfaced like
        # diff/install/update rather than silently degraded.
        if profile is not None:
            _emit_expected_error(
                command="status",
                fmt=fmt,
                profile_path=profile_path,
                error=_profile_error(exc),
            )
            return
        # The default profile is the drift baseline but not a status
        # precondition: an unreadable one degrades drift to "unknown" rather
        # than aborting the read-only sweep (installed/verified stay reportable).
        shared_profile = {}
        baseline_warning = _baseline_unavailable_entry(profile_path, exc)

    # The degradation is deliberate but must never be silent: report it once,
    # up front, so the rows below are read as degraded rather than clean.
    if baseline_warning is not None and fmt != "json":
        con.print(f"[yellow]![/] {escape(str(baseline_warning['message']))}")

    sweep = _StatusSweep(
        fmt=fmt,
        con=con,
        no_color=no_color,
        project_root=project_root,
        shared_profile=shared_profile,
        has_baseline=baseline_warning is None,
        profile_path=profile_path if profile is not None else None,
    )
    results: list[dict[str, object]] = []
    errored = False
    for entry in iter_harness_entries():
        row, row_errored = _status_row(sweep, entry)
        results.append(row)
        errored = errored or row_errored

    exit_code = _EXIT_PARTIAL if errored else 0

    if fmt == "json":
        payload = _lifecycle_envelope(
            status=_pkg._status_for_exit_code(exit_code),
            command="status",
            action="status",
            harness="all",
            profile_path=profile_path,
            project_root=project_root,
            files_written=[],
            results=results,
            warnings=[baseline_warning] if baseline_warning is not None else [],
        )
        emit_json(payload)
        if exit_code:
            sys.exit(exit_code)
        return

    if not results:
        con.print("[yellow]No harness adapters registered.[/]")
    if exit_code:
        sys.exit(exit_code)


@dataclass(frozen=True)
class _StatusSweep:
    """What every row of the status table is worked out from.

    Attributes:
        fmt: The output format, ``plain`` or ``json``.
        con: The console for plain output.
        no_color: Whether to print without color.
        project_root: The project folder, or None without one.
        shared_profile: The profile's settings.
        has_baseline: Whether files can be compared with what the profile gives.
        profile_path: The file ``--profile`` named, or None for the default one.
    """

    fmt: str
    con: Console
    no_color: bool
    project_root: Path | None
    shared_profile: dict[str, Any]
    has_baseline: bool
    profile_path: Path | None = None


def _status_row(
    sweep: _StatusSweep, entry: HarnessRegistryEntry
) -> tuple[dict[str, object], bool]:
    """Compute and print one harness's status row; return it and whether it errored."""
    harness_id = entry.public_id
    project = sweep.project_root if entry.scope == "project" else None
    try:
        adapter = _pkg._load_adapter_for_entry(entry)
    except Exception as exc:
        # Adapter loading is the untrusted edge: one adapter raising (a
        # structured load error or any uncaught import-time fault) becomes a
        # recorded error row, never an aborted sweep.
        failure = _adapter_failure_result(harness_id, "status", None, exc)
        if sweep.fmt != "json":
            get_error_console(no_color=sweep.no_color).print(
                f"[red]✗[/] [cyan]{harness_id}[/] failed to load: "
                f"{escape(error_text(exc) + _run_step('for the fix', 'doctor', project=sweep.project_root))}"
            )
        return failure, True

    # Project-scope harnesses without a --project cannot resolve their target;
    # surface a skipped row rather than crashing (mirrors verify's gate).
    if entry.scope == "project" and sweep.project_root is None:
        if sweep.fmt != "json":
            sweep.con.print(
                f"[yellow]-[/] [cyan]{harness_id}[/] needs --project "
                "(project-scope harness)"
            )
        return {
            "harness": harness_id,
            "installed": False,
            "verified": False,
            "drift": "needs-project",
        }, False

    try:
        installed, verified, drift = _probe_status(sweep, entry, adapter)
    except Exception as exc:
        failure = _adapter_failure_result(harness_id, "status", None, exc)
        failure["installed"] = False
        failure["verified"] = False
        failure["drift"] = "error"
        if sweep.fmt != "json":
            get_error_console(no_color=sweep.no_color).print(
                f"[red]✗[/] [cyan]{harness_id}[/] status failed: "
                f"{escape(error_text(exc) + _run_step('for the fix', 'doctor', project=sweep.project_root))}"
            )
        return failure, True

    if sweep.fmt != "json":
        sweep.con.print(
            _status_line(
                harness_id,
                installed,
                verified,
                drift,
                project=project,
                profile=sweep.profile_path,
            )
        )
    return {
        "harness": harness_id,
        "installed": installed,
        "verified": verified,
        "drift": drift,
    }, False


def _status_line(
    harness_id: str,
    installed: bool,
    verified: bool,
    drift: str,
    *,
    project: Path | None = None,
    profile: Path | None = None,
) -> str:
    """Return one harness's plain-mode line, naming the command that repairs it.

    *project* is the project folder of a project-scope harness, which its
    commands need. *profile* is the profile the drift was measured against when
    the operator named one, so the update applies that profile.

    Example:
        >>> _status_line("codex", False, False, "absent")
        '[dim]-[/] [cyan]codex[/]  not installed'
    """
    if not installed:
        return f"[dim]-[/] [cyan]{harness_id}[/]  not installed"
    mark = "[green]✓[/]" if verified else "[red]✗[/]"
    state = "verified" if verified else "not verified"
    line = f"{mark} [cyan]{harness_id}[/]  installed, {state}, "
    line += _DRIFT_STYLE.get(drift, drift)
    if not verified:
        line += escape(
            _run_step("for the cause", "verify", harness=harness_id, project=project)
        )
    elif drift == "drift":
        line += escape(
            _run_step(
                "to apply the profile",
                "update",
                harness=harness_id,
                project=project,
                profile=profile,
            )
        )
    return line


def _probe_status(
    sweep: _StatusSweep, entry: HarnessRegistryEntry, adapter: _Adapter
) -> tuple[bool, bool, str]:
    """Return one adapter's ``(installed, verified, drift)``; adapter faults raise."""
    project_root = sweep.project_root
    installed = bool(_invoke_with_project(adapter.is_installed, project=project_root))
    verified = bool(_invoke_with_project(adapter.verify, project=project_root))
    # Without a readable baseline there is nothing to compare an
    # installed harness against — comparing to an empty profile would
    # misreport every install as drifted.
    if not sweep.has_baseline:
        return installed, verified, "unknown" if installed else "absent"
    drift = _drift_state(entry, adapter, installed, project_root, sweep.shared_profile)
    return installed, verified, drift
