"""``apothem migrate-workspace`` — collapse a legacy layout into shared ``.apothem``.

With ``--adopt`` the command also brings work already in progress (loose plan,
spec and notes files, and the harness memories kept for this project) under
``.apothem/adopted/<date>/`` through :mod:`apothem.lib.workspace_adoption`.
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
from apothem.cli._epilogs import _EP_MIGRATE_WORKSPACE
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
from apothem.lib.workspace_migration import (
    WorkspaceMigrationError,
    detect_legacy_layout,
    has_legacy_data_homes,
    legacy_plans_blocked,
    migrate_workspace,
)


@main.command(name="migrate-workspace", epilog=_EP_MIGRATE_WORKSPACE)
@_project_option
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Show what would move, without writing anything.",
)
@click.option(
    "--adopt",
    is_flag=True,
    default=False,
    help="Also copy unfinished work (loose plan, spec and notes files, and "
    "this project's harness memories) into .apothem/adopted/<date>/.",
)
@click.option(
    "--move",
    is_flag=True,
    default=False,
    help="With --adopt: remove each adopted project-root file after its copy "
    "is checked. Asks first unless --yes is given. Memories are never moved.",
)
@click.option(
    "--yes",
    "assume_yes",
    is_flag=True,
    default=False,
    help="With --adopt --move: remove the sources without asking.",
)
@click.option(
    "--pattern",
    "patterns",
    multiple=True,
    metavar="GLOB",
    help="With --adopt: a file-name pattern for loose working files; "
    "repeat for more. Replaces the default set.",
)
@common_options
def migrate_workspace_command(
    project: str | None,
    dry_run: bool,
    adopt: bool,
    move: bool,
    assume_yes: bool,
    patterns: tuple[str, ...],
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Move an older workspace to the .apothem/ layout.

    Works on the --project folder, or on the current folder without it. The
    memory, contexts and learning records of each harness are merged into the
    shared store; a record that conflicts is skipped, never overwritten. A
    .plans/ folder moves to .apothem/plans/. Every source is backed up first,
    and running the command again is safe.
    """
    _check_flags(adopt=adopt, move=move, assume_yes=assume_yes, patterns=patterns)
    fmt = resolve_format(output_format, json_flag)
    con = get_console(no_color=no_color, quiet=quiet)
    try:
        project_root = _resolve_project_root(project)
    except _CliUserError as exc:
        _emit_expected_error(
            command="migrate-workspace",
            fmt=fmt,
            harness=None,
            profile_path=None,
            error=exc.to_dict(),
        )
        return

    base = project_root if project_root is not None else Path.cwd()

    if adopt:
        _run_adopt(
            con,
            base,
            fmt=fmt,
            dry_run=dry_run,
            move=move,
            assume_yes=assume_yes,
            patterns=patterns or DEFAULT_PATTERNS,
        )
        return

    if dry_run:
        detected = detect_legacy_layout(base)
        if fmt == "json":
            emit_json(
                {
                    "command": "migrate-workspace",
                    "base": str(base),
                    "dry_run": True,
                    "legacy_layout_detected": detected,
                }
            )
            return
        _print_dry_run(con, base, detected=detected)
        return

    try:
        outcome = migrate_workspace(base)
    except WorkspaceMigrationError as exc:
        # The standard expected-error envelope, not an ad-hoc shape: JSON
        # consumers parse one error contract across every command.
        _emit_expected_error(
            command="migrate-workspace",
            fmt=fmt,
            harness=None,
            profile_path=None,
            error=_CliUserError(
                code="workspace.migration_failed",
                message="Apothem could not migrate the workspace.",
                field="project",
                reason=f"{base}: {exc}",
                fix="Fix the path the reason names, then run "
                "'apothem migrate-workspace' again; running it twice is safe.",
            ).to_dict(),
        )
        return

    if fmt == "json":
        payload = outcome.to_dict()
        payload["command"] = "migrate-workspace"
        payload["status"] = "success"
        emit_json(payload)
        return

    if not outcome.migrated:
        if detect_legacy_layout(base):
            # A legacy source is still there but could not be migrated (a
            # .plans tree blocked by a populated .apothem/plans): say why,
            # never "nothing to migrate".
            con.print(
                f"[yellow]Legacy layout under {escape(str(base))} was not migrated.[/]"
            )
            for note in outcome.notes:
                con.print(f"  [yellow]Note:[/] {escape(note)}")
            return
        con.print(
            f"[green]No legacy layout under {escape(str(base))}; nothing to migrate.[/]"
        )
        return

    con.print(f"[green]✓[/] Migrated the workspace under {escape(str(base))}.")
    con.print(
        f"  Merged: {outcome.memory_merged} memory, "
        f"{outcome.contexts_merged} contexts, "
        f"{outcome.learning_merged} learning records."
    )
    if outcome.plans_moved:
        con.print("  Moved: .plans/ -> .apothem/plans/")
    if outcome.backup_root is not None:
        con.print(f"  Backup: {escape(str(outcome.backup_root))}")
    if outcome.conflicts:
        con.print(
            f"  [yellow]Skipped {len(outcome.conflicts)} conflicting record(s) "
            "(same id, different body): "
            f"{escape(', '.join(outcome.conflicts))}[/]"
        )
    for note in outcome.notes:
        con.print(f"  [yellow]Note:[/] {escape(note)}")


def _check_flags(
    *, adopt: bool, move: bool, assume_yes: bool, patterns: tuple[str, ...]
) -> None:
    """Refuse an option that has no effect without the option it belongs to."""
    if not adopt:
        for given, name in ((move, "--move"), (patterns, "--pattern")):
            if given:
                raise click.UsageError(f"{name} works only with --adopt.")
    if assume_yes and not move:
        raise click.UsageError("--yes works only with --adopt --move.")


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
        fix="Fix the cause above, then re-run "
        "'apothem migrate-workspace --adopt'; adopted files are skipped.",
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


def _print_dry_run(con: Console, base: Path, *, detected: bool) -> None:
    """Print the text-mode ``--dry-run`` report for *base*."""
    blocked = detected and legacy_plans_blocked(base)
    if blocked and not has_legacy_data_homes(base):
        # The blocked .plans tree is the only legacy source: running the
        # migration would move nothing, so do not suggest it.
        con.print(
            f"[yellow]Legacy .plans/ tree under {escape(str(base))}.[/] "
            ".apothem/plans/ already has content, so the legacy .plans/ "
            "tree will not move; merge it by hand from "
            f"{escape(str(base / '.plans'))}."
        )
    elif detected:
        con.print(
            f"[yellow]Legacy layout detected under {escape(str(base))}.[/] "
            "Run 'apothem migrate-workspace' to migrate it."
        )
        if blocked:
            con.print(
                "  [yellow]Note:[/] .apothem/plans/ already has content, so "
                "the legacy .plans/ tree will not move; merge it by hand "
                f"from {escape(str(base / '.plans'))}."
            )
    else:
        con.print(
            f"[green]No legacy layout under {escape(str(base))}; nothing to migrate.[/]"
        )


def _report_adopt_dry_run(
    con: Console,
    base: Path,
    survey: AdoptionSurvey,
    refusal: OSError | None,
    *,
    fmt: str,
    detected: bool,
    move: bool,
) -> None:
    """Report what ``--adopt`` would do, as JSON or text; nothing is written."""
    items = survey.items
    movable = [item for item in items if item.kind == "file"]
    notes = [*survey.notes, *([str(refusal)] if refusal else [])]
    if fmt == "json":
        payload: dict[str, object] = {
            "command": "migrate-workspace",
            "base": str(base),
            "dry_run": True,
            "legacy_layout_detected": detected,
            "adoptable": _rows(items),
            "notes": notes,
        }
        if move:
            payload["would_remove"] = [str(item.source) for item in movable]
        emit_json(payload)
        return
    _print_dry_run(con, base, detected=detected)
    for note in notes:
        con.print(f"  [yellow]Note:[/] {_shown(note)}")
    if not items:
        con.print("No unfinished work to adopt.")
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
    """Run ``--adopt``: the legacy migration when one is found, then adoption.

    A dry run lists what would migrate and what would be adopted and writes
    nothing. ``--move`` removes adopted project-root files only after the
    user confirms (or ``--yes``); under ``--json`` without ``--yes`` the
    command refuses rather than prompt. A workspace that cannot safely hold
    the copies is refused before the legacy migration runs.
    """
    detected = detect_legacy_layout(base)
    try:
        survey, refusal = _survey_workspace(base, patterns)
    except OSError as exc:
        _emit_expected_error(
            command="migrate-workspace",
            fmt=fmt,
            error=_adoption_error(base, exc).to_dict(),
        )
        return
    movable = [item for item in survey.items if item.kind == "file"]
    if dry_run:
        _report_adopt_dry_run(
            con, base, survey, refusal, fmt=fmt, detected=detected, move=move
        )
        return

    if refusal is not None:
        _emit_expected_error(
            command="migrate-workspace",
            fmt=fmt,
            error=_adoption_error(base, refusal).to_dict(),
        )
        return

    if move and not assume_yes:
        if fmt == "json" and movable:
            _emit_expected_error(
                command="migrate-workspace",
                fmt=fmt,
                harness=None,
                profile_path=None,
                error=_CliUserError(
                    code="workspace.confirmation_required",
                    message="Moving adopted files removes them from the project root.",
                    field="move",
                    reason=f"{len(movable)} file(s) would be removed after copying.",
                    fix="Re-run with --yes to confirm, or drop --move to copy only.",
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

    migration_payload: dict[str, object] | None = None
    if detected:
        try:
            migration = migrate_workspace(base)
        except WorkspaceMigrationError as exc:
            _emit_expected_error(
                command="migrate-workspace",
                fmt=fmt,
                harness=None,
                profile_path=None,
                error=_CliUserError(
                    code="workspace.migration_failed",
                    message="Apothem could not migrate the workspace.",
                    field="project",
                    reason=f"{base}: {exc}",
                    fix="Fix the path the reason names, then run "
                    "'apothem migrate-workspace --adopt' again; running it "
                    "twice is safe.",
                ).to_dict(),
            )
            return
        migration_payload = migration.to_dict()
    try:
        outcome = adopt_workspace(base, move=move, patterns=patterns)
    except OSError as exc:
        _emit_expected_error(
            command="migrate-workspace",
            fmt=fmt,
            error=_adoption_error(base, exc).to_dict(),
        )
        return
    if fmt == "json":
        emit_json(
            {
                "command": "migrate-workspace",
                "status": "partial" if outcome.failed else "success",
                "migration": migration_payload,
                "adoption": outcome.to_dict(),
            }
        )
        if outcome.failed:
            sys.exit(_EXIT_PARTIAL)
        return
    if migration_payload is not None and migration_payload.get("migrated"):
        con.print(f"[green]✓[/] Migrated the legacy layout under {escape(str(base))}.")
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
