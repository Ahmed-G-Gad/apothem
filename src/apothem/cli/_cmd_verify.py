"""``apothem verify`` — verify a harness adapter installation."""

from __future__ import annotations

import sys
from collections.abc import Sequence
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
from apothem.cli._epilogs import _EP_VERIFY
from apothem.cli._helpers import (
    _EXIT_EXPECTED,
    _Adapter,
    _adapter_failure_result,
    _adapter_harness_root,
    _adapter_resolve_output_path,
    _CliUserError,
    _drift_state,
    _emit_expected_error,
    _exclusions_unavailable_entry,
    _fidelity,
    _harness_option,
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
from apothem.cli._ledger_state import ledger_problem_row
from apothem.cli._missing_block_report import (
    missing_block_paths,
    missing_block_text,
)
from apothem.cli._stray_begin_report import (
    record_lists,
    size_limited,
    stray_begin_note,
    stray_begin_paths,
)
from apothem.cli._user_level_report import is_project_scope, verify_hint
from apothem.lib.error_text import error_text
from apothem.lib.install_advisories import instruction_override_advisories
from apothem.lib.next_command import inline_command
from apothem.lib.profile import ProfileValidationError
from apothem.lib.propagation import user_home


@main.command(epilog=_EP_VERIFY)
@_harness_option
@_profile_option
@_project_option
@common_options
def verify(
    harness: str,
    profile: str | None,
    project: str | None,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Check that a harness's installed files are in place.

    Without --profile, verify checks that every file Apothem manages is present
    and valid. With --profile it also checks that they match that profile, so an
    install that has drifted from it fails.
    """
    fmt = resolve_format(output_format, json_flag)
    con = get_console(no_color=no_color, quiet=quiet)
    profile_path = _resolve_profile_path(profile) if profile is not None else None
    exclusions_warning: dict[str, object] | None = None
    try:
        project_root = _resolve_project_root(project)
        shared_profile: dict[str, Any] | None = (
            _load_profile(profile_path) if profile_path is not None else None
        )
        excludes_profile, exclusions_warning = _excludes_profile(
            harness, shared_profile
        )
        adapters = _pkg._select_and_load_adapters(
            harness,
            project_root,
            shared_profile=excludes_profile,
            apply_excludes=harness.strip().lower() == "all",
        )
    except ProfileValidationError as exc:
        _emit_expected_error(
            command="verify",
            fmt=fmt,
            harness=harness,
            profile_path=profile_path,
            error=_profile_error(exc),
        )
        return
    except _CliUserError as exc:
        _emit_expected_error(
            command="verify",
            fmt=fmt,
            harness=harness,
            profile_path=profile_path,
            error=exc.to_dict(),
            # Dropped excludes can *cause* this error: without them the
            # project-scope harnesses the operator excluded re-enter the
            # selection and demand --project. The advisory rides along so the
            # error names its own cause.
            warnings=([exclusions_warning] if exclusions_warning is not None else None),
        )
        return

    # Printed ahead of the rows so a resulting failure is attributable to the
    # unreadable profile rather than to the harnesses it stopped excluding.
    if exclusions_warning is not None and fmt != "json":
        get_error_console(no_color=no_color).print(
            f"[yellow]![/] {escape(str(exclusions_warning['message']))}"
        )

    sweep = _VerifySweep(
        fmt=fmt,
        con=con,
        no_color=no_color,
        project_root=project_root,
        shared_profile=shared_profile,
        profile_path=profile_path,
    )
    results: list[dict[str, object]] = []
    warnings: list[dict[str, object]] = (
        [exclusions_warning] if exclusions_warning is not None else []
    )
    last_output_path: Path | None = None
    all_verified = True
    for harness_id, adapter in adapters:
        output_path = _adapter_resolve_output_path(adapter, project_root)
        last_output_path = output_path
        row = _verify_row(sweep, harness_id, adapter, output_path)
        all_verified = all_verified and bool(row["verified"])
        results.append(row)
        warnings.extend(_override_notes(sweep, harness_id))

    if fmt == "json":
        payload = _lifecycle_envelope(
            status="success" if all_verified else "error",
            command="verify",
            action="verified",
            harness=harness,
            profile_path=profile_path,
            project_root=project_root,
            files_written=[],
            results=results,
            warnings=warnings,
            output_path=last_output_path if len(adapters) == 1 else None,
        )
        if len(results) == 1:
            payload["installed"] = results[0]["installed"]
            payload["verified"] = results[0]["verified"]
        emit_json(payload)

    if not all_verified:
        sys.exit(_EXIT_EXPECTED)


def _excludes_profile(
    harness: str, shared_profile: dict[str, Any] | None
) -> tuple[dict[str, Any] | None, dict[str, object] | None]:
    """Return the profile whose exclude_harnesses the batch selection honors.

    Batch selection honors the profile's exclude_harnesses, mirroring the
    install/update that produced the state: ``verify --harness all`` right
    after a green ``install --harness all`` must not report the excluded
    harnesses as missing. Without --profile the default profile supplies the
    excludes; an unreadable or absent default degrades to the full registry.
    Fidelity checking stays gated on an explicit --profile. Returns the
    profile and, when the default could not be read, the advisory recording
    the fallback.
    """
    if shared_profile is not None or harness.strip().lower() != "all":
        return shared_profile, None
    default_path = _resolve_profile_path(None)
    try:
        return _load_profile(default_path), None
    except (ProfileValidationError, OSError) as exc:
        # Dropping the excludes is the only way to keep going, but it
        # re-creates the false failure the excludes prevent — so the
        # fallback is recorded rather than swallowed.
        return None, _exclusions_unavailable_entry(default_path, exc)


@dataclass(frozen=True)
class _VerifySweep:
    """What every row of the verify report is worked out from.

    Attributes:
        fmt: The output format, ``plain`` or ``json``.
        con: The console for plain output.
        no_color: Whether to print without color.
        project_root: The project folder, or None without one.
        shared_profile: The settings of the profile ``--profile`` named, or None without
            the option.
        profile_path: That profile's file, or None without the option.
    """

    fmt: str
    con: Console
    no_color: bool
    project_root: Path | None
    shared_profile: dict[str, Any] | None
    profile_path: Path | None = None


def _verify_row(
    sweep: _VerifySweep, harness_id: str, adapter: _Adapter, output_path: Path
) -> dict[str, object]:
    """Verify one harness, print its line, and return its result row.

    The row's ``verified`` key carries the verdict; an adapter that raises
    yields an error row with ``verified`` false rather than aborting the batch.
    """
    project_root = sweep.project_root
    project = project_root if is_project_scope(adapter) else None
    try:
        installed = bool(
            _invoke_with_project(adapter.is_installed, project=project_root)
        )
        verified_struct = bool(
            _invoke_with_project(adapter.verify, project=project_root)
        )
        drift: str | None = None
        drifted: list[str] = []
        if sweep.shared_profile is not None:
            entry = _pkg.get_harness_entry(harness_id)
            drift = _drift_state(
                entry, adapter, installed, project_root, sweep.shared_profile
            )
            if drift == "drift":
                found = _fidelity(entry, adapter, project_root, sweep.shared_profile)
                drifted = [item.target for item in found if item.status != "faithful"]
    except Exception as exc:
        failure = _adapter_failure_result(harness_id, "verify", output_path, exc)
        failure["installed"] = False
        failure["verified"] = False
        if sweep.shared_profile is not None:
            failure["drift"] = "error"
        if sweep.fmt != "json":
            get_error_console(no_color=sweep.no_color).print(
                f"[red]✗[/] [cyan]{harness_id}[/] verify failed: "
                f"{escape(error_text(exc) + _run_step('for the fix', 'doctor', project=project_root))}"
            )
        return failure
    if installed:
        # The files may be whole, but no update, rollback or uninstall can run.
        unreadable = ledger_problem_row(
            harness_id,
            "verify",
            output_path,
            writing=False,
            fmt=sweep.fmt,
            no_color=sweep.no_color,
        )
        if unreadable is not None:
            return {**unreadable, "installed": True, "verified": False}
    # With --profile the verdict is structural presence AND profile
    # fidelity: a present-but-drifted install fails verify so a chosen
    # profile is confirmed faithfully installed, not merely present.
    verified = verified_struct and drift != "drift"
    row: dict[str, object] = {
        "harness": harness_id,
        "outcome": "unchanged" if verified else "error",
        "operation": "verify",
        "path": str(output_path),
        "message": _verify_message(
            verified_struct, drift, has_profile=sweep.shared_profile is not None
        ),
        "installed": installed,
        "verified": verified,
    }
    if drift is not None:
        row["drift"] = drift
    notes = (
        []
        if verified_struct
        else _failure_notes(
            row,
            harness_id,
            adapter,
            sweep.project_root,
            output_path,
            installed=installed,
            profile=sweep.profile_path,
        )
    )
    if sweep.fmt != "json":
        _print_verify_line(
            sweep.con,
            harness_id,
            output_path,
            verified_struct,
            drift,
            drifted=drifted,
            names_files="stray_begin" in row or "missing_block" in row,
            repair=_repair_step(
                harness_id,
                project,
                sweep.profile_path,
                installed=installed,
                notes=notes,
                drifted=verified_struct,
            ),
        )
        for note in notes:
            sweep.con.print(f"  [yellow]Note:[/] {escape(note)}")
    return row


def _failure_notes(
    row: dict[str, object],
    harness_id: str,
    adapter: _Adapter,
    project_root: Path | None,
    output_path: Path,
    *,
    installed: bool,
    profile: Path | None = None,
) -> list[str]:
    """Add why the structural check failed to *row*; return the notes to print.

    Says it where the cause is one the operator can act on, so the fix is not a
    guess: ``user_level`` names the user-home folders that are missing or not
    Apothem's, or that Apothem cannot prove it wrote (see
    :func:`_user_level_hint`), ``missing_block`` names each file that lost
    Apothem's block (see :func:`_missing_block_note`), and ``stray_begin``
    names each file that holds a
    BEGIN marker with no END marker, two or more whole blocks, or marker pairs
    no rule can place, such as Apothem's block inside a code block of the
    operator's (install and update keep such a marker, leave a file with two
    blocks as it is, and leave such a pair while an install record lists the
    file). Each note is also appended to the row's message.
    """
    notes: list[str] = []
    hint = _user_level_hint(
        harness_id,
        adapter,
        project_root,
        output_path,
        installed=installed,
        profile=profile,
    )
    if hint is not None:
        row["user_level"] = hint
        notes.append(str(hint["message"]))
    stray, note = _stray_begin_note(harness_id, adapter, project_root, profile)
    if stray:
        row["stray_begin"] = {"files": [str(path) for path in stray], "message": note}
        notes.append(note)
    missing, note = _missing_block_note(
        harness_id,
        adapter,
        project_root,
        output_path,
        profile,
        stray=stray,
        installed=installed,
    )
    if missing:
        row["missing_block"] = {
            "files": [str(path) for path in missing],
            "message": note,
        }
        notes.append(note)
    if notes:
        row["message"] = "; ".join([str(row["message"]), *notes])
    return notes


def _override_notes(sweep: _VerifySweep, harness_id: str) -> list[dict[str, object]]:
    """Return, and print under the harness's line, the notes for a hidden block.

    A file the harness loads ahead of its instruction file, in the same folder,
    hides the Apothem block while it has text; for OpenCode 1, an
    ``opencode.jsonc`` ``instructions`` list replaces the one in
    ``opencode.json``, and a ``config.json``, ``opencode.json`` or
    ``opencode.jsonc`` it cannot load stops it from loading any configuration
    (see ``install_advisories._installed_notes`` for when verify gives each).
    Verify gives the note only while the instruction file holds what the
    install wrote, under a passing or a failing row alike, and the note never
    changes the verdict.
    """
    notes = instruction_override_advisories(
        harness_id, home=user_home(), require_block=True
    )
    if sweep.fmt != "json":
        for note in notes:
            sweep.con.print(f"  [yellow]Note:[/] {escape(str(note['message']))}")
    return notes


def _user_level_hint(
    harness_id: str,
    adapter: _Adapter,
    project_root: Path | None,
    output_path: Path,
    *,
    installed: bool,
    profile: Path | None = None,
) -> dict[str, object] | None:
    """Return why a failed verify points at the user-home folders, or ``None``.

    The install root is the one the adapter's ``verify`` checks: the
    ``--project`` root of a project-scope harness, the harness folder of a
    user-scope one. For a harness that is not installed
    there, the unproven and unlisted pass is skipped (its update would install
    a harness the operator did not choose); the missing-folder note stays as
    it was.
    """
    try:
        project = project_root if is_project_scope(adapter) else None
        if not installed:
            return verify_hint(harness_id, installed=False)
        if is_project_scope(adapter):
            return verify_hint(
                harness_id, project_root=project_root, project=project, profile=profile
            )
        return verify_hint(
            harness_id,
            harness_root=_adapter_harness_root(adapter, output_path),
            profile=profile,
        )
    except OSError:
        return None


def _stray_begin_note(
    harness_id: str,
    adapter: _Adapter,
    project_root: Path | None,
    profile: Path | None = None,
) -> tuple[list[Path], str]:
    """Return the files whose markers fail *harness_id*'s verify, and the note.

    The note names each file and how to fix it (see :func:`stray_begin_note`;
    whether an install record lists a file, see :func:`record_lists`, decides
    whether it says that install and update leave the file as it is). No
    files and an empty note for a harness id the registry does not know (a
    test double), or when no file holds such a marker.
    """
    try:
        entry = _pkg.get_harness_entry(harness_id)
    except KeyError:
        return [], ""
    stray = stray_begin_paths(entry, adapter, project_root)
    if not stray:
        return [], ""
    project = project_root if is_project_scope(adapter) else None
    update, verify = (
        inline_command(action, harness=harness_id, project=project, profile=profile)
        for action in ("update", "verify")
    )
    note = stray_begin_note(
        stray,
        then=f"run {update}, then {verify}",
        listed=record_lists(entry, adapter, project_root),
        limited=size_limited(entry),
    )
    return stray, note


def _missing_block_note(
    harness_id: str,
    adapter: _Adapter,
    project_root: Path | None,
    output_path: Path,
    profile: Path | None = None,
    *,
    stray: list[Path],
    installed: bool,
) -> tuple[list[Path], str]:
    """Return the files that lost Apothem's block, and the note that says so.

    The note ends with the update that writes the block back. A missing file
    at *output_path* is left out, because the harness's own line already names
    it with that command, and so are the *stray* files, which have a note of
    their own. No files and an empty note for a harness id the registry does
    not know (a test double), or when no file lost its block.
    """
    try:
        entry = _pkg.get_harness_entry(harness_id)
    except KeyError:
        return [], ""
    found = missing_block_paths(
        entry, adapter, project_root, stray=stray, installed=installed
    )
    missing = [path for path in found if path != output_path or path.exists()]
    if not missing:
        return [], ""
    note = missing_block_text(missing, entry, adapter, project_root) + _run_step(
        "to write the block back and keep your own text",
        "update",
        harness=harness_id,
        project=project_root if is_project_scope(adapter) else None,
        profile=profile,
    )
    return missing, note


def _verify_message(
    verified_struct: bool, drift: str | None, *, has_profile: bool
) -> str:
    """Return the result message for one verified (or failed) harness."""
    if not verified_struct:
        return "managed targets missing or invalid"
    if drift == "drift":
        return "managed targets present but drifted from the profile"
    if has_profile:
        return "managed targets verified and profile-faithful"
    return "managed targets verified"


def _repair_step(
    harness_id: str,
    project: Path | None,
    profile: Path | None,
    *,
    installed: bool,
    notes: list[str],
    drifted: bool = False,
) -> str:
    """Return the ending of a failed verify line that says what to do.

    The update names *project*, the folder of a project-scope harness, and
    *profile*, the one ``--profile`` gave, so it applies the profile that was
    checked. *drifted* says that the files are in place but hold another profile.
    A harness that is not installed gets no command, because an update would
    install a harness the operator may not want. A failure with notes gets
    nothing here: the notes under the line give the steps.
    """
    if notes:
        return ""
    if not installed:
        return "; it is not installed"
    return _run_step(
        "to apply the profile" if drifted else "to repair it",
        "update",
        harness=harness_id,
        project=project,
        profile=profile,
    )


def _print_verify_line(
    con: Console,
    harness_id: str,
    output_path: Path,
    verified_struct: bool,
    drift: str | None,
    *,
    drifted: Sequence[str] = (),
    names_files: bool = False,
    repair: str = "",
) -> None:
    """Print one harness's verify verdict (plain mode).

    *drifted* names the files that hold something else than the profile gives.
    With *names_files* the failure is printed without the adapter's output path:
    the note under the line names the files to fix, which can be other files.
    *repair* ends any other failing line (see :func:`_repair_step`).
    """
    if verified_struct and drift != "drift":
        con.print(
            f"[green]✓[/] [cyan]{harness_id}[/] is verified at "
            f"{escape(str(output_path))}"
        )
    elif verified_struct:
        where = " and ".join(drifted) or str(output_path)
        con.print(
            f"[red]✗[/] [cyan]{harness_id}[/] is installed but drifted "
            f"from the profile at {escape(where + repair)}"
        )
    elif names_files:
        con.print(f"[red]✗[/] [cyan]{harness_id}[/] is NOT verified")
    else:
        con.print(
            f"[red]✗[/] [cyan]{harness_id}[/] is NOT verified "
            f"(expected path: {escape(str(output_path))}){escape(repair)}"
        )
