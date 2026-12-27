"""Give a tool that is installed per project a private copy of the instructions.

An instruction file inside a project may be committed, so it never holds the
user's standing instructions. Where the tool's vendor documents a personal
file, the install keeps a copy there, in Apothem's managed block
(:mod:`apothem.lib.harness_instruction_files` names the files):

* The user's own text in that file, outside the block, stays as it is, line ends
  included. A block that another tool's install wrote there stays too.
* No copy is written inside a project, where it might be committed.
* Every install and update brings the copy up to date, and takes it out once the
  user's file has no text for the tool.
* It goes once no project has the harness installed any more. A rollback of one
  project leaves it: it follows the user's file, not a project's history.
"""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Final

from apothem.lib.atomic_io import write_bytes_atomically
from apothem.lib.harness_instruction_files import InstructionFile, copies
from apothem.lib.harness_materializer import (
    APOTHEM_BLOCK_BEGIN,
    complete_managed_block,
    merge_managed_block,
    remove_managed_block,
    wrap_managed_block,
)
from apothem.lib.harness_registry import get_harness_entry
from apothem.lib.next_command import ANY_UPDATE, inline_command
from apothem.lib.private_folder import active_roots
from apothem.lib.profile import coerce_profile
from apothem.lib.user_instructions import (
    COPY_ORIGIN,
    InstructionsConfig,
    instruction_lines,
)

from . import user_file
from .install_driver_backup import write_bytes_safely
from .install_driver_blocks import markers_to_fix_at
from .install_driver_jsonmerge import in_own_newlines
from .install_driver_merge import apply_managed_block_anchor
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
        limit=entry.room(),
        measure=entry.measure(),
    )
    if not lines:
        return ""
    origin = (
        f"{COPY_ORIGIN}{config.source}. Edit that file, then run `apothem profile"
        " instructions` for the command that updates this copy; an edit between"
        " these markers is lost."
    )
    return "\n".join([f"{entry.front_matter}{origin}", "", *lines])


def _text_at(path: Path) -> str | None:
    """Return the text at *path*, or ``None`` when there is no file."""
    try:
        return path.read_bytes().decode("utf-8")
    except FileNotFoundError:
        return None


def _block_at(path: Path) -> str | None:
    """Return the whole block at *path* with LF line ends, or ``None``."""
    try:
        text = _text_at(path) or ""
    except (OSError, UnicodeDecodeError):
        return None
    return complete_managed_block(text.replace("\r\n", "\n"))


def _is_copy(block: str) -> bool:
    return block.removeprefix(APOTHEM_BLOCK_BEGIN).lstrip().startswith(COPY_ORIGIN)


def _still_there(copy: _Copy) -> bool:
    """Say whether *copy* is in its file; True also when its markers are unclear."""
    path = Path(copy.path)
    block = _block_at(path)
    return bool(markers_to_fix_at(path)) or (block is not None and _is_copy(block))


def _real(path: Path) -> Path:
    return Path(os.path.realpath(path))


def _no_place(
    harness: str, entry: InstructionFile, project: Path | None = None
) -> str | None:
    """Say why *harness* has no place for a private copy; ``None`` when it has one.

    A tool's environment variable can put its folder inside a project, where the
    copy might be committed.
    """
    misplaced = entry.misplaced()
    if misplaced is not None:
        return misplaced
    path = entry.file()
    for root in [*active_roots(harness), *([] if project is None else [project])]:
        if _real(path).is_relative_to(_real(root)):
            return f"{path} is inside the project {root}"
    return None


def _is_leftover(copy: _Copy | None, config: InstructionsConfig) -> bool:
    """Say whether *copy* holds text that *config* no longer has for the tool.

    Not so for the run of another profile that has no instructions: it says
    nothing about the file this copy follows.
    """
    return copy is not None and (
        config.file is None
        or bool(config.text)
        or copy.source == config.path
        or not Path(copy.source).exists()
    )


def sync_user_instructions(
    harness: str, profile: dict[str, Any], *, project: Path, dry_run: bool = False
) -> Results:
    """Bring *harness*'s private copy of the instructions up to date.

    Args:
        harness: The harness's package key.
        profile: The profile of this run, with the instructions' text.
        project: The project this run installs in.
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
    copy = _read_record(harness)
    body = _body(config, harness_id, tool, entry)
    path = entry.file()
    if not body:
        if not _is_leftover(copy, config):
            return ()
        return _withdraw(harness, copy, dry_run=dry_run)
    refused = _no_place(harness, entry, project)
    if refused is not None:
        return _withdraw(harness, copy, dry_run=dry_run) + user_file.note(
            _OPERATION,
            path,
            f"{tool} gets no copy of your standing instructions: {refused}. Its"
            " project file says where they are.",
        )
    if not entry.takes_copy():
        command = inline_command("update", harness=harness_id, project=project)
        moved = copy is not None and Path(copy.path) != path
        gone = _withdraw(harness, copy, dry_run=dry_run) if moved else ()
        return gone + user_file.note(
            _OPERATION,
            path,
            f"{tool} has no folder at {entry.tool_folder()} yet, so it gets no copy"
            " of your standing instructions; its project file says where they are."
            f" Once {tool} is set up, run {command}.",
        )
    if dry_run:
        results = _preview(harness, path, body)
    else:
        results = _guarded(
            harness, path, lambda: _put(harness, entry, body, config.path)
        )
    if not results or results[-1].outcome in {"unchanged", "warning", "error"}:
        return results
    said = f"{tool} reads your standing instructions from a private copy at {path}."
    return results + user_file.note(_OPERATION, path, said)


def planned_copy(
    harness: str, profile: dict[str, Any], project: Path | None
) -> Path | None:
    """Return the personal file an install in *project* would write, for a preview.

    Args:
        harness: The harness's package key.
        profile: The profile of this run, with the instructions' text.
        project: The project this run installs in.

    Returns:
        The file; ``None`` when no copy would be written.
    """
    found = _entry(harness)
    if found is None:
        return None
    harness_id, tool, entry = found
    if not _body(_config(harness_id, profile), harness_id, tool, entry):
        return None
    if not entry.takes_copy() or _no_place(harness, entry, project) is not None:
        return None
    block = _block_at(entry.file())
    return entry.file() if block is None or _is_copy(block) else None


def _withdraw(harness: str, copy: _Copy | None, *, dry_run: bool) -> Results:
    """Take *copy* out, or say that a run would."""
    if copy is None:
        return ()
    path = Path(copy.path)
    if dry_run:
        said = f"The copy of your standing instructions at {path} would go."
        return user_file.note(_OPERATION, path, said)
    return _guarded(harness, path, lambda: _drop(harness))


def _guarded(harness: str, path: Path, step: Callable[[], Results]) -> Results:
    try:
        return user_file.guarded(_OPERATION, path, _record_path(harness), step)
    except UnicodeDecodeError:
        return user_file.left_alone(_OPERATION, path, "it is not UTF-8 text")


def _preview(harness: str, path: Path, body: str) -> Results:
    """Say what a run would do with the copy; a problem is a note, as in a run."""
    if markers_to_fix_at(path):
        return _unclear(path)
    block = _block_at(path)
    if block is not None and not _is_copy(block):
        return ()
    result = apply_managed_block_anchor(
        path,
        body,
        install_root=path.parent,
        harness_name=harness,
        allowed_root=user_file.boundary(path),
        dry_run=True,
    )
    if result.outcome == "error":
        return user_file.left_alone(_OPERATION, path, result.message)
    return (result,)


def _write(harness: str, path: Path, text: str) -> Results:
    result = write_bytes_safely(
        path,
        in_own_newlines(path, text),
        install_root=path.parent,
        harness_name=harness,
        operation=_OPERATION,
        allowed_root=user_file.boundary(path),
    )
    if result.outcome == "error":
        return user_file.left_alone(_OPERATION, path, result.message)
    return (result,)


def _holds(path: Path, entry: InstructionFile, body: str) -> bool:
    """Return True when the block at *path* is *body* and nothing more."""
    wanted = wrap_managed_block(body.removeprefix(entry.front_matter))
    return _block_at(path) == wanted.strip() and not markers_to_fix_at(path)


def _put(harness: str, entry: InstructionFile, body: str, source: str) -> Results:
    path = entry.file()
    earlier = _read_record(harness)
    moved: Results = ()
    if earlier is not None and Path(earlier.path) != path:
        # The tool's folder moved (its environment variable changed).
        moved = _drop(harness)
        if _read_record(harness) is not None:
            return moved  # still there: the record of it must not be lost
        earlier = None
    if markers_to_fix_at(path):
        return moved + _unclear(path)
    block = _block_at(path)
    if block is not None and not _is_copy(block):
        # The record stays: a rollback of that install can bring the copy back.
        return moved + user_file.note(
            _OPERATION,
            path,
            f"{path} holds the block of another tool's Apothem install, which"
            " carries your standing instructions, so it was left as it was.",
        )
    before = _text_at(path) or ""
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
    merged = merge_managed_block(before.replace("\r\n", "\n"), body)
    return moved + _write(harness, path, merged)


def _unclear(path: Path) -> Results:
    return user_file.problem(
        _OPERATION,
        path,
        f"{path} holds Apothem marker lines whose place is unclear, so it was left"
        " as it was. Delete those lines and any old copy of your instructions"
        f" between them, then run {ANY_UPDATE}.",
    )


def leftover_copy(harness: str) -> Path | None:
    """Return the copy that is still in its file, whoever has *harness* installed.

    Args:
        harness: The harness's package key.

    Returns:
        The file, or ``None``.
    """
    copy = _read_record(harness)
    return Path(copy.path) if copy is not None and _still_there(copy) else None


def remove_user_instructions(harness: str, *, gone: Path | None = None) -> Results:
    """Take out the copy once no project has *harness* installed any more.

    Call it after the uninstall or rollback was recorded in the ledger.

    Args:
        harness: The harness's package key.
        gone: A project where the harness was found not to be installed.

    Returns:
        The write's or removal's result; empty when there is nothing to do.
    """
    copy = _read_record(harness)
    if copy is None:
        return ()
    return _guarded(
        harness,
        Path(copy.path),
        lambda: () if user_file.still_installed(harness, gone=gone) else _drop(harness),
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
    if markers_to_fix_at(path):
        return _unclear(path)
    block = _block_at(path)
    if block is None or not _is_copy(block):
        return ()
    found = _entry(harness)
    after = remove_managed_block(
        before.replace("\r\n", "\n"),
        # Front matter above the block is the user's in a file they share with it.
        own_head=found is not None and bool(found[2].front_matter),
    )
    if not after and copy.created:
        folders = [Path(folder) for folder in copy.folders]
        return user_file.delete_own_file(harness, _OPERATION, path, folders)
    return _write(harness, path, after)


def check_user_instructions(
    harness: str, profile: dict[str, Any]
) -> list[FidelityResult]:
    """Say whether *harness*'s copy holds the instructions of *profile*.

    Args:
        harness: The harness's package key.
        profile: The profile to compare with.

    Returns:
        One result; none for a harness that keeps no copy, or with no text for it.
    """
    found = _entry(harness)
    if found is None:
        return []
    harness_id, tool, entry = found
    config = _config(harness_id, profile)
    copy = _read_record(harness)
    body = _body(config, harness_id, tool, entry)
    path = entry.file()
    if not body or _no_place(harness, entry) is not None:
        stale = body or _is_leftover(copy, config)
        if copy is not None and stale and _still_there(copy):
            return [FidelityResult(copy.path, "drifted")]
        return []
    if not entry.takes_copy():
        # The tool's folder moved to one that is not there yet.
        earlier = copy is not None and Path(copy.path) != path and _still_there(copy)
        return [FidelityResult(copy.path, "drifted")] if copy and earlier else []
    block = _block_at(path)
    if markers_to_fix_at(path):
        return [FidelityResult(str(path), "drifted")]
    if block is None:
        return [FidelityResult(str(path), "missing")]
    if not _is_copy(block):
        return []  # the other tool's own check covers it
    holds = _holds(path, entry, body)
    return [FidelityResult(str(path), "faithful" if holds else "drifted")]


__all__ = [
    "check_user_instructions",
    "leftover_copy",
    "planned_copy",
    "remove_user_instructions",
    "sync_user_instructions",
]
