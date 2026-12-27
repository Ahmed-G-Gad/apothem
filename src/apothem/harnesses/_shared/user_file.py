"""What the steps that write one of the user's own tool files share.

Such a file sits in the home, belongs to the user, and serves every project the
tool is installed in. A step records what it added in a small file beside the
install ledger, takes it out once no project has the harness installed any
more, and never fails an install: a problem is reported as a note
(:mod:`.user_setting`, :mod:`.user_instructions_copy`).
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from apothem.lib import home_write_guard, install_ledger
from apothem.lib.atomic_io import advisory_lock
from apothem.lib.error_text import error_text
from apothem.lib.private_folder import active_roots
from apothem.lib.propagation import user_home

from .install_driver_backup import backup_existing
from .install_driver_pathsafety import _normalized, _within_allowed_root
from .install_driver_shared import home_namespace
from .install_driver_treeops import remove_created_dirs
from .install_driver_types import ADVISORY, NOTICE, MaterializationResult, _result

Results = tuple[MaterializationResult, ...]


def record_path(harness: str, name: str) -> Path:
    """Return where the step's own record for *harness* is kept."""
    return install_ledger.STATE_ROOT / harness / name


def note(operation: str, path: Path, message: str) -> Results:
    """Return the result of a step that left *path* as it is, with a note."""
    return (_result("unchanged", operation, path, message, detail={NOTICE: message}),)


def problem(operation: str, path: Path, message: str) -> Results:
    """Return a problem as an advisory, so the run still succeeds."""
    return (_result("warning", operation, path, message, detail={ADVISORY: "1"}),)


def left_alone(operation: str, path: Path, reason: str) -> Results:
    """Return the advisory for a file that could not be written, with a next step.

    Args:
        operation: The name the result carries, such as ``user_instructions``.
        path: The file.
        reason: Why it was not written.

    Returns:
        One advisory, so the run still succeeds.
    """
    message = (
        f"{path} was left as it was: {reason.rstrip('.')}. Check that it is a plain"
        " text file in a folder you can write to, then run the command again."
    )
    return problem(operation, path, message)


def boundary(path: Path) -> Path:
    """Return the folder a write to *path* must stay in.

    Returns:
        The home when *path* is in it, else the file's own folder.
    """
    home = _normalized(user_home())
    return home if _within_allowed_root(_normalized(path), home) else path.parent


def guarded(
    operation: str, path: Path, record: Path, step: Callable[[], Results]
) -> Results:
    """Run *step* under the record's lock, reporting a system error as a note.

    Returns:
        The step's results, or one advisory that names the error.

    Raises:
        RealHomeWriteError: A test tried to write in the account's own home.
    """
    try:
        with (
            home_namespace(path.parent, None),
            advisory_lock(record.with_suffix(".lock")),
        ):
            return step()
    except home_write_guard.RealHomeWriteError:
        raise
    except OSError as exc:  # TimeoutError included
        return left_alone(operation, path, error_text(exc))


def install_made(harness: str, folder: Path) -> bool:
    """Say whether an install of *harness* made *folder*.

    Returns:
        True when the ledger lists the folder; False when it cannot be read.
    """
    try:
        records = install_ledger.read_records(harness)
    except install_ledger.LedgerError:
        return False
    made = {_normalized(Path(name)) for item in records for name in item.created_dirs}
    return _normalized(folder) in made


def still_installed(harness: str, *, gone: Path | None = None) -> bool:
    """Return True while a project that still exists has *harness* installed.

    Args:
        harness: The harness's package key.
        gone: A project where the harness was found not to be installed, whatever
            the ledger says.

    Returns:
        True also when the ledger cannot be read, so what was added stays.
    """
    try:
        install_ledger.read_records(harness)
    except (OSError, install_ledger.LedgerError):
        return True
    return any(
        gone is None or _normalized(root) != _normalized(gone)
        for root in active_roots(harness)
    )


def delete_own_file(
    harness: str, operation: str, path: Path, folders: list[Path]
) -> Results:
    """Delete *path*, which Apothem made and which holds nothing else.

    A backup is taken first. *folders* are the folders Apothem made for it,
    deepest first; each goes once it is empty.

    Returns:
        The removal's result, then one for each folder removed.
    """
    home_write_guard.refuse_real_home_write(path, operation="remove")
    backup = backup_existing(
        path,
        install_root=path.parent,
        harness_name=harness,
        allowed_root=boundary(path),
    )
    path.unlink()
    return (
        _result(
            "updated",
            operation,
            path,
            "removed the file Apothem made",
            backup_path=backup,
        ),
        # The uninstall or rollback left the folder, as the file was still in it.
        *remove_created_dirs(folders, allowed_root=boundary(path)),
    )


__all__ = [
    "Results",
    "boundary",
    "delete_own_file",
    "guarded",
    "install_made",
    "left_alone",
    "note",
    "problem",
    "record_path",
    "still_installed",
]
