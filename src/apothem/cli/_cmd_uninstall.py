"""``apothem uninstall`` + the continuous-form aliases."""

from __future__ import annotations

import sys
from collections import Counter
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
from apothem.cli._epilogs import _EP_UNINSTALL
from apothem.cli._helpers import (
    _EXIT_EXPECTED,
    _EXIT_PARTIAL,
    _adapter_failure_result,
    _adapter_harness_root,
    _adapter_resolve_output_path,
    _CliUserError,
    _confirmation_required_error,
    _emit_expected_error,
    _harness_option,
    _invoke_with_project,
    _lifecycle_envelope,
    _project_option,
    _resolve_project_root,
    _with_commands,
    detail_paths,
    kept_listing,
    kept_paths,
)
from apothem.cli._json_formatter import emit_json
from apothem.cli._ledger_state import ledger_problem_row
from apothem.cli._user_level_report import (
    existing_user_level_dirs,
    is_project_scope,
    preview_uninstall,
    uninstall_advisories,
)
from apothem.harnesses._shared import install_driver_homelink
from apothem.harnesses._shared.install_driver import (
    MaterializationResult,
    MaterializationRun,
)
from apothem.harnesses._shared.install_driver_backup import REMOVED_APOTHEM_ONLY_FILE
from apothem.harnesses._shared.install_driver_blocks import (
    ANOTHER_BLOCK,
    MARKER_LEFT,
    UNCLEAR_BLOCK,
)
from apothem.harnesses._shared.install_driver_types import KEPT_REASON
from apothem.harnesses._shared.install_driver_written import UNPROVEN_REASONS
from apothem.harnesses._shared.user_file import still_installed
from apothem.harnesses._shared.user_instructions_copy import (
    leftover_copy,
    remove_user_instructions,
)
from apothem.lib import home_write_guard
from apothem.lib.error_text import error_text
from apothem.lib.harness_registry import package_key_for_public_id
from apothem.lib.install_ledger import recorded_root
from apothem.lib.next_command import inline_command
from apothem.lib.shell_quote import shell_quoted


def _retention_advisories(
    harness_id: str,
    adapter: object,
    project_root: Path | None,
    output_path: Path,
) -> list[dict[str, object]]:
    """Return the retained and released advisories for uninstalling *adapter*.

    Empty when the harness writes no user-home folder or has no install record.
    The ledger root is the project for a project-scope adapter, spelled as its
    install record spells it (an install made through the Python API can keep
    the folder as typed), and the harness folder for a user-scope one. A
    report that cannot be built never blocks the uninstall.
    """
    root = (
        project_root
        if is_project_scope(adapter)
        else _adapter_harness_root(adapter, output_path)
    )
    if root is None:
        return []
    try:
        if is_project_scope(adapter):
            root = recorded_root(package_key_for_public_id(harness_id), root)
        return uninstall_advisories(harness_id, preview_uninstall(harness_id, root))
    except (OSError, ValueError):
        return []


def _refuse_or_confirm(
    harness_id: str, adapter: object, output_path: Path, *, yes: bool
) -> None:
    """Refuse an uninstall a link would lead out of the home, else confirm it.

    Such an uninstall changes nothing, so it is refused before the question,
    as rollback is (see
    :func:`~apothem.harnesses._shared.install_driver_homelink.refuse_link_leaving_home`).
    A project-scope install root is the ``--project`` folder, already
    resolved, so only a user-scope one is checked.

    Raises:
        MaterializationError: When a link leads the install root out of the home.
        click.Abort: When the operator declines the confirmation.
    """
    if not is_project_scope(adapter):
        install_driver_homelink.refuse_link_leaving_home(
            harness_id,
            _adapter_harness_root(adapter, output_path),
            operation="uninstall_refused",
            uninstall=True,
        )
    if not yes:
        paths = " and ".join(map(str, _paths_to_clean(adapter, output_path)))
        click.confirm(f"Remove {harness_id} configuration at {paths}?", abort=True)


def _remove_leftover_copy(
    harness_id: str,
    project: Path | None,
    warnings: list[dict[str, object]],
    *,
    yes: bool,
    fmt: str,
    con: Console,
) -> dict[str, object] | None:
    """Take out the private copy that an install which is gone left in the home.

    A project deleted before its uninstall leaves one, and so does an uninstall
    that could not write the file.

    Returns:
        The result row; ``None`` when there is no such copy, or another project
        still uses it.

    Raises:
        click.Abort: When the operator declines the confirmation.
    """
    key = package_key_for_public_id(harness_id)
    path = leftover_copy(key)
    if path is None or still_installed(key, gone=project):
        return None
    if not yes:
        question = f"Remove the copy of your standing instructions in {path}?"
        click.confirm(question, abort=True)
    results = remove_user_instructions(key, gone=project)
    problems = [item.message for item in results if item.outcome == "warning"]
    message = (
        " ".join(problems)
        or f"removed the copy of your standing instructions in {path}"
    )
    row: dict[str, object] = {
        "harness": harness_id,
        "outcome": "skipped" if problems else "updated",
        "operation": "uninstall",
        "path": str(path),
        "message": message,
    }
    if problems:
        warnings.append({**row, "outcome": "advisory"})
    if fmt != "json":
        sign = "[yellow]Note:[/]" if problems else "[green]✓[/]"
        con.print(f"{sign} {harness_id} - {escape(message)}")
    return row


def _paths_to_clean(adapter: object, output_path: Path) -> list[Path]:
    """Return the configuration files the uninstall cleans, for the question.

    An adapter whose uninstall can cover another folder than the one of
    *output_path* lists its files with ``uninstall_paths()``.
    """
    listed = getattr(adapter, "uninstall_paths", None)
    paths = cast("list[Path]", listed()) if callable(listed) else []
    return paths or [output_path]


#: The grouped line for paths an uninstall kept, by ``kept_reason``.
_KEPT_GROUP_LINES = {
    "unrecorded": "{count} paths were kept: the install record does not list them",
    "no-record": (
        "{count} paths were kept: no install record shows whether Apothem wrote them"
    ),
    "no-active-install": (
        "{count} paths were kept: no install record lists them, and they do not "
        "match what this release writes; remove them by hand if you no longer "
        "want them"
    ),
    "no-digests": (
        "{count} paths were kept: the install record (made by an earlier "
        "release) cannot show they are Apothem's, and they differ from what "
        "this release writes"
    ),
    "changed": (
        "{count} paths were kept: they are not what Apothem wrote (changed or yours)"
    ),
}


def _warning_groups(run: MaterializationRun) -> list[dict[str, object]]:
    """Group a run's warnings the way they are reported.

    Paths kept for the same link (all the files under a linked folder), and
    paths kept for the same reason, form one group with their count; any
    other warning is a group of one. Each group is the first warning's
    dictionary with the grouped ``message``, ``count`` and ``paths``. A group
    of paths no record shows are Apothem's, whose next step is apothem update,
    says to fix first each file a warning names for an Apothem marker
    (:func:`_marker_fix`), as the failure line does.
    """
    marker_fix = _marker_fix(run)
    fix = f". Before you run apothem update, {marker_fix}" if marker_fix else ""
    groups: dict[tuple[str, str], list[MaterializationResult]] = {}
    for warning in run.warnings:
        link = warning.detail.get("symlink")
        reason = warning.detail.get("kept_reason", "")
        if link:
            key = ("blocked" if warning.detail.get("blocked") else "link", link)
        elif reason in _KEPT_GROUP_LINES:
            key = ("kept", reason)
        else:
            key = ("message", warning.message)
        groups.setdefault(key, []).append(warning)
    return [_group(key, members, fix) for key, members in groups.items()]


def _group(
    key: tuple[str, str], members: list[MaterializationResult], fix: str = ""
) -> dict[str, object]:
    """Return one reported warning for the *members* grouped under *key*.

    *fix* ends the message of a group of paths kept for a reason Apothem
    update settles (see :func:`_warning_groups`).
    """
    group = members[0].to_dict()
    count = len(members)
    kind, value = key
    if count > 1 and kind in {"link", "blocked"}:
        group["message"] = (
            f"{count} paths reached through the link {value} were left in "
            "place: Apothem does not remove anything through a link"
        )
    elif count > 1 and kind == "kept":
        group["message"] = _KEPT_GROUP_LINES[value].format(count=count)
    if kind == "kept" and value in UNPROVEN_REASONS:
        group["message"] = f"{group['message']}{fix}"
    group["count"] = count
    group["paths"] = [member.path for member in members]
    if kind == "kept":
        group["files"] = [path for member in members for path in kept_paths(member)]
        detail = group.get("detail")
        if isinstance(detail, dict):
            # The complete list is ``files``; member 0's own would repeat part.
            detail.pop("kept_files", None)
    return group


def _warning_lines(run: MaterializationRun) -> list[tuple[str, bool]]:
    """Return the warnings to print, one per group (see :func:`_warning_groups`).

    A group of kept paths lists every file under its line, so the advice that
    names them ("copy any you edited") points at files the reader can see. A
    link that keeps Apothem's own files is reported as a failure instead. Each
    line comes with whether it names an Apothem marker left in a file.
    """
    return [
        (_with_files(group), _names_marker(group))
        for group in _warning_groups(run)
        if not _is_blocked(group)
    ]


def _names_marker(group: dict[str, object]) -> bool:
    """Return True for a warning that names an Apothem marker left in a file."""
    detail = group.get("detail")
    return isinstance(detail, dict) and bool(detail.get(MARKER_LEFT))


def _print_warnings(
    harness_id: str,
    run: MaterializationRun,
    con: Console,
    *,
    no_color: bool,
    loud: bool,
) -> None:
    """Print *run*'s warnings on *con*, or on standard error under ``--quiet``.

    Under ``--quiet`` a warning prints there only when *loud* (an uninstall
    that did not finish, so the paths its advice is about stay in view) or
    when it names an Apothem marker left in a file: a later install keeps
    such a marker, and verify fails until the operator changes it, so it is
    not informational.
    """
    err = get_error_console(no_color=no_color)
    for line, marked in _warning_lines(run):
        listing = err if con.quiet and (loud or marked) else con
        listing.print(f"[yellow]Warning:[/] {harness_id} - {escape(line)}")


def _with_files(group: dict[str, object]) -> str:
    """Return *group*'s message, followed by the paths it kept, one per line.

    Only a group of one whose sole kept path is its own (which its message
    names) prints no list.
    """
    files = group.get("files")
    if not isinstance(files, list):
        return str(group["message"])
    own = str(group.get("path")) if group.get("count") == 1 else None
    return kept_listing(str(group["message"]), files, own)


def _is_blocked(group: dict[str, object]) -> bool:
    """Return True for a group of Apothem's files left behind a link."""
    detail = group.get("detail")
    return isinstance(detail, dict) and bool(detail.get("blocked"))


def _blocked_by_link(run: MaterializationRun) -> Counter[str]:
    """Count the installed paths an uninstall left because a link leads to them."""
    return Counter(
        warning.detail.get("symlink", "")
        for warning in run.warnings
        if warning.detail.get("blocked")
    )


def _unloaded_links(run: MaterializationRun) -> set[str]:
    """Return the blocking links whose files the tool no longer loads.

    A warning says so with ``loaded: "0"`` (open-claw's rules file, whose hook
    entry the uninstall has already removed); a link counts only when every
    blocked warning for it says so.
    """
    loaded = {
        warning.detail.get("symlink", "")
        for warning in run.warnings
        if warning.detail.get("blocked") and warning.detail.get("loaded") != "0"
    }
    return set(_blocked_by_link(run)) - loaded


def _earlier_release_paths(run: MaterializationRun) -> int:
    """Count the paths kept because no record shows whether Apothem wrote them.

    The install was recorded by an earlier release without digests, or not
    recorded at all; either leaves the uninstall unfinished, as its ledger
    record says (the same kept reasons). Each kept path counts once, a folder
    with its files listed under it included, as the grouped line counts them.
    """
    return sum(
        1
        for warning in run.warnings
        if warning.detail.get("kept_reason") in UNPROVEN_REASONS
    )


def _error_groups(
    run: MaterializationRun,
) -> list[tuple[MaterializationResult, list[MaterializationResult]]]:
    """Group a run's failed steps by message and by the link they name.

    Returns the first step of each group with the group's members, so the
    steps refused at one link form one line, and steps refused at two links
    form two.
    """
    groups: dict[tuple[str, str], list[MaterializationResult]] = {}
    for error in run.errors:
        key = (error.message, error.detail.get("symlink", ""))
        groups.setdefault(key, []).append(error)
    return [(members[0], members) for members in groups.values()]


def _error_line(error: MaterializationResult, count: int) -> str:
    """Return the line reporting *count* failed steps like *error*.

    A step refused because a link leads it out of the allowed folder has a
    message that does not name the link; the line adds the link, where it
    leads and the fix.
    """
    line = f"{error.message} ({count} paths)" if count > 1 else error.message
    named = install_driver_homelink.unnamed_link_text(error)
    return f"{line}: {named}" if named else line


def _one_named_link(run: MaterializationRun, blocked: Counter[str]) -> dict[str, str]:
    """Return ``symlink`` and ``leads_to`` when the problems name one link only.

    The link is one a failed step names, or one that keeps installed paths
    behind it. Empty when the problems name no link, or more than one.
    """
    links: dict[str, str] = {}
    for error in run.errors:
        link = error.detail.get("symlink")
        if link:
            links.setdefault(link, error.detail.get("leads_to", ""))
    for link in blocked:
        if link:
            links.setdefault(link, "")
    if len(links) != 1:
        return {}
    ((link, leads_to),) = links.items()
    return {
        "symlink": link,
        "leads_to": leads_to or install_driver_homelink.leads_to_text(link),
    }


#: The failure line for the paths :func:`_earlier_release_paths` counts;
#: ``{fix}`` is ``", and "`` with :func:`_marker_fix` when a warning names a
#: file with an Apothem marker the uninstall left, otherwise empty.
_UNPROVEN_PATHS = (
    "{count} path(s) stay because no record shows whether Apothem wrote them "
    "(the install was recorded by an earlier release, or not at all). apothem "
    "update writes this release's files over them and replaces each Apothem "
    "folder entry it writes whole (backing both up first), so first copy any "
    "listed file you edited or added{fix}; then run {update}, then {uninstall} "
    "again"
)

#: What to do first with each file whose warning names a BEGIN marker with no
#: END after it (``marker_left`` without ``kept_reason`` ``another-block``): an
#: update keeps that marker and the text after it, so it is safe, but only the
#: operator clears the marker, by the numbered step each warning gives (it
#: changes that marker line), and verify fails until then.
_FIX_STRAY = (
    "fix the {count} file(s) whose warnings name a BEGIN marker with no END "
    "after it: an update keeps that marker and the text below it as they are, "
    "and apothem verify fails until you follow the numbered step in each "
    "warning, which changes that marker line so it no longer reads as a marker"
)

#: What to do first with each file that holds two different blocks
#: (``kept_reason`` ``another-block``): an update does not fix such a file. It
#: leaves a file with two whole blocks as it is (Apothem writes one block per
#: file), and in a file whose second block shows only once Apothem's is out
#: (a BEGIN marker above Apothem's block and an END marker below it) it
#: rewrites Apothem's block and keeps those two marker lines. So the operator
#: follows one numbered fix of the file's warning, which changes marker
#: lines in place (those of each block that is not Apothem's, or every one),
#: before any update.
_FIX_ANOTHER = (
    "fix the {count} file(s) that hold two different blocks as each warning "
    "says (follow one of its numbered fixes, which change marker lines in "
    "place): an update does not fix such a file, and apothem verify fails "
    "until you fix it"
)

#: What to do first with each file whose marker pairs Apothem cannot place
#: (``kept_reason`` ``unclear-block``): an update leaves such a file as it is,
#: and verify fails until the operator fixes the marker lines its warning
#: names (each pair and where it reads, each BEGIN marker that starts no pair,
#: and a numbered fix for each case).
_FIX_UNCLEAR = (
    "fix the marker lines the warnings name in the {count} file(s) where "
    "Apothem cannot tell its block from your text: an update leaves those "
    "files as they are, and apothem verify fails until you fix them"
)


def _marker_fix(run: MaterializationRun) -> str:
    """Return what to fix before apothem update in the files a warning names.

    ``""`` when no warning names an Apothem marker the uninstall left. A BEGIN
    marker with no END (:data:`_FIX_STRAY`), two different blocks
    (:data:`_FIX_ANOTHER`) and a marker pair Apothem cannot place
    (:data:`_FIX_UNCLEAR`) each get their own advice, since an update keeps
    the first and leaves the file as it is for the other two.
    """
    another = _another_block_paths(run)
    unclear = _kept_paths(run, UNCLEAR_BLOCK)
    stray = [path for path in _marked_files(run) if path not in another + unclear]
    parts = [
        *([_FIX_STRAY.format(count=len(stray))] if stray else []),
        *([_FIX_ANOTHER.format(count=len(another))] if another else []),
        *([_FIX_UNCLEAR.format(count=len(unclear))] if unclear else []),
    ]
    return ", and ".join(parts)


#: The failure line for files that hold another block between Apothem's
#: markers (``kept_reason`` ``another-block``).
_ANOTHER_BLOCK_LINE = (
    "{count} file(s) hold two different blocks between Apothem's markers, so "
    "Apothem left them as they are; fix each as its warning says, keeping your "
    "own text (follow one of its numbered fixes, which change marker lines in "
    "place), then run {uninstall} again"
)


#: The failure line for files whose marker pairs Apothem cannot place
#: (``kept_reason`` ``unclear-block``): one of those pairs may be Apothem's
#: block, so the uninstall stays unfinished until the operator fixes them.
_UNCLEAR_BLOCK_LINE = (
    "{count} file(s) hold marker lines Apothem cannot tell from your text, so "
    "Apothem left them as they are; fix the marker lines each warning names, "
    "keeping your own text, then run {uninstall} again"
)


def _another_block_paths(run: MaterializationRun) -> list[str]:
    """Return each file left because it holds two different marked blocks."""
    return _kept_paths(run, ANOTHER_BLOCK)


def _kept_paths(run: MaterializationRun, reason: str) -> list[str]:
    """Return each file a warning of *run* says was kept for *reason*."""
    held = (w.path for w in run.warnings if w.detail.get("kept_reason") == reason)
    return list(dict.fromkeys(held))


def _marked_files(run: MaterializationRun) -> list[str]:
    """Return each file a warning names for an Apothem marker the uninstall left.

    A BEGIN marker with no END marker after it, or another block between
    Apothem's markers: the warning's ``detail`` carries ``marker_left`` (see
    :data:`~apothem.harnesses._shared.install_driver_blocks.MARKER_LEFT`).
    """
    marked = (w.path for w in run.warnings if w.detail.get(MARKER_LEFT))
    return list(dict.fromkeys(marked))


def _link_problems(
    harness_id: str, run: MaterializationRun, blocked: Counter[str]
) -> dict[str, list[str]]:
    """Return the failure line for each link that keeps Apothem's files in place.

    A link whose files the tool no longer loads (see :func:`_unloaded_links`)
    does not say it still loads them.
    """
    unloaded = _unloaded_links(run)
    return {
        f"{count} installed path(s) stay because they are reached through the "
        f"link {link}"
        + ("" if link in unloaded else f", and {harness_id} still loads them")
        + "; replace the link with a real folder that holds the same files, "
        "then run the command again": []
        for link, count in blocked.items()
    }


def _kept_lines(
    run: MaterializationRun, earlier: int, harness_id: str, project: Path | None
) -> list[str]:
    """Return the lines for kept paths that leave the uninstall unfinished.

    First the *earlier* paths no record shows are Apothem's (see
    :func:`_earlier_release_paths`), whose next step is to run apothem
    update; when a warning names a file with an Apothem marker the uninstall
    left, that step says to fix the file first (:func:`_marker_fix`). Then a
    line for the files with two different marked blocks, and one for the
    files with marker pairs Apothem cannot place: the operator fixes each by
    hand, then runs the uninstall again.
    """
    update = inline_command("update", harness=harness_id, project=project)
    uninstall = inline_command("uninstall", harness=harness_id, project=project)
    lines: list[str] = []
    if earlier:
        marker_fix = _marker_fix(run)
        fix = f", and {marker_fix}" if marker_fix else ""
        lines.append(
            _UNPROVEN_PATHS.format(
                count=earlier, fix=fix, update=update, uninstall=uninstall
            )
        )
    another = _another_block_paths(run)
    if another:
        lines.append(
            _ANOTHER_BLOCK_LINE.format(count=len(another), uninstall=uninstall)
        )
    unclear = _kept_paths(run, UNCLEAR_BLOCK)
    if unclear:
        lines.append(
            _UNCLEAR_BLOCK_LINE.format(count=len(unclear), uninstall=uninstall)
        )
    return lines


def _problems(
    harness_id: str,
    run: MaterializationRun,
    blocked: Counter[str],
    earlier: int,
    *,
    project: Path | None,
    said: str = "",
) -> dict[str, list[str]]:
    """Return each reason an uninstall did not finish, with the paths it names.

    Failed steps are grouped by message and by the link they name (see
    :func:`_error_groups`). A failed step that could not remove files Apothem
    wrote names them, so the advice to close what holds them points at files
    the reader can see. The kept paths that leave the uninstall unfinished
    come last (see :func:`_kept_lines`). A failed step whose message equals
    *said*, the refused step the error that stopped the uninstall repeats
    (see :func:`_refused_step`), is left out.
    """
    problems = _link_problems(harness_id, run, blocked)
    for first, members in _error_groups(run):
        if said and first.message == said:
            continue
        problems[_error_line(first, len(members))] = [
            path for member in members for path in detail_paths(member, "stuck_files")
        ]
    for line in _kept_lines(run, earlier, harness_id, project):
        problems[line] = []
    return problems


def _refused_step(exc: Exception, run: MaterializationRun) -> str:
    """Return the message of the refused step *exc* repeats, or ``""``.

    The refusal of a link that leads the folder out of the home stops the
    uninstall before anything is removed: its run holds the refused step
    only, and the error's message starts with that step's message. Any other
    stop repeats no step, also when its text holds a step's message.
    """
    if len(run.results) != 1 or run.results[0].outcome != "error":
        return ""
    message = run.results[0].message
    return message if str(exc).startswith(f"uninstall refused: {message}") else ""


#: The ``detail`` keys that join the files a removal kept.
_KEPT_KEYS = ("kept_files", "kept_differing")


def _step_rows(
    harness_id: str, run: MaterializationRun | None
) -> list[dict[str, object]]:
    """Return one ``results`` row per failed step of *run*.

    The files a step kept are a ``files`` list, as in the warnings, and the
    files Apothem wrote that it could not remove a ``stuck`` list, in place of
    the ``detail`` strings that join them.
    """
    rows = []
    for error in run.errors if run is not None else ():
        row: dict[str, object] = {"harness": harness_id, **error.to_dict()}
        detail = row.get("detail")
        if isinstance(detail, dict):
            files = [path for key in _KEPT_KEYS for path in detail_paths(error, key)]
            stuck = detail_paths(error, "stuck_files")
            for key in (*_KEPT_KEYS, "stuck_files"):
                detail.pop(key, None)
            if files:
                row["files"] = files
            if stuck:
                row["stuck"] = stuck
            if not detail:
                del row["detail"]
        rows.append(row)
    return rows


def _report_run(
    harness_id: str,
    outcome: object,
    output_path: Path,
    warnings: list[dict[str, object]],
    *,
    fmt: str,
    con: Console,
    no_color: bool,
    project: Path | None,
) -> tuple[list[dict[str, object]], bool]:
    """Report an adapter's uninstall results; return the failure rows and partial flag.

    A link the uninstall left in place, or a step that failed (such as removing
    a leftover folder), is reported rather than hidden behind the success line.
    Each warning is added to *warnings*; the printed lines are grouped. A
    failure returns one ``uninstall`` error row for the harness, then one row
    per failed step. The uninstall is partial when it removed files before the
    failure, when installed files stay because they are reached through a
    link (most tools still load them), when files stay that no record shows
    are Apothem's (see :func:`_earlier_release_paths`), when a file holds two
    different marked blocks, or when a file holds marker pairs Apothem cannot
    place. For an install with no record, the error row carries
    ``kept_reason`` ``no-record``, and a ``Note:`` line says what was kept and
    what was still removed.
    """
    run = outcome if isinstance(outcome, MaterializationRun) else None
    if run is None:
        return [], False
    run = _with_commands(run, harness_id, project)
    warnings.extend(
        {"harness": harness_id, **group}
        for group in _warning_groups(run)
        if not _is_blocked(group)
    )
    blocked = _blocked_by_link(run)
    earlier = _earlier_release_paths(run)
    problems = _problems(harness_id, run, blocked, earlier, project=project)
    if fmt != "json":
        # Under --quiet an unfinished uninstall prints the paths its advice is
        # about with the failure (see _print_warnings).
        _print_warnings(harness_id, run, con, no_color=no_color, loud=bool(problems))
        for line, paths in problems.items():
            listed = kept_listing(line, paths, None)
            get_error_console(no_color=no_color).print(
                f"[red]✗[/] {harness_id} uninstall did not finish: {escape(listed)}"
            )
    if not problems:
        return [], False
    summary: dict[str, object] = {
        "harness": harness_id,
        "outcome": "error",
        "operation": "uninstall",
        "path": str(output_path),
        "message": "; ".join(problems),
    }
    detail = dict(_one_named_link(run, blocked))
    _note_no_record(
        harness_id,
        run,
        summary,
        detail,
        fmt=fmt,
        con=con,
        no_color=no_color,
        project=project,
    )
    if detail:
        summary["detail"] = detail
    removed = any(result.outcome == "updated" for result in run.results)
    # Each of these stays until the operator acts, so a retry that removes
    # nothing more is graded as the first run was.
    waiting = _waiting(run, blocked, earlier)
    return [summary, *_step_rows(harness_id, run)], waiting or removed


def _waiting(run: MaterializationRun, blocked: Counter[str], earlier: int) -> bool:
    """Return True when *run* kept paths that stay until the operator acts.

    A link that keeps installed paths in place, paths no record shows are
    Apothem's, a file with two different marked blocks, or a file with marker
    pairs Apothem cannot place: each makes the uninstall partial, also when it
    removed nothing.
    """
    return (
        bool(blocked)
        or bool(earlier)
        or bool(_another_block_paths(run))
        or bool(_kept_paths(run, UNCLEAR_BLOCK))
    )


def _note_no_record(
    harness_id: str,
    run: MaterializationRun,
    row: dict[str, object],
    detail: dict[str, str],
    *,
    fmt: str,
    con: Console,
    no_color: bool,
    project: Path | None,
) -> None:
    """Add the ``Note:`` of an uninstall that kept paths no install record matched.

    The note (see :func:`_no_record_message`) ends the error *row*'s message,
    *detail* gets ``kept_reason`` ``no-record``, and the plain output prints
    the note after the failure lines: on *con*, or under ``--quiet`` on the
    error stream, with them. Nothing happens when no record was missing.
    """
    if not _no_record(run):
        return
    found = _no_record_message(run, harness_id, project=project)
    row["message"] = f"{row['message']}; {found}"
    detail[KEPT_REASON] = _NO_RECORD
    if fmt != "json":
        out = get_error_console(no_color=no_color) if con.quiet else con
        out.print(f"[yellow]Note:[/] {harness_id} - {escape(found)}.")


def _failed_adapter(
    harness_id: str,
    exc: Exception,
    output_path: Path,
    warnings: list[dict[str, object]],
    *,
    fmt: str,
    con: Console,
    no_color: bool,
    project: Path | None,
) -> tuple[list[dict[str, object]], bool]:
    """Report an uninstall that raised; return its rows and whether it is partial.

    When the error carries the run so far (a
    :class:`~apothem.harnesses._shared.install_driver.MaterializationError`
    with ``run``, as a stop in the shared pass or at a native-config step
    does), its warnings and failed steps are reported. An ``updated`` result in
    it makes the uninstall partial and its failure line say ``stopped after
    removing files``: a file removed, or a file Apothem's entries or block were
    taken out of (``openclaw.json`` after the native-config step, say), which
    counts as removing files here as it does for an uninstall that finished its
    steps. The warnings print where :func:`_report_run` prints them: on *con*,
    or with the failure on standard error under ``--quiet``. The failed steps,
    and what the run kept that leaves the uninstall unfinished, are reported as
    :func:`_report_run` reports them (see :func:`_problems`): a ``did not
    finish`` line for each link that keeps Apothem's files in place, then for
    each group of failed steps (with the files Apothem wrote that they could
    not remove, and the link a step refused at a link names), then for the
    paths no record shows are Apothem's, for the files that hold two different
    marked blocks and for those whose marker pairs Apothem cannot place
    (see :func:`_kept_lines`), each added to the end of the row's message
    too. The row's ``detail`` names the link when it is the only one the run
    names, one a step that failed before the stop names included (see
    :func:`_one_named_link`). Such a link that keeps Apothem's files in place,
    and such paths and files, make the uninstall partial, also when it removed
    nothing, as in :func:`_report_run` (see :func:`_waiting`). Paths kept
    because no install record matched get the ``Note:`` line and the row's
    ``kept_reason`` too, with the check of the ``--project`` folder for a
    project-scope harness (*project*; see :func:`_note_no_record`).
    """
    run = getattr(exc, "run", None)
    run = run if isinstance(run, MaterializationRun) else None
    removed = run is not None and any(
        result.outcome == "updated" for result in run.results
    )
    partial = removed
    problems: dict[str, list[str]] = {}
    named: dict[str, str] = {}
    if run is not None:
        run = _with_commands(run, harness_id, project)
        warnings.extend(
            {"harness": harness_id, **group}
            for group in _warning_groups(run)
            if not _is_blocked(group)
        )
        blocked = _blocked_by_link(run)
        earlier = _earlier_release_paths(run)
        said = _refused_step(exc, run)
        problems = _problems(
            harness_id, run, blocked, earlier, project=project, said=said
        )
        named = _one_named_link(run, blocked)
        partial = partial or _waiting(run, blocked, earlier)
    if fmt != "json":
        err = get_error_console(no_color=no_color)
        if run is not None:
            _print_warnings(harness_id, run, con, no_color=no_color, loud=True)
        # A file changed (Apothem's entries taken out) counts as removed.
        verb = "stopped after removing files" if removed else "failed"
        err.print(f"[red]✗[/] {harness_id} uninstall {verb}: {escape(error_text(exc))}")
        # Each failed step names the files Apothem wrote that it could not
        # remove, as in an uninstall that finished its steps (see _problems).
        for line, paths in problems.items():
            listed = kept_listing(line, paths, None)
            err.print(
                f"[red]✗[/] {harness_id} uninstall did not finish: {escape(listed)}"
            )
    row = _adapter_failure_result(harness_id, "uninstall", output_path, exc)
    row["message"] = "; ".join([str(row["message"]), *problems])
    detail = dict(named)
    if run is not None:
        _note_no_record(
            harness_id,
            run,
            row,
            detail,
            fmt=fmt,
            con=con,
            no_color=no_color,
            project=project,
        )
    if detail:
        row["detail"] = detail
    return [row, *_step_rows(harness_id, run)], partial


def _finished_row(
    harness_id: str, outcome: object, output_path: Path
) -> dict[str, object]:
    """Return the ``results`` row of an uninstall that finished.

    ``updated`` when it removed files; ``unchanged`` when everything it found
    stayed (each kept path is a warning), so a batch is not reported partial
    on the strength of a harness that removed nothing.
    """
    run = outcome if isinstance(outcome, MaterializationRun) else None
    removed = run is not None and any(
        result.outcome == "updated" for result in run.results
    )
    return {
        "harness": harness_id,
        "outcome": "updated" if removed else "unchanged",
        "operation": "uninstall",
        "path": str(output_path),
        "message": "managed files removed" if removed else "no files removed",
    }


#: The ``kept_reason`` of a path kept because no install record matched.
_NO_RECORD = "no-record"


def _no_record(run: MaterializationRun) -> bool:
    """Return True when the uninstall kept files because no install record matched."""
    return any(
        warning.detail.get(KEPT_REASON) == _NO_RECORD for warning in run.warnings
    )


def _no_record_message(
    run: MaterializationRun, harness_id: str, *, project: Path | None
) -> str:
    """Return the ``Note:`` of an uninstall that matched no install record.

    It names the shared home folders left as they were and what the run
    still removed; the grouped warning line and the failure line already
    count the paths kept. The next step (update, then uninstall again) is on
    the failure line, with the files to fix first when a warning names an
    Apothem marker the uninstall left (see :func:`_marker_fix`); for a
    project-scope harness (*project* is its ``--project`` folder) this adds
    the check that ``--project`` names the folder installed into, since an
    update in the wrong folder installs there, and repeats that those files
    come first.
    """
    message = "no install record matched"
    shared = existing_user_level_dirs(harness_id)
    if shared:
        folders = "the shared folder" if len(shared) == 1 else "the shared folders"
        was = _was(len(shared))
        message += f", and {folders} {', '.join(shared)} {was} left in your home"
    parts = _removed_parts(run)
    if parts:
        one = len(parts) == 1 and parts[0][1]
        names = " and ".join(part for part, _ in parts)
        message += f"; {names} {_was(1 if one else 2)} removed"
    if project is not None:
        # Quoted as every printed command quotes a folder; one the quotes
        # cannot carry is named as it is.
        quoted = shell_quoted(str(project))
        named = f"--project {quoted}" if quoted else f"the --project folder {project}"
        message += (
            f"; before you run apothem update, check that {named} is the "
            "folder you installed into"
        )
        marked = len(_marked_files(run))
        if marked:
            message += (
                f", and fix the {marked} file(s) whose warnings name an Apothem marker"
            )
    return message


def _removed_parts(run: MaterializationRun) -> list[tuple[str, bool]]:
    """Name what an uninstall that matched no install record still removed.

    Apothem-only files deleted whole, Apothem's lines taken out of a shared
    file, the data stores, and anything else, each with its count and
    whether it is one thing (``was removed``) or more (``were removed``).
    """
    removed = [result for result in run.results if result.outcome == "updated"]
    whole = sum(1 for r in removed if r.message == REMOVED_APOTHEM_ONLY_FILE)
    surgical = sum(1 for r in removed if r.operation == "surgical_uninstall")
    stores = sum(1 for r in removed if r.operation == "remove_data_home")
    other = len(removed) - surgical - stores
    homes = "its data folder" if stores == 1 else f"its {stores} data folders"
    lines = surgical - whole
    stored = f"the memory, contexts and learning stores in {homes} (backed up)"
    return [
        *([(_count(whole, "Apothem-only file"), whole == 1)] if whole else []),
        *(
            [(f"Apothem's own lines in {_count(lines, 'file')}", False)]
            if lines
            else []
        ),
        *([(stored, False)] if stores else []),
        *([(_count(other, "other path"), other == 1)] if other else []),
    ]


def _count(number: int, noun: str) -> str:
    """Return *number* and *noun*, with the noun plural unless *number* is 1."""
    return f"{number} {noun}" if number == 1 else f"{number} {noun}s"


def _was(number: int) -> str:
    """Return ``was`` for 1, else ``were``."""
    return "was" if number == 1 else "were"


def _settled(retention: list[dict[str, object]]) -> list[dict[str, object]]:
    """Return the retention notes as they stand after the uninstall ran.

    A note is built before the uninstall (from the ledger it then replaces),
    so a folder it says was removed may still be there, holding files Apothem
    did not write; that note is reworded to say so.
    """
    settled = []
    for advisory in retention:
        path = Path(str(advisory.get("path", "")))
        if advisory.get("role") == "released" and path.is_dir():
            advisory = {
                **advisory,
                "message": (
                    f"{advisory['path']} was kept: no other Apothem install uses "
                    "it, but it holds files Apothem did not write."
                ),
            }
        settled.append(advisory)
    return settled


def _print_removed(
    harness_id: str,
    retention: list[dict[str, object]],
    *,
    fmt: str,
    con: Console,
) -> None:
    """Print the success line and each retention note (plain output only)."""
    if fmt == "json":
        return
    con.print(f"[green]✓[/] Uninstalled [cyan]{harness_id}[/]")
    for advisory in retention:
        con.print(f"[yellow]Note:[/] {harness_id} - {escape(str(advisory['message']))}")


def _uninstall_impl(
    harness: str,
    yes: bool,
    fmt: str,
    quiet: bool,
    no_color: bool,
    project: str | None = None,
) -> None:
    """Shared body for ``uninstall`` and its continuous-form aliases."""
    con = get_console(no_color=no_color, quiet=quiet)
    try:
        project_root = _resolve_project_root(project)
        adapters = _pkg._select_and_load_adapters(
            harness, project_root, shared_profile=None, apply_excludes=False
        )
    except _CliUserError as exc:
        _emit_expected_error(
            command="uninstall",
            fmt=fmt,
            harness=harness,
            error=exc.to_dict(),
        )
        return

    # Destructive-confirmation gate: when no prompt is possible (JSON mode
    # would corrupt the single-document contract; a non-interactive run has
    # no terminal), refuse up front with a structured error instead of dying
    # mid-batch on a bare Abort. Resolved through the patchable ``_pkg`` seam
    # so the interactivity check is test-reachable.
    if not yes and (fmt == "json" or not _pkg._stdin_is_interactive()):
        _emit_expected_error(
            command="uninstall",
            fmt=fmt,
            harness=harness,
            error=_confirmation_required_error("uninstall").to_dict(),
        )
        return

    results: list[dict[str, object]] = []
    warnings: list[dict[str, object]] = []
    last_output_path: Path | None = None
    errored = False
    removed_any = False
    for harness_id, adapter in adapters:
        output_path = _adapter_resolve_output_path(adapter, project_root)
        last_output_path = output_path
        scoped = project_root if is_project_scope(adapter) else None
        # A bad adapter degrades to a per-harness error result rather than
        # aborting the batch (the confirm prompt's Abort still propagates).
        try:
            installed = bool(
                _invoke_with_project(adapter.is_installed, project=project_root)
            )
            if not installed:
                left = _remove_leftover_copy(
                    harness_id, project_root, warnings, yes=yes, fmt=fmt, con=con
                )
                if left is not None:
                    results.append(left)
                    removed_any |= left["outcome"] == "updated"
                    continue
                results.append(
                    {
                        "harness": harness_id,
                        "outcome": "skipped",
                        "operation": "uninstall",
                        "path": str(output_path),
                        "message": "not installed; no files removed",
                    }
                )
                if fmt != "json":
                    con.print(
                        f"[dim]{harness_id} is not installed; nothing to remove.[/]"
                    )
                continue
            unreadable = ledger_problem_row(
                harness_id,
                "uninstall",
                output_path,
                writing=True,
                fmt=fmt,
                no_color=no_color,
            )
            if unreadable is not None:
                errored = True
                results.append(unreadable)
                continue
            _refuse_or_confirm(harness_id, adapter, output_path, yes=yes)
            # What the uninstall keeps in the user home because another install
            # still uses it is read from the ledger before the install's own
            # record is replaced.
            retention = _retention_advisories(
                harness_id, adapter, project_root, output_path
            )
            outcome = _invoke_with_project(adapter.uninstall, project=project_root)
        except (click.Abort, home_write_guard.RealHomeWriteError):
            raise  # neither is a failed uninstall
        except Exception as exc:
            errored = True
            rows, partial = _failed_adapter(
                harness_id,
                exc,
                output_path,
                warnings,
                fmt=fmt,
                con=con,
                no_color=no_color,
                project=scoped,
            )
            results.extend(rows)
            removed_any |= partial
            continue
        failures, partial = _report_run(
            harness_id,
            outcome,
            output_path,
            warnings,
            fmt=fmt,
            con=con,
            no_color=no_color,
            project=scoped,
        )
        # A partial uninstall removed files, so a batch of one exits as partial.
        removed_any |= partial
        if failures:
            errored = True
            results.extend(failures)
            continue
        row = _finished_row(harness_id, outcome, output_path)
        removed_any |= row["outcome"] == "updated"
        results.append(row)
        retention = _settled(retention)
        warnings.extend(retention)
        _print_removed(harness_id, retention, fmt=fmt, con=con)

    exit_code = 0
    if errored:
        exit_code = _EXIT_PARTIAL if removed_any else _EXIT_EXPECTED
    if fmt == "json":
        status = _pkg._status_for_exit_code(exit_code)
        emit_json(
            _lifecycle_envelope(
                status=status,
                command="uninstall",
                action="uninstalled",
                harness=harness,
                profile_path=None,
                project_root=project_root,
                files_written=[],
                results=results,
                warnings=warnings,
                output_path=last_output_path if len(adapters) == 1 else None,
            )
        )
    if exit_code:
        sys.exit(exit_code)


@main.command(epilog=_EP_UNINSTALL)
@_harness_option
@click.option("--yes", is_flag=True, help="Skip confirmation prompt.")
@_project_option
@common_options
def uninstall(
    harness: str,
    yes: bool,
    project: str | None,
    quiet: bool,
    verbose: bool,
    output_format: str,
    no_color: bool,
    json_flag: bool,
) -> None:
    """Remove Apothem's configuration from a harness."""
    _uninstall_impl(
        harness,
        yes,
        resolve_format(output_format, json_flag),
        quiet,
        no_color,
        project=project,
    )


def _make_uninstalling_alias(name: str) -> click.Command:
    """Build the ``Uninstalling`` / ``uninstalling`` continuous-form alias."""

    @click.command(name=name, epilog=_EP_UNINSTALL, hidden=True)
    @_harness_option
    @click.option("--yes", is_flag=True, help="Skip confirmation prompt.")
    @_project_option
    @common_options
    def _alias(
        harness: str,
        yes: bool,
        project: str | None,
        quiet: bool,
        verbose: bool,
        output_format: str,
        no_color: bool,
        json_flag: bool,
    ) -> None:
        """Same as uninstall."""
        _uninstall_impl(
            harness,
            yes,
            resolve_format(output_format, json_flag),
            quiet,
            no_color,
            project=project,
        )

    return _alias


main.add_command(_make_uninstalling_alias("Uninstalling"))


main.add_command(_make_uninstalling_alias("uninstalling"))
