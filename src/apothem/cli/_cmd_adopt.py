"""``apothem adopt`` — bring unfinished work into the project's ``.apothem/``.

It copies work already in progress (loose plan, spec and notes files, and the
harness memories kept for this project) into ``.apothem/adopted/<date>/``
through :mod:`apothem.lib.workspace_adoption`.
"""

from __future__ import annotations

import sys
from pathlib import Path

import click
from rich.console import Console
from rich.markup import escape

from apothem.cli import main
from apothem.cli._common_flags import (
    common_options,
    get_console,
    resolve_format,
)
from apothem.cli._epilogs import _EP_ADOPT
from apothem.cli._helpers import (
    _EXIT_PARTIAL,
    _CliUserError,
    _emit_expected_error,
    _project_option,
    _resolve_project_root,
)
from apothem.cli._json_formatter import emit_json
from apothem.lib.error_text import error_text
from apothem.lib.workspace_adoption import (
    DEFAULT_PATTERNS,
    AdoptionItem,
    AdoptionOutcome,
    AdoptionSurvey,
    WorkspaceAdoptionError,
    adopt_workspace,
    check_workspace,
    survey_adoptable,
)


@main.command(name="adopt", epilog=_EP_ADOPT)
@_project_option
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Show what would be copied, without writing anything.",
)
@click.option(
    "--move",
    is_flag=True,
    default=False,
    help="Remove each adopted project-root file after its copy is checked. "
    "Asks first unless --yes is given. Memories are never moved.",
)
@click.option(
    "--yes",
    "assume_yes",
    is_flag=True,
    default=False,
    help="With --move: remove the sources without asking.",
)
@click.option(
    "--pattern",
    "patterns",
    multiple=True,
    metavar="GLOB",
    help="A file-name pattern for loose working files; repeat for more. "
    "Replaces the default set.",
)
@common_options
def adopt_command(
    project: str | None,
    dry_run: bool,
    move: bool,
    assume_yes: bool,
    patterns: tuple[str, ...],
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Copy unfinished work into .apothem/adopted/.

    Works on the --project folder, or on the current folder without it. It
    copies loose plan, spec and notes files, and the memories a harness keeps
    for this project, into .apothem/adopted/<date>/ with a REPORT.md. Your
    originals stay unless you add --move, and running the command again skips
    what is already there.
    """
    if assume_yes and not move:
        raise click.UsageError("--yes works only with --move.")
    fmt = resolve_format(output_format, json_flag)
    con = get_console(no_color=no_color, quiet=quiet)
    try:
        project_root = _resolve_project_root(project)
    except _CliUserError as exc:
        _emit_expected_error(command="adopt", fmt=fmt, error=exc.to_dict())
        return
    _run_adopt(
        con,
        project_root if project_root is not None else Path.cwd(),
        fmt=fmt,
        dry_run=dry_run,
        move=move,
        assume_yes=assume_yes,
        patterns=patterns or DEFAULT_PATTERNS,
    )


def _shown(value: object) -> str:
    """Return *value* safe to print: no markup, no undecodable name bytes."""
    return escape(str(value).encode("utf-8", "backslashreplace").decode("utf-8"))


def _adoption_error(base: Path, exc: OSError) -> _CliUserError:
    """Describe an adoption that was refused or could not run."""
    refused = isinstance(exc, WorkspaceAdoptionError)
    return _CliUserError(
        code="workspace.adoption_refused" if refused else "workspace.adoption_failed",
        message="Adopting unfinished work was refused."
        if refused
        else "Adopting unfinished work failed.",
        field="project",
        reason=error_text(exc) if refused else f"{base}: {error_text(exc)}",
        fix="Fix the cause above, then run 'apothem adopt' again; adopted "
        "files are skipped.",
    )


def _rows(items: list[AdoptionItem]) -> list[dict[str, str]]:
    """Return the JSON form of the adopted items."""
    return [
        {
            "kind": item.kind,
            "origin": item.origin,
            "source": str(item.source),
            "target": str(item.target),
        }
        for item in items
    ]


def _report_dry_run(
    con: Console,
    base: Path,
    survey: AdoptionSurvey,
    refusal: OSError | None,
    *,
    fmt: str,
    move: bool,
) -> None:
    """Report what the command would do, as JSON or text; nothing is written."""
    items = survey.items
    movable = [item for item in items if item.kind == "file"]
    notes = [*survey.notes, *([str(refusal)] if refusal else [])]
    if fmt == "json":
        payload: dict[str, object] = {
            "command": "adopt",
            "base": str(base),
            "dry_run": True,
            "adoptable": _rows(items),
            "notes": notes,
        }
        if move:
            payload["would_remove"] = [str(item.source) for item in movable]
        emit_json(payload)
        return
    for note in notes:
        con.print(f"  [yellow]Note:[/] {_shown(note)}")
    if not items:
        con.print(f"No unfinished work to adopt under {_shown(base)}.")
        return
    con.print(f"Would adopt {len(items)} file(s):")
    for item in items:
        con.print(
            f"  {item.kind} ({escape(item.origin)}): "
            f"{_shown(item.source)} -> {_shown(item.target)}"
        )
    if move and movable:
        con.print(f"Would then remove {len(movable)} file(s) from the project root:")
        for item in movable:
            con.print(f"  {_shown(item.source)}")


def _survey_workspace(
    base: Path, patterns: tuple[str, ...]
) -> tuple[AdoptionSurvey, WorkspaceAdoptionError | None]:
    """Return what adoption would copy, and why the workspace cannot hold it.

    Raises:
        OSError: When the project or the workspace cannot be read.
    """
    survey = survey_adoptable(base, patterns=patterns)
    if survey.items:
        try:
            check_workspace(base)
        except WorkspaceAdoptionError as exc:
            return survey, exc
    return survey, None


def _run_adopt(
    con: Console,
    base: Path,
    *,
    fmt: str,
    dry_run: bool,
    move: bool,
    assume_yes: bool,
    patterns: tuple[str, ...],
) -> None:
    """List or copy the unfinished work under *base*.

    A dry run lists what would be adopted and writes nothing. ``--move``
    removes adopted project-root files only after the user confirms (or
    ``--yes``); under ``--json`` without ``--yes`` the command refuses rather
    than prompt. A workspace that cannot safely hold the copies is refused.
    """
    try:
        survey, refusal = _survey_workspace(base, patterns)
    except OSError as exc:
        _emit_expected_error(
            command="adopt",
            fmt=fmt,
            error=_adoption_error(base, exc).to_dict(),
        )
        return
    movable = [item for item in survey.items if item.kind == "file"]
    if dry_run:
        _report_dry_run(con, base, survey, refusal, fmt=fmt, move=move)
        return

    if refusal is not None:
        _emit_expected_error(
            command="adopt",
            fmt=fmt,
            error=_adoption_error(base, refusal).to_dict(),
        )
        return

    if move and not assume_yes:
        if fmt == "json" and movable:
            _emit_expected_error(
                command="adopt",
                fmt=fmt,
                error=_CliUserError(
                    code="workspace.confirmation_required",
                    message="Moving adopted files removes them from the project root.",
                    field="move",
                    reason=f"{len(movable)} file(s) would be removed after copying.",
                    fix="Run it with --yes to confirm, or drop --move to copy only.",
                ).to_dict(),
            )
            return
        if movable:
            names = _shown(", ".join(item.source.name for item in movable))
            move = click.confirm(
                f"Remove {len(movable)} file(s) from the project root after "
                f"copying them ({names})?",
                default=False,
            )

    try:
        outcome = adopt_workspace(base, move=move, patterns=patterns)
    except OSError as exc:
        _emit_expected_error(
            command="adopt",
            fmt=fmt,
            error=_adoption_error(base, exc).to_dict(),
        )
        return
    if fmt == "json":
        payload = outcome.to_dict()
        payload["command"] = "adopt"
        payload["status"] = "partial" if outcome.failed else "success"
        emit_json(payload)
        if outcome.failed:
            sys.exit(_EXIT_PARTIAL)
        return
    _print_adoption(con, outcome)
    if outcome.failed:
        sys.exit(_EXIT_PARTIAL)


def _print_adoption(con: Console, outcome: AdoptionOutcome) -> None:
    """Print the text-mode adoption summary."""
    for note in outcome.notes:
        con.print(f"  [yellow]Note:[/] {_shown(note)}")
    if not (outcome.adopted or outcome.skipped or outcome.conflicts or outcome.failed):
        con.print(
            f"[green]No unfinished work to adopt under {escape(str(outcome.base))}.[/]"
        )
        return
    con.print(
        f"[green]✓[/] Adopted {len(outcome.adopted)} file(s) into "
        f"{escape(str(outcome.folder))}."
    )
    if outcome.moved:
        con.print(f"  Removed {len(outcome.moved)} source file(s) after copying.")
    if outcome.skipped:
        con.print(f"  Already adopted: {len(outcome.skipped)} file(s).")
    if outcome.conflicts:
        con.print(
            f"  [yellow]Conflicts: {len(outcome.conflicts)} file(s) left as they "
            "are; see the report.[/]"
        )
    if outcome.failed:
        con.print(f"  [red]Failed: {len(outcome.failed)} file(s):[/]")
        for failure in outcome.failed:
            con.print(f"    {_shown(failure.path)}: {_shown(failure.reason)}")
    if outcome.report is not None:
        con.print(f"  Report: {escape(str(outcome.report))}")
