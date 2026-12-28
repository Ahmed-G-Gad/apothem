"""Stop a command early when a tool's install ledger cannot be used.

The ledger says what each install wrote. An install or update that cannot read
it, or add its record to it, would write files no later command could remove or
put back, so the commands that need the record check it before they change
anything. One that only looks (``diff``, ``verify``) needs to read it alone.
"""

from __future__ import annotations

from pathlib import Path

from rich.markup import escape

from apothem.cli._common_flags import get_error_console
from apothem.cli._helpers import _CliUserError
from apothem.lib import install_ledger
from apothem.lib.error_text import error_text
from apothem.lib.harness_registry import (
    HarnessRegistryEntry,
    package_key_for_public_id,
)


def ledger_error(
    harness_id: str, exc: Exception, *, writing: bool = False
) -> _CliUserError:
    """Describe an install ledger that cannot be used.

    A damaged ledger has to be moved away before an install can be recorded
    again. One the system will not open is not damaged: another program holds
    it, or a permission is missing. The error names the file.

    Args:
        harness_id: The harness, as the user types it.
        exc: What reading or opening the ledger raised.
        writing: Whether it could be read but not opened to add a record.

    Returns:
        The error, which names the file and says what to do.
    """
    fix = (
        "Move it to another folder, then run the command again. An install or "
        "update then starts a new record."
        if isinstance(exc, install_ledger.LedgerError)
        else "Close any program that has that file open, or give your account "
        "access to it, then run the command again."
    )
    use = "write to" if writing else "read"
    return _CliUserError(
        code="ledger.unreadable",
        message=f"Apothem cannot {use} the install record of this harness.",
        field="harness",
        reason=f"{harness_id}: {error_text(exc)}.",
        fix=fix,
    )


def missing_projects(entry: HarnessRegistryEntry) -> list[Path]:
    """Return the project folders of recorded installs that are no longer there.

    Args:
        entry: The harness. One that installs into the home folder has none.

    Returns:
        The folders, as recorded. One the system will not look into is left out.
        Empty when the ledger cannot be read, which the caller's own ledger check
        reports.
    """
    if entry.scope != "project":
        return []
    try:
        roots = install_ledger.installed_roots(entry.package_key)
    except (install_ledger.LedgerError, OSError):
        return []
    return [Path(root) for root in roots if _is_gone(root)]


def _is_gone(folder: str) -> bool:
    """Return True when *folder* is not there, False when that cannot be told."""
    try:
        Path(folder).stat()
    except (FileNotFoundError, NotADirectoryError):
        return True
    except (OSError, ValueError):
        return False
    return False


def ledger_problem(harness_id: str, *, writing: bool) -> _CliUserError | None:
    """Check whether a harness's ledger can be used.

    Args:
        harness_id: The harness, as the user types it. An unknown one has no ledger.
        writing: Whether the command will add a record.

    Returns:
        The error of :func:`ledger_error`, or ``None``.
    """
    try:
        key = package_key_for_public_id(harness_id)
    except KeyError:
        return None
    try:
        install_ledger.read_records(key)
    except (install_ledger.LedgerError, OSError) as exc:
        return ledger_error(harness_id, exc)
    if writing:
        try:
            install_ledger.require_writable(key)
        except OSError as exc:
            return ledger_error(harness_id, exc, writing=True)
    return None


def require_ledger(harness_id: str, *, writing: bool) -> None:
    """Stop the command when a harness's ledger cannot be used.

    Args:
        harness_id: The harness, as the user types it.
        writing: Whether the command will add a record.

    Raises:
        _CliUserError: The ledger is damaged or cannot be opened.
    """
    problem = ledger_problem(harness_id, writing=writing)
    if problem is not None:
        raise problem


def ledger_problem_row(
    harness_id: str,
    operation: str,
    output_path: Path,
    *,
    writing: bool,
    fmt: str,
    no_color: bool,
) -> dict[str, object] | None:
    """Return the failed row of a command that goes on with the next harness.

    ``verify`` and ``uninstall`` report each harness by itself. In plain output
    the failure is printed on stderr first.

    Args:
        harness_id: The harness, as the user types it.
        operation: The command's name, for the row.
        output_path: Where the harness keeps its configuration, for the row.
        writing: Whether the command will add a record.
        fmt: The output format, ``plain`` or ``json``.
        no_color: Whether to print without color.

    Returns:
        The ``results`` row, or ``None`` when the ledger can be used.
    """
    problem = ledger_problem(harness_id, writing=writing)
    if problem is None:
        return None
    text = f"{problem.reason} {problem.fix}"
    if fmt != "json":
        get_error_console(no_color=no_color).print(
            f"[red]✗[/] {harness_id} {operation} failed: {escape(text)}"
        )
    return {
        "harness": harness_id,
        "outcome": "error",
        "operation": operation,
        "path": str(output_path),
        "message": text,
    }
