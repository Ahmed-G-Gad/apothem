"""``apothem profile`` group — show / init / set / instructions / edit the shared profile."""

from __future__ import annotations

from pathlib import Path
from typing import BinaryIO

import click
from rich.markup import escape

from apothem.cli import main
from apothem.cli._common_flags import (
    common_options,
    get_console,
    resolve_format,
)
from apothem.cli._epilogs import (
    _EP_PROFILE_EDIT,
    _EP_PROFILE_INIT,
    _EP_PROFILE_INSTRUCTIONS,
    _EP_PROFILE_SET,
    _EP_PROFILE_SHOW,
)
from apothem.cli._helpers import (
    _CONTEXT,
    AliasedGroup,
    _CliUserError,
    _emit_expected_error,
    _lifecycle_envelope,
    _load_profile,
    _parse_set_value,
    _placeholder_advisory_entry,
    _placeholder_identity_fields,
    _profile_error,
    _profile_option,
    _profile_scaffold_text,
    _refuse_profile_outside_home,
    _resolve_profile_path,
    _set_nested,
    _write_profile_text_safely,
)
from apothem.cli._instructions_report import save_instructions, show_instructions
from apothem.cli._json_formatter import emit_json
from apothem.lib import home_write_guard
from apothem.lib.error_text import error_text
from apothem.lib.profile import (
    PROFILE_NOT_FOUND_FIX,
    ProfileValidationError,
    current_schema_version,
    validate_profile,
)


@main.group(cls=AliasedGroup, context_settings=_CONTEXT)
def profile() -> None:
    """Manage the shared Apothem profile."""


@profile.command("show", epilog=_EP_PROFILE_SHOW)
@_profile_option
@common_options
def profile_show(
    profile: str | None,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Display the current shared profile."""
    fmt = resolve_format(output_format, json_flag)
    con = get_console(no_color=no_color, quiet=quiet)
    profile_path = _resolve_profile_path(profile)

    if not profile_path.exists():
        error = _CliUserError(
            code="profile.not_found",
            message="No profile was found.",
            field="profile",
            reason="profile file does not exist",
            fix=PROFILE_NOT_FOUND_FIX,
        ).to_dict()
        _emit_expected_error(
            command="profile show",
            fmt=fmt,
            profile_path=profile_path,
            error=error,
        )
        return

    try:
        data = _load_profile(profile_path)
    except ProfileValidationError as exc:
        _emit_expected_error(
            command="profile show",
            fmt=fmt,
            profile_path=profile_path,
            error=_profile_error(exc),
        )
        return
    # The document is the profile's own keys, not the text of the file one names.
    instructions = data["instructions"]
    data["instructions"] = {key: instructions[key] for key in ("file", "only_for")}
    if fmt == "json":
        # The document is a profile, so its schema_version is the profile
        # schema version (the JSON contract's rule for versioned artifacts).
        emit_json({"schema_version": current_schema_version(), **data})
    else:
        con.print_json(data=data)


@profile.command("init", epilog=_EP_PROFILE_INIT)
@_profile_option
@click.option(
    "--force",
    is_flag=True,
    help="Overwrite an existing profile.",
)
@common_options
def profile_init(
    profile: str | None,
    force: bool,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Create a starter shared profile."""
    fmt = resolve_format(output_format, json_flag)
    con = get_console(no_color=no_color, quiet=quiet)
    profile_path = _resolve_profile_path(profile)

    if profile_path.exists() and not force:
        _emit_expected_error(
            command="profile init",
            fmt=fmt,
            profile_path=profile_path,
            error=_CliUserError(
                code="profile.exists",
                message="The profile already exists.",
                field="profile",
                reason="profile file already exists",
                fix="Pass --force to overwrite it or choose another --profile PATH.",
            ).to_dict(),
        )
        return

    try:
        result = _write_profile_text_safely(
            profile_path,
            _profile_scaffold_text(),
            operation="profile_init",
        )
        scaffold_profile = _load_profile(profile_path)
    except _CliUserError as exc:
        _emit_expected_error(
            command="profile init",
            fmt=fmt,
            profile_path=profile_path,
            error=exc.to_dict(),
        )
        return
    except home_write_guard.RealHomeWriteError:
        raise  # a refusal during a test, not a permissions problem
    except OSError as exc:
        _emit_expected_error(
            command="profile init",
            fmt=fmt,
            profile_path=profile_path,
            error=_CliUserError(
                code="profile.write_failed",
                message="Apothem could not create the profile.",
                field="profile",
                reason=error_text(exc),
                fix="Check that you can write to the profile's folder, or pass "
                "--profile PATH.",
            ).to_dict(),
        )
        return
    except ProfileValidationError as exc:
        _emit_expected_error(
            command="profile init",
            fmt=fmt,
            profile_path=profile_path,
            error=_profile_error(exc),
        )
        return

    placeholder_fields = _placeholder_identity_fields(scaffold_profile)
    init_warnings: list[dict[str, object]] = []
    if placeholder_fields:
        init_warnings.append(
            _placeholder_advisory_entry(profile_path, placeholder_fields)
        )

    payload = _lifecycle_envelope(
        status="success",
        command="profile init",
        action="initialized",
        harness=None,
        profile_path=profile_path,
        project_root=None,
        files_written=[str(profile_path)],
        results=[
            {
                **result.to_dict(),
                "message": "starter profile written",
            }
        ],
        warnings=init_warnings,
        output_path=profile_path,
    )
    if fmt == "json":
        emit_json(payload)
    else:
        con.print(
            f"[green]✓[/] Initialized profile at [cyan]{escape(str(profile_path))}[/]"
        )
        if placeholder_fields:
            named = ", ".join(placeholder_fields)
            con.print(
                f"[yellow]Personalize your profile[/] before installing: the "
                f"identity fields ({escape(named)}) still hold starter "
                f"values. Edit [cyan]{escape(str(profile_path))}[/] or run "
                f"'apothem profile set identity.name \"Your Name\"'."
            )


@profile.command("set", epilog=_EP_PROFILE_SET)
@click.argument("key")
@click.argument("value")
@_profile_option
@common_options
def profile_set(
    key: str,
    value: str,
    profile: str | None,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Set a key in the shared profile.

    KEY is a dotted path into the profile, such as identity.name,
    preferences.style, enforcement.sprints or
    harnesses.<harness>.preferences.style; a KEY with no dot is a top-level
    field.

    VALUE is stored as text, so no, 2024-01-01 and 1.0 stay text. true and false
    are read as switches, [...] and {...} as a list and a map, and a plain number
    as a number where the field takes one.

    The result is checked before it is written; an invalid value is refused and
    the profile stays unchanged.
    """
    import yaml

    fmt = resolve_format(output_format, json_flag)
    con = get_console(no_color=no_color, quiet=quiet)
    profile_path = _resolve_profile_path(profile)

    if profile_path.exists():
        # A malformed existing profile must surface as a clean diagnostic, not
        # a raw YAML traceback — and the file on disk is left unchanged (the
        # write happens only after validation below). A non-mapping top-level
        # (e.g. a YAML list) is rejected with the same standard error shape.
        load_error: str | None = None
        try:
            with profile_path.open(encoding="utf-8") as fh:
                data = yaml.safe_load(fh) or {}
        except (yaml.YAMLError, OSError) as exc:
            data, load_error = (
                {},
                f"existing profile is not valid YAML: {error_text(exc)}",
            )
        if load_error is None and not isinstance(data, dict):
            load_error = "existing profile is not a YAML mapping"
        if load_error is not None:
            _emit_expected_error(
                command="profile set",
                fmt=fmt,
                profile_path=profile_path,
                error=_CliUserError(
                    code="profile.unreadable",
                    message="The profile cannot be read.",
                    field="profile",
                    reason=load_error,
                    fix=(
                        "Fix the file at the path above, or replace it "
                        "with a starter profile using 'apothem profile init --force'."
                    ),
                ).to_dict(),
            )
            return
    else:
        data = {}

    parsed = _parse_set_value(value, key)
    data = _set_nested(data, key, parsed)

    try:
        validate_profile(data, profile_path=profile_path)
    except ProfileValidationError as exc:
        _emit_expected_error(
            command="profile set",
            fmt=fmt,
            profile_path=profile_path,
            error=_profile_error(exc),
        )
        return

    try:
        _write_profile_text_safely(
            profile_path,
            # sort_keys=False preserves the operator's hand-authored key order,
            # matching the scaffold writer (_helpers.py); the default True would
            # alphabetize and silently reformat the whole profile on every set.
            # Values stay on one line and as written, so the hooks, which read
            # the profile without a YAML library, can read them too.
            yaml.safe_dump(
                data, sort_keys=False, allow_unicode=True, width=float("inf")
            ),
            operation="profile_set",
        )
    except _CliUserError as exc:
        _emit_expected_error(
            command="profile set",
            fmt=fmt,
            profile_path=profile_path,
            error=exc.to_dict(),
        )
        return

    if fmt == "json":
        emit_json({"action": "set", "key": key, "value": parsed})
    else:
        con.print(f"[green]✓[/] Set [cyan]{escape(key)}[/] = {escape(repr(parsed))}")


@profile.command("instructions", epilog=_EP_PROFILE_INSTRUCTIONS)
@click.option(
    "--from",
    "source",
    type=click.File("rb"),
    help="Save this file, or - for standard input, as your standing instructions.",
)
@_profile_option
@common_options
def profile_instructions(
    source: BinaryIO | None,
    profile: str | None,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Save your standing instructions, and show which tools have them.

    The text is what you want every assistant to follow, such as the personal
    instructions you keep in a chat app. It is saved as user-instructions.md
    beside the profile. The report names the update command that carries it into
    each tool.
    """
    fmt = resolve_format(output_format, json_flag)
    con = get_console(no_color=no_color, quiet=quiet)
    profile_path = _resolve_profile_path(profile)
    saved: Path | None = None
    try:
        if source is not None:
            saved = save_instructions(source.read(), profile_path)
        loaded = _load_profile(profile_path)
    except ProfileValidationError as exc:
        error = _profile_error(exc)
    except _CliUserError as exc:
        error = exc.to_dict()
    else:
        show_instructions(con, fmt, profile_path, loaded, saved)
        return
    _emit_expected_error(
        command="profile instructions",
        fmt=fmt,
        profile_path=profile_path,
        error=error,
    )


@profile.command("edit", epilog=_EP_PROFILE_EDIT)
@_profile_option
@common_options
def profile_edit(
    profile: str | None,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Open the shared profile in the system editor."""
    profile_path = _resolve_profile_path(profile)
    try:
        # The editor writes the file itself, so a default path a link leads
        # out of the home is refused before it opens, as every other write is.
        _refuse_profile_outside_home(profile_path)
        if not profile_path.exists():
            _write_profile_text_safely(
                profile_path,
                _profile_scaffold_text(),
                operation="profile_edit_init",
            )
    except _CliUserError as exc:
        _emit_expected_error(
            command="profile edit",
            fmt=resolve_format(output_format, json_flag),
            profile_path=profile_path,
            error=exc.to_dict(),
        )
        return
    click.edit(filename=str(profile_path))
    # The editor session is interactive, but --json still owes the caller one
    # parseable document instead of silence.
    if resolve_format(output_format, json_flag) == "json":
        emit_json({"action": "edit", "path": str(profile_path)})
