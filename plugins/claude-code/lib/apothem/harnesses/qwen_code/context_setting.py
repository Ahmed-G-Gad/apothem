"""Undo the ``context.fileName`` value an earlier Apothem install wrote over.

Qwen Code reads ``QWEN.md`` and ``AGENTS.md`` by default, and a
``context.fileName`` value replaces that list. Earlier releases set it to
``QWEN.md``. Where they added the key, the install record lists it and the
normal update or uninstall removes it. Where they replaced a value the user
had, the record does not list the key, so nothing removes it.

This module finds that second case from evidence only: the settings file still
carries a compaction hook those releases registered (so an earlier release was
the last to write it), and the newest backup that held another value was taken
by an install, right before it wrote ``QWEN.md``. The user's value then goes
back. With less evidence the value stays and the run says so.
"""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from typing import Final

from apothem.harnesses._shared.install_driver_backup import write_bytes_safely
from apothem.harnesses._shared.install_driver_jsonmerge import (
    in_own_newlines,
    is_apothem_hook,
)
from apothem.harnesses._shared.install_driver_pathsafety import _allowed_write_root
from apothem.harnesses._shared.install_driver_preview import prospective_result
from apothem.harnesses._shared.install_driver_prior import current_target
from apothem.harnesses._shared.install_driver_types import (
    NOTICE,
    MaterializationResult,
    _result,
)
from apothem.lib import install_ledger
from apothem.lib.harness_materializer import split_bom

_HARNESS_NAME: Final[str] = "qwen_code"

#: Where Qwen Code keeps the names of its context files.
CONTEXT_FILE_PATH: Final[tuple[str, str]] = ("context", "fileName")

#: The value earlier releases wrote there.
WRITTEN_FILE_NAME: Final[str] = "QWEN.md"

#: The hook events only those releases registered.
RETIRED_EVENTS: Final[tuple[str, ...]] = ("PreCompact", "PostCompact")

_OPERATION: Final[str] = "context_file_name"


def _strict_settings(path: Path) -> dict[str, object] | None:
    """Return the settings at *path*, or ``None`` when they are not plain JSON."""
    try:
        parsed = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None
    return parsed if isinstance(parsed, dict) else None


def _file_name(settings: dict[str, object]) -> object:
    """Return the ``context.fileName`` value in *settings*, ``None`` without one."""
    section = settings.get(CONTEXT_FILE_PATH[0])
    return section.get(CONTEXT_FILE_PATH[1]) if isinstance(section, dict) else None


def _has_retired_hook(settings: dict[str, object], root: Path) -> bool:
    """Return True when a compaction hook of Apothem's is still registered."""
    hooks = settings.get("hooks")
    if not isinstance(hooks, dict):
        return False
    for event in RETIRED_EVENTS:
        entries = hooks.get(event)
        for entry in entries if isinstance(entries, list) else []:
            handlers = entry.get("hooks") if isinstance(entry, dict) else None
            if isinstance(handlers, list) and any(
                is_apothem_hook(handler, harness_root=root) for handler in handlers
            ):
                return True
    return False


def _replaced_value(config_path: Path) -> object:
    """Return the user's value an install replaced, ``None`` without proof.

    Every backup of the settings file shows it right before one Apothem pass.
    Read from the newest back, the ones that already hold ``QWEN.md`` say
    nothing; the first that differs settles it. It counts only when an install
    took it, since an uninstall or a rollback wrote no value. A pass that changed
    the file with no backup left to read ends the search.
    """
    try:
        records = install_ledger.read_records(_HARNESS_NAME)
    except (OSError, install_ledger.LedgerError):
        return None
    wanted = str(config_path)
    for record in reversed(records):
        for target in record.targets:
            if target.path != wanted:
                continue
            if target.backup_ref is None:
                if target.outcome == "unchanged":
                    continue
                return None
            before = _strict_settings(Path(target.backup_ref))
            if before is None:
                return None
            value = _file_name(before)
            if value != WRITTEN_FILE_NAME:
                return value if record.kind == "install" else None
    return None


def _recorded_as_written(config_path: Path) -> bool:
    """Return True when the install record settles who wrote the value.

    It lists the key as Apothem's, or it predates ownership recording, and the
    update or uninstall that follows then removes the value.
    """
    target = current_target(_HARNESS_NAME, config_path.parent, config_path)
    if target is None:
        return False
    return target.owned is None or any(
        entry.kind == "key" and entry.path == CONTEXT_FILE_PATH
        for entry in target.owned
    )


def _is_file_name_value(value: object) -> bool:
    """Return True for a name, or a list of names, Qwen Code takes."""
    if isinstance(value, list):
        return bool(value) and all(isinstance(name, str) for name in value)
    return isinstance(value, str) and bool(value.strip())


def restore_replaced_file_name(
    config_path: Path, *, dry_run: bool = False
) -> tuple[MaterializationResult, ...]:
    """Put back a ``context.fileName`` value that an earlier install replaced.

    It runs before the update or uninstall that removes the retired hooks, so it
    acts once: afterwards a ``QWEN.md`` value is the user's own. A settings file
    with comments stays as it is.

    Args:
        config_path: Qwen Code's ``settings.json``.
        dry_run: True for a preview, which writes nothing.

    Returns:
        The write's result, or an ``unchanged`` one with a notice when the value stays
        because nothing shows who set it. Empty when there is nothing to do.
    """
    settings = _strict_settings(config_path)
    if (
        settings is None
        or _file_name(settings) != WRITTEN_FILE_NAME
        or not _has_retired_hook(settings, config_path.parent)
    ):
        return ()
    value = _replaced_value(config_path)
    dotted = ".".join(CONTEXT_FILE_PATH)
    if not _is_file_name_value(value):
        if _recorded_as_written(config_path):
            return ()
        message = (
            f'{dotted} is "{WRITTEN_FILE_NAME}" and nothing shows whether you or an '
            "earlier Apothem install set it, so it stays. While it is set, Qwen Code "
            "does not read a project's AGENTS.md; delete the key to get its default."
        )
        return (
            _result(
                "unchanged", _OPERATION, config_path, message, detail={NOTICE: message}
            ),
        )
    section = settings[CONTEXT_FILE_PATH[0]]
    if not isinstance(section, dict):  # pragma: no cover - _file_name read it
        return ()
    section[CONTEXT_FILE_PATH[1]] = value
    before = config_path.read_text(encoding="utf-8")
    text = json.dumps(settings, indent=2, ensure_ascii=False) + "\n"
    text = split_bom(before)[0] + text
    message = (
        f"{dotted} set back to {json.dumps(value, ensure_ascii=False)}, the value "
        "an earlier Apothem install had replaced."
    )
    if dry_run:
        result = prospective_result(
            config_path,
            before=before,
            after=text,
            operation=_OPERATION,
        )
    else:
        result = write_bytes_safely(
            config_path,
            in_own_newlines(config_path, text),
            install_root=config_path.parent,
            harness_name=_HARNESS_NAME,
            operation=_OPERATION,
            allowed_root=_allowed_write_root(config_path.parent, None),
        )
    if result.outcome != "updated":
        return (result,)
    return (replace(result, detail={**result.detail, NOTICE: message}),)
