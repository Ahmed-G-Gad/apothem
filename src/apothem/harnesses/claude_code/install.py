"""Install logic for the claude-code harness adapter.

Installs the Apothem convention surface — not the Python library
implementation — into the Claude Code harness target (the folder
``CLAUDE_CONFIG_DIR`` names, else ``~/.claude/``). The skills, commands (as skills), agents and output styles reach
Claude Code as the Apothem plugin, written into the install's data home and
registered as a local plugin marketplace (see
:mod:`apothem.harnesses.claude_code.plugin`), so they load as
``/apothem:<name>``, exactly as a plugin manager install loads them, and
never take a name Claude Code uses for its own command or skill. The rules
land in Claude Code's native ``rules/`` folder.
The hook dispatcher, conformity gate, and
their schema fixtures are materialized under the shared ``.apothem/`` working
directory's ``support/`` child at the harness root
(``.apothem/support/hooks/``, ``.apothem/support/conformity/``,
``.apothem/support/schemas/``)
so the settings.json hook entries invoke them by absolute script path
— no importable ``apothem`` package is required on the host. Each hook
entry's ``command`` carries a ``${PYTHON_BIN}`` placeholder the install
resolves to the absolute path of a real CPython >= 3.10 (per
``apothem.lib.python_resolver``) so no entry invokes a bare ``python``
that a host PATH could resolve to a Microsoft Store WindowsApps launcher
stub.

The shared profile is projected into the user-scope ``CLAUDE.md`` instruction
anchor as a sentinel-delimited Apothem managed block (identity / preferences /
rules / seriousness / opted-in behaviors); operator prose outside the sentinels
is preserved verbatim. Per the ratified transport map, Claude Code MCP is
registered via ``claude mcp add`` into ``~/.claude.json`` / project ``.mcp.json``
— not a file Apothem authors — so this adapter projects no MCP server entries and the
``settings.json`` permissions/hooks template is left unchanged. The one MCP surface
it does author is the per-agent tool grant: the profile's ``agent_mcp_servers`` key
names, per agent, the servers whose tools (``mcp__<server>__*``) that agent's
``tools`` list admits.

The adapter is user-scope: it propagates under the harness root resolved
as ``output_path.parent`` (see :mod:`apothem.lib.claude_config_dir`). Its propagation contract —
the install list, exclude globs, stale-sweep entries, and per-directory
filename filter — is declared in the canonical manifest at
``src/apothem/lib/propagation-manifest.yaml`` under the ``claude_code``
key and applied by the shared driver at
``apothem.harnesses._shared.install_driver``. Drift between the
propagation contract and the on-disk install is impossible by
construction: the manifest IS the contract.
"""

from __future__ import annotations

import contextlib
import json
import os
from dataclasses import replace
from pathlib import Path
from typing import Any

from apothem.harnesses._shared import install_driver, install_driver_homelink
from apothem.harnesses._shared.install_driver import (
    MaterializationResult,
    MaterializationRun,
)
from apothem.harnesses._shared.install_driver_blocks import (
    stray_begin_install_warnings,
)
from apothem.harnesses._shared.install_driver_digests import file_digest
from apothem.harnesses._shared.install_driver_layout import with_support_announcement
from apothem.harnesses._shared.install_driver_materialize import raise_on_error
from apothem.harnesses._shared.install_driver_reversal import (
    removing_new_dirs_on_error,
)
from apothem.harnesses._shared.install_driver_types import (
    ADVISORY,
    NOTICE,
    _result,
    resolve_source,
)
from apothem.harnesses.claude_code import plugin as claude_plugin
from apothem.lib import home_write_guard, install_ledger
from apothem.lib.agent_turns import (
    agent_turn_limits,
    profile_turn_limits,
    unknown_agent_problems,
)
from apothem.lib.claude_agent_mcp import agent_mcp_grants, grant_problems
from apothem.lib.claude_config_dir import (
    claude_config_dir,
    claude_config_dir_note,
    claude_config_dir_problem,
    claude_config_dir_source,
)
from apothem.lib.data_home import resolve_install_data_home
from apothem.lib.error_text import error_text
from apothem.lib.plugin_tree import PLUGIN_NAME
from apothem.lib.profile import coerce_profile
from apothem.lib.profile_projection import project
from apothem.lib.python_resolver import resolve_python_bin, windows_short_path

# Manifest harness key for this adapter.
_HARNESS_NAME: str = "claude_code"
# Public adapter id used to resolve per-harness profile overrides.
_HARNESS_ID: str = "claude-code"


def _statusline_interpreter(python: Path) -> Path:
    """Return the interpreter spelling the statusline's Windows command runs.

    That command writes its interpreter unquoted, so a path containing a space
    would split into two words. Such a path is replaced by its 8.3 short form,
    which has no space and runs under Git Bash, cmd and PowerShell alike. A path
    without a space is returned unchanged, and so is a spaced path that has no
    short form. The hook entries never use this value; they keep the full path.
    """
    if " " not in str(python):
        return python
    return windows_short_path(python)


#: The files earlier releases copied to ``<harness root>/statuslines/``, a
#: folder Claude Code does not read. The statusline now ships under the support
#: subtree (``.apothem/support/statuslines/``) with the other support files.
_LEGACY_STATUSLINE_FILES: tuple[str, ...] = (
    "render.py",
    "conformity.json",
    "statusline.md",
)
_RETIRE_OPERATION: str = "retire_statusline_copy"


def _same_path(left: str | Path, right: Path) -> bool:
    """Return True when *left* and *right* name one path (case-folded on Windows)."""
    return os.path.normcase(str(Path(left).absolute())) == os.path.normcase(
        str(right.absolute())
    )


def _recorded_statusline_digests(folder: Path) -> dict[str, set[str]]:
    """Return, per file name, every SHA-256 an install record lists in *folder*."""
    digests: dict[str, set[str]] = {}
    try:
        records = install_ledger.read_records(_HARNESS_NAME)
    except (OSError, install_ledger.LedgerError):
        return digests
    for record in records:
        if record.kind != "install":
            continue
        for target in record.targets:
            if target.files and _same_path(target.path, folder):
                for name, digest in target.files.items():
                    digests.setdefault(name, set()).add(digest)
            elif target.digest and _same_path(Path(target.path).parent, folder):
                digests.setdefault(Path(target.path).name, set()).add(target.digest)
    return digests


def _statusline_command(harness_root: Path) -> str:
    """Return the ``statusLine`` command of the user's settings, or ``""``."""
    try:
        settings = json.loads((harness_root / "settings.json").read_text("utf-8-sig"))
    except (OSError, ValueError):
        return ""
    status = settings.get("statusLine") if isinstance(settings, dict) else None
    command = status.get("command") if isinstance(status, dict) else None
    return command if isinstance(command, str) else ""


def _retire_legacy_statusline(harness_root: Path) -> list[MaterializationResult]:
    """Remove the statusline copies an earlier release wrote, when provably its own.

    A copy goes only while its SHA-256 matches one an install record lists for
    it, so a file the user changed or added stays. ``render.py`` also stays while
    the ``statusLine`` command in the user's ``settings.json`` still runs it;
    other settings files are not read, so removing it is reported with the new
    path. Each removed copy is backed up first. Each kept file is reported with what to do; the folder goes once it is
    empty.
    """
    folder = harness_root / "statuslines"
    if not folder.is_dir() or folder.is_symlink():
        return []
    recorded = _recorded_statusline_digests(folder)
    # The command may already run the new copy, whose path ends the same way.
    command = _statusline_command(harness_root).replace("\\", "/")
    wired = "statuslines/render.py" in command.replace(
        "support/statuslines/render.py", ""
    )
    results: list[MaterializationResult] = []
    for name in _LEGACY_STATUSLINE_FILES:
        path = folder / name
        if not path.is_file() or path.is_symlink():
            continue
        if name == "render.py" and wired:
            results.append(
                _result(
                    "warning",
                    _RETIRE_OPERATION,
                    path,
                    f"kept {path}: your statusLine command still runs it. Point "
                    "the command at .apothem/support/statuslines/render.py, the "
                    "copy updates now keep current, then delete this one.",
                )
            )
        elif file_digest(path) in recorded.get(name, set()):
            try:
                backup = install_driver.backup_existing(
                    path,
                    install_root=harness_root,
                    harness_name=_HARNESS_NAME,
                    allowed_root=harness_root.parent,
                )
            except home_write_guard.RealHomeWriteError:
                raise
            except OSError as exc:
                results.append(
                    _result(
                        "warning",
                        _RETIRE_OPERATION,
                        path,
                        f"kept {path}: it could not be backed up ({error_text(exc)}). The next "
                        "update tries again.",
                    )
                )
                continue
            removed = replace(
                install_driver._guarded_unlink(
                    path, allowed_root=harness_root, operation=_RETIRE_OPERATION
                ),
                backup_path=None if backup is None else str(backup),
            )
            results.append(removed)
            if name == "render.py" and removed.changed:
                # Only the user settings file is read: a project, local or
                # managed settings file that runs this copy is not seen.
                results.append(
                    _result(
                        "warning",
                        _RETIRE_OPERATION,
                        path,
                        f"removed {path}: only {harness_root / 'settings.json'} "
                        "was checked for a statusLine command that runs it. If a "
                        "project, local or managed settings file runs it, point "
                        "that command at .apothem/support/statuslines/render.py.",
                    )
                )
        else:
            results.append(
                _result(
                    "warning",
                    _RETIRE_OPERATION,
                    path,
                    f"kept {path}: it differs from the copy an earlier release "
                    "wrote. The statusline now ships under "
                    ".apothem/support/statuslines/; delete this file when you no "
                    "longer need it.",
                )
            )
    with contextlib.suppress(OSError):
        folder.rmdir()  # only once nothing is left in it
    return results


def _other_install_roots(harness_root: Path) -> list[Path]:
    """Return the other folders the ledger shows an active install in, oldest first."""
    try:
        records = install_ledger.read_records(_HARNESS_NAME)
        roots = [
            Path(root)
            for root in dict.fromkeys(record.root for record in records)
            if install_ledger.active_install_records(_HARNESS_NAME, root=root)
        ]
    except (OSError, install_ledger.LedgerError):
        return []
    others = []
    for root in roots:
        if _same_path(root, harness_root):
            continue
        try:
            if not root.is_dir() or root.samefile(harness_root):
                continue
        except OSError:
            pass  # harness_root does not exist yet on a dry run
        others.append(root)
    return others


def _folder_results(harness_root: Path) -> list[MaterializationResult]:
    """Return the line naming the install folder, and an advisory per other install.

    A warning comes first when a relative ``CLAUDE_CONFIG_DIR`` set the folder.
    Nothing when *harness_root* is not the resolved Claude Code folder (a
    caller named it).
    """
    if harness_root != claude_config_dir(Path.home()):
        return []
    message = f"Claude Code folder: {harness_root} ({claude_config_dir_source()})."
    results = [
        *install_driver_homelink.relative_root_warnings(
            harness_root,
            claude_config_dir_note(Path.home()),
            operation="claude_config_dir",
        ),
        _result(
            "unchanged",
            "claude_config_dir",
            harness_root,
            message,
            detail={NOTICE: message},
        ),
    ]
    for other in _other_install_roots(harness_root):
        results.append(
            _result(
                "warning",
                "claude_config_dir",
                other,
                f"Another Apothem install is in {other}. It stays as it is, and "
                f"this command does not change it. Claude Code uses it when "
                f"CLAUDE_CONFIG_DIR points there (unset means ~/.claude). To "
                f"remove it, run the uninstall with CLAUDE_CONFIG_DIR set that way.",
                detail={ADVISORY: "1"},
            )
        )
    return results


@install_driver.backup_session()
def install(
    output_path: Path, profile: dict[str, Any], *, dry_run: bool = False
) -> MaterializationRun:
    """Install the Apothem convention surface into the Claude Code harness.

    The harness root is derived as ``output_path.parent`` — the
    ``ClaudeCodeAdapter`` resolves this to the folder ``CLAUDE_CONFIG_DIR``
    names, else ``~/.claude/``. A folder spelled inside the home that a link
    leads out of it is refused before anything else (see
    :func:`~apothem.harnesses._shared.install_driver_homelink.refuse_link_leaving_home`).
    So is a ``CLAUDE_CONFIG_DIR`` that is the home folder itself, a folder above
    it or a whole drive. The hook interpreter is resolved next, before any tree is written: a resolution failure
    (:func:`resolve_python_bin` raising when no real CPython >= 3.10 is found)
    aborts the install with nothing on disk. The resolved path is substituted
    for the template's ``${PYTHON_BIN}`` token while settings.json is rendered,
    so the file is written once in its final form (a re-install and ``diff``
    then see no pending change). The manifest-driven convention surface
    (settings.json, rules/, support trees) is materialized, the shared
    *profile* is projected into the
    user-scope ``CLAUDE.md`` instruction anchor as a sentinel-delimited managed
    block (identity / preferences / rules / seriousness / opted-in behaviors),
    then the Apothem plugin is written and registered (see :mod:`.plugin`).
    Operator prose outside the sentinels is preserved verbatim. A ``CLAUDE.md``
    Apothem may not write (a link, a file that is not UTF-8 text) stops the
    install before anything is written, and a write of it that fails later
    undoes the files written before it and the folders it created. For each agent
    the profile's ``agent_mcp_servers`` key lists, the plugin's copy of the
    agent gains one ``mcp__<server>__*`` entry per named server in its explicit
    ``tools`` list, and each agent ``agents.max_turns`` lists gets that turn limit;
    with neither key every agent is written as its source. All operations
    are idempotent — re-running with the same profile yields byte-identical
    output and preserves unrelated operator-authored discovery entries.

    With ``dry_run=True`` nothing is written: the returned run previews every
    write, the ``CLAUDE.md`` anchor included. The run ends with a line naming
    the folder and what set it, and an advisory for each other folder that
    holds an Apothem install, which stays as it is.

    Returns:
        The run with every result, the folder notices last.

    Raises:
        MaterializationError: When a write is refused or fails.
    """
    harness_root = output_path.parent
    install_driver_homelink.refuse_link_leaving_home(
        _HARNESS_NAME, harness_root, operation="claude_config_dir", dry_run=dry_run
    )
    if harness_root == claude_config_dir(Path.home()):
        install_driver_homelink.refuse_wide_root(
            _HARNESS_NAME,
            harness_root,
            claude_config_dir_problem(Path.home()),
            operation="claude_config_dir",
            dry_run=dry_run,
        )
    # Resolve the hook interpreter before writing anything: a resolution failure
    # must abort with no half-written tree carrying literal ``${PYTHON_BIN}``.
    python_path = resolve_python_bin()
    python_bin = python_path.as_posix()
    # The statusline command gets its own token: the 8.3 short form when the
    # interpreter path has a space, so the unquoted command word still runs.
    statusline_python_bin = _statusline_interpreter(python_path).as_posix()
    for_harness = coerce_profile(profile).for_harness(_HARNESS_ID)
    # CLAUDE.md is the instruction file this install writes, so it also names
    # where the install placed the support files the corpus cites.
    body = with_support_announcement(
        project(for_harness, _HARNESS_ID, harness_root).managed_block_body,
        _HARNESS_NAME,
        harness_root,
    )
    data_home = resolve_install_data_home(harness_root, profile=profile).root
    plugin_folder = (
        claude_plugin.install_marketplace(harness_root, data_home) / PLUGIN_NAME
    )

    def claude_md(preview: bool) -> MaterializationResult:
        return install_driver.apply_managed_block_anchor(
            harness_root / "CLAUDE.md",
            body,
            install_root=harness_root,
            harness_name=_HARNESS_NAME,
            allowed_root=harness_root.parent,
            dry_run=preview,
        )

    def closing_writes() -> list[MaterializationResult]:
        written = claude_md(dry_run)
        return [written, *stray_begin_install_warnings([written], dry_run=dry_run)]

    raise_on_error(_HARNESS_NAME, [claude_md(True)], dry_run=dry_run)
    missing = install_driver.capture_missing_dirs(
        _HARNESS_NAME,
        harness_root=harness_root,
        profile=profile,
        extra=(harness_root / "CLAUDE.md", plugin_folder),
    )
    grants = for_harness.get("agent_mcp_servers")
    turns = profile_turn_limits(for_harness)
    with (
        install_driver.content_tokens(
            PYTHON_BIN=python_bin, STATUSLINE_PYTHON_BIN=statusline_python_bin
        ),
        agent_mcp_grants(grants),
        removing_new_dirs_on_error(
            () if dry_run else missing, harness_root=harness_root
        ),
    ):
        run = install_driver.run_install(
            _HARNESS_NAME,
            harness_root=harness_root,
            dry_run=dry_run,
            closing_writes=closing_writes,
        )
    # The skills, commands, agents and output styles reach Claude Code as the
    # Apothem plugin, registered as a local marketplace (see plugin.py), so
    # they carry the same /apothem:<name> names a plugin manager install
    # gives them. The settings entries it may write land after run_install
    # wrote settings.json, and the next run_install keeps them.
    with agent_turn_limits(turns):
        plugin_results = claude_plugin.install(
            harness_root, data_home, grants=grants, dry_run=dry_run
        )
    run = run.extend(plugin_results)
    # A grant or turn limit that cannot take effect (an unknown agent, or a grant
    # to an agent that already inherits every tool) is reported, never silently dropped.
    agents = resolve_source("agents")
    run = run.extend(
        [
            _result(
                "warning",
                "claude_agents",
                plugin_folder / "agents",
                message,
            )
            for message in (
                *grant_problems(agents, grants),
                *unknown_agent_problems(agents, turns),
            )
        ]
    )
    if dry_run:
        return run.extend(_folder_results(harness_root))
    # Before the record, which lists what this removes apart from what is
    # installed, so a rollback can put it back.
    run = run.extend(_retire_legacy_statusline(harness_root))
    # The record keeps the interpreter this pass wrote into hook commands.
    with install_driver.content_tokens(PYTHON_BIN=python_bin):
        finished = install_driver.finalize_install(
            run,
            root=harness_root,
            missing_before=missing,
        )
    return finished.extend(_folder_results(harness_root))


def plan(output_path: Path) -> list[dict[str, str]]:
    """Return the propagation plan for the configured harness without writing.

    Each entry carries ``source`` (resolved on-disk path), ``target``
    (resolved absolute path under ``output_path.parent``), and ``mode``
    (``write_text``, a tree mode, or a conversion mode). The plan is the manifest's
    install list materialized against the active harness root — the same
    sequence ``install`` would apply, in declaration order.
    """
    return install_driver.build_plan(_HARNESS_NAME, harness_root=output_path.parent)
