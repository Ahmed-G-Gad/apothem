"""``apothem routing`` group — check the model-routing settings against real sessions.

``routing evaluate`` reads the usage records in session transcripts and reports
the tokens each tier used and their relative cost under the profile's routing
map, next to the cost of the same tokens on one baseline tier. The tier map and
costs come from ``orchestration.routing`` in the shared profile; ``--tier``
fills in or replaces a tier's model for one run.

The outcome side comes from the tool results in the transcripts and, while
``orchestration.blender`` is on, from execution signals: ``--signals`` files,
else the workspace's ``routing/signals.jsonl`` (and its rotated copy
``signals.jsonl.1``) when they exist. The workspace's file holds every session
of the project, so only the given transcripts' sessions count from it.
``--baseline-run`` reads transcripts of a run made on one model so its success
rate and cost show next to the routed run's.
"""

from __future__ import annotations

from pathlib import Path

import click
from rich.console import Console
from rich.markup import escape
from rich.table import Table

from apothem.cli import main
from apothem.cli._common_flags import common_options, get_console, resolve_format
from apothem.cli._epilogs import _EP_ROUTING_EVALUATE
from apothem.cli._helpers import (
    _CONTEXT,
    AliasedGroup,
    _CliUserError,
    _emit_expected_error,
    _profile_error,
    _profile_option,
    _resolve_profile_path,
)
from apothem.cli._json_formatter import emit_json
from apothem.lib.data_home import DataHomeError, resolve_shared_data_home
from apothem.lib.profile import (
    ROUTING_TIERS,
    OrchestrationConfig,
    ProfileValidationError,
    WorkspaceConfig,
    load_profile_file,
)
from apothem.lib.routing_eval import (
    TOKEN_FIELDS,
    UNMAPPED,
    RoutingReport,
    evaluate,
    expand_paths,
)

_DEFAULT_BASELINE = "deep"
#: Where the tool-call hook writes execution signals, under the workspace
#: directory. The hook moves a full file to ``signals.jsonl.1``; both are read.
EXECUTION_SIGNALS_PATH = Path("routing") / "signals.jsonl"
_COLUMN_LABELS = {
    "input_tokens": "Input",
    "output_tokens": "Output",
    "cache_creation_input_tokens": "Cache write",
    "cache_read_input_tokens": "Cache read",
}


@main.group(cls=AliasedGroup, context_settings=_CONTEXT)
def routing() -> None:
    """Check the model-routing settings against real sessions."""


def _default_signal_files(workspace: WorkspaceConfig) -> list[Path]:
    """Return the workspace's execution-signal files that exist, oldest first.

    The workspace is the profile's working directory under the current folder
    (project-local scope) or the home folder (user-home scope).
    """
    base = Path.home() if workspace.scope == "user-home" else Path.cwd()
    try:
        home = resolve_shared_data_home(
            base=base, directory_name=workspace.directory_name
        )
    except DataHomeError:
        return []
    path = home.root / EXECUTION_SIGNALS_PATH
    rotated = path.with_name(path.name + ".1")
    return [item for item in (rotated, path) if item.is_file()]


def _rate(value: float | None) -> str:
    return "n/a" if value is None else f"{value * 100:.1f}%"


def _print_usage(con: Console, report: RoutingReport, baseline: str) -> None:
    """Print the tokens and cost of each tier, and the total against *baseline*."""
    table = Table(title="Token use by tier", header_style="bold cyan")
    table.add_column("Tier", style="cyan", no_wrap=True)
    table.add_column("Model ids")
    table.add_column("Messages", justify="right")
    for name in TOKEN_FIELDS:
        table.add_column(_COLUMN_LABELS[name], justify="right")
    table.add_column("Relative cost", justify="right")
    table.add_column("Success", justify="right")
    for name, usage in report.tiers.items():
        if not usage.messages and not usage.succeeded + usage.failed:
            continue
        price = (
            report.relative_cost[baseline]
            if name == UNMAPPED
            else report.relative_cost[name]
        )
        table.add_row(
            name,
            escape(", ".join(sorted(usage.models))),
            f"{usage.messages:,}",
            *(f"{usage.tokens[field]:,}" for field in TOKEN_FIELDS),
            f"{usage.total * price:,.0f}",
            _rate(usage.success_rate),
        )
    con.print(table)
    con.print(f"Routed cost: {report.routed_cost:,.0f}")
    con.print(f"Baseline cost (every token on {baseline}): {report.baseline_cost:,.0f}")
    saving = report.saving_percent
    if saving is not None:
        word = "saved" if saving >= 0 else "extra"
        con.print(f"Routing {word}: {abs(saving):.1f}% of the baseline cost")


def _print_outcomes(con: Console, report: RoutingReport, baseline: str) -> None:
    """Print the success rates of the routed run and of any baseline run."""
    counted = report.succeeded + report.failed
    if counted:
        con.print(
            f"Routed success rate: {_rate(report.success_rate)}"
            f" ({report.succeeded:,} of {counted:,} steps)"
        )
    else:
        con.print("No step outcomes found: the transcripts hold no tool results.")
    run = report.baseline_run
    if run is not None:
        run_counted = run.succeeded + run.failed
        con.print(
            f"Baseline run: cost {run.cost:,.0f} (priced on {baseline}),"
            f" success rate {_rate(run.success_rate)}"
            f" ({run.succeeded:,} of {run_counted:,} steps)"
        )


def _parse_tier_overrides(values: tuple[str, ...]) -> dict[str, str]:
    """Read ``TIER=MODEL`` pairs; raise a user error on a malformed one."""
    overrides: dict[str, str] = {}
    for value in values:
        tier, sep, model = value.partition("=")
        tier, model = tier.strip(), model.strip()
        if not sep or tier not in ROUTING_TIERS or not model:
            raise _CliUserError(
                code="routing.tier_invalid",
                message="Apothem routing evaluate failed.",
                field="--tier",
                reason=f"{value!r} is not TIER=MODEL with TIER one of "
                + ", ".join(ROUTING_TIERS),
                fix="Pass --tier fast=<model id>, --tier balanced=<model id> or "
                "--tier deep=<model id>.",
            )
        overrides[tier] = model
    return overrides


@routing.command("evaluate", epilog=_EP_ROUTING_EVALUATE)
@click.argument(
    "transcripts",
    nargs=-1,
    required=True,
    type=click.Path(path_type=Path),
)
@click.option(
    "--baseline",
    type=click.Choice(ROUTING_TIERS),
    default=_DEFAULT_BASELINE,
    show_default=True,
    help="The single tier every token is priced at for the comparison.",
)
@click.option(
    "--tier",
    "tier_overrides",
    multiple=True,
    metavar="TIER=MODEL",
    help="Map a tier to a model id for this run (repeatable); "
    "replaces the profile's orchestration.routing.tiers entry.",
)
@click.option(
    "--signals",
    "signal_paths",
    multiple=True,
    type=click.Path(path_type=Path),
    metavar="PATH",
    help="Execution-signal files (JSON Lines) or folders to count outcomes "
    "from (repeatable). Read only while orchestration.blender is on; default: "
    "the sessions in TRANSCRIPTS from the workspace's routing/signals.jsonl.",
)
@click.option(
    "--baseline-run",
    "baseline_run_paths",
    multiple=True,
    type=click.Path(path_type=Path),
    metavar="PATH",
    help="Transcripts (files or folders) of a run made on one model, to compare "
    "its success rate and cost with the routed run (repeatable).",
)
@_profile_option
@common_options
def routing_evaluate(
    transcripts: tuple[Path, ...],
    baseline: str,
    tier_overrides: tuple[str, ...],
    signal_paths: tuple[Path, ...],
    baseline_run_paths: tuple[Path, ...],
    profile: str | None,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Report token use and relative cost under the routing map vs one tier.

    TRANSCRIPTS are session transcript files (JSON Lines) or folders, searched
    for *.jsonl.
    """
    fmt = resolve_format(output_format, json_flag)
    con = get_console(no_color=no_color, quiet=quiet)
    profile_path = _resolve_profile_path(profile)
    try:
        overrides = _parse_tier_overrides(tier_overrides)
    except _CliUserError as exc:
        _emit_expected_error(command="routing evaluate", fmt=fmt, error=exc.to_dict())
        return

    settings = OrchestrationConfig()
    workspace = WorkspaceConfig()
    if profile_path.exists():
        try:
            loaded = load_profile_file(profile_path)
            settings, workspace = loaded.orchestration, loaded.workspace
        except ProfileValidationError as exc:
            _emit_expected_error(
                command="routing evaluate",
                fmt=fmt,
                profile_path=profile_path,
                error=_profile_error(exc),
            )
            return

    files = expand_paths(transcripts)
    if not files:
        _emit_expected_error(
            command="routing evaluate",
            fmt=fmt,
            error=_CliUserError(
                code="routing.no_transcripts",
                message="Apothem routing evaluate failed.",
                field="transcripts",
                reason="no transcript file (*.jsonl) found at the given paths",
                fix="Pass a session transcript file or a folder that holds them.",
            ).to_dict(),
        )
        return

    signal_files: list[Path] = []
    if settings.blender:
        signal_files = (
            expand_paths(signal_paths)
            if signal_paths
            else _default_signal_files(workspace)
        )
    tiers = {**settings.routing.tiers, **overrides}
    report = evaluate(
        files,
        tiers=tiers,
        relative_cost=settings.routing.relative_cost,
        baseline_tier=baseline,
        signals=signal_files,
        baseline_run=expand_paths(baseline_run_paths),
        only_transcript_sessions=not signal_paths,
    )
    signals_ignored = bool(signal_paths) and not settings.blender

    if fmt == "json":
        emit_json(
            {
                "status": "success",
                "command": "routing evaluate",
                "action": "evaluate",
                "tier_map": tiers,
                "signals_ignored": signals_ignored,
                **report.to_dict(),
            }
        )
        return

    _print_usage(con, report, baseline)
    _print_outcomes(con, report, baseline)
    if signals_ignored:
        con.print(
            "[yellow]--signals was not read[/]: execution signals count only "
            "while orchestration.blender is on."
        )
    if report.tiers[UNMAPPED].messages:
        con.print(
            "[yellow]Some models match no tier[/]; they are priced at the "
            "baseline tier in both columns. Map them with "
            "'apothem profile set orchestration.routing.tiers.<tier> <model id>' "
            "or --tier."
        )
    if report.skipped_lines:
        con.print(
            f"Skipped {report.skipped_lines} line(s) that are not JSON or "
            "carry no known outcome."
        )
    if report.overlapping_signals:
        con.print(
            f"Left out {report.overlapping_signals} execution signal(s) for "
            "steps the transcripts already counted."
        )
    if report.other_session_signals:
        con.print(
            f"Left out {report.other_session_signals} execution signal(s) of "
            "sessions outside this run."
        )
    if report.repeated_messages:
        con.print(
            f"Counted {report.repeated_messages} repeated message(s) once: "
            "another transcript already held them."
        )
