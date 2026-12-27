"""Add one setting to a tool's own user settings file, and take it out again.

The file belongs to the user and every project installed for the tool shares it,
so four rules hold (the settings are in :mod:`apothem.lib.user_settings`):

* A value the user set is never changed or recorded.
* A file that is not plain JSON (it has comments, say) is never rewritten; the
  run says which line to add.
* A small record beside the install ledger says that Apothem added the setting.
  Only then is it taken out, and only while it still holds Apothem's value.
* It goes once no project has the harness installed any more.

Nothing here fails an install or an uninstall: a problem is reported as a note.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Final

from apothem.lib.atomic_io import write_bytes_atomically
from apothem.lib.harness_materializer import split_bom
from apothem.lib.user_settings import USER_SETTINGS, UserSetting

from . import user_file
from .install_driver_backup import write_bytes_safely
from .install_driver_jsonmerge import in_own_newlines
from .install_driver_preview import prospective_result
from .install_driver_types import MaterializationResult
from .user_file import Results

_OPERATION: Final[str] = "user_setting"
_RECORD_NAME: Final[str] = "user-setting.json"


@dataclass(frozen=True)
class _Added:
    """The record that Apothem added a setting to a file."""

    #: The settings file.
    path: Path
    #: Whether Apothem made the file, which then goes once it is empty.
    created: bool
    #: An install made the file's folder, so it goes once it is empty.
    made_folder: bool


def _record_path(harness: str) -> Path:
    return user_file.record_path(harness, _RECORD_NAME)


def _read_record(harness: str) -> _Added | None:
    """Return the record for *harness*, or ``None`` without a readable one."""
    try:
        raw = json.loads(_record_path(harness).read_text(encoding="utf-8"))
        return _Added(
            Path(raw["path"]), raw["created"] is True, raw["made_folder"] is True
        )
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _write_record(harness: str, added: _Added) -> None:
    path = _record_path(harness)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps({**asdict(added), "path": str(added.path)}) + "\n"
    write_bytes_atomically(path, text.encode("utf-8"))


def _read_settings(path: Path) -> tuple[dict[str, object], str] | None:
    """Return the settings at *path* and their text, ``None`` when not plain JSON."""
    try:
        text = path.read_bytes().decode("utf-8")
        parsed = json.loads(split_bom(text)[1])
    except (OSError, ValueError):
        return None
    return (parsed, text) if isinstance(parsed, dict) else None


def _dump(settings: dict[str, object]) -> str:
    """Return *settings* as JSON text."""
    return json.dumps(settings, indent=2, ensure_ascii=False) + "\n"


def _by_hand(setting: UserSetting, path: Path) -> str:
    """Return how the user turns the credit off themselves."""
    line = f'"{setting.key}": {json.dumps(setting.value)}'
    return (
        f"{setting.tool} adds its own name to commits and pull requests. "
        f"To stop that, add {line} to {path}."
    )


def _write(harness: str, path: Path, text: str) -> MaterializationResult:
    """Write a settings file, with a backup and its own line endings."""
    return write_bytes_safely(
        path,
        in_own_newlines(path, text),
        install_root=path.parent,
        harness_name=harness,
        operation=_OPERATION,
        allowed_root=user_file.boundary(path),
    )


def add_user_setting(harness: str, *, dry_run: bool = False) -> Results:
    """Add *harness*'s setting where the user has not set it.

    Args:
        harness: The harness's package key.
        dry_run: Return what would happen without writing anything.

    Returns:
        The write's result, or a note when the file was left as it is; empty
        for a harness with no such setting and when the key is already set.
    """
    setting = USER_SETTINGS.get(harness)
    if setting is None:
        return ()
    if dry_run:
        return _add(harness, setting, dry_run=True)
    return user_file.guarded(
        _OPERATION,
        setting.file(),
        _record_path(harness),
        lambda: _add(harness, setting, dry_run=False),
    )


def _add(harness: str, setting: UserSetting, *, dry_run: bool) -> Results:
    """Add the setting to the user's file, unless the file has it.

    A file that cannot be changed safely stays as it is, with a note that says
    what to add by hand.
    """
    path = setting.file()
    exists = path.exists()
    if not exists and setting.needs_folder and not path.parent.is_dir():
        return user_file.note(_OPERATION, path, _by_hand(setting, path))
    read = _read_settings(path) if exists else ({}, "")
    if read is None:
        reason = f"{path} is not plain JSON, so Apothem left it as it is. "
        return user_file.note(_OPERATION, path, reason + _by_hand(setting, path))
    settings, before = read
    if setting.key in settings:
        return ()
    text = split_bom(before)[0] + _dump({**settings, setting.key: setting.value})
    if dry_run:
        return (
            prospective_result(
                path,
                before=before if exists else None,
                after=text,
                operation=_OPERATION,
            ),
        )
    # Recorded first: a stop between the two leaves a record of a setting that
    # is not there, which the removal passes over. The other order would leave
    # a setting nothing takes out.
    earlier = _read_record(harness)
    if earlier is None or earlier.path != path:
        earlier = _Added(path, created=False, made_folder=False)
    _write_record(
        harness,
        _Added(
            path,
            created=not exists or earlier.created,
            made_folder=earlier.made_folder
            or user_file.install_made(harness, path.parent),
        ),
    )
    result = _write(harness, path, text)
    if result.outcome == "error":
        return user_file.problem(
            _OPERATION, path, f"{result.message}. {_by_hand(setting, path)}"
        )
    return (result,)


def remove_user_setting(harness: str, *, gone: Path | None = None) -> Results:
    """Take out the setting an install added, once no project needs it.

    Call it after the uninstall or rollback was recorded in the ledger.

    Args:
        harness: The harness's package key.
        gone: A project where the harness was found not to be installed.

    Returns:
        The write's or removal's result; empty when there is nothing to do.
    """
    setting = USER_SETTINGS.get(harness)
    if setting is None or _read_record(harness) is None:
        return ()
    return user_file.guarded(
        _OPERATION,
        setting.file(),
        _record_path(harness),
        lambda: _remove(harness, setting, gone),
    )


def _remove(harness: str, setting: UserSetting, gone: Path | None) -> Results:
    """Take the setting out once no install of the harness needs it."""
    added = _read_record(harness)
    if added is None or user_file.still_installed(harness, gone=gone):
        return ()
    results = _take_out(harness, setting, added)
    if not any(result.outcome == "warning" for result in results):
        _record_path(harness).unlink(missing_ok=True)
    return results


def _take_out(harness: str, setting: UserSetting, added: _Added) -> Results:
    """Take the setting out of the file; a file Apothem made goes when empty."""
    path = added.path
    if not path.exists():
        return ()
    read = _read_settings(path)
    if read is None:
        return user_file.problem(
            _OPERATION,
            path,
            f'{path} is not plain JSON, so "{setting.key}" stays in it. '
            "Delete that line if you no longer want it.",
        )
    settings, before = read
    if settings.get(setting.key) is not setting.value:
        return ()
    del settings[setting.key]
    if settings or not added.created:
        result = _write(harness, path, split_bom(before)[0] + _dump(settings))
        if result.outcome == "error":
            return user_file.problem(_OPERATION, path, result.message)
        return (result,)
    # Apothem made the file and nothing else is in it.
    folders = [path.parent] if added.made_folder else []
    return user_file.delete_own_file(harness, _OPERATION, path, folders)


__all__ = ["add_user_setting", "remove_user_setting"]
