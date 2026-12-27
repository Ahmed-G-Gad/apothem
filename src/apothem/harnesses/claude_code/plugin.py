"""Register the Apothem plugin with Claude Code, as ``apothem install`` does it.

``apothem install --harness claude-code`` gives Claude Code the same skills,
commands and agents a plugin manager install gives it: it writes the Apothem
plugin into the install's data home and registers that folder as a local
plugin marketplace, so every skill loads as ``/apothem:<name>`` and every
agent as ``apothem:<agent>``. A plugin skill is namespaced, so it never takes
a name Claude Code uses for one of its own commands or skills
(https://code.claude.com/docs/en/skills, "Resolve skills that share a name").

The copy is the catalog only (see
:func:`apothem.lib.plugin_tree.assemble_plugin_tree` with
``with_engine=False``): no engine copy, no rules and no plugin hooks, because
the install's ``settings.json`` already registers the same hooks, with the
interpreter the install found, and its ``rules/`` folder is what Claude Code
loads. Each skill made from a command ends with the ``## Installed
Reference Paths`` note naming those folders, and each agent the profile's
``agent_mcp_servers`` key lists is written with its granted MCP tools, as the
skills and agents folders used to be.

How the folder is registered, per the Claude Code plugin documentation
(https://code.claude.com/docs/en/plugins/cli-reference.md and
https://code.claude.com/docs/en/plugins/loading.md, retrieved 2026-12-20):

* With the ``claude`` command on ``PATH`` (or named by
  :data:`CLI_ENV`): ``claude plugin marketplace add <folder> --scope user``,
  then ``claude plugin install apothem@apothem-local --scope user``. A
  marketplace added from a local path loads its relative-path plugins in
  place, so a later install that rewrites the folder needs no update step.
* Without it: the ``extraKnownMarketplaces`` entry (a ``directory`` source)
  and the ``enabledPlugins`` entry are written to the user ``settings.json``,
  and Claude Code loads the plugin the next time it starts.

An uninstall runs ``claude plugin uninstall`` and ``claude plugin marketplace
remove`` while Claude Code's own records hold the plugin and the marketplace
(with no ``claude`` command, it warns and names them), takes out both settings
entries while they still name this folder, and removes the folder. A rollback
that leaves no plugin turned on takes the same records out
(:func:`after_rollback`).
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any, Final, Literal

import apothem
from apothem.harnesses._shared.install_driver_backup import backup_existing
from apothem.harnesses._shared.install_driver_converters import (
    _installed_reference_note,
)
from apothem.harnesses._shared.install_driver_datahome import _data_home_for
from apothem.harnesses._shared.install_driver_jsonmerge import in_own_newlines
from apothem.harnesses._shared.install_driver_layout import REFERENCE_NOTE_HEADING
from apothem.harnesses._shared.install_driver_types import (
    NOTICE,
    MaterializationResult,
    _result,
)
from apothem.lib import home_write_guard
from apothem.lib.atomic_io import write_bytes_atomically
from apothem.lib.claude_agent_mcp import agent_mcp_grants, claude_agent_text
from apothem.lib.claude_config_dir import default_claude_dir
from apothem.lib.claude_skill_frontmatter import drop_apothem_keys
from apothem.lib.error_text import error_text
from apothem.lib.harness_materializer import split_bom
from apothem.lib.install_ledger import LedgerRecord
from apothem.lib.plugin_tree import (
    PLUGIN_AUTHOR,
    PLUGIN_DESCRIPTION,
    PLUGIN_NAME,
    assemble_plugin_tree,
)

#: The marketplace name the install registers. It differs from the GitHub
#: marketplace's ``apothem``, so both can be known to Claude Code at once.
MARKETPLACE_NAME: Final[str] = "apothem-local"

#: The plugin id Claude Code keys ``enabledPlugins`` on.
PLUGIN_KEY: Final[str] = f"{PLUGIN_NAME}@{MARKETPLACE_NAME}"

#: The operation every result of this module carries.
OPERATION: Final[str] = "claude_plugin"

#: Names the ``claude`` command the install runs. Unset: the one on ``PATH``.
#: Set to :data:`CLI_OFF` or to an empty value: run no command and write the
#: settings entries.
CLI_ENV: Final[str] = "APOTHEM_CLAUDE_CLI"

#: The :data:`CLI_ENV` value that turns the command off. It is not empty,
#: because Windows removes a variable set to an empty value, so an empty value
#: never reaches a process it starts, and the ``claude`` on ``PATH`` would run.
CLI_OFF: Final[str] = "none"

#: Names how many seconds one ``claude`` command may run before it is stopped.
CLI_TIMEOUT_ENV: Final[str] = "APOTHEM_CLAUDE_CLI_TIMEOUT"

#: The limit when :data:`CLI_TIMEOUT_ENV` is unset or not a whole number above 0.
DEFAULT_CLI_TIMEOUT_SECONDS: Final[int] = 120

#: The folder, under the data home, that holds the marketplace and its plugin.
#: It is a fixed child of the data home, like ``plans`` and ``memory``: the
#: data home itself is the setting (the profile's ``workspace.scope`` and
#: ``workspace.directory_name``). :func:`install_marketplace` says when its name
#: gets a suffix. Uninstall, verify and rollback find the folder again from the
#: install record (:func:`recorded_marketplace`).
_MARKETPLACE_RELATIVE: Final[Path] = Path("plugins") / "claude-code"

#: Names the folder Claude Code keeps its plugin records in, when set; else it
#: is ``plugins`` in the Claude Code folder
#: (https://code.claude.com/docs/en/plugins/loading.md, "Find plugins on disk",
#: retrieved 2026-12-20).
_RECORDS_ENV: Final[str] = "CLAUDE_CODE_PLUGIN_CACHE_DIR"

#: The line an install prints when it wrote the settings entries.
NEXT_START: Final[str] = (
    "Claude Code turns on the Apothem plugin (/apothem:<name>) the next time it starts."
)

#: The result ``detail`` key whose text an install prints as a note.
NOTICE_KEY: Final[str] = NOTICE

#: Documentation files in the commands folder, which are not commands.
_DOC_FILES: Final[frozenset[str]] = frozenset({"README.md", "AGENTS.md"})

Outcome = Literal["created", "updated", "unchanged"]
Runner = Callable[[list[str], dict[str, str]], tuple[int, str]]


def marketplace_root(data_home: Path) -> Path:
    """Return the folder registered as the marketplace, under *data_home*."""
    return data_home / _MARKETPLACE_RELATIVE


def plugin_root(data_home: Path) -> Path:
    """Return the plugin folder inside the marketplace under *data_home*."""
    return marketplace_root(data_home) / PLUGIN_NAME


def install_marketplace(harness_root: Path, data_home: Path) -> Path:
    """Return the marketplace folder that an install writes.

    The plugin's skills name the ``rules/`` folder of one Claude Code folder, so
    two installs never share a copy. A data home right in the home, which is the
    profile's ``user-home`` workspace scope, serves every Claude Code folder.
    There ``~/.claude`` uses :func:`marketplace_root`, and any other folder one
    next to it whose name ends in a digest of its path.

    Args:
        harness_root: The Claude Code folder.
        data_home: The data home of the install.

    Returns:
        The folder, which may not exist yet.
    """
    shared = marketplace_root(data_home)
    home = Path.home()
    if not _same_folder(data_home.parent, home) or _same_folder(
        harness_root, default_claude_dir(home)
    ):
        return shared
    key = os.path.normcase(os.path.normpath(harness_root.absolute()))
    digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:12]
    return shared.with_name(f"{shared.name}-{digest}")


def recorded_marketplace(harness_root: Path, record: LedgerRecord | None) -> Path:
    """Return the marketplace folder that a recorded install wrote.

    The folder the record lists is trusted only where an install could have put
    it: in a data home right in the Claude Code folder or in the home.
    Otherwise, and without a record, it is the one in the recorded data home.

    Args:
        harness_root: The Claude Code folder.
        record: The install record, or None.

    Returns:
        The folder, which may no longer exist.
    """
    for target in record.targets if record is not None else ():
        if target.mode != OPERATION:
            continue
        folder = Path(target.path)
        data_home = folder.parent.parent
        if any(
            _same_folder(data_home.parent, base) for base in (harness_root, Path.home())
        ) and _same_folder(folder, install_marketplace(harness_root, data_home)):
            return folder
    return install_marketplace(harness_root, _data_home_for(record, root=harness_root))


def package_root() -> Path:
    """Return the ``apothem`` package folder the catalog is read from."""
    return Path(apothem.__file__).resolve().parent


def find_claude_cli() -> str | None:
    """Return the ``claude`` command to run, or ``None`` to write settings instead.

    Returns:
        The value of :data:`CLI_ENV` when it names a command, else the path found on
        ``PATH``; ``None`` when the variable is blank or turns the command off, or
        nothing is found.
    """
    configured = os.environ.get(CLI_ENV)
    if configured is not None:
        command = configured.strip()
        return None if command.lower() in {"", CLI_OFF} else command
    return shutil.which("claude")


def cli_timeout_seconds() -> int:
    """Return how many seconds one ``claude`` command may run (see :data:`CLI_TIMEOUT_ENV`).

    Returns:
        The variable's value, or the default when it is not a whole number above zero.
    """
    try:
        seconds = int(os.environ.get(CLI_TIMEOUT_ENV, "").strip())
    except ValueError:
        return DEFAULT_CLI_TIMEOUT_SECONDS
    return seconds if seconds > 0 else DEFAULT_CLI_TIMEOUT_SECONDS


def _run(args: list[str], env: dict[str, str]) -> tuple[int, str]:
    """Run one ``claude`` command; return its exit status and its output."""
    try:
        done = subprocess.run(  # noqa: S603  # a fixed argument list, no shell
            args,
            env=env,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=cli_timeout_seconds(),
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return 1, error_text(exc)
    return done.returncode, (done.stdout + done.stderr).strip()


#: The command runner. A test replaces it to stand in for ``claude``.
run_cli: Runner = _run


def _same_folder(left: Path, right: Path) -> bool:
    """Return True when *left* and *right* name one folder."""

    def key(path: Path) -> str:
        return os.path.normcase(os.path.normpath(path.absolute()))

    return key(left) == key(right)


def _cli_env(harness_root: Path) -> dict[str, str]:
    """Return the environment a ``claude`` command runs with for *harness_root*.

    ``CLAUDE_CONFIG_DIR`` points the command at *harness_root* when that is
    not the default ``~/.claude``, so it registers the plugin where this
    install wrote ``settings.json``; for the default it is cleared.
    """
    env = dict(os.environ)
    if _same_folder(harness_root, default_claude_dir(Path.home())):
        env.pop("CLAUDE_CONFIG_DIR", None)
    else:
        env["CLAUDE_CONFIG_DIR"] = str(harness_root)
    return env


def _files(folder: Path) -> Iterator[Path]:
    """Yield every file under *folder*, in a fixed order."""
    for path in sorted(folder.rglob("*")):
        if path.is_file():
            yield path


def _tree_digest(folder: Path) -> str | None:
    """Return one SHA-256 over every file name and its bytes, or ``None``."""
    if not folder.is_dir():
        return None
    digest = hashlib.sha256()
    for path in _files(folder):
        digest.update(path.relative_to(folder).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def _marketplace_json() -> str:
    """Return the ``marketplace.json`` text the folder carries."""
    payload = {
        "name": MARKETPLACE_NAME,
        "owner": {"name": PLUGIN_AUTHOR["name"]},
        "plugins": [
            {
                "name": PLUGIN_NAME,
                "source": f"./{PLUGIN_NAME}",
                "description": PLUGIN_DESCRIPTION,
            }
        ],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def _add_reference_notes(source: Path, skills: Path, *, harness_root: Path) -> None:
    """Append the installed reference note to each command-derived skill.

    The plugin copy carries no rules, templates or schemas: they are the
    folders the install writes under *harness_root*. Each skill made from a
    command gets the ``## Installed Reference Paths`` note naming them, as the
    ``command_skills`` install mode gives it; a native skill keeps its text.
    """
    note = _installed_reference_note("claude_code", harness_root)
    for command in sorted((source / "commands").glob("*.md")):
        skill = skills / command.stem / "SKILL.md"
        if command.name in _DOC_FILES or not skill.is_file():
            continue
        if command.stem in _native_skill_names(source):
            continue
        text = skill.read_text(encoding="utf-8")
        if REFERENCE_NOTE_HEADING in text:
            continue
        skill.write_text(text.rstrip() + "\n" + note, encoding="utf-8", newline="\n")


def _native_skill_names(source: Path) -> frozenset[str]:
    return frozenset(
        path.parent.name for path in (source / "skills").glob("*/SKILL.md")
    )


def _build(staging: Path, *, grants: object, harness_root: Path) -> None:
    """Write the marketplace and its plugin into the empty folder *staging*."""
    source = package_root()
    plugin = staging / PLUGIN_NAME
    assemble_plugin_tree(source, plugin, with_engine=False)
    _add_reference_notes(source, plugin / "skills", harness_root=harness_root)
    with agent_mcp_grants(grants):
        for agent in sorted((plugin / "agents").glob("*.md")):
            rendered = claude_agent_text(source / "agents" / agent.name)
            text = drop_apothem_keys(rendered)
            agent.write_text(text, encoding="utf-8", newline="\n")
    meta = staging / ".claude-plugin"
    meta.mkdir(parents=True, exist_ok=True)
    (meta / "marketplace.json").write_text(
        _marketplace_json(), encoding="utf-8", newline="\n"
    )


def stage(
    marketplace: Path, *, grants: object, harness_root: Path, dry_run: bool = False
) -> tuple[Outcome, Path | None]:
    """Write the marketplace folder.

    The new folder is built next to the old one and swapped in only when it
    differs, so an install that changes nothing leaves the old one alone. The
    old one is backed up first, inside the folder a rollback restores into, the
    one above *harness_root*.

    The swap is two renames: the old folder moves to ``<name>.previous``, then
    the new one moves in, and only then is the old one removed. When the second
    rename fails, for example on a Windows file lock, the old folder moves back.
    When that fails too, the error goes on and ``<name>.previous`` stays: no
    copy is removed while the plugin folder is missing, and the next run moves
    it back before it builds anything.

    A leftover ``.staging`` folder, and a ``.previous`` one next to a plugin
    folder in place, are removed at the start and at the end of a run. A removal
    that fails leaves the plugin folder as it was, and the step that needs the
    name then fails.

    Args:
        marketplace: The marketplace folder.
        grants: The profile's ``agent_mcp_servers`` value.
        harness_root: The Claude Code folder.
        dry_run: True for a preview, which builds the folder in a temporary place and
            writes nothing else.

    Returns:
        ``(outcome, backup)``; the backup is None when no folder was replaced, and in a
        preview.

    Raises:
        OSError: When the new folder cannot be moved into place.
        RealHomeWriteError: When a test would write into the real home.
    """
    if dry_run:
        with tempfile.TemporaryDirectory(prefix="apothem-plugin-") as scratch:
            staging = Path(scratch) / "marketplace"
            staging.mkdir()
            _build(staging, grants=grants, harness_root=harness_root)
            before = _tree_digest(marketplace)
            if before == _tree_digest(staging):
                return "unchanged", None
            return ("created" if before is None else "updated"), None
    home_write_guard.refuse_real_home_write(
        marketplace, operation="write the Claude Code plugin", tree=True
    )
    staging = marketplace.with_name(marketplace.name + ".staging")
    previous = marketplace.with_name(marketplace.name + ".previous")
    if previous.exists() and not marketplace.exists():
        # An earlier run could not move the old folder back: do it now.
        previous.rename(marketplace)
    _discard_leftovers(marketplace, staging, previous)
    staging.mkdir(parents=True)
    try:
        _build(staging, grants=grants, harness_root=harness_root)
        before = _tree_digest(marketplace)
        if before == _tree_digest(staging):
            return "unchanged", None
        backup: Path | None = None
        if marketplace.exists():
            backup = _backup(marketplace, harness_root)
            marketplace.rename(previous)
        try:
            staging.rename(marketplace)
        except OSError:
            if previous.exists() and not marketplace.exists():
                previous.rename(marketplace)
            raise
        return ("created" if before is None else "updated"), backup
    finally:
        _discard_leftovers(marketplace, staging, previous)


def _discard_leftovers(marketplace: Path, staging: Path, previous: Path) -> None:
    """Remove the swap's side folders, keeping *previous* while it is needed.

    *staging* is always disposable. *previous* is removed only while
    *marketplace* exists; with the plugin folder missing it is the only copy
    left. A removal that fails is not an error here (the swap is already done
    or has not started), so the plugin folder is never touched by it.
    """
    if staging.exists():
        shutil.rmtree(staging, ignore_errors=True)
    if previous.exists() and marketplace.exists():
        shutil.rmtree(previous, ignore_errors=True)


def _backup(marketplace: Path, harness_root: Path) -> Path | None:
    """Back *marketplace* up before it is replaced or removed; return the copy.

    The copy is keyed against the folder above *harness_root*, the boundary
    rollback restores against, when the folder is inside it, and against the
    data home folder otherwise.
    """
    boundary = harness_root.parent
    if not marketplace.is_relative_to(boundary):
        boundary = marketplace.parent
    return backup_existing(
        marketplace,
        install_root=harness_root,
        harness_name="claude_code",
        allowed_root=boundary,
    )


def _read_settings(path: Path) -> dict[str, Any] | None:
    """Return the settings object at *path*; ``{}`` when absent, ``None`` when unreadable."""
    if not path.exists():
        return {}
    try:
        data = json.loads(split_bom(path.read_text(encoding="utf-8"))[1])
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _marketplace_entry(marketplace: Path) -> dict[str, Any]:
    """Return the ``extraKnownMarketplaces`` value for *marketplace*."""
    return {"source": {"source": "directory", "path": str(marketplace)}}


def _names_folder(value: object, marketplace: Path) -> bool:
    """Return True when an ``extraKnownMarketplaces`` value names *marketplace*."""
    if not isinstance(value, dict):
        return False
    source = value.get("source")
    if not isinstance(source, dict) or source.get("source") != "directory":
        return False
    path = source.get("path")
    return isinstance(path, str) and _same_folder(Path(path), marketplace)


def registered(settings: dict[str, Any], marketplace: Path) -> bool:
    """Tell whether settings enable the plugin from a marketplace folder.

    Args:
        settings: The content of Claude Code's ``settings.json``.
        marketplace: The marketplace folder.

    Returns:
        False also when either setting is missing or malformed.
    """
    enabled = settings.get("enabledPlugins")
    known = settings.get("extraKnownMarketplaces")
    return (
        isinstance(enabled, dict)
        and enabled.get(PLUGIN_KEY) is True
        and isinstance(known, dict)
        and _names_folder(known.get(MARKETPLACE_NAME), marketplace)
    )


def other_apothem_plugins(settings: dict[str, Any]) -> list[str]:
    """List the other enabled plugins named ``apothem``.

    Args:
        settings: The content of Claude Code's ``settings.json``.

    Returns:
        Their ids, sorted.
    """
    enabled = settings.get("enabledPlugins")
    if not isinstance(enabled, dict):
        return []
    return sorted(
        key
        for key, value in enabled.items()
        if value is True
        and isinstance(key, str)
        and key.split("@", 1)[0] == PLUGIN_NAME
        and key != PLUGIN_KEY
    )


def _write_settings(
    path: Path, settings: dict[str, Any], *, harness_root: Path
) -> Path | None:
    """Back up *path*, write *settings* there, and return the backup."""
    backup = backup_existing(
        path,
        install_root=harness_root,
        harness_name="claude_code",
        allowed_root=harness_root.parent,
    )
    bom = split_bom(path.read_text(encoding="utf-8"))[0] if path.exists() else ""
    text = bom + json.dumps(settings, indent=2, ensure_ascii=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    write_bytes_atomically(path, in_own_newlines(path, text))
    return backup


def _register_in_settings(
    settings_path: Path,
    settings: dict[str, Any],
    marketplace: Path,
    *,
    harness_root: Path,
    next_start: bool = True,
) -> MaterializationResult:
    """Write the two settings entries that enable the plugin from *marketplace*."""
    known = settings.get("extraKnownMarketplaces")
    known = dict(known) if isinstance(known, dict) else {}
    known[MARKETPLACE_NAME] = _marketplace_entry(marketplace)
    enabled = settings.get("enabledPlugins")
    enabled = dict(enabled) if isinstance(enabled, dict) else {}
    enabled[PLUGIN_KEY] = True
    updated = {**settings, "extraKnownMarketplaces": known, "enabledPlugins": enabled}
    backup = _write_settings(settings_path, updated, harness_root=harness_root)
    if not next_start:
        return _result(
            "created",
            OPERATION,
            settings_path,
            f"turned on {PLUGIN_KEY}",
            backup_path=backup,
            detail={"registration": "cli", "plugin": PLUGIN_KEY},
        )
    # A normal outcome: the CLI prints the notice as a note in plain output,
    # and a JSON caller finds it in the result, not among the warnings.
    return _result(
        "created",
        OPERATION,
        settings_path,
        NEXT_START,
        backup_path=backup,
        detail={
            "registration": "settings",
            "plugin": PLUGIN_KEY,
            NOTICE_KEY: NEXT_START,
        },
    )


def register(
    harness_root: Path, marketplace: Path, *, dry_run: bool = False
) -> list[MaterializationResult]:
    """Make a marketplace known to Claude Code and enable the plugin.

    Args:
        harness_root: The Claude Code folder.
        marketplace: The marketplace folder.
        dry_run: True for a preview, which writes nothing.

    Returns:
        One result per step or note; a single error when ``settings.json`` cannot be
        read.
    """
    settings_path = harness_root / "settings.json"
    settings = _read_settings(settings_path)
    results: list[MaterializationResult] = []
    if settings is None:
        return [
            _result(
                "error",
                OPERATION,
                settings_path,
                f"cannot read {settings_path} as a JSON object, so the Apothem "
                "plugin was not turned on. Fix the file, then run the install "
                "again.",
            )
        ]
    for other in other_apothem_plugins(settings):
        results.append(
            _result(
                "warning",
                OPERATION,
                settings_path,
                f"{other} is also turned on. Both copies load under the "
                "apothem: prefix, and its own hooks can run beside the "
                "settings.json hooks this install writes, so a hook can run "
                f"twice; turn one off with `claude plugin disable {other}` or "
                "`apothem uninstall --harness claude-code`.",
            )
        )
    if registered(settings, marketplace):
        results.append(
            _result(
                "unchanged",
                OPERATION,
                settings_path,
                f"{PLUGIN_KEY} is already turned on",
                detail={"plugin": PLUGIN_KEY},
            )
        )
        return results
    if dry_run:
        results.append(
            _result(
                "created",
                OPERATION,
                settings_path,
                f"would turn on {PLUGIN_KEY} from {marketplace}",
                detail={"plugin": PLUGIN_KEY},
            )
        )
        return results
    cli = find_claude_cli()
    if cli is not None:
        env = _cli_env(harness_root)
        steps = (
            [cli, "plugin", "marketplace", "add", str(marketplace), "--scope", "user"],
            [cli, "plugin", "install", PLUGIN_KEY, "--scope", "user"],
        )
        failure = ""
        for step in steps:
            status, output = run_cli(step, env)
            if status != 0:
                failure = f"`{' '.join(step[1:])}` exited {status}: {output}"
                break
        if not failure:
            after = _read_settings(settings_path) or {}
            if registered(after, marketplace):
                results.append(
                    _result(
                        "created",
                        OPERATION,
                        settings_path,
                        f"turned on {PLUGIN_KEY} with {cli}",
                        detail={"registration": "cli", "plugin": PLUGIN_KEY},
                    )
                )
            else:
                # The command recorded the plugin in its own files; the two
                # settings entries make the registration readable to verify.
                results.append(
                    _register_in_settings(
                        settings_path,
                        after,
                        marketplace,
                        harness_root=harness_root,
                        next_start=False,
                    )
                )
            return results
        results.append(
            _result(
                "warning",
                OPERATION,
                settings_path,
                f"{failure}. The settings entries were written instead.",
            )
        )
        # The command may have changed the file before it failed.
        settings = _read_settings(settings_path) or settings
    results.append(
        _register_in_settings(
            settings_path, settings, marketplace, harness_root=harness_root
        )
    )
    return results


def install(
    harness_root: Path, data_home: Path, *, grants: object, dry_run: bool = False
) -> list[MaterializationResult]:
    """Write the plugin and register it with Claude Code.

    Args:
        harness_root: The Claude Code folder.
        data_home: The data home, which holds the plugin.
        grants: The profile's ``agent_mcp_servers`` value.
        dry_run: True for a preview, which writes nothing.

    Returns:
        The result for the folder, then those of :func:`register`; the error alone when
        the folder cannot be written.
    """
    marketplace = install_marketplace(harness_root, data_home)
    try:
        outcome, backup = stage(
            marketplace, grants=grants, harness_root=harness_root, dry_run=dry_run
        )
    except OSError as exc:
        return [
            _result(
                "error",
                OPERATION,
                marketplace,
                f"could not write the Apothem plugin: {error_text(exc)}",
            )
        ]
    staged = _result(
        outcome,
        OPERATION,
        marketplace,
        f"Apothem plugin for Claude Code ({PLUGIN_KEY})",
        backup_path=backup,
        detail={"plugin": PLUGIN_KEY, "ownership_class": "apothem-owned"},
    )
    return [staged, *register(harness_root, marketplace, dry_run=dry_run)]


def _unregister_in_settings(
    harness_root: Path, marketplace: Path
) -> MaterializationResult | None:
    """Take the two settings entries out while they name *marketplace*."""
    settings_path = harness_root / "settings.json"
    settings = _read_settings(settings_path)
    if not settings:
        return None
    changed = False
    known = settings.get("extraKnownMarketplaces")
    if isinstance(known, dict) and _names_folder(
        known.get(MARKETPLACE_NAME), marketplace
    ):
        known = {k: v for k, v in known.items() if k != MARKETPLACE_NAME}
        if known:
            settings["extraKnownMarketplaces"] = known
        else:
            del settings["extraKnownMarketplaces"]
        changed = True
    enabled = settings.get("enabledPlugins")
    if isinstance(enabled, dict) and PLUGIN_KEY in enabled:
        enabled = {k: v for k, v in enabled.items() if k != PLUGIN_KEY}
        if enabled:
            settings["enabledPlugins"] = enabled
        else:
            del settings["enabledPlugins"]
        changed = True
    if not changed:
        return None
    backup = _write_settings(settings_path, settings, harness_root=harness_root)
    return _result(
        "updated",
        OPERATION,
        settings_path,
        f"turned off {PLUGIN_KEY}",
        backup_path=backup,
    )


def _ours(marketplace: Path) -> bool:
    """Return True when *marketplace* holds the marketplace this module writes."""
    try:
        data = json.loads(
            (marketplace / ".claude-plugin" / "marketplace.json").read_text("utf-8")
        )
    except (OSError, ValueError):
        return False
    return isinstance(data, dict) and data.get("name") == MARKETPLACE_NAME


def _records_root(harness_root: Path) -> Path:
    """Return the folder Claude Code keeps its plugin records in for *harness_root*."""
    configured = os.environ.get(_RECORDS_ENV, "").strip()
    if configured:
        return Path(configured).expanduser()
    return harness_root / "plugins"


def _record_names(path: Path, *, under: str | None = None) -> frozenset[str] | None:
    """Return the names a Claude Code record file lists; ``None`` when unsure.

    A missing file lists nothing. A file that cannot be read, or whose shape
    is not the documented one (an object, or an object under *under*), gives
    ``None``, so the caller runs the command rather than skip a record it
    could not read.
    """
    if not path.exists():
        return frozenset()
    try:
        data: object = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if under is not None:
        data = data.get(under) if isinstance(data, dict) else None
    if not isinstance(data, dict):
        return None
    return frozenset(key for key in data if isinstance(key, str))


def claude_records(harness_root: Path) -> tuple[bool, bool]:
    """Return whether Claude Code's own records hold the plugin and the marketplace.

    ``installed_plugins.json`` lists each install under ``plugins``, keyed by
    plugin id, and ``known_marketplaces.json`` each marketplace it has
    fetched, keyed by name (https://code.claude.com/docs/en/plugins/loading.md,
    "Check which stage a plugin reached", retrieved 2026-12-20). A record file
    that cannot be read counts as holding the entry.

    Args:
        harness_root: The Claude Code folder.

    Returns:
        ``(plugin, marketplace)``.
    """
    root = _records_root(harness_root)
    installed = _record_names(root / "installed_plugins.json", under="plugins")
    known = _record_names(root / "known_marketplaces.json")
    return (
        installed is None or PLUGIN_KEY in installed,
        known is None or MARKETPLACE_NAME in known,
    )


def _forget(harness_root: Path) -> list[MaterializationResult]:
    """Take the plugin and the marketplace out of Claude Code's own records.

    Each ``claude plugin`` command runs only while the record it changes holds
    the entry, so an install that wrote only the settings entries, and that
    Claude Code has not started since, gets no command and no warning. With a
    record left and no ``claude`` command to run, a warning names the command
    to run by hand.
    """
    plugin_known, marketplace_known = claude_records(harness_root)
    steps = [
        step
        for step, known in (
            (["plugin", "uninstall", PLUGIN_KEY, "--scope", "user"], plugin_known),
            (["plugin", "marketplace", "remove", MARKETPLACE_NAME], marketplace_known),
        )
        if known
    ]
    if not steps:
        return []
    settings_path = harness_root / "settings.json"
    cli = find_claude_cli()
    if cli is None:
        commands = " and ".join(f"`claude {' '.join(step)}`" for step in steps)
        return [
            _result(
                "warning",
                OPERATION,
                settings_path,
                f"Claude Code still lists {PLUGIN_KEY} in its plugin records; "
                f"run {commands} to take it out.",
            )
        ]
    results: list[MaterializationResult] = []
    env = _cli_env(harness_root)
    for step in steps:
        status, output = run_cli([cli, *step], env)
        if status != 0:
            results.append(
                _result(
                    "warning",
                    OPERATION,
                    settings_path,
                    f"`{' '.join(step)}` exited {status}: {output}",
                )
            )
    return results


def _remove_swap_leftovers(
    marketplace: Path, harness_root: Path
) -> list[MaterializationResult]:
    """Remove the side folders :func:`stage` can leave beside *marketplace*.

    A ``<name>.previous`` copy stays after an update whose swap could not be
    undone, and a ``<name>.staging`` folder after a removal that failed. Either
    one keeps the folder above *marketplace* from being empty, so uninstall
    removes them too. The ``.previous`` copy is removed only when it holds the
    marketplace this module writes, and it is backed up first, as the plugin
    folder is; the ``.staging`` folder is always disposable.
    """
    results: list[MaterializationResult] = []
    staging = marketplace.with_name(marketplace.name + ".staging")
    previous = marketplace.with_name(marketplace.name + ".previous")
    if staging.is_dir() and not staging.is_symlink():
        home_write_guard.refuse_real_home_write(staging, operation="remove", tree=True)
        shutil.rmtree(staging)
    if previous.is_dir() and not previous.is_symlink() and _ours(previous):
        home_write_guard.refuse_real_home_write(previous, operation="remove", tree=True)
        backup = _backup(previous, harness_root)
        shutil.rmtree(previous)
        results.append(
            _result(
                "updated",
                OPERATION,
                previous,
                "removed the copy of the Apothem plugin an earlier update left",
                backup_path=backup,
            )
        )
    return results


def uninstall(harness_root: Path, marketplace: Path) -> list[MaterializationResult]:
    """Turn the plugin off, forget its marketplace, and remove its folder.

    The copies that :func:`stage` can leave next to the folder go too (see
    :func:`_remove_swap_leftovers`), so the folder above it can be removed once
    it is empty.

    Args:
        harness_root: The Claude Code folder.
        marketplace: The marketplace folder.

    Returns:
        One result per change, with a warning when a folder that is not Apothem's stays.
    """
    results = _forget(harness_root)
    removed = _unregister_in_settings(harness_root, marketplace)
    if removed is not None:
        results.append(removed)
    leftovers = _remove_swap_leftovers(marketplace, harness_root)
    results.extend(leftovers)
    removed_folder = bool(leftovers)
    if marketplace.is_dir() and not marketplace.is_symlink():
        if _ours(marketplace):
            home_write_guard.refuse_real_home_write(
                marketplace, operation="remove", tree=True
            )
            # The backup lets the uninstall record show the folder went.
            backup = _backup(marketplace, harness_root)
            shutil.rmtree(marketplace)
            results.append(
                _result(
                    "updated",
                    OPERATION,
                    marketplace,
                    "removed the Apothem plugin",
                    backup_path=backup,
                )
            )
            removed_folder = True
        else:
            results.append(
                _result(
                    "warning",
                    OPERATION,
                    marketplace,
                    f"kept {marketplace}: it does not hold the {MARKETPLACE_NAME} "
                    "marketplace this install writes.",
                )
            )
    parent = marketplace.parent
    if removed_folder and parent.is_dir() and not any(parent.iterdir()):
        parent.rmdir()
    return results


def after_rollback(
    harness_root: Path, marketplace: Path
) -> list[MaterializationResult]:
    """Bring Claude Code's own plugin records in line after a rollback.

    A rollback puts ``settings.json`` and the plugin folder back from the
    install record. The records Claude Code keeps in its plugins folder are its
    own, and no install record holds them. When no plugin folder is left
    enabled, they are taken out with ``claude plugin`` (see :func:`_forget`).
    When the rollback restored an install with the plugin, nothing changes.

    Args:
        harness_root: The Claude Code folder.
        marketplace: The marketplace folder.

    Returns:
        What each ``claude`` command did; empty when no record was left to change.
    """
    settings = _read_settings(harness_root / "settings.json") or {}
    if _ours(marketplace) and registered(settings, marketplace):
        return []
    return _forget(harness_root)


def verify(harness_root: Path, marketplace: Path) -> bool:
    """Tell whether the plugin folder is in place and enabled.

    The user's settings must enable the plugin from this folder. Apothem writes
    that, and so does ``claude plugin marketplace add`` with ``claude plugin
    install``.

    Args:
        harness_root: The Claude Code folder.
        marketplace: The marketplace folder.

    Returns:
        False also when the settings cannot be read.
    """
    plugin = marketplace / PLUGIN_NAME / ".claude-plugin" / "plugin.json"
    if not plugin.is_file() or not _ours(marketplace):
        return False
    settings = _read_settings(harness_root / "settings.json")
    return settings is not None and registered(settings, marketplace)


__all__ = [
    "CLI_ENV",
    "CLI_OFF",
    "CLI_TIMEOUT_ENV",
    "DEFAULT_CLI_TIMEOUT_SECONDS",
    "MARKETPLACE_NAME",
    "NEXT_START",
    "NOTICE_KEY",
    "OPERATION",
    "PLUGIN_KEY",
    "after_rollback",
    "claude_records",
    "cli_timeout_seconds",
    "find_claude_cli",
    "install",
    "install_marketplace",
    "marketplace_root",
    "other_apothem_plugins",
    "package_root",
    "plugin_root",
    "recorded_marketplace",
    "register",
    "registered",
    "run_cli",
    "stage",
    "uninstall",
    "verify",
]
