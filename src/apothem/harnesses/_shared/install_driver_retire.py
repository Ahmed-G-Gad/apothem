"""Take out what the last install wrote and this one does not.

The install record lists every file and folder an install wrote, with the mode
of the manifest entry behind it. A path that a member of a source folder went to
(a skill, a command, an agent, a rule or a support file), and that no install
entry writes now, is left over: the member no longer ships, its name now belongs
to a feature of the harness (see
:func:`apothem.lib.harness_builtin_names.reserved_names`), or its folder moved.

An install or update removes such a path before it writes anything else, and an
uninstall removes it with the rest, both only as far as the record shows Apothem
wrote it (see :func:`~.install_driver_written.remove_written`): a file the user
added or changed stays, with a warning. A path the record does not list is never
looked at. A path in a folder in the home that other installs share stays while
another install's record lists it; the last install to let go of it removes it.
Each removal is backed up first, so a failed install puts it back. The new
install record does not list what this pass removed.
"""

from __future__ import annotations

import os
from collections.abc import Iterable
from dataclasses import replace
from pathlib import Path
from typing import Final

from apothem.lib import install_ledger
from apothem.lib.install_ledger import LedgerTarget
from apothem.lib.propagation import HarnessRules

from .install_driver_keys import path_key
from .install_driver_pathsafety import _allowed_write_root, _is_link, _root_for
from .install_driver_planvalidation import generated_targets_for_entry
from .install_driver_shared import UserLevelGate
from .install_driver_types import (
    _INSTALL_ENTRY_MODES,
    SINGLE_FILE_MODES,
    MaterializationResult,
    _path_text,
    member_name,
    names_left_out,
)
from .install_driver_written import kept_file_warnings, remove_written

#: The operation of a result for a path this module took out. The install record
#: leaves it out: what it names is no longer installed.
RETIRE_OPERATION: Final[str] = "retire_member"

#: Modes that write one file or folder per member of the source folder.
_MEMBER_MODES: Final[frozenset[str]] = (
    frozenset(_INSTALL_ENTRY_MODES) - SINGLE_FILE_MODES
)


def written_targets(
    rules: HarnessRules,
    *,
    harness_name: str,
    harness_root: Path | None,
    project_root: Path | None,
) -> set[str]:
    """Return the path of each member a harness's install entries write.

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


def left_over_targets(
    rules: HarnessRules,
    recorded: Iterable[LedgerTarget],
    *,
    harness_name: str,
    harness_root: Path | None,
    project_root: Path | None,
) -> list[Path]:
    """Return the member paths a record lists that no install entry writes now.

    A path the install writes under another spelling of the same folder (see
    :func:`~.install_driver_keys.path_key`) is not left over.

    Args:
        rules: The harness's part of the manifest.
        recorded: What the install record lists.
        harness_name: The adapter's folder name.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.

    Returns:
        The paths, in the order the record lists them.
    """
    memo: dict[str, str] = {}
    written = {
        path_key(path, memo)
        for path in written_targets(
            rules,
            harness_name=harness_name,
            harness_root=harness_root,
            project_root=project_root,
        )
    }
    return [
        Path(target.path)
        for target in recorded
        if target.mode in _MEMBER_MODES and path_key(target.path, memo) not in written
    ]


def retire_left_over(
    rules: HarnessRules,
    *,
    harness_name: str,
    harness_root: Path | None,
    project_root: Path | None,
) -> list[MaterializationResult]:
    """Remove, for an install, what the last one wrote and this one does not.

    Args:
        rules: The harness's part of the manifest.
        harness_name: The adapter's folder name.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.

    Returns:
        One result per such path, plus a warning for each folder in which it kept a
        file of the user's; empty when no install is in place or its record cannot be
        read.
    """
    root = _root_for(harness_root, project_root)
    try:
        active = install_ledger.active_install_records(harness_name, root=root)
    except (OSError, install_ledger.LedgerError):
        return []
    if not active:
        return []
    recorded = {target.path: target for target in active[-1].targets}
    gate = UserLevelGate.build(
        rules,
        harness_name=harness_name,
        root=root,
        harness_root=harness_root,
        project_root=project_root,
    )
    results: list[MaterializationResult] = []
    for target in left_over_targets(
        rules,
        recorded.values(),
        harness_name=harness_name,
        harness_root=harness_root,
        project_root=project_root,
    ):
        shared = gate.covers(target)
        result = gate.retained(target) if shared else None
        if result is None:
            with gate.scope_for(target):
                result = remove_written(
                    target,
                    recorded=recorded,
                    install_root=root,
                    harness_name=harness_name,
                    allowed_root=gate.boundary
                    if shared
                    else _allowed_write_root(harness_root, project_root),
                )
            remove_emptied_support_folders(target)
        if result is None:
            continue
        results += [
            replace(each, operation=RETIRE_OPERATION)
            for each in (result, *kept_file_warnings([result]))
        ]
    return results


#: The folder, below an install root, whose subfolders hold the support files
#: a harness has no native place for; see :func:`remove_emptied_support_folders`.
_SUPPORT_PARTS: Final[tuple[str, str]] = (".apothem", "support")


def remove_emptied_support_folders(target: Path) -> None:
    """Remove the empty folders that the removal of a support file left.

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


__all__ = [
    "RETIRE_OPERATION",
    "left_over_targets",
    "remove_emptied_support_folders",
    "retire_left_over",
    "written_targets",
]
