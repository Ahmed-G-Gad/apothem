"""``apothem harnesses`` group — list and inspect registered adapters."""

from __future__ import annotations

import os
import sys

import click
from rich.markup import escape
from rich.table import Table

import apothem.cli as _pkg
from apothem.cli import main
from apothem.cli._common_flags import (
    common_options,
    get_console,
    resolve_format,
)
from apothem.cli._epilogs import (
    _EP_HARNESSES_DETECT,
    _EP_HARNESSES_LIST,
    _EP_HARNESSES_SHOW,
)
from apothem.cli._helpers import (
    _CONTEXT,
    _EXIT_EXPECTED,
    _EXIT_PARTIAL,
    _EXIT_USAGE,
    AliasedGroup,
    _CliUserError,
    _complete_harness,
    _emit_expected_error,
    _unknown_harness_error,
)
from apothem.cli._json_formatter import emit_json
from apothem.cli._presence_gate import is_detected, not_found_message
from apothem.lib import tool_presence
from apothem.lib.error_text import error_text
from apothem.lib.harness_registry import SUPPORTED_HARNESS_IDS
from apothem.lib.tool_presence import ToolPresence


def _presence_fields(name: str) -> dict[str, object]:
    """Return ``tool_present`` and ``tool_signal`` for *name*'s tool."""
    if name not in tool_presence.presence_table():
        return {"tool_present": None, "tool_signal": None}
    presence = _pkg._probe_harness(name)
    return {"tool_present": presence.present, "tool_signal": presence.signal}


def _lifecycle(name: str) -> str:
    """Return the registry lifecycle of *name*, or ``active`` when unregistered."""
    try:
        return _pkg.get_harness_entry(name).lifecycle
    except KeyError:
        return "active"


def _legacy_line(name: str) -> str:
    """Return the one-line notice for a legacy adapter: its status and successor."""
    entry = _pkg.get_harness_entry(name)
    return (
        f"{entry.public_id} is legacy: {entry.lifecycle_note}"
        f" New users: --harness {entry.successor}."
    )


@main.group(cls=AliasedGroup, context_settings=_CONTEXT)
def harnesses() -> None:
    """List the supported harnesses and show their details."""


@harnesses.command("list", epilog=_EP_HARNESSES_LIST)
@common_options
def harnesses_list(
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """List every supported harness."""
    fmt = resolve_format(output_format, json_flag)
    con = get_console(no_color=no_color, quiet=quiet)
    adapters, load_failures = _pkg._all_adapters()

    # One adapter raising while reporting its status must not abort the listing;
    # it becomes an error row and the command exits non-zero so the fault is
    # observable. Load failures take the same error-row shape.
    entries: list[dict[str, object]] = []
    errored = bool(load_failures)
    for failure in load_failures:
        entries.append(
            {
                "name": failure["name"],
                "outcome": "error",
                "message": failure["error"],
            }
        )
    for adapter in adapters:
        name = getattr(adapter, "name", type(adapter).__name__)
        try:
            entries.append(
                {
                    "name": name,
                    "installed": adapter.is_installed(),
                    "output_path": str(adapter.output_path),
                    "lifecycle": _lifecycle(name),
                    **_presence_fields(name),
                }
            )
        except Exception as exc:
            errored = True
            entries.append(
                {
                    "name": name,
                    "outcome": "error",
                    "message": f"{type(exc).__name__}: {error_text(exc)}",
                }
            )

    listed_any = any("installed" in entry for entry in entries)
    exit_code = 0
    if errored:
        exit_code = _EXIT_PARTIAL if listed_any else _EXIT_EXPECTED

    if fmt == "json":
        emit_json(entries)
        if exit_code:
            sys.exit(exit_code)
        return

    table = Table(
        title="Registered Harness Adapters",
        show_header=True,
        header_style="bold cyan",
    )
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("Installed", justify="center")
    table.add_column("Tool", justify="center")
    table.add_column("Output Path")

    for entry in entries:
        if entry.get("outcome") == "error":
            table.add_row(
                str(entry["name"]),
                "[red]error[/]",
                "",
                escape(str(entry.get("message", ""))),
            )
            continue
        table.add_row(
            str(entry["name"]),
            "[green]✓[/]" if entry["installed"] else "[red]✗[/]",
            _tool_cell(entry),
            escape(str(entry["output_path"])),
        )

    con.print(table)
    for entry in entries:
        if entry.get("lifecycle") == "legacy":
            con.print(escape(_legacy_line(str(entry["name"]))))
    if exit_code:
        sys.exit(exit_code)


def _tool_cell(entry: dict[str, object]) -> str:
    """Return the "Tool" cell: the signal that found the tool, or a cross."""
    if entry.get("tool_present") is None:
        return "-"
    if not entry["tool_present"]:
        return "[red]✗[/]"
    return f"[green]✓[/] {escape(str(entry.get('tool_signal')))}"


def _presence_dict(presence: ToolPresence) -> dict[str, object]:
    """Return the JSON form of what was found out about one tool."""
    entry = _pkg.get_harness_entry(presence.harness_id)
    return {
        "name": presence.harness_id,
        "display_name": entry.display_name,
        "present": presence.present,
        "signal": presence.signal,
        "detail": presence.detail,
        "looked_for": list(presence.looked_for),
        "fallback_only": presence.fallback_only,
    }


@harnesses.command("detect", epilog=_EP_HARNESSES_DETECT)
@click.option(
    "--harness",
    default=None,
    metavar="NAME",
    help="Check one harness's tool, or 'all' (the default) for every harness.",
    shell_complete=_complete_harness,
)
@common_options
def harnesses_detect(
    harness: str | None,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Report whether each harness's tool is on this machine.

    Exits 0 when the named tool is found (with 'all' or no --harness, when
    any is) and 1 when it is not, so a script can check before it installs.
    With APOTHEM_INCLUDE_ABSENT turned on, install skips no harness, so the
    exit code is 0 whatever is found; the report still says what was found.
    """
    fmt = resolve_format(output_format, json_flag)
    con = get_console(no_color=no_color, quiet=quiet)
    if harness is None or harness.strip().lower() == "all":
        ids = list(SUPPORTED_HARNESS_IDS)
    else:
        try:
            ids = [_pkg.get_harness_entry(harness).public_id]
        except KeyError:
            _emit_expected_error(
                command="harnesses detect",
                fmt=fmt,
                harness=harness,
                error=_unknown_harness_error(harness).to_dict(),
                exit_code=_EXIT_USAGE,
            )
            return
    found = [_pkg._probe_harness(item) for item in ids]
    # GLM has no tool to detect: named, it counts as found, as install takes
    # it; for 'all' it does not, as ``install --harness all`` skips it.
    named = harness is not None and harness.strip().lower() != "all"
    present = found[0].present if named else any(map(is_detected, found))
    if fmt == "json":
        emit_json([_presence_dict(item) for item in found])
    else:
        for item in found:
            if item.present:
                con.print(
                    f"[green]✓[/] [cyan]{item.harness_id}[/]: found "
                    f"({escape(item.detail)})"
                )
            else:
                con.print(
                    f"[red]✗[/] [cyan]{item.harness_id}[/]: "
                    f"{escape(not_found_message(item))}"
                )
    if not present and not tool_presence.env_include_absent(os.environ):
        sys.exit(_EXIT_EXPECTED)


@harnesses.command("show", epilog=_EP_HARNESSES_SHOW)
@click.argument("name")
@common_options
def harnesses_show(
    name: str,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Show the details of one harness."""
    fmt = resolve_format(output_format, json_flag)
    con = get_console(no_color=no_color, quiet=quiet)
    try:
        entry = _pkg.get_harness_entry(name)
        adapter = _pkg._load_adapter_for_entry(entry)
    except KeyError:
        error = _unknown_harness_error(name).to_dict()
        _emit_expected_error(
            command="harnesses show",
            fmt=fmt,
            harness=name,
            error=error,
        )
        return
    except _CliUserError as exc:
        _emit_expected_error(
            command="harnesses show",
            fmt=fmt,
            harness=name,
            error=exc.to_dict(),
        )
        return

    # Adapter lifecycle code is the untrusted edge (see _adapter_failure_result):
    # is_installed() may raise, so probe it once behind a structured error rather
    # than letting a broken adapter surface a bare traceback in either branch.
    try:
        installed = adapter.is_installed()
    except Exception as exc:
        _emit_expected_error(
            command="harnesses show",
            fmt=fmt,
            harness=name,
            error=_CliUserError(
                code="harness.load_failed",
                message="Apothem could not check the harness.",
                field="harness",
                reason=f"{entry.public_id}: {type(exc).__name__}: {error_text(exc)}",
                fix="Run the installer, then run the command again.",
            ).to_dict(),
        )
        return

    if fmt == "json":
        emit_json(
            {
                "name": adapter.name,
                "display_name": entry.display_name,
                "scope": entry.scope,
                "installed": installed,
                "output_path": str(adapter.output_path),
                "lifecycle": entry.lifecycle,
                "successor": entry.successor,
            }
        )
    else:
        con.print(f"  [bold]Name:[/]       {adapter.name}")
        con.print(f"  [bold]Display:[/]    {entry.display_name}")
        con.print(f"  [bold]Scope:[/]      {entry.scope}")
        con.print(f"  [bold]Installed:[/]  {installed}")
        con.print(f"  [bold]Output:[/]     {escape(str(adapter.output_path))}")
        if entry.lifecycle == "legacy":
            con.print(f"  [bold]Status:[/]     {escape(_legacy_line(entry.public_id))}")
