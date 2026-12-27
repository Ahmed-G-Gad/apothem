"""Take out what an earlier install wrote at a path this release does not write.

Three kinds of path qualify.

- A command or skill an earlier release wrote under a name the harness uses
  for its own feature (``plan`` in Codex, for example). The current install
  leaves those names out (see
  :func:`apothem.lib.harness_builtin_names.reserved_names`), but a copy an
  earlier install wrote would still take the harness's name.
- Everything a manifest ``retired`` entry names: an install entry an earlier
  release applied and this one does not (the bare Claude Code skills, agents
  and output styles the Claude Code plugin now carries, for example).
- A member of an install source that an earlier release shipped and this one
  does not: a command, skill, agent or rule, or a support file. The members
  are listed once, per source folder, in ``lib/retired-names.yaml`` (see
  :func:`load_retired_names`), and each install or ``retired`` entry maps a
  member to the path it wrote the way it maps a member it ships now (see
  :func:`unshipped_targets`). A ``retired`` entry is walked too: its source
  folder holds only what ships now, so a member an earlier release wrote
  through it and that no longer ships is found only through this list. A
  member that stopped shipping in one source folder and still ships in
  another (``projectify``, once a command and a skill, now a command) may map
  to a path this release writes, where a harness takes commands as skill
  folders; that path is not one of these (see :func:`written_targets`).

Before it writes anything else, an install or update removes such a copy,
only as far as the latest install record at the same root shows Apothem wrote
it (see :func:`~.install_driver_written.remove_written`): a file the user
added or changed stays, with a warning, and a path the record does not list is
never looked at, so a file of the user's under the same name stays too. A
record with no checksums keeps the path, with a warning. A path in a folder in
the home that other installs share stays while another install's record still
lists it; the last install to let go of it removes it. Each removal is backed
up first, so a failed install puts it back. The new install record does not
list what this pass handled.

An uninstall walks every source member of the install and ``retired``
entries, the reserved names included, and the targets of the members this
release no longer ships (see :func:`~.install_driver_lifecycle.run_uninstall`);
in the folders in the home it walks what the record lists. Either way it
removes what the record shows Apothem wrote. A path an install entry writes
now is handled there once, through that entry.
"""

from __future__ import annotations

import os
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import replace
from functools import cache
from importlib.resources import as_file, files
from pathlib import Path
from types import MappingProxyType
from typing import Final

import yaml

from apothem.lib import install_ledger
from apothem.lib.harness_builtin_names import reserved_names
from apothem.lib.install_ledger import LedgerTarget
from apothem.lib.propagation import HarnessRules, InstallEntry, resolve_target

from .install_driver_agent_emitters import AGENT_EMITTERS
from .install_driver_apply import RULE_RENDERERS
from .install_driver_pathsafety import _is_link, _root_for
from .install_driver_planvalidation import generated_targets_for_entry
from .install_driver_shared import UserLevelGate, entry_scope, entry_write_root
from .install_driver_types import (
    MaterializationResult,
    _path_text,
    _result,
    names_left_out,
)
from .install_driver_written import _proof, kept_file_warnings, remove_written

#: The operation of a result for a name the harness uses for its own feature.
#: The install record leaves it out: what it names is no longer installed.
RETIRE_OPERATION: Final[str] = "retire_builtin_name"

#: The operation a removal a ``retired`` manifest entry asked for carries.
RETIRE_ENTRY_OPERATION: Final[str] = "retire_entry"

#: The operation of a result for a member this release no longer ships. The
#: install record leaves it out too.
RETIRE_UNSHIPPED_OPERATION: Final[str] = "retire_unshipped_name"

#: The data file, in ``apothem.lib``, that lists the members per source folder.
RETIRED_NAMES_FILENAME: Final[str] = "retired-names.yaml"

#: Modes that turn a source member into a file named ``<name><suffix>``: the
#: member's name is the file's stem. Every other mode keeps the member's name
#: whole (a skill folder, a command rendered as a skill folder).
_FILE_MODES: Final[frozenset[str]] = frozenset({"markdown_commands", "gemini_commands"})

#: Modes that copy each top-level member under its own name.
_COPY_MODES: Final[frozenset[str]] = frozenset({"merge_tree_entries", "native_skills"})

#: Why a path stays when the record that lists it holds no digests.
_NO_DIGESTS: Final[str] = (
    "an earlier release wrote it and this release does not write it there, "
    "but the install record holds no checksum that shows it is unchanged; "
    "remove it by hand if you no longer want it"
)


def member_name(entry: InstallEntry, target: Path) -> str:
    """Return the command or skill name *entry* wrote as *target*."""
    return target.stem if entry.mode in _FILE_MODES else target.name


def _parse_retired_names(text: str) -> Mapping[str, tuple[str, ...]]:
    """Parse the text of ``retired-names.yaml`` into source folder -> members.

    Raises:
        ValueError: When the file does not have the documented shape, or a
            member is not a plain name (empty, ``.``/``..``, or holding a
            path separator).
    """
    raw = yaml.safe_load(text)
    sources = raw.get("sources") if isinstance(raw, dict) else None
    if not isinstance(sources, dict):
        raise ValueError(f"{RETIRED_NAMES_FILENAME}: 'sources' must be a mapping")
    parsed: dict[str, tuple[str, ...]] = {}
    for folder, members in sources.items():
        if not isinstance(folder, str) or not folder or "/" in folder.strip("/"):
            raise ValueError(f"{RETIRED_NAMES_FILENAME}: bad source folder {folder!r}")
        if not isinstance(members, list):
            raise ValueError(
                f"{RETIRED_NAMES_FILENAME}: '{folder}' must list member names"
            )
        for member in members:
            if (
                not isinstance(member, str)
                or member in {"", ".", ".."}
                or "/" in member
                or "\\" in member
            ):
                raise ValueError(
                    f"{RETIRED_NAMES_FILENAME}: bad member {member!r} in '{folder}'"
                )
        if len(set(members)) != len(members):
            raise ValueError(
                f"{RETIRED_NAMES_FILENAME}: '{folder}' lists a member twice"
            )
        parsed[folder.strip("/")] = tuple(members)
    return MappingProxyType(parsed)


@cache
def load_retired_names() -> Mapping[str, tuple[str, ...]]:
    """Return the members each install source folder no longer ships.

    Returns:
        A read-only mapping. Keys are source folders as the manifest names them,
        without the trailing slash (``commands``); values are the member names as
        they were shipped (``fortress.md``, ``workflow``).

    Raises:
        FileNotFoundError: When the data file is missing from the package.
        ValueError: When the data file is malformed.
    """
    traversable = files("apothem.lib") / RETIRED_NAMES_FILENAME
    with as_file(traversable) as concrete:
        text = Path(concrete).read_text(encoding="utf-8")
    return _parse_retired_names(text)


def member_targets(entry: InstallEntry, folder: Path, member: str) -> list[Path]:
    """Return the paths an entry writes for one member of its source.

    The mapping is the one that install, preview and uninstall use for a member
    that ships (see
    :func:`~.install_driver_planvalidation.generated_targets_for_entry`). A
    ``replace_tree`` entry gives nothing: it replaces its whole folder, so a
    member that no longer ships goes with the old one.

    Args:
        entry: The manifest entry to apply.
        folder: The folder it writes into.
        member: The member's name in the source.

    Returns:
        The paths, first the one this release writes; empty when *entry* does not write
        such a member.
    """
    path = folder / member
    if entry.mode in _COPY_MODES:
        return [path]
    emitter = AGENT_EMITTERS.get(entry.mode)
    is_markdown = path.suffix == ".md"
    if emitter is not None:
        if not is_markdown:
            return []
        named = folder / emitter.target_name(path)
        # Codex wrote ``<name>.md`` before it wrote ``<name>.toml``.
        stale = [path] if emitter.remove_stale_markdown and named != path else []
        return [named, *stale]
    if not is_markdown:
        return []
    if entry.mode == "command_skills":
        return [folder / path.stem]
    if entry.mode == "gemini_commands":
        return [folder / f"{path.stem}.toml"]
    if entry.mode in {"markdown_commands", *RULE_RENDERERS}:
        return [path]
    return []


def unshipped_targets(
    entry: InstallEntry,
    *,
    harness_root: Path | None,
    project_root: Path | None,
) -> list[Path]:
    """Return the paths an entry wrote for members that no longer ship.

    *entry* is an install entry or a manifest ``retired`` entry: either maps
    a member the same way.

    Args:
        entry: An install entry or a ``retired`` one of the manifest; both map a member
            the same way.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.

    Returns:
        The paths, without repeats; empty when every member still ships.
    """
    members = load_retired_names().get(entry.source.rstrip("/"), ())
    if not members:
        return []
    folder = resolve_target(
        entry.target, harness_root=harness_root, project_root=project_root
    )
    targets: dict[str, Path] = {}
    for member in members:
        for target in member_targets(entry, folder, member):
            targets.setdefault(_path_text(target), target)
    return list(targets.values())


def written_targets(
    rules: HarnessRules,
    *,
    harness_name: str,
    harness_root: Path | None,
    project_root: Path | None,
) -> set[str]:
    """Return the path of each member a harness's install entries write now.

    A command or skill the install leaves out for the harness (see
    :func:`~.install_driver_types.names_left_out`) is not among them, and
    neither is the target of an entry that writes a single file.

    Args:
        rules: The harness's part of the manifest.
        harness_name: The adapter's folder name.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.

    Returns:
        The paths as text, as an install record spells them.
    """
    written: set[str] = set()
    for entry in rules.install:
        left_out = names_left_out(entry, rules, harness_name)
        written.update(
            _path_text(target)
            for target in generated_targets_for_entry(
                entry,
                harness_root=harness_root,
                project_root=project_root,
                exclude=rules.exclude,
            )
            if member_name(entry, target) not in left_out
        )
    return written


def remove_unshipped(
    entries: Iterable[InstallEntry],
    remove: Callable[[Path], MaterializationResult | None],
    recorded_paths: set[str] | None,
    handled: set[str],
    *,
    roots: tuple[Path | None, Path | None],
) -> list[MaterializationResult]:
    """Remove, for an uninstall, what was written for members that no longer ship.

    *remove* removes a path as far as the install record shows Apothem wrote
    it. Only a path *recorded_paths* lists is walked: one it does not list is
    the user's, and with no record (``None``) nothing is. A path in *handled*
    is skipped, and each path walked is added to it; the caller has put there
    every path the install entries write now. *roots* is the
    ``(harness_root, project_root)`` pair the targets resolve against.

    Args:
        entries: The manifest entries.
        remove: Removes a path as far as the install record shows that Apothem wrote it.
        recorded_paths: The paths the record lists. Only these are looked at, because
            any other is the user's. None, without a record, looks at none.
        handled: Paths to skip, which starts with every path the install entries write
            now. Each path looked at is added.
        roots: The harness folder and the project folder of the install.

    Returns:
        One result per path removed or kept; a path with nothing at it gives none.
    """
    harness_root, project_root = roots
    results: list[MaterializationResult] = []
    for entry in entries:
        for target in unshipped_targets(
            entry, harness_root=harness_root, project_root=project_root
        ):
            key = _path_text(target)
            if recorded_paths is None or key not in recorded_paths or key in handled:
                continue
            removal = remove(target)
            if removal is not None:
                results.append(removal)
            handled.add(key)
    return results


def _candidates(
    rules: HarnessRules,
    *,
    harness_name: str,
    harness_root: Path | None,
    project_root: Path | None,
) -> Iterator[tuple[InstallEntry, Path, str]]:
    """Yield each path this pass checks, with its entry and operation.

    The ``retired`` entries come first: each member that ships now, then each
    member that no longer ships. Then the install entries: each member under a
    name *harness_name* keeps for its own feature, then each member that no
    longer ships. A path the install writes now is not given for a member that
    no longer ships: the install is about to write it again.
    """
    written = written_targets(
        rules,
        harness_name=harness_name,
        harness_root=harness_root,
        project_root=project_root,
    )
    for entry in rules.retired:
        for target in generated_targets_for_entry(
            entry,
            harness_root=harness_root,
            project_root=project_root,
            exclude=rules.exclude,
        ):
            yield entry, target, RETIRE_ENTRY_OPERATION
        for target in unshipped_targets(
            entry, harness_root=harness_root, project_root=project_root
        ):
            if _path_text(target) not in written:
                yield entry, target, RETIRE_UNSHIPPED_OPERATION
    for entry in rules.install:
        names = reserved_names(harness_name, entry)
        if names:
            # Every member, README and AGENTS included: an earlier release may
            # have written any of them, and only what the record lists is
            # touched.
            for target in generated_targets_for_entry(
                entry,
                harness_root=harness_root,
                project_root=project_root,
                exclude=[],
            ):
                if member_name(entry, target) in names:
                    yield entry, target, RETIRE_OPERATION
        for target in unshipped_targets(
            entry, harness_root=harness_root, project_root=project_root
        ):
            if _path_text(target) not in written:
                yield entry, target, RETIRE_UNSHIPPED_OPERATION


def retire_earlier_names(
    rules: HarnessRules,
    *,
    harness_name: str,
    harness_root: Path | None,
    project_root: Path | None,
) -> list[MaterializationResult]:
    """Remove what the latest install wrote where this release writes nothing.

    These are the members of a ``retired`` entry, those of an install entry
    whose name the harness uses for its own feature, and those that no longer
    ship. A path the install entries write now stays.

    Args:
        rules: The harness's part of the manifest.
        harness_name: The adapter's folder name.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.

    Returns:
        One result per such path the latest install record lists, plus a warning for
        each folder in which it kept a file of the user's; empty when no install is in
        place or its record cannot be read.
    """
    root = _root_for(harness_root, project_root)
    try:
        active = install_ledger.active_install_records(harness_name, root=root)
    except (OSError, install_ledger.LedgerError):
        return []
    if not active:
        return []
    recorded = {target.path: target for target in active[-1].targets}
    pending = set(recorded)
    gate = UserLevelGate.build(
        rules,
        harness_name=harness_name,
        root=root,
        harness_root=harness_root,
        project_root=project_root,
    )
    results: list[MaterializationResult] = []
    for entry, target, operation in _candidates(
        rules,
        harness_name=harness_name,
        harness_root=harness_root,
        project_root=project_root,
    ):
        key = _path_text(target)
        if key not in pending:
            continue
        # The path is handled once, whichever entry names it.
        pending.discard(key)
        result = _retire_one(
            target,
            recorded,
            entry,
            gate,
            operation=operation,
            harness_name=harness_name,
            root=root,
            harness_root=harness_root,
            project_root=project_root,
        )
        if operation == RETIRE_ENTRY_OPERATION:
            remove_emptied_support_folders(target)
        if result is None:
            continue
        results.append(replace(result, operation=operation))
        results.extend(
            replace(warning, operation=operation)
            for warning in kept_file_warnings([result])
        )
    return results


#: The folder, below an install root, whose subfolders hold the support files
#: a harness has no native place for; see :func:`remove_emptied_support_folders`.
_SUPPORT_PARTS: Final[tuple[str, str]] = (".apothem", "support")


def remove_emptied_support_folders(target: Path) -> None:
    """Remove the empty folders that a retired entry's removal left.

    It walks up from the folder that held the removed path and removes each
    empty one. It stops at the first folder that holds anything, at a link, or
    at ``.apothem/support/`` itself, which stays.

    Args:
        target: The removed path. Nothing happens when it is still there or not below a
            ``.apothem/support/`` folder.
    """
    if os.path.lexists(target):
        return
    support = next(
        (
            folder
            for folder in target.parents
            if (folder.parent.name, folder.name) == _SUPPORT_PARTS
        ),
        None,
    )
    if support is None:
        return
    folder = target.parent
    while folder != support and support in folder.parents:
        if _is_link(folder) or not folder.is_dir():
            return
        try:
            # rmdir removes only an empty folder: one that holds a file stays.
            folder.rmdir()
        except OSError:
            return
        folder = folder.parent


def _retire_one(
    target: Path,
    recorded: Mapping[str, LedgerTarget],
    entry: InstallEntry,
    gate: UserLevelGate,
    *,
    operation: str,
    harness_name: str,
    root: Path,
    harness_root: Path | None,
    project_root: Path | None,
) -> MaterializationResult | None:
    """Remove *target* as far as *recorded* shows Apothem wrote it."""
    if entry.user_level:
        held = gate.retained(target)
        if held is not None:
            return held
    if _proof(recorded[_path_text(target)]) is None:
        if not target.exists():
            return None
        return _result(
            "warning", operation, target, f"{target} was kept: {_NO_DIGESTS}"
        )
    with entry_scope(entry, harness_root, project_root):
        return remove_written(
            target,
            recorded=recorded,
            install_root=root,
            harness_name=harness_name,
            allowed_root=entry_write_root(entry, harness_root, project_root),
        )


__all__ = [
    "RETIRED_NAMES_FILENAME",
    "RETIRE_ENTRY_OPERATION",
    "RETIRE_OPERATION",
    "RETIRE_UNSHIPPED_OPERATION",
    "load_retired_names",
    "member_name",
    "member_targets",
    "remove_emptied_support_folders",
    "remove_unshipped",
    "retire_earlier_names",
    "unshipped_targets",
    "written_targets",
]
