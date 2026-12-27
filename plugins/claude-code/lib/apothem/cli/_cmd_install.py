"""``apothem install`` + ``quickstart`` + the continuous-form aliases."""

from __future__ import annotations

import sys
from pathlib import Path

import click
from rich.markup import escape

import apothem.cli as _pkg
from apothem.cli import main
from apothem.cli._common_flags import (
    common_options,
    get_console,
    resolve_format,
)
from apothem.cli._epilogs import (
    _EP_INSTALL,
    _EP_QUICKSTART,
)
from apothem.cli._helpers import (
    _EXIT_PARTIAL,
    _CliUserError,
    _complete_harness,
    _emit_expected_error,
    _harness_option,
    _include_absent_option,
    _load_profile,
    _placeholder_identity_fields,
    _profile_error,
    _profile_option,
    _profile_scaffold_text,
    _project_option,
    _resolve_profile_path,
    _write_profile_text_safely,
)
from apothem.cli._json_formatter import emit_json
from apothem.cli._materialize import _materialize
from apothem.lib import home_write_guard
from apothem.lib.error_text import error_text
from apothem.lib.harness_registry import SUPPORTED_HARNESS_IDS
from apothem.lib.next_command import command_parts
from apothem.lib.profile import ProfileValidationError


@main.command(epilog=_EP_INSTALL)
@_harness_option
@_profile_option
@click.option(
    "--dry-run",
    is_flag=True,
    help="Preview install without writing files.",
)
@click.option(
    "--clean",
    "--fresh",
    "clean",
    is_flag=True,
    help="Opt-in clean slate: back up and remove the prior install state "
    "(~/.claude, ~/.codex, ~/.agents, ~/.config/apothem) before installing.",
)
@click.option(
    "--yes",
    "assume_yes",
    is_flag=True,
    help="Skip the --clean confirmations (required for non-interactive --clean "
    "runs) and the question --harness all asks before it writes outside the "
    "project.",
)
@_project_option
@_include_absent_option
@common_options
def install(
    harness: str,
    profile: str | None,
    dry_run: bool,
    clean: bool,
    assume_yes: bool,
    project: str | None,
    include_absent: bool,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Install Apothem's configuration for a harness."""
    _materialize(
        harness,
        profile,
        dry_run,
        "install",
        "Installed",
        fmt=resolve_format(output_format, json_flag),
        quiet=quiet,
        no_color=no_color,
        project=project,
        clean=clean,
        assume_yes=assume_yes,
        verbose=verbose,
        create_default_profile=True,
        include_absent=include_absent,
    )


def _create_starter_profile(profile_path: Path) -> dict[str, object] | None:
    """Write quickstart's starter profile; return the error to emit, or None.

    A refusal of a write into the real home during a test is raised as it is,
    not reported as a permissions problem.
    """
    try:
        _write_profile_text_safely(
            profile_path, _profile_scaffold_text(), operation="quickstart"
        )
    except _CliUserError as exc:
        return exc.to_dict()
    except home_write_guard.RealHomeWriteError:
        raise
    except OSError as exc:
        return _CliUserError(
            code="profile.write_failed",
            message="Apothem could not create the starter profile.",
            field="profile",
            reason=error_text(exc),
            fix="Check that you can write to the profile's folder, or pass "
            "--profile PATH.",
        ).to_dict()
    return None


@main.command(epilog=_EP_QUICKSTART)
@click.option(
    "--harness",
    default=None,
    metavar="NAME",
    help="Harness name, or 'all' for every supported harness. When "
    "omitted, quickstart asks; a run that cannot ask (--yes, --format json, or "
    "no terminal) must pass it.",
    shell_complete=_complete_harness,
)
@_profile_option
@click.option(
    "--yes",
    "assume_yes",
    is_flag=True,
    help="Run the full guided sequence non-interactively: skip every prompt, "
    "also the question --harness all asks before it writes outside the project.",
)
@click.option(
    "--project",
    default=".",
    metavar="PATH",
    help="Project root for project-scope harnesses (default: current directory).",
)
@_include_absent_option
@common_options
def quickstart(
    harness: str | None,
    profile: str | None,
    assume_yes: bool,
    project: str | None,
    include_absent: bool,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Guided first run: create a profile, preview, install.

    Creates a starter profile if you have none, lists the files each harness
    will write, asks you to confirm, installs, and ends with the next commands
    to run. --yes skips the questions; --format json prints one summary of every
    step.

    Without --harness it asks which harness to install; 'all' installs every
    one whose tool is found. A run that cannot ask must name a harness, and
    stops before writing anything if it does not.
    """
    fmt = resolve_format(output_format, json_flag)
    con = get_console(no_color=no_color, quiet=quiet)
    if harness is None:
        harness = _ask_for_harness(
            can_ask=not assume_yes and fmt != "json" and _pkg._stdin_is_interactive()
        )
    profile_path = _resolve_profile_path(profile)
    steps: list[dict[str, object]] = []

    # Step 1 — ensure a profile exists (offer to scaffold one if it is missing).
    created = False
    if not profile_path.is_file():
        may_create = assume_yes or fmt == "json" or not _pkg._stdin_is_interactive()
        if not may_create:
            may_create = click.confirm(
                f"No profile at {profile_path}. Create a starter profile?",
                default=True,
            )
        if not may_create:
            _emit_expected_error(
                command="quickstart",
                fmt=fmt,
                harness=harness,
                profile_path=profile_path,
                error=_CliUserError(
                    code="profile.required",
                    message="Apothem quickstart needs a profile.",
                    field="profile",
                    reason="no profile exists and creation was declined",
                    fix="Run 'apothem profile init', or re-run quickstart and "
                    "accept profile creation.",
                ).to_dict(),
            )
            return
        error = _create_starter_profile(profile_path)
        if error is not None:
            _emit_expected_error(
                command="quickstart",
                fmt=fmt,
                harness=harness,
                profile_path=profile_path,
                error=error,
            )
            return
        created = True

    try:
        placeholder = _placeholder_identity_fields(_load_profile(profile_path))
    except ProfileValidationError as exc:
        _emit_expected_error(
            command="quickstart",
            fmt=fmt,
            harness=harness,
            profile_path=profile_path,
            error=_profile_error(exc),
        )
        return
    if fmt != "json" and created:
        con.print(
            f"[green]✓[/] Created a starter profile at "
            f"[cyan]{escape(str(profile_path))}[/]"
        )
        if placeholder:
            named = ", ".join(placeholder)
            con.print(
                f"[yellow]Personalize[/] the identity ({named}) — edit the "
                f"profile or run 'apothem profile set identity.name \"Your Name\"'."
            )
    steps.append(
        {
            "step": "profile",
            "outcome": "created" if created else "existing",
            "path": str(profile_path),
            "placeholder_identity": placeholder,
        }
    )

    given_profile = None if profile is None else profile_path
    verify_cmd, verify_words = _next_command("verify", harness, project, given_profile)
    recommended = [
        f"Run {verify_cmd}{verify_words}" if verify_words else verify_cmd,
        "apothem doctor",
    ]

    # Steps 2-4 — preview + confirm + install, composed from the install path
    # (blast-radius preview/confirm, placeholder advisory, and grouped notes all
    # live in ``_materialize``; quickstart never reimplements them). The sink
    # takes the install's envelope in either format, so an install that left a
    # file as it is hands its exit back and the summary or next steps print.
    sink: list[dict[str, object]] = []
    _materialize(
        harness,
        profile,
        False,
        "install",
        "Installed",
        fmt=fmt,
        quiet=quiet,
        no_color=no_color,
        project=project,
        assume_yes=assume_yes,
        verbose=verbose,
        payload_sink=sink,
        include_absent=include_absent,
    )
    if not sink:
        # The install step failed; ``_materialize`` already emitted the error
        # (under --json, one JSON document) — do not emit a second.
        return
    install_payload = sink[0]
    status = install_payload.get("status", "success")
    update_cmd, update_words = _next_command("update", harness, project, given_profile)
    if status == "partial":
        # verify fails for a file the install left as it is, so the first
        # step is that file's fix, then an update.
        recommended[0] = (
            "Fix each file the install left as it is, as its warning says, then "
            f"run {update_cmd}{update_words}"
        )
    if fmt == "json":
        steps.append(
            {
                "step": "install",
                "status": install_payload.get("status"),
                "harness": harness,
                "files_written": install_payload.get("files_written"),
                "warnings": install_payload.get("warnings"),
                "results": install_payload.get("results"),
            }
        )
        steps.append({"step": "recommend", "next": recommended})
        emit_json(
            {
                "status": status,
                "command": "quickstart",
                "profile_path": str(profile_path),
                "steps": steps,
                "recommended_next": recommended,
            }
        )
    elif not quiet:
        con.print("\n[bold]Recommended next step:[/]")
        step = (
            (update_cmd, update_words)
            if status == "partial"
            else (verify_cmd, verify_words)
        )
        con.print(f"  {_first_step(status, *step)}")
        con.print(f"  Check system health:  [cyan]{escape(recommended[1])}[/]")
    if status == "partial":
        # The install left a file as it is because of its Apothem markers;
        # ``_materialize`` handed the exit to quickstart.
        sys.exit(_EXIT_PARTIAL)


def _first_step(status: object, command: str, words: str) -> str:
    """Return the first next step quickstart prints, with its markup.

    After an install that left a file as it is because of its Apothem marker
    lines (*status* ``"partial"``), verify fails for that file until it is
    fixed, so the step is to fix it as its warning says and run the update
    for the same tools; otherwise it is ``apothem verify``. *command* and
    *words* are the update or the verify, as :func:`_next_command` returns them.
    """
    if status == "partial":
        return (
            "Fix the files it left:  follow each file's warning, then run "
            f"[cyan]{escape(command)}[/]{escape(words)}"
        )
    confirm = f"[cyan]{escape(command)}[/]"
    if words:
        confirm = f"run {confirm}{escape(words)}"
    return f"Confirm the install:  {confirm}"


def _next_command(
    action: str, harness: str, project: str | None, profile: Path | None
) -> tuple[str, str]:
    """Return the *action* command quickstart recommends, and any words after it.

    The follow-up must actually run: a project-scope selection (a named
    project-scope harness as much as ``all``) needs ``--project``, naming the
    root the operator just installed into, and a *profile* the operator gave is
    named too. What the shell quotes cannot carry stays out of the command and
    the words name it (:func:`~apothem.lib.next_command.command_parts`), so
    nothing printed as a command holds prose.
    """
    requested = harness.strip().lower()
    try:
        needs_project = (
            requested == "all" or _pkg.get_harness_entry(requested).scope == "project"
        )
    except KeyError:
        needs_project = False
    command, words = command_parts(
        action,
        harness=harness,
        project=Path(project or ".") if needs_project else None,
        profile=profile,
    )
    return command, f" with {words}" if words else ""


def _ask_for_harness(*, can_ask: bool) -> str:
    """Return the harness quickstart should install, asking when it can.

    Raises :class:`click.UsageError` when no prompt is possible, so a scripted
    run never falls back to every harness.
    """
    if not can_ask:
        raise click.UsageError(
            "Missing option '--harness'. Name one harness (for example "
            "'--harness claude-code'), or pass '--harness all' for every "
            "supported harness.",
            ctx=click.get_current_context(silent=True),
        )
    # The harnesses whose tool is on this machine come first; a chosen harness
    # whose tool is absent is still refused by the install that follows.
    detected = _pkg._detected_ids(list(SUPPORTED_HARNESS_IDS))
    others = [item for item in SUPPORTED_HARNESS_IDS if item not in detected]
    choices = [*detected, *others, "all"]
    con = get_console()
    if detected:
        con.print(f"Found on this machine: {', '.join(detected)}")
    else:
        con.print("No supported tool was found on this machine.")
    answer: str = click.prompt(
        "Which harness should quickstart install? (a name from the list, or "
        "'all' for every harness)",
        type=click.Choice(choices, case_sensitive=False),
        show_choices=True,
    )
    return answer.strip().lower()


def _make_installing_alias(name: str) -> click.Command:
    """Build the ``Installing`` / ``installing`` continuous-form alias."""

    @click.command(name=name, epilog=_EP_INSTALL, hidden=True)
    @_harness_option
    @_profile_option
    @click.option(
        "--dry-run",
        is_flag=True,
        help="Preview install without writing files.",
    )
    @click.option(
        "--clean",
        "--fresh",
        "clean",
        is_flag=True,
        help="Opt-in clean slate: back up and remove the prior install state "
        "(~/.claude, ~/.codex, ~/.agents, ~/.config/apothem) before installing.",
    )
    @click.option(
        "--yes",
        "assume_yes",
        is_flag=True,
        help="Skip the --clean confirmations (required for non-interactive --clean "
        "runs) and the question --harness all asks before it writes outside the "
        "project.",
    )
    @_project_option
    @_include_absent_option
    @common_options
    def _alias(
        harness: str,
        profile: str | None,
        dry_run: bool,
        clean: bool,
        assume_yes: bool,
        project: str | None,
        include_absent: bool,
        quiet: bool,
        verbose: bool,
        output_format: str,
        no_color: bool,
        json_flag: bool,
    ) -> None:
        """Same as install."""
        _materialize(
            harness,
            profile,
            dry_run,
            "install",
            "Installed",
            fmt=resolve_format(output_format, json_flag),
            quiet=quiet,
            no_color=no_color,
            project=project,
            clean=clean,
            assume_yes=assume_yes,
            verbose=verbose,
            create_default_profile=True,
            include_absent=include_absent,
        )

    return _alias


main.add_command(_make_installing_alias("Installing"))


main.add_command(_make_installing_alias("installing"))
