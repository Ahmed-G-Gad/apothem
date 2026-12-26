"""Give a tool that is installed per project a private copy of the instructions.

An instruction file inside a project may be committed, so it never holds the
user's standing instructions. Where the tool's vendor documents a personal
file, the install keeps a copy there, in Apothem's managed block
(:mod:`apothem.lib.harness_instruction_files` names the files):

* The user's own text in that file, outside the block, is never changed.
* Every install and update brings the copy up to date, and an update after the
  user deleted their instructions takes it out.
* It goes once no project has the harness installed any more. A rollback of one
  project leaves it: it follows the user's file, not a project's history.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Final

from apothem.lib.atomic_io import write_bytes_atomically
from apothem.lib.harness_instruction_files import InstructionFile, copies
from apothem.lib.harness_materializer import (
    defuse_sentinels,
    extract_managed_block,
    remove_managed_block,
)
from apothem.lib.harness_registry import get_harness_entry
from apothem.lib.profile import coerce_profile
from apothem.lib.user_instructions import InstructionsConfig, instruction_lines

from . import user_file
from .install_driver_backup import write_bytes_safely
from .install_driver_merge import apply_managed_block_anchor
from .install_driver_types import MaterializationResult
from .install_driver_verify import FidelityResult
from .user_file import Results

_OPERATION: Final[str] = "user_instructions"
_RECORD_NAME: Final[str] = "user-instructions.json"


@dataclass(frozen=True)
class _Copy:
    """The record of a copy: where it is, and what Apothem made for it."""

    path: str
    #: The user's file the text came from.
    source: str
    #: Apothem made the file, so it goes once nothing else is in it.
    created: bool
    #: The folders Apothem made for it, deepest first.
    folders: tuple[str, ...]


def _record_path(harness: str) -> Path:
    return user_file.record_path(harness, _RECORD_NAME)


def _read_record(harness: str) -> _Copy | None:
    """Return the record for *harness*, or ``None`` without a readable one."""
    try:
        raw = json.loads(_record_path(harness).read_text(encoding="utf-8"))
        return _Copy(
            str(raw["path"]),
            str(raw["source"]),
            raw["created"] is True,
            tuple(str(folder) for folder in raw["folders"]),
        )
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _write_record(harness: str, copy: _Copy) -> None:
    path = _record_path(harness)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_bytes_atomically(path, (json.dumps(asdict(copy)) + "\n").encode("utf-8"))


def _entry(harness: str) -> tuple[str, str, InstructionFile] | None:
    """Return the public id, the display name and the file of *harness*."""
    try:
        registered = get_harness_entry(harness)
    except KeyError:
        return None  # an adapter the registry does not list keeps no copy
    entry = copies().get(registered.public_id)
    if entry is None:
        return None
    return registered.public_id, registered.display_name, entry


def _config(harness_id: str, profile: dict[str, Any]) -> InstructionsConfig:
    return coerce_profile(coerce_profile(profile).for_harness(harness_id)).instructions


def _body(
    config: InstructionsConfig, harness_id: str, tool: str, entry: InstructionFile
) -> str:
    """Return the block's text with its front matter, or ``""`` for no copy."""
    lines = instruction_lines(
        config,
        harness_id,
        tool,
        level=1,
        limit=None if entry.limit is None else entry.limit - entry.reserve,
        unit=entry.unit,
    )
    if not lines:
        return ""
    origin = (
        f"Managed by Apothem from {config.source}. Edit that file, then run"
        " `apothem update`; an edit between these markers is lost."
    )
    return "\n".join([f"{entry.front_matter}{origin}", "", *lines])


def _text_at(path: Path) -> str | None:
    """Return the text at *path*, or ``None`` when there is no file."""
    try:
        return path.read_bytes().decode("utf-8")
    except FileNotFoundError:
        return None


def sync_user_instructions(
    harness: str, profile: dict[str, Any], *, dry_run: bool = False
) -> Results:
    """Bring *harness*'s private copy of the instructions up to date.

    Args:
        harness: The harness's package key.
        profile: The profile of this run, with the instructions' text.
        dry_run: Return what would happen without writing anything.

    Returns:
        The write's or removal's result, or a note when the copy was left as it
        was; empty for a harness with no such file and with nothing to do.
    """
    found = _entry(harness)
    if found is None:
        return ()
    harness_id, tool, entry = found
    config = _config(harness_id, profile)
    body = _body(config, harness_id, tool, entry)
    path = entry.file()
    if not body:
        copy = _read_record(harness)
        # Another profile's run says nothing about the file this copy follows.
        if copy is None or (config.file is not None and Path(copy.source).exists()):
            return ()
        return () if dry_run else _guarded(harness, path, lambda: _drop(harness))
    if not entry.takes_copy():
        return user_file.note(
            _OPERATION,
            path,
            f"{tool} has no folder at {entry.tool_folder()} yet, so it gets no copy"
            " of your standing instructions; its project file names your file."
            f" Once {tool} is set up, run apothem update --harness {harness_id}.",
        )
    if dry_run:
        results: Results = (_apply(harness, path, body, dry_run=True),)
    else:
        results = _guarded(
            harness, path, lambda: _put(harness, entry, body, config.path)
        )
    if results[-1].outcome in {"unchanged", "warning", "error"}:
        return results
    said = f"{tool} reads your standing instructions from a private copy at {path}."
    return results + user_file.note(_OPERATION, path, said)


def _guarded(harness: str, path: Path, step: Callable[[], Results]) -> Results:
    try:
        return user_file.guarded(_OPERATION, path, _record_path(harness), step)
    except UnicodeDecodeError:
        return user_file.problem(
            _OPERATION, path, f"{path} is not UTF-8 text, so it was left as it was."
        )


def _apply(
    harness: str, path: Path, body: str, *, dry_run: bool
) -> MaterializationResult:
    return apply_managed_block_anchor(
        path,
        body,
        install_root=path.parent,
        harness_name=harness,
        allowed_root=user_file.boundary(path),
        dry_run=dry_run,
    )


def _holds(path: Path, entry: InstructionFile, body: str) -> bool | None:
    """Return True when the block at *path* is *body*; ``None`` without a block."""
    try:
        block = extract_managed_block((_text_at(path) or "").replace("\r\n", "\n"))
    except (OSError, UnicodeDecodeError):
        return None
    if block is None:
        return None
    return defuse_sentinels(body.removeprefix(entry.front_matter)).strip() in block


def _put(harness: str, entry: InstructionFile, body: str, source: str) -> Results:
    path = entry.file()
    earlier = _read_record(harness)
    moved: Results = ()
    if earlier is not None and Path(earlier.path) != path:
        # The tool's folder moved (its environment variable changed).
        moved = _drop(harness)
        earlier = None
    boundary = user_file.boundary(path)
    made = tuple(
        str(folder)
        for folder in path.parents
        if folder != boundary
        and folder.is_relative_to(boundary)
        and (not folder.exists() or user_file.install_made(harness, folder))
    )
    # Recorded first: a stop between the two leaves a record of a copy that is
    # not there, which the removal passes over. The other order would leave a
    # copy nothing takes out.
    _write_record(
        harness,
        _Copy(
            str(path),
            source,
            created=not path.exists() or (earlier is not None and earlier.created),
            folders=tuple(
                dict.fromkeys([*made, *(earlier.folders if earlier else ())])
            ),
        ),
    )
    result = _apply(harness, path, body, dry_run=False)
    if result.outcome == "error":
        return moved + user_file.problem(_OPERATION, path, result.message)
    if not _holds(path, entry, body):
        return moved + user_file.problem(
            _OPERATION,
            path,
            f"{path} holds Apothem marker lines whose place is unclear, so it was"
            " left as it was. Delete those lines, then run apothem update.",
        )
    return (*moved, result)


def remove_user_instructions(harness: str) -> Results:
    """Take out the copy once no project has *harness* installed any more.

    Call it after the uninstall or rollback was recorded in the ledger.

    Args:
        harness: The harness's package key.

    Returns:
        The write's or removal's result; empty when there is nothing to do.
    """
    copy = _read_record(harness)
    if copy is None:
        return ()
    return _guarded(
        harness,
        Path(copy.path),
        lambda: () if user_file.still_installed(harness) else _drop(harness),
    )


def _drop(harness: str) -> Results:
    """Take the block out, then the record, unless a problem was reported."""
    copy = _read_record(harness)
    results = () if copy is None else _take_out(harness, copy)
    if not any(result.outcome == "warning" for result in results):
        _record_path(harness).unlink(missing_ok=True)
    return results


def _take_out(harness: str, copy: _Copy) -> Results:
    path = Path(copy.path)
    before = _text_at(path)
    if before is None:
        return ()
    after = remove_managed_block(before)
    if after == before:
        return ()
    if not after and copy.created:
        folders = [Path(folder) for folder in copy.folders]
        return user_file.delete_own_file(harness, _OPERATION, path, folders)
    result = write_bytes_safely(
        path,
        after.encode("utf-8"),
        install_root=path.parent,
        harness_name=harness,
        operation=_OPERATION,
        allowed_root=user_file.boundary(path),
    )
    if result.outcome == "error":
        return user_file.problem(_OPERATION, path, result.message)
    return (result,)


def check_user_instructions(
    harness: str, profile: dict[str, Any]
) -> list[FidelityResult]:
    """Say whether *harness*'s copy holds the instructions of *profile*.

    Args:
        harness: The harness's package key.
        profile: The profile to compare with.

    Returns:
        One result; none for a harness that keeps no copy, or with no text.
    """
    found = _entry(harness)
    if found is None:
        return []
    harness_id, tool, entry = found
    body = _body(_config(harness_id, profile), harness_id, tool, entry)
    if not body or not entry.takes_copy():
        return []
    path = entry.file()
    holds = _holds(path, entry, body)
    if holds is None:
        return [FidelityResult(str(path), "missing")]
    return [FidelityResult(str(path), "faithful" if holds else "drifted")]


__all__ = [
    "check_user_instructions",
    "remove_user_instructions",
    "sync_user_instructions",
]
