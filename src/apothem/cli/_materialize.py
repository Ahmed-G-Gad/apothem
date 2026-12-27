"""Shared install/update materialization orchestrators.

``_materialize`` drives a single-harness or batch install/update from the
shared profile (blast-radius preview, placeholder advisory, fail-fast batch
error handling — the first harness failure aborts the run and emits the
partial result accumulated so far, lifecycle envelope);
``_dry_run_materialization`` returns a
no-write plan run. Both are consumed by the install / update / quickstart
command modules. Patchable-helper call sites resolve through the
``apothem.cli`` package (``_pkg``)."""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

import click
from rich.console import Console
from rich.markup import escape

import apothem.cli as _pkg
from apothem.cli._clean_slate_phase import _clean_slate_phase, _refuse_unsafe_home
from apothem.cli._common_flags import get_console, get_error_console
from apothem.cli._helpers import (
    _EXIT_EXPECTED,
    _EXIT_PARTIAL,
    _Adapter,
    _adapter_resolve_output_path,
    _CliUserError,
    _emit_expected_error,
    _invoke_with_project,
    _lifecycle_envelope,
    _load_profile,
    _materialization_error,
    _partition_blast_radius,
    _placeholder_advisory_entry,
    _placeholder_identity_fields,
    _profile_error,
    _profile_scaffold_text,
    _refuse_profile_outside_home,
    _refused_by_system,
    _render_blast_radius,
    _resolve_profile_path,
    _resolve_project_root,
    _result_dicts,
    _warning_dicts,
    _with_commands,
    _write_profile_text_safely,
    kept_listing,
)
from apothem.cli._instructions_report import (
    repeated_text_advisories,
    text_advisories,
)
from apothem.cli._json_formatter import emit_json
from apothem.cli._ledger_state import require_ledger
from apothem.cli._presence_gate import NO_TOOL_REASON, GateOutcome, resolve_policy
from apothem.cli._user_level_report import (
    is_project_scope,
    ledger_holders,
    shared_folders,
    user_level_write_advisory,
)
from apothem.harnesses._shared.install_driver import (
    MaterializationError,
    MaterializationResult,
    MaterializationRun,
)
from apothem.harnesses._shared.install_driver_blocks import LEFT_AS_IS
from apothem.harnesses._shared.install_driver_materialize import raise_on_error
from apothem.harnesses._shared.install_driver_types import ADVISORY, NOTICE
from apothem.harnesses._shared.user_instructions_copy import planned_copy
from apothem.lib import home_write_guard
from apothem.lib.clean_slate import CleanSlateResult
from apothem.lib.error_text import error_text
from apothem.lib.harness_registry import package_key_for_public_id
from apothem.lib.install_advisories import (
    adoption_advisories,
    hook_review_advisories,
    instruction_override_advisories,
    mcp_profile_advisories,
    shared_root_advisories,
)
from apothem.lib.next_command import inline_command
from apothem.lib.profile import (
    ProfileValidationError,
    coerce_profile,
    resolve_profile_path,
    validate_profile,
)
from apothem.lib.propagation import user_home
from apothem.lib.user_instructions import DEFAULT_FILE


@dataclass(frozen=True)
class _RunContext:
    """What the user asked for, the same in every step of an install or update."""

    #: The harness the command named, or ``all``.
    harness: str
    #: The profile file in use.
    profile_path: Path
    #: The command's name, such as ``install``.
    verb_present: str
    #: The same verb for the report, such as ``installed``.
    verb_past: str
    #: The output format, ``plain`` or ``json``.
    fmt: str
    #: Whether to show the changes without making them.
    dry_run: bool
    #: Whether to print nothing but errors.
    quiet: bool
    #: Whether to print each warning by itself.
    verbose: bool
    #: The console for plain output.
    con: Console
    #: Whether to print without color.
    no_color: bool = False
    #: Whether to install for a tool that was not found.
    include_absent: bool = False
    #: The file ``--profile`` gave, for the commands a message names; None
    #: when the default profile applies.
    given_profile: Path | None = None

    @property
    def is_batch(self) -> bool:
        """Whether the selection is the ``all`` batch."""
        return self.harness.strip().lower() == "all"

    def fail(
        self,
        error: dict[str, object],
        *,
        project_root: Path | None = None,
        files_written: list[str] | None = None,
        results: list[dict[str, object]] | None = None,
        warnings: list[dict[str, object]] | None = None,
        exit_code: int = _EXIT_EXPECTED,
    ) -> None:
        """Emit an expected failure for this run (the emitter exits)."""
        _emit_expected_error(
            command=self.verb_present,
            fmt=self.fmt,
            harness=self.harness,
            profile_path=self.profile_path,
            project_root=project_root,
            error=error,
            files_written=files_written,
            results=results,
            warnings=warnings,
            exit_code=exit_code,
        )


@dataclass(frozen=True)
class _RunInputs:
    """What the run loaded before it writes anything.

    Attributes:
        project_root: The project folder, or None without one.
        shared_profile: The profile's settings.
        adapters: The harnesses to write, each with its adapter.
        first_run_entry: The ``results`` row for a profile this run created, or None.
        skipped: One ``results`` row for each harness whose tool was not found.
        presence_warnings: What the search for the tools has to say.
        presence_lines: The lines that name the skipped harnesses in plain output.
    """

    project_root: Path | None
    shared_profile: dict[str, Any]
    adapters: list[tuple[str, _Adapter]]
    first_run_entry: dict[str, object] | None
    skipped: list[dict[str, object]] = field(default_factory=list)
    presence_warnings: list[dict[str, object]] = field(default_factory=list)
    presence_lines: list[str] = field(default_factory=list)


@dataclass
class _RunTotals:
    """What the run has done so far, over all its harnesses.

    Attributes:
        files_written: Every file that was written.
        results: One row per harness, for JSON output.
        warnings: What the run has to say about them.
        last_output_path: Where the harness visited last keeps its configuration.
        last_materialization: What its adapter reported.
        left_as_is: The files a real run left alone because of their Apothem markers
            (see :data:`LEFT_AS_IS`). The run is then partial.
    """

    files_written: list[str] = field(default_factory=list)
    results: list[dict[str, object]] = field(default_factory=list)
    warnings: list[dict[str, object]] = field(default_factory=list)
    last_output_path: Path | None = None
    last_materialization: MaterializationRun | None = None
    left_as_is: list[str] = field(default_factory=list)


def _materialize(
    harness: str,
    profile: str | None,
    dry_run: bool,
    verb_present: str,
    verb_past: str,
    *,
    fmt: str = "plain",
    quiet: bool = False,
    no_color: bool = False,
    project: str | None = None,
    clean: bool = False,
    assume_yes: bool = False,
    verbose: bool = False,
    payload_sink: list[dict[str, object]] | None = None,
    create_default_profile: bool = False,
    include_absent: bool = False,
) -> None:
    """Install or update a harness adapter from the shared profile.

    The command accepts a single harness id or ``all``. Profiles are
    validated before dry-runs and writes, and JSON output always uses the
    lifecycle envelope required by the product contract.

    With *create_default_profile* (``install``), a run that names no
    ``--profile`` and finds no profile at the default path scaffolds the
    starter profile first, so the first documented command succeeds on a
    clean machine. A dry run uses that scaffold in memory and writes nothing.

    The run proceeds in phases: load the profile and adapters, the opt-in
    clean-slate removal, the blast-radius disclosure, the run-wide advisories,
    one materialization per adapter, then the closing envelope or summary.

    The load phase runs the tool-presence gate (see
    :mod:`apothem.cli._presence_gate`) before the clean-slate removal and the
    disclosure, so a refusal removes and writes nothing and the preview lists
    only what will be written. *include_absent* is ``--include-absent``.

    A run that left a file as it is because of its Apothem markers (two or
    more whole blocks, or marker pairs no rule can place) is partial: the
    envelope's ``status`` is ``partial`` and the command exits with code 2,
    except when *payload_sink* takes the envelope (its caller then exits).
    """
    con = get_console(no_color=no_color, quiet=quiet)
    profile_path = _resolve_profile_path(profile)
    run = _RunContext(
        harness=harness,
        profile_path=profile_path,
        verb_present=verb_present,
        verb_past=verb_past,
        fmt=fmt,
        dry_run=dry_run,
        quiet=quiet,
        verbose=verbose,
        con=con,
        no_color=no_color,
        include_absent=include_absent,
        given_profile=None if profile is None else profile_path,
    )
    first_run = (
        create_default_profile
        and profile is None
        and not profile_path.exists()
        and not profile_path.is_symlink()
    )
    if clean and not _refuse_unsafe_home(run):
        return
    inputs = _load_run_inputs(run, project, first_run=first_run)
    if inputs is None:
        return
    if fmt != "json":
        # The harnesses the tool-presence gate skipped, before any preview.
        for line in inputs.presence_lines:
            con.print(f"[dim]{escape(line)}[/]")

    clean_result: CleanSlateResult | None = None
    if clean:
        named = inputs.shared_profile.get("instructions", {}).get("path")
        # The default files are kept too when this profile turns them off or
        # names another: they hold the user's own words.
        own_texts = {
            path.with_name(DEFAULT_FILE)
            for path in (run.profile_path, resolve_profile_path(None))
        }
        own_texts |= {Path(named)} if named else set()
        proceed, clean_result = _clean_slate_phase(
            run,
            assume_yes=assume_yes,
            instructions=tuple(sorted(own_texts)),
        )
        if not proceed:
            return

    _disclose_blast_radius(run, inputs, assume_yes=assume_yes)

    totals = _RunTotals()
    _record_run_advisories(run, inputs, totals)
    for harness_id, adapter in inputs.adapters:
        if not _materialize_harness(run, inputs, totals, harness_id, adapter):
            return

    _emit_run_outcome(
        run,
        inputs,
        totals,
        clean_result=clean_result,
        payload_sink=payload_sink,
    )
    if totals.left_as_is:
        # verify fails for a file left as it is, so a partial run ends here,
        # without the --clean next step below; a sink's caller takes the exit.
        if payload_sink is None:
            sys.exit(_EXIT_PARTIAL)
        return
    if clean and not dry_run and fmt != "json" and not quiet:
        scoped = run.is_batch or is_project_scope(inputs.adapters[0][1])
        verify = inline_command(
            "verify",
            harness="all" if run.is_batch else harness,
            project=inputs.project_root if scoped else None,
            profile=run.given_profile,
        )
        con.print(
            "[bold]Next step:[/] confirm the fresh install with "
            f"[cyan]{escape(verify)}[/]"
        )


def _load_run_inputs(
    run: _RunContext, project: str | None, *, first_run: bool
) -> _RunInputs | None:
    """Resolve the project root, the shared profile, and the selected adapters.

    The selection passes through the tool-presence gate before the project
    check and the adapter load. On a first run the gate runs before the
    starter profile is written (with the profile's defaults), so a refusal
    writes nothing. Every selected harness must have an install ledger that
    can be read and added to, before the clean-slate removal and the first
    write to that harness's files. Returns ``None`` after emitting the expected
    error when any step fails.
    """
    first_run_entry: dict[str, object] | None = None
    try:
        project_root = _resolve_project_root(project)
        if first_run:
            gate = _gated_selection(run, None, project_root)
            shared_profile, first_run_entry = _first_run_profile(
                run.profile_path, dry_run=run.dry_run
            )
        else:
            shared_profile = _load_profile(run.profile_path)
            gate = _gated_selection(run, shared_profile, project_root)
        _pkg._require_project_for_selection(gate.kept, project_root)
        adapters = [
            (
                harness_id,
                _pkg._load_adapter_for_entry(_pkg.get_harness_entry(harness_id)),
            )
            for harness_id in gate.kept
        ]
        for harness_id in gate.kept:
            require_ledger(harness_id, writing=True)
    except ProfileValidationError as exc:
        run.fail(_profile_error(exc))
        return None
    except _CliUserError as exc:
        run.fail(exc.to_dict())
        return None
    return _RunInputs(
        project_root,
        shared_profile,
        adapters,
        first_run_entry,
        skipped=gate.skipped,
        presence_warnings=gate.warnings,
        presence_lines=gate.lines,
    )


def _gated_selection(
    run: _RunContext, shared_profile: dict[str, Any] | None, project_root: Path | None
) -> GateOutcome:
    """Resolve the run's harness ids and pass them through the presence gate."""
    selected = _pkg._selected_harness_ids(
        run.harness, shared_profile=shared_profile, apply_excludes=run.is_batch
    )
    return _pkg._gate_selection(
        selected,
        run.verb_present,
        run.is_batch,
        resolve_policy(run.include_absent, shared_profile),
        project_root,
        dry_run=run.dry_run,
    )


def _private_copies(inputs: _RunInputs) -> list[tuple[str, Path]]:
    """Return the personal files that get a copy of the standing instructions."""
    found: list[tuple[str, Path]] = []
    for harness_id, _ in inputs.adapters:
        key = package_key_for_public_id(harness_id)
        path = planned_copy(key, inputs.shared_profile, inputs.project_root)
        if path is not None:
            found.append((harness_id, path))
    return found


def _disclose_blast_radius(
    run: _RunContext, inputs: _RunInputs, *, assume_yes: bool
) -> None:
    """Disclose where a multi-harness install writes; confirm home-rooted writes.

    An ``all`` install fans out into mixed scopes: project-scope adapters write
    under --project, but user-scope adapters write under the operator's real
    home directory, a surprise worth disclosing before any byte is written.
    The grouped preview prints in plain mode. Besides the project files and the
    home-rooted adapters it lists the shared user-home folders the project-scope
    adapters write (skills and the rules and templates they cite) and the
    personal files that get a copy of the user's standing instructions, because
    those land outside the project root too. When the selection writes outside the
    supplied project root, an interactive confirmation guards the home-rooted
    writes. --yes, a non-interactive context, --dry-run, and
    --format json each bypass the prompt (dry-run and json still print/return
    the preview data without mutating). Single-named installs and update are
    out of scope.
    """
    if not (run.is_batch and run.verb_present == "install" and run.fmt != "json"):
        return
    within, outside = _partition_blast_radius(inputs.adapters, inputs.project_root)
    outside += _private_copies(inputs)
    shared = shared_folders(inputs.adapters)
    _render_blast_radius(run.con, within, outside, inputs.project_root, shared)
    if (
        not run.dry_run
        and (outside or shared)
        and not assume_yes
        and _pkg._stdin_is_interactive()
    ):
        click.confirm("Proceed and write these files?", abort=True)


def _record_run_advisories(
    run: _RunContext, inputs: _RunInputs, totals: _RunTotals
) -> None:
    """Record the run-wide advisories once, before any harness is written."""
    con = run.con
    # The tool-presence gate's outcome: a results row per skipped harness, and
    # its advisories (an override, a newly detected tool, a tool now gone).
    totals.results.extend(inputs.skipped)
    for advisory in inputs.presence_warnings:
        totals.warnings.append(advisory)
        if run.fmt != "json":
            label = "Warning" if advisory.get("outcome") == "warning" else "Note"
            who = advisory.get("harness")
            prefix = f"{who} - " if who else ""
            con.print(f"[yellow]{label}:[/] {prefix}{escape(str(advisory['message']))}")
    first_run_entry = inputs.first_run_entry
    if first_run_entry is not None:
        totals.warnings.append(first_run_entry)
        if run.fmt != "json":
            if run.dry_run:
                con.print(f"[yellow]Note:[/] {escape(str(first_run_entry['message']))}")
            else:
                con.print(
                    f"[green]✓[/] Created a starter profile at "
                    f"[cyan]{escape(str(run.profile_path))}[/]"
                )

    # Placeholder-identity advisory (install + update). When the loaded profile
    # still carries the shipped scaffold identity, surface a single advisory so a
    # fake identity is not silently projected — advisory only, never blocking
    # (identity is never fabricated or coerced). It rides the JSON warnings array
    # and prints once in plain mode, regardless of the harness selection.
    placeholder_fields = _placeholder_identity_fields(inputs.shared_profile)
    if placeholder_fields:
        advisory = _placeholder_advisory_entry(run.profile_path, placeholder_fields)
        totals.warnings.append(advisory)
        if run.fmt != "json":
            con.print(f"[yellow]Note:[/] {escape(str(advisory['message']))}")
    # MCP advisories (install + update): a deprecated transport, plain http:// to
    # a remote host, or a literal credential in headers/env would be copied into
    # every harness config that takes MCP servers. Advisory only, printed once.
    # An install also names the dry run that brings unfinished work in.
    # The same goes for the user's standing instructions: a token in the text, or a
    # section title that names nothing.
    notes = mcp_profile_advisories(inputs.shared_profile, run.profile_path)
    notes.extend(text_advisories(coerce_profile(inputs.shared_profile).instructions))
    if run.verb_present == "install":
        notes.extend(adoption_advisories(inputs.project_root))
    for advisory in notes:
        totals.warnings.append(advisory)
        if run.fmt != "json":
            con.print(f"[yellow]Note:[/] {escape(str(advisory['message']))}")


def _run_adapter(
    run: _RunContext,
    inputs: _RunInputs,
    harness_id: str,
    adapter: _Adapter,
    output_path: Path,
) -> MaterializationRun | None:
    """Preview, update, or install one adapter, per the run's verb and mode."""
    if run.dry_run:
        return _dry_run_materialization(
            harness_id,
            adapter,
            output_path,
            inputs.project_root,
            inputs.shared_profile,
        )
    action = adapter.update if run.verb_present == "update" else adapter.install
    maybe_run = _invoke_with_project(
        action, inputs.shared_profile, project=inputs.project_root
    )
    return maybe_run if isinstance(maybe_run, MaterializationRun) else None


def _materialize_harness(
    run: _RunContext,
    inputs: _RunInputs,
    totals: _RunTotals,
    harness_id: str,
    adapter: _Adapter,
) -> bool:
    """Materialize one harness and fold its outcome into *totals*.

    The first harness failure aborts the batch: it emits the partial result
    accumulated so far and returns ``False``. A failed install undoes its own
    writes first, so the files it reports are the earlier harnesses' and any
    the undo could not put back; the run is partial only when there are some.
    A run that ends with an error among its results fails the same way, and
    the files it reports are the ones it wrote.
    """
    project_root = inputs.project_root
    output_path = _adapter_resolve_output_path(adapter, project_root)
    totals.last_output_path = output_path
    scoped = project_root if is_project_scope(adapter) else None
    try:
        materialization = _run_adapter(run, inputs, harness_id, adapter, output_path)
        if materialization is not None:
            # A step that returned its error (the Claude Code plugin's, say)
            # fails the run as one that raised it does.
            raise_on_error(
                materialization.harness,
                materialization.results,
                dry_run=materialization.dry_run,
            )
    except MaterializationError as exc:
        exc.run = _with_commands(exc.run, harness_id, scoped, run.given_profile)
        files_written = [*totals.files_written, *exc.run.files_written]
        run.fail(
            _materialization_error(exc, files_written=exc.run.files_written),
            project_root=project_root,
            files_written=files_written,
            results=[*totals.results, *_result_dicts(harness_id, exc.run)],
            warnings=[*totals.warnings, *_warning_dicts(harness_id, exc.run)],
            exit_code=_EXIT_PARTIAL if files_written else _EXIT_EXPECTED,
        )
        return False
    except NotImplementedError:
        error = _CliUserError(
            code="harness.not_implemented",
            message="This harness is not supported yet.",
            field="harness",
            reason=f"{harness_id} does not implement {run.verb_present}.",
            fix="Update Apothem, or choose another harness.",
        )
        _fail_with_totals(run, totals, error.to_dict(), project_root)
        return False
    except _CliUserError as exc:
        _fail_with_totals(run, totals, exc.to_dict(), project_root)
        return False
    except home_write_guard.RealHomeWriteError:
        raise
    except OSError as exc:
        # A folder, lock or ledger the system refused; the pass wrote nothing or
        # undid its writes.
        _fail_with_totals(run, totals, _refused_by_system(exc), project_root)
        return False

    if materialization is not None:
        materialization = _with_commands(
            materialization, harness_id, scoped, run.given_profile
        )
    totals.last_materialization = materialization
    left: list[str] = []
    if materialization is not None:
        totals.files_written.extend(materialization.files_written)
        if not run.dry_run:
            left = _left_as_is(materialization)
    totals.left_as_is.extend(left)
    totals.results.extend(_result_dicts(harness_id, materialization))
    totals.warnings.extend(_warning_dicts(harness_id, materialization))
    # Shared-root advisories: a path this harness writes that other
    # harnesses also load, or a path it loads that already holds another
    # install's Apothem content, named from the installs the ledger says hold
    # it. A project-scope install also says which user-home folders it writes
    # outside --project. Advisory only; the install is unchanged.
    shared_advisories: list[dict[str, object]] = []
    if is_project_scope(adapter):
        write_advisory = user_level_write_advisory(harness_id)
        if write_advisory is not None:
            shared_advisories.append(write_advisory)
    shared_advisories.extend(
        shared_root_advisories(
            harness_id,
            home=user_home(),
            project=project_root,
            holders=ledger_holders(),
        )
    )
    shared_advisories.extend(hook_review_advisories(harness_id, project=project_root))
    # A file the harness loads ahead of its instruction file, in the same
    # folder, hides the Apothem block while it has text.
    shared_advisories.extend(
        instruction_override_advisories(harness_id, home=user_home())
    )
    # The user's own older copy of their instructions in the same file.
    if materialization is not None:
        shared_advisories.extend(
            repeated_text_advisories(
                harness_id,
                coerce_profile(inputs.shared_profile).instructions,
                materialization,
            )
        )
    totals.warnings.extend(shared_advisories)
    if run.fmt != "json":
        _print_harness_outcome(
            run,
            harness_id,
            materialization,
            shared_advisories,
            output_path,
            left,
            project=scoped,
        )
    return True


def _left_as_is(materialization: MaterializationRun) -> list[str]:
    """Return each file *materialization* left as it is because of its markers.

    Its warning carries :data:`LEFT_AS_IS`: the file holds two or more whole
    blocks, or marker pairs no rule can place, so it got no current Apothem
    block.
    """
    paths = (w.path for w in materialization.warnings if w.detail.get(LEFT_AS_IS))
    return list(dict.fromkeys(paths))


#: The line a run prints, on standard error, for the files it left as they
#: are because of their Apothem markers (see :func:`_left_as_is`).
_LEFT_LINE = (
    "{harness} {verb} left {count} file(s) as they are, without Apothem's "
    "current block, because of their Apothem marker lines; fix those lines as "
    "each warning says, keeping your own text, then run {update} again"
)


def _fail_with_totals(
    run: _RunContext,
    totals: _RunTotals,
    error: dict[str, object],
    project_root: Path | None,
) -> None:
    """Emit a harness failure carrying everything the batch wrote before it."""
    run.fail(
        error,
        project_root=project_root,
        files_written=totals.files_written,
        results=totals.results,
        warnings=totals.warnings,
        exit_code=_EXIT_PARTIAL if totals.files_written else _EXIT_EXPECTED,
    )


def _print_harness_outcome(
    run: _RunContext,
    harness_id: str,
    materialization: MaterializationRun | None,
    shared_advisories: list[dict[str, object]],
    output_path: Path,
    left: list[str],
    *,
    project: Path | None,
) -> None:
    """Print one harness's advisories, warnings, and result line (plain mode).

    A run that left files as they are because of their markers (*left*)
    prints, in place of the success line, a line on standard error that
    names them, so ``--quiet`` keeps it too.
    """
    con = run.con
    for advisory in shared_advisories:
        con.print(f"[yellow]Note:[/] {harness_id} - {escape(str(advisory['message']))}")
    # Paths and adapter-produced messages are operator/user data, not
    # trusted markup: a bracketed path segment would otherwise crash
    # or restyle the Rich rendering.
    if materialization is not None and materialization.warnings:
        print_adapter_warnings(
            run.con, harness_id, materialization, verbose=run.verbose
        )
    if materialization is not None:
        # A line the operator needs on a normal run, carried by a result with
        # a normal outcome so it stays out of the JSON warnings array.
        for result in materialization.results:
            notice = result.detail.get(NOTICE)
            if notice and result.outcome != "warning":
                con.print(f"[yellow]Note:[/] {harness_id} - {escape(notice)}")
    if run.dry_run:
        con.print(
            f"[bold yellow]DRY RUN[/] would {run.verb_present} "
            f"[cyan]{harness_id}[/] -> {escape(str(output_path))}"
        )
    elif left:
        line = _LEFT_LINE.format(
            harness=harness_id,
            verb=run.verb_present,
            count=len(left),
            update=inline_command(
                "update",
                harness=harness_id,
                project=project,
                profile=run.given_profile,
            ),
        )
        get_error_console(no_color=run.no_color).print(
            f"[red]✗[/] {escape(kept_listing(line, left, None))}"
        )
    else:
        con.print(
            f"[green]✓[/] {run.verb_past} [cyan]{harness_id}[/] -> "
            f"{escape(str(output_path))}"
        )


def print_adapter_warnings(
    con: Console, harness_id: str, run: MaterializationRun, *, verbose: bool
) -> None:
    """Print what an adapter has to say about its harness.

    Without ``--verbose`` the capabilities a harness lacks become one count. Any
    other warning, such as an instruction file the install hides, prints by
    itself. One marked with :data:`ADVISORY` prints as a ``Note:`` either way,
    as the install's own notes do.

    Args:
        con: The console to print on.
        harness_id: The harness, as the user types it.
        run: What the adapter reported.
        verbose: Whether to print each warning by itself.
    """
    capability_count = 0
    for warning in run.warnings:
        if warning.detail.get(ADVISORY):
            con.print(f"[yellow]Note:[/] {harness_id} - {escape(warning.message)}")
            continue
        if not verbose and warning.operation == "capability_projection":
            capability_count += 1
            continue
        con.print(f"[yellow]Warning:[/] {harness_id} - {escape(warning.message)}")
    if capability_count:
        noun = "capability" if capability_count == 1 else "capabilities"
        con.print(
            f"[dim]Note:[/] {harness_id} - {capability_count} {noun} "
            "not installed; pass --verbose for detail"
        )


def _emit_run_outcome(
    run: _RunContext,
    inputs: _RunInputs,
    totals: _RunTotals,
    *,
    clean_result: CleanSlateResult | None,
    payload_sink: list[dict[str, object]] | None,
) -> None:
    """Emit the JSON lifecycle envelope, or the plain multi-harness summary.

    A run that left a file as it is because of its markers is ``partial``.
    A *payload_sink* takes the envelope in either format.
    """
    solo = len(inputs.adapters) == 1
    status = "partial" if totals.left_as_is else "success"
    if run.fmt == "json" or payload_sink is not None:
        payload = _lifecycle_envelope(
            status="dry_run" if run.dry_run else status,
            command=run.verb_present,
            action="dry_run" if run.dry_run else run.verb_past.lower(),
            harness=run.harness,
            profile_path=run.profile_path,
            project_root=inputs.project_root,
            files_written=totals.files_written,
            results=totals.results,
            warnings=totals.warnings,
            output_path=totals.last_output_path if solo else None,
            materialization=totals.last_materialization if solo else None,
        )
        if clean_result is not None:
            payload["clean"] = _clean_slate_dict(clean_result)
        # When a caller supplies a sink (the guided ``quickstart`` flow), hand it
        # the envelope instead of emitting: under --json the caller folds it
        # into one combined summary rather than printing two documents, and in
        # plain mode it reads the status. Either way it ends the run itself.
        if payload_sink is not None:
            payload_sink.append(payload)
        else:
            emit_json(payload)
    if (
        run.fmt != "json"
        and (len(inputs.adapters) > 1 or inputs.skipped)
        and not run.quiet
    ):
        left = len(totals.left_as_is)
        mark, tail = (
            ("[yellow]![/]", f"; {left} file(s) left as they are, named above")
            if left
            else ("[green]✓[/]", "")
        )
        noun = "harness" if len(inputs.adapters) == 1 else "harnesses"
        verb = f"Would {run.verb_present}" if run.dry_run else run.verb_past
        run.con.print(
            f"{mark} {verb} {len(inputs.adapters)} {noun} "
            f"({len(totals.files_written)} files written){tail}"
            f"{escape(_skipped_tail(inputs.skipped, dry_run=run.dry_run))}."
        )


def _skipped_tail(skipped: list[dict[str, object]], *, dry_run: bool) -> str:
    """Return the summary's clause naming the harnesses the gate skipped."""
    verb = "would skip" if dry_run else "skipped"
    undetectable = [
        str(row["harness"])
        for row in skipped
        if str(row.get("message", "")).endswith(NO_TOOL_REASON)
    ]
    absent = [
        str(row["harness"]) for row in skipped if row["harness"] not in undetectable
    ]
    tail = ""
    if absent:
        tail += (
            f"; {verb} {len(absent)} whose tool was not found: {', '.join(absent)}; "
            "pass --include-absent to install them"
        )
    if undetectable:
        tail += (
            f"; {verb} {', '.join(undetectable)} (no tool to detect; "
            "name it with --harness to install)"
        )
    return tail


def _first_run_profile(
    profile_path: Path, *, dry_run: bool
) -> tuple[dict[str, Any], dict[str, object]]:
    """Scaffold the default profile for a first ``install``; return it and its advisory.

    A real run writes the starter profile through the shared atomic boundary
    and loads it back. A dry run validates the same scaffold in memory and
    writes nothing. Either way the returned advisory rides the envelope's
    ``warnings`` array so a JSON caller learns the profile was (or would be)
    created; the placeholder-identity advisory follows separately. A default
    path a link leads out of the home folder (``~/.config`` linked outside
    it) stops the run before anything is written, the dry run included (see
    :func:`~apothem.cli._helpers._refuse_profile_outside_home`).
    """
    import yaml

    _refuse_profile_outside_home(profile_path)
    text = _profile_scaffold_text()
    if dry_run:
        loaded = validate_profile(yaml.safe_load(text), profile_path=profile_path)
        return loaded.to_dict(), {
            "harness": None,
            "outcome": "advisory",
            "operation": "profile_scaffold_preview",
            "path": str(profile_path),
            "message": (
                f"No profile at {profile_path}; this dry run uses the starter "
                "profile in memory. A real install creates it."
            ),
        }
    try:
        _write_profile_text_safely(profile_path, text, operation="install_profile_init")
    except home_write_guard.RealHomeWriteError:
        raise  # a refusal during a test, not a permissions problem
    except OSError as exc:
        raise _CliUserError(
            code="profile.write_failed",
            message="Apothem could not create the starter profile.",
            field="profile",
            reason=error_text(exc),
            fix="Check the profile path and directory permissions, or pass "
            "an existing profile with --profile PATH.",
        ) from exc
    return _load_profile(profile_path), {
        "harness": None,
        "outcome": "advisory",
        "operation": "profile_created",
        "path": str(profile_path),
        "message": (
            f"Created a starter profile at {profile_path}. Its identity fields "
            "hold starter values; personalize them, then run "
            "'apothem update --harness <name>'."
        ),
    }


def _clean_slate_dict(result: CleanSlateResult) -> dict[str, object]:
    """Return the clean-slate outcome as JSON-envelope data."""
    return {
        "dry_run": result.dry_run,
        "backup_dir": str(result.backup_dir) if result.backup_dir else None,
        "targets": [
            {
                "path": str(disposition.path),
                "present": disposition.present,
                "removed": disposition.removed,
                "skipped_reason": disposition.skipped_reason,
            }
            for disposition in result.dispositions
        ],
    }


def _dry_run_materialization(
    harness_id: str,
    adapter: _Adapter,
    output_path: Path,
    project_root: Path | None,
    shared_profile: dict[str, Any] | None = None,
) -> MaterializationRun:
    """Return a no-write materialization run for one harness.

    An adapter with ``preview`` (every registered adapter) reports what its
    install would do to each path, with diffs: the same plan ``diff`` shows.
    Otherwise the adapter's static ``plan`` entries are listed.
    """
    preview = getattr(adapter, "preview", None)
    if shared_profile is not None and callable(preview):
        previewed = _invoke_with_project(preview, shared_profile, project=project_root)
        if isinstance(previewed, MaterializationRun):
            return previewed
    plan_entries: list[dict[str, str]] = []
    plan_fn = getattr(adapter, "plan", None)
    if callable(plan_fn):
        try:
            candidate = _invoke_with_project(plan_fn, output_path, project=project_root)
        except Exception as exc:
            raise _CliUserError(
                code="materialization.plan_failed",
                message="Apothem could not plan the dry run.",
                field="harness",
                reason=error_text(exc),
                fix="Check the harness name and the --project folder, then run the "
                "command again.",
            ) from exc
        if isinstance(candidate, list):
            plan_entries = cast("list[dict[str, str]]", candidate)
    results = tuple(
        MaterializationResult(
            outcome="skipped",
            operation=entry.get("mode", "plan"),
            path=entry.get("target", str(output_path)),
            source=entry.get("source"),
            message="dry run: no filesystem changes made",
        )
        for entry in plan_entries
    )
    return MaterializationRun(
        harness=_pkg.get_harness_entry(harness_id).package_key,
        dry_run=True,
        results=results,
    )
