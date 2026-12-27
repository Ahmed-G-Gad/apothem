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
from apothem.lib.harness_registry import package_key_for_public_id


def ledger_error(
    harness_id: str, exc: Exception, *, writing: bool = False
) -> _CliUserError:
    """Return the error for a ledger that raised *exc* when it was read.

    With *writing*, the ledger reads well and *exc* came from opening it to add
    a record.

    A damaged ledger has to be moved away before anything can record an install
    again. One the system will not open is not damaged: another program holds
    it, or a permission is missing. *exc* names the file, which can be the one an
    earlier release kept under another name for the harness.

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


def ledger_problem(harness_id: str, *, writing: bool) -> _CliUserError | None:
    """Return the error for *harness_id*'s ledger, or ``None`` when it can be used.

    *writing* says whether the command adds a record to it. An id the registry
    does not know has no ledger.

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
    """Raise when *harness_id*'s ledger cannot be used (see :func:`ledger_problem`).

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
    """Return the failed row of a command that reports each harness by itself.

    ``verify`` and ``uninstall`` go on with the next harness. In plain output the
    failure prints on standard error first.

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
