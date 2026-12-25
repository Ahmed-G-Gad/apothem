"""``apothem learning`` group — review what the opt-in learning loop captured.

``learning review`` runs one learning cycle for a project: it reads the signals
the hooks captured, rewrites each agent's lessons file, and writes a draft
skill for each lesson strong enough to promote. The work is done by
:func:`apothem.lib.learning.run_project_cycle`; this module only reads the
options and prints the result. With ``enforcement.learning_loop`` off, or no
profile, it reads and writes nothing.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import click
from rich.markup import escape

from apothem.cli import main
from apothem.cli._common_flags import common_options, get_console, resolve_format
from apothem.cli._epilogs import _EP_LEARNING_REVIEW
from apothem.cli._helpers import (
    _CONTEXT,
    AliasedGroup,
    _CliUserError,
    _emit_expected_error,
    _profile_error,
    _profile_option,
    _resolve_profile_path,
    _resolve_project_root,
)
from apothem.cli._json_formatter import emit_json
from apothem.lib.data_home import DataHomeError
from apothem.lib.learning import LearningCycle, LearningError, run_project_cycle
from apothem.lib.profile import ProfileValidationError, load_profile_file

_COMMAND = "learning review"


@main.group(cls=AliasedGroup, context_settings=_CONTEXT)
def learning() -> None:
    """Review what the opt-in learning loop captured."""


@learning.command("review", epilog=_EP_LEARNING_REVIEW)
@click.option(
    "--project",
    default=None,
    metavar="PATH",
    help="Project folder whose signals to review (default: current folder).",
)
@_profile_option
@common_options
def learning_review(
    project: str | None,
    profile: str | None,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Group captured signals into lessons and draft a skill from each strong one."""
    fmt = resolve_format(output_format, json_flag)
    con = get_console(no_color=no_color, quiet=quiet)
    profile_path = _resolve_profile_path(profile)
    try:
        project_root = _resolve_project_root(project) or Path.cwd()
    except _CliUserError as exc:
        _emit_expected_error(command=_COMMAND, fmt=fmt, error=exc.to_dict())
        return
    enabled = False
    cycle = LearningCycle()
    if profile_path.exists():
        try:
            loaded = load_profile_file(profile_path)
            enabled = loaded.enforcement.learning_loop
            cycle = run_project_cycle(
                loaded, project_root, today=date.today().isoformat()
            )
        except ProfileValidationError as exc:
            _emit_expected_error(
                command=_COMMAND,
                fmt=fmt,
                profile_path=profile_path,
                error=_profile_error(exc),
            )
            return
        except (LearningError, DataHomeError, OSError) as exc:
            _emit_expected_error(
                command=_COMMAND,
                fmt=fmt,
                error=_CliUserError(
                    code="learning.review_failed",
                    message="Apothem learning review failed.",
                    field="project",
                    reason=f"{project_root}: {exc}",
                    fix="Repair or remove the reported file, then run "
                    "'apothem learning review' again.",
                ).to_dict(),
            )
            return
    if fmt == "json":
        emit_json(
            {
                "status": "success",
                "command": _COMMAND,
                "learning_loop": enabled,
                "signals": cycle.signals,
                "lessons_files": {
                    agent: str(path) for agent, path in cycle.lessons_files.items()
                },
                "promoted": [str(path) for path in cycle.promoted],
            }
        )
        return
    if not enabled:
        con.print(
            "The learning loop is off: nothing was read or written. Turn it on "
            "with 'apothem profile set enforcement.learning_loop true'."
        )
        return
    con.print(
        f"Read {cycle.signals} signal(s); wrote {len(cycle.lessons_files)} "
        f"lessons file(s); drafted {len(cycle.promoted)} skill(s)."
    )
    for path in (*cycle.lessons_files.values(), *cycle.promoted):
        con.print(f"  {escape(str(path))}", soft_wrap=True)
