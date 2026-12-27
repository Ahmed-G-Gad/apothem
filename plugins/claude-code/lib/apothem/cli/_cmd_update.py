"""``apothem update`` + ``rollback`` + the update continuous-form aliases."""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import cast

import click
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
from apothem.cli._epilogs import (
    _EP_ROLLBACK,
    _EP_UPDATE,
)
from apothem.cli._helpers import (
    _EXIT_EXPECTED,
    _EXIT_PARTIAL,
    _adapter_harness_root,
    _adapter_resolve_output_path,
    _CliUserError,
    _confirmation_required_error,
    _emit_expected_error,
    _harness_option,
    _include_absent_option,
    _lifecycle_envelope,
    _profile_option,
    _project_option,
    _resolve_project_root,
    kept_listing,
    kept_paths,
)
from apothem.cli._json_formatter import emit_json
from apothem.cli._ledger_state import ledger_error
from apothem.cli._materialize import _materialize
from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver import MaterializationResult
from apothem.harnesses._shared.install_driver_homelink import (
    link_leaving_home_refusal,
)
from apothem.harnesses._shared.install_driver_reversal import LEFT_IN_PLACE
from apothem.harnesses._shared.install_driver_sharedback import (
    SHARED_PATHS,
    SHARED_USERS,
    kept_version_warning,
)
from apothem.harnesses._shared.install_driver_written import kept_file_warnings
from apothem.harnesses._shared.user_instructions_copy import remove_user_instructions
from apothem.harnesses._shared.user_setting import remove_user_setting
from apothem.lib import home_write_guard, install_ledger
from apothem.lib.error_text import error_text
from apothem.lib.install_ledger import LedgerRecord


@main.command(epilog=_EP_UPDATE)
@_harness_option
@_profile_option
@click.option("--dry-run", is_flag=True, help="Preview update without writing files.")
@_project_option
@_include_absent_option
@common_options
def update(
    harness: str,
    profile: str | None,
    dry_run: bool,
    project: str | None,
    include_absent: bool,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Reapply the current profile to a harness."""
    _materialize(
        harness,
        profile,
        dry_run,
        "update",
        "Updated",
        fmt=resolve_format(output_format, json_flag),
        quiet=quiet,
        no_color=no_color,
        project=project,
        verbose=verbose,
        include_absent=include_absent,
    )


def _make_updating_alias(name: str) -> click.Command:
    """Build the ``Updating`` / ``updating`` continuous-form alias."""

    @click.command(name=name, epilog=_EP_UPDATE, hidden=True)
    @_harness_option
    @_profile_option
    @click.option(
        "--dry-run",
        is_flag=True,
        help="Preview update without writing files.",
    )
    @_project_option
    @_include_absent_option
    @common_options
    def _alias(
        harness: str,
        profile: str | None,
        dry_run: bool,
        project: str | None,
        include_absent: bool,
        quiet: bool,
        verbose: bool,
        output_format: str,
        no_color: bool,
        json_flag: bool,
    ) -> None:
        """Same as update."""
        _materialize(
            harness,
            profile,
            dry_run,
            "update",
            "Updated",
            fmt=resolve_format(output_format, json_flag),
            quiet=quiet,
            no_color=no_color,
            project=project,
            verbose=verbose,
            include_absent=include_absent,
        )

    return _alias


def _record_harness_error(
    error: _CliUserError,
    *,
    solo: bool,
    harness_id: str,
    output_path: Path,
    fmt: str,
    harness: str,
    no_color: bool,
    plain_line: str,
    results: list[dict[str, object]],
) -> bool:
    """Dispatch a per-harness rollback error, solo or as a batch member.

    When only one harness was selected (*solo*), the error is the whole
    command's outcome: emit the structured expected-error envelope and return
    ``True`` so the caller stops. Otherwise the failure is one batch row: append
    an ``error`` result for *harness_id*, print *plain_line* to the error console
    outside JSON mode (so the failure is visible in plain mode, not only as a
    JSON row), and return ``False`` so the caller marks the batch errored and
    continues. *plain_line* is Rich markup, printed verbatim by the caller-chosen
    console.
    """
    if solo:
        _emit_expected_error(
            command="rollback",
            fmt=fmt,
            harness=harness,
            error=error.to_dict(),
        )
        return True
    results.append(
        {
            "harness": harness_id,
            "outcome": "error",
            "operation": "rollback",
            "path": str(output_path),
            "message": error.message,
        }
    )
    if fmt != "json":
        get_error_console(no_color=no_color).print(plain_line)
    return False


#: The reasons for a path left as it is that rolling another harness back can settle.
_SETTLED_ELSEWHERE = frozenset({"in-use", "no-backup"})


@dataclass(frozen=True)
class _RollbackRun:
    """What the user asked for, the same for every harness of the rollback.

    Attributes:
        harness: The harness the command named, or ``all``.
        install_id: The backup to go back to, or None for the newest.
        yes: Whether to go on without asking.
        fmt: The output format, ``plain`` or ``json``.
        no_color: Whether to print without color.
        con: The console for plain output.
        project_root: The project folder, or None without one.
        solo: Whether only one harness is rolled back; its error is then the command's.
    """

    harness: str
    install_id: str | None
    yes: bool
    fmt: str
    no_color: bool
    con: Console
    project_root: Path | None
    solo: bool


@dataclass
class _RollbackTally:
    """What the rollback has done so far, over all its harnesses."""

    #: One row per harness, for JSON output.
    results: list[dict[str, object]] = field(default_factory=list)
    #: Whether some harness got files back.
    restored_any: bool = False
    #: Whether some harness failed.
    errored: bool = False
    #: Where the harness visited last keeps its configuration.
    last_output_path: Path | None = None
    #: Swept paths left in place because something else now stands there, so
    #: nothing was restored at them (``nothing was restored there``).
    warnings: list[dict[str, object]] = field(default_factory=list)
    #: Warnings that rolling another harness back can settle, held until the run
    #: ends (see :func:`_report_unsettled`), each with its harness.
    unsettled: list[tuple[str, MaterializationResult]] = field(default_factory=list)

    def exit_code(self) -> int:
        """0 when clean; partial when something was restored; else expected-error."""
        if not self.errored:
            return 0
        return _EXIT_PARTIAL if self.restored_any else _EXIT_EXPECTED


class _RollbackRefusedError(Exception):
    """A harness whose recorded install cannot be resolved for rollback."""

    def __init__(self, error: _CliUserError, plain_line: str) -> None:
        super().__init__(error.message)
        self.error = error
        self.plain_line = plain_line


def _rollback_impl(
    harness: str,
    *,
    install_id: str | None,
    yes: bool,
    fmt: str,
    quiet: bool,
    no_color: bool,
    project: str | None,
) -> None:
    """Shared body for the ``rollback`` command.

    Resolves the recorded install (the latest, or the supplied ``--install-id``)
    for each selected harness, then reverses it through
    :func:`install_driver.rollback_install`: every recorded backup is restored
    to its recorded path, every file and directory the install created is
    removed. Emits the standard lifecycle envelope.
    """
    con = get_console(no_color=no_color, quiet=quiet)
    try:
        project_root = _resolve_project_root(project)
        selected = _pkg._selected_harness_ids(
            harness, shared_profile=None, apply_excludes=False
        )
        _pkg._require_project_for_selection(selected, project_root)
    except _CliUserError as exc:
        _emit_expected_error(
            command="rollback", fmt=fmt, harness=harness, error=exc.to_dict()
        )
        return

    # Destructive-confirmation gate: mirror uninstall — refuse up front with
    # a structured error when no prompt is possible (JSON mode or no
    # interactive terminal) and --yes was not given.
    if not yes and (fmt == "json" or not _pkg._stdin_is_interactive()):
        _emit_expected_error(
            command="rollback",
            fmt=fmt,
            harness=harness,
            error=_confirmation_required_error("rollback").to_dict(),
        )
        return

    run = _RollbackRun(
        harness=harness,
        install_id=install_id,
        yes=yes,
        fmt=fmt,
        no_color=no_color,
        con=con,
        project_root=project_root,
        solo=len(selected) == 1,
    )
    tally = _RollbackTally()
    try:
        for harness_id in selected:
            if not _rollback_harness(run, tally, harness_id):
                return
    finally:  # a declined prompt ends the run, not the report of what it did
        _report_unsettled(run, tally)

    exit_code = tally.exit_code()
    if fmt == "json":
        status = _pkg._status_for_exit_code(exit_code)
        emit_json(
            _lifecycle_envelope(
                status=status,
                command="rollback",
                action="rolled_back",
                harness=harness,
                profile_path=None,
                project_root=project_root,
                files_written=[
                    str(item["path"])
                    for item in tally.results
                    if item.get("outcome") in {"created", "updated"}
                ],
                results=tally.results,
                warnings=tally.warnings,
                output_path=tally.last_output_path if run.solo else None,
            )
        )
    if exit_code:
        sys.exit(exit_code)


def _report_unsettled(run: _RollbackRun, tally: _RollbackTally) -> None:
    """Report each warning in *tally* that no later harness of the run settled.

    A file one harness could not put back, or kept because another one uses it,
    comes back or goes when that one is rolled back too, in the same run or not.
    So a path is reported once, as the last harness that kept it left it, and
    not at all when another warning of the run names it.
    """
    settled = {
        os.path.normpath(str(row["path"]))
        for row in (*tally.results, *tally.warnings)
        if row.get("outcome") in {"created", "updated", "advisory", "warning"}
    }
    listed = [
        result.detail.get(SHARED_PATHS, result.path).split("\n")
        for _, result in tally.unsettled
    ]
    last = {
        os.path.normpath(path): index
        for index, paths in enumerate(listed)
        for path in paths
    }
    for index, (harness_id, result) in enumerate(tally.unsettled):
        paths = listed[index]
        left = [
            path
            for path in paths
            if (key := os.path.normpath(path)) not in settled and last[key] == index
        ]
        if not left:
            continue
        warning = result
        if SHARED_PATHS in result.detail and len(left) < len(paths):
            users = result.detail.get(SHARED_USERS, "").splitlines()
            warning = kept_version_warning(left, users) or result
        tally.warnings.append(_advisory(harness_id, warning))
        if run.fmt != "json":
            _print_left(run, harness_id, warning)


def _advisory(harness_id: str, result: MaterializationResult) -> dict[str, object]:
    """Return the JSON ``warnings`` entry for a path left as it is."""
    entry: dict[str, object] = {
        "harness": harness_id,
        "outcome": "advisory",
        "operation": "rollback",
        "path": result.path,
        "message": result.message,
    }
    if SHARED_PATHS in result.detail:
        entry["files"] = result.detail[SHARED_PATHS].split("\n")
    return entry


def _print_left(
    run: _RollbackRun,
    harness_id: str,
    result: MaterializationResult,
    label: str = "Warning",
) -> None:
    """Print the line for a path the rollback left as it is."""
    run.con.print(
        f"[yellow]{label}:[/] {harness_id} - {escape(str(result.path))} "
        f"{escape(str(result.message))}"
    )


def _rollback_harness(
    run: _RollbackRun, tally: _RollbackTally, harness_id: str
) -> bool:
    """Roll back one harness and fold its outcome into *tally*.

    Returns ``False`` once a solo run's failure has been emitted, so the caller
    stops; a batch member's failure is recorded and the batch continues.
    """
    entry = _pkg.get_harness_entry(harness_id)
    try:
        adapter = _pkg._load_adapter_for_entry(entry)
    except _CliUserError as exc:
        _emit_expected_error(
            command="rollback", fmt=run.fmt, harness=run.harness, error=exc.to_dict()
        )
        return False
    output_path = _adapter_resolve_output_path(adapter, run.project_root)
    tally.last_output_path = output_path
    if entry.scope == "user":
        install_root = _adapter_harness_root(adapter, output_path)
        root_kwargs: dict[str, Path] = {"harness_root": install_root}
    else:
        # Spelled as the install record spells it: an install made through
        # the Python API can keep the project folder as typed, a link included.
        install_root = install_ledger.recorded_root(
            entry.package_key, cast(Path, run.project_root)
        )
        root_kwargs = {"project_root": install_root}

    try:
        record = _rollback_record(run, entry.package_key, harness_id, install_root)
    except _RollbackRefusedError as refused:
        if _record_harness_error(
            refused.error,
            solo=run.solo,
            harness_id=harness_id,
            output_path=output_path,
            fmt=run.fmt,
            harness=run.harness,
            no_color=run.no_color,
            plain_line=refused.plain_line,
            results=tally.results,
        ):
            return False
        tally.errored = True
        return True

    if not record.targets and not record.created_dirs and not record.removed:
        tally.results.append(
            {
                "harness": harness_id,
                "outcome": "skipped",
                "operation": "rollback",
                "path": str(output_path),
                "message": "the install recorded no changes; nothing to roll back",
            }
        )
        if run.fmt != "json":
            run.con.print(
                f"[dim]{harness_id}: install {escape(str(record.install_id))} "
                "recorded no changes; nothing to roll back.[/]"
            )
        return True

    # A rollback that a link leaving the home refuses changes nothing, so it
    # is not confirmed first; rollback_install reports the refusal.
    harness_root = root_kwargs.get("harness_root")
    if not run.yes and (
        harness_root is None
        or link_leaving_home_refusal(harness_root, operation="rollback_refused") is None
    ):
        click.confirm(
            f"Roll back {harness_id} to the state before install {record.install_id}?",
            abort=True,
        )

    # Reverse the record target by target: restore each recorded backup
    # to its recorded path, remove what the install created, and remove
    # the directories it created once empty.
    target_results: list[MaterializationResult] = install_driver.rollback_install(
        record, harness_name=entry.package_key, **root_kwargs
    )
    # A rollback stopped because the ledger of the shared user-level folders
    # could not be read, or because a link leads the install root out of the
    # home, changed nothing, so the install stays recorded and the command can
    # be run again once the ledger is repaired or the link fixed.
    stopped = any(
        item.outcome == "error"
        and item.operation in {"shared_retained", "rollback_refused"}
        for item in target_results
    )
    # A harness that keeps records of its own outside the install record (the
    # Claude Code plugin records) brings them in line once the rollback ran.
    after_rollback = getattr(adapter, "after_rollback", None)
    after: list[MaterializationResult] = []
    if not stopped and callable(after_rollback) and harness_root is not None:
        after = after_rollback(record, harness_root=harness_root)
    if not stopped:
        target_results = [
            *target_results,
            *_end_install(entry.package_key, install_root, record, target_results),
        ]
        install_driver.apply_retention(entry.package_key)
        # Once no project has the harness any more, what an install added to the
        # user's own files goes too.
        after = [
            *after,
            *remove_user_setting(entry.package_key),
            *remove_user_instructions(entry.package_key),
        ]
    _record_rollback_results(run, tally, harness_id, record, target_results)
    _record_after_rollback(run, tally, harness_id, after)
    return True


def _end_install(
    package_key: str,
    install_root: Path,
    record: LedgerRecord,
    target_results: list[MaterializationResult],
) -> list[MaterializationResult]:
    """Append the rollback of *record* to the ledger, which ends that install.

    Returns:
        The error to report when the record could not be written (a disk that
        filled up, say); the files are rolled back either way.
    """
    entry = LedgerRecord.create(
        harness=package_key,
        root=install_root,
        kind="rollback",
        targets=install_driver.backup_ledger_targets(target_results),
        install_id=record.install_id,
    )
    try:
        install_ledger.append_record(entry)
    except home_write_guard.RealHomeWriteError:
        raise
    except OSError as exc:
        return [
            MaterializationResult(
                outcome="error",
                operation="record_rollback",
                path=str(install_ledger.ledger_path(package_key)),
                message=(
                    "the files are rolled back, but the rollback could not be "
                    f"recorded ({error_text(exc)}). Fix what stopped it, then run the command "
                    "again"
                ),
            )
        ]
    return []


def _record_after_rollback(
    run: _RollbackRun,
    tally: _RollbackTally,
    harness_id: str,
    after: list[MaterializationResult],
) -> None:
    """Fold what an adapter's ``after_rollback`` did into *tally*, and report it.

    Each result is listed; a warning (a record the rollback could not take out)
    also joins the run's warnings and prints in plain output.
    """
    for result in after:
        entry: dict[str, object] = {
            "harness": harness_id,
            "outcome": result.outcome,
            "operation": "rollback",
            "path": result.path,
            "message": result.message,
        }
        tally.results.append(entry)
        if result.outcome != "warning":
            continue
        tally.warnings.append(entry)
        if run.fmt != "json":
            run.con.print(
                f"[yellow]Warning:[/] {harness_id} - {escape(result.message)}"
            )


def _refuse_reversed(harness_id: str, install_id: str) -> None:
    """Refuse to roll back an install a rollback or uninstall already reversed.

    Raises:
        _RollbackRefusedError: Always.
    """
    reason = f"install {install_id!r} was already rolled back or uninstalled"
    reversed_already = _CliUserError(
        code="rollback.already_reversed",
        message="That install was already reversed.",
        field="install-id",
        reason=f"{harness_id}: {reason}.",
        fix="Leave --install-id out to roll back the install now in place.",
    )
    raise _RollbackRefusedError(
        reversed_already, f"[red]✗[/] {harness_id} rollback refused: {escape(reason)}."
    )


def _rollback_record(
    run: _RollbackRun, package_key: str, harness_id: str, install_root: Path
) -> LedgerRecord:
    """Return the install record to reverse: ``--install-id``'s, else the current.

    The current install is the newest one still in place, so a second rollback
    reverses the install before it rather than the one already reversed. An
    ``--install-id`` naming an install a rollback or uninstall already
    reversed is refused: reversing it again would remove what came after.

    Raises:
        _RollbackRefusedError: When the ledger is corrupted, cannot be read or
            added to, holds no such record, or the record was already reversed.
    """
    install_id = run.install_id
    try:
        active = install_ledger.active_install_records(package_key, root=install_root)
        if install_id is not None:
            record = install_ledger.find_record(
                package_key, install_id, root=install_root
            )
            if record is not None and all(
                live.install_id != install_id for live in active
            ):
                _refuse_reversed(harness_id, install_id)
        else:
            record = active[-1] if active else None
    except install_ledger.LedgerError as exc:
        # The ledger is the source of truth for what to restore; a corrupted
        # record cannot be silently skipped without risking a wrong or
        # partial rollback, so surface it as a structured error rather than
        # letting the raw parse failure escape as a traceback.
        corrupt = _CliUserError(
            code="rollback.ledger_corrupt",
            message="The install ledger is corrupted.",
            field="harness",
            reason=f"{harness_id}: {exc}.",
            fix="Run 'apothem doctor'; it names the ledger file and says how to "
            "fix it.",
        )
        raise _RollbackRefusedError(
            corrupt,
            f"[red]✗[/] {harness_id} rollback failed: its install ledger "
            "is damaged; run 'apothem doctor' for the fix.",
        ) from exc
    except OSError as exc:
        raise _closed_ledger(harness_id, exc) from exc

    if record is None:
        reason = (
            f"no install record with id {install_id!r}"
            if install_id is not None
            else "no recorded install to roll back"
        )
        no_record = _CliUserError(
            code="rollback.no_record",
            message="Nothing to roll back.",
            field="install-id" if install_id is not None else "harness",
            reason=f"{harness_id}: {reason}.",
            fix="Install first with 'apothem install --harness <name>', check "
            "--harness and --project, or pass an --install-id that "
            "the harness's ledger under ~/.apothem/state/ lists.",
        )
        # Mirror uninstall: a batch member's failure is visible in plain
        # mode, not only as a JSON result row.
        raise _RollbackRefusedError(
            no_record, f"[red]✗[/] {harness_id} rollback failed: {escape(reason)}."
        )
    try:
        install_ledger.require_writable(package_key)
    except OSError as exc:
        raise _closed_ledger(harness_id, exc, writing=True) from exc
    return record


def _closed_ledger(
    harness_id: str, exc: OSError, *, writing: bool = False
) -> _RollbackRefusedError:
    """Return the refusal for a ledger the system would not open."""
    closed = ledger_error(harness_id, exc, writing=writing)
    return _RollbackRefusedError(
        closed,
        f"[red]✗[/] {harness_id} rollback failed: {escape(closed.reason)} "
        f"{escape(closed.fix)}",
    )


def _kept_by_rollback(
    target_results: list[MaterializationResult],
) -> list[MaterializationResult]:
    """Return a warning for each path the rollback kept because it is not Apothem's.

    A file the install created that has changed since, or a file of the
    operator's in a folder it created, stays; each such target, and each
    folder that keeps such files, gets one warning.
    """
    whole = [
        result
        for result in target_results
        if result.outcome == "warning" and "kept_reason" in result.detail
    ]
    return [*whole, *kept_file_warnings(target_results)]


def _kept_dict(harness_id: str, warning: MaterializationResult) -> dict[str, object]:
    """Return the JSON ``warnings`` entry for a path the rollback kept.

    ``files`` lists each file kept, as the uninstall's warnings do.
    """
    entry: dict[str, object] = {"harness": harness_id, **warning.to_dict()}
    entry["files"] = kept_paths(warning)
    detail = entry.get("detail")
    if isinstance(detail, dict):
        detail.pop("kept_files", None)
    return entry


def _record_rollback_results(
    run: _RollbackRun,
    tally: _RollbackTally,
    harness_id: str,
    record: LedgerRecord,
    target_results: list[MaterializationResult],
) -> None:
    """Fold one harness's per-target rollback results into *tally*, and report."""
    harness_failures: list[MaterializationResult] = []
    for result in target_results:
        if result.outcome in {"created", "updated"}:
            tally.restored_any = True
        elif result.detail.get(LEFT_IN_PLACE) in _SETTLED_ELSEWHERE:
            tally.unsettled.append((harness_id, result))
        elif LEFT_IN_PLACE in result.detail:
            tally.warnings.append(_advisory(harness_id, result))
        elif result.outcome == "error":
            tally.errored = True
            harness_failures.append(result)
        entry_dict: dict[str, object] = {
            "harness": harness_id,
            "outcome": result.outcome,
            "operation": "rollback",
            "path": result.path,
            "message": result.message,
        }
        if result.backup_path is not None:
            entry_dict["backup_path"] = result.backup_path
        tally.results.append(entry_dict)
    kept_here = _kept_by_rollback(target_results)
    tally.warnings.extend(_kept_dict(harness_id, warning) for warning in kept_here)
    if run.fmt == "json":
        return
    # A restore failure is visible in plain mode, not only as a JSON
    # result row — and never behind an unconditional success line.
    err_con = get_error_console(no_color=run.no_color)
    for failed in harness_failures:
        err_con.print(
            f"[red]✗[/] {harness_id} restore failed: "
            f"{escape(str(failed.path))} — {escape(str(failed.message))}"
        )
    if not harness_failures:
        run.con.print(
            f"[green]✓[/] Rolled back [cyan]{harness_id}[/] to the state before "
            f"install [dim]{escape(str(record.install_id))}[/]"
        )
    # What the rollback kept is listed whether or not a restore failed.
    for warning in kept_here:
        listed = kept_listing(warning.message, kept_paths(warning), warning.path)
        run.con.print(f"[yellow]Warning:[/] {harness_id} - {escape(listed)}")
    # A swept or removed path is restored only where files are missing (see
    # ``rollback_install``); say what was kept and where the backup is.
    for kept in target_results:
        reason = kept.detail.get(LEFT_IN_PLACE)
        if kept.outcome == "error" or reason in _SETTLED_ELSEWHERE:
            continue
        if reason is not None:
            _print_left(run, harness_id, kept)
        elif kept.operation == "restore_backup" and (
            "missing file" in kept.message or kept.message.startswith("left in place")
        ):
            _print_left(run, harness_id, kept, "Note")


@main.command(epilog=_EP_ROLLBACK)
@_harness_option
@click.option(
    "--install-id",
    default=None,
    metavar="ULID",
    help=(
        "Undo the install with this id, listed in the harness's ledger under "
        "~/.apothem/state/ (default: the newest install still in place)."
    ),
)
@click.option(
    "--last",
    is_flag=True,
    help="Roll back the newest install still in place (the default).",
)
@click.option("--yes", is_flag=True, help="Skip confirmation prompt.")
@_project_option
@common_options
def rollback(
    harness: str,
    install_id: str | None,
    last: bool,
    yes: bool,
    project: str | None,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Restore a harness to its state before an install."""
    if install_id is not None and last:
        _emit_expected_error(
            command="rollback",
            fmt=resolve_format(output_format, json_flag),
            harness=harness,
            error=_CliUserError(
                code="rollback.conflicting_selectors",
                message="Pass at most one of --install-id and --last.",
                field="install-id",
                reason="--install-id selects a specific install; --last selects "
                "the most recent. They are mutually exclusive.",
                fix="Drop --last to roll back the given id, or drop --install-id "
                "to roll back the latest.",
            ).to_dict(),
        )
        return
    _rollback_impl(
        harness,
        install_id=install_id,
        yes=yes,
        fmt=resolve_format(output_format, json_flag),
        quiet=quiet,
        no_color=no_color,
        project=project,
    )


main.add_command(_make_updating_alias("Updating"))


main.add_command(_make_updating_alias("updating"))
