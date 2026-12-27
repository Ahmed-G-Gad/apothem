"""Uninstall logic for the hermes harness adapter.

It removes the install in the Hermes home and, on Windows with ``HERMES_HOME``
unset, the one the install ledger records in ``~/.hermes`` as well.
"""

from __future__ import annotations

from pathlib import Path

from apothem.harnesses._shared import install_driver_homelink
from apothem.harnesses._shared.install_driver import (
    MaterializationError,
    MaterializationRun,
    detect_install,
)
from apothem.harnesses._shared.install_driver_types import _result
from apothem.harnesses._shared.wrapper_factories import make_native_config_uninstall
from apothem.harnesses.hermes.materializer import (
    materialize_at,
    materialize_native_config,
    retired_entries,
)
from apothem.lib import install_ledger
from apothem.lib.hermes_home import (
    HERMES_HOME_ENV,
    hermes_home,
    hermes_home_note,
    unread_hermes_home,
)
from apothem.lib.tool_folder import same_folder

_HARNESS_NAME: str = "hermes"

# The native ``config.yaml`` is rendered by the materializer rather than the
# manifest, so it is cleaned surgically: only the entries the install ledger
# records as Apothem's (the MCP servers it wrote, the skills directory it added
# to ``skills.external_dirs`` and the skill it added to ``skills.auto_load``) are stripped from the parsed operator YAML —
# operator keys, including the rest of an ``auxiliary`` block and the operator's
# own ``external_dirs`` and ``auto_load`` entries, survive — and the file is deleted only when
# Apothem created it and nothing operator-authored remains. An install from an earlier release, which wrote the
# MCP servers under ``auxiliary.mcp``, has that value removed while it is still
# exactly what that release wrote (the rule an update applies), so uninstalling
# without updating first leaves no stale block. The pre-mutation file is copied
# into the Apothem backup root; no whole-file ``.bak`` sibling is left beside the
# operator's file. The manifest support subtree is then cleaned child-by-child
# by the shared driver.
_uninstall = make_native_config_uninstall(
    _HARNESS_NAME,
    materialize_native_config,
    retired_fn=retired_entries,
    materialize_at=materialize_at,
)


def recorded_unread_install(root: Path) -> Path | None:
    """Return the ``~/.hermes`` that holds an install Hermes never reads.

    ``None`` unless *root* is the Hermes home, Hermes never reads ``~/.hermes``
    here (see :func:`~apothem.lib.hermes_home.unread_hermes_home`) and the
    install ledger shows an install in it that was not removed. A ledger that
    cannot be read shows none; the uninstall at *root* reports it.

    Args:
        root: The folder that is uninstalled.

    Returns:
        The old folder. None unless *root* is the Hermes home, Hermes never reads
        ``~/.hermes`` here (see :func:`~apothem.lib.hermes_home.unread_hermes_home`),
        and the ledger shows an install in place there. A ledger that cannot be read
        shows none, and the uninstall at *root* reports it.
    """
    old = unread_hermes_home(Path.home())
    if old is None or root != hermes_home(Path.home()) or same_folder(old, root):
        return None
    try:
        records = install_ledger.active_install_records(_HARNESS_NAME, root=old)
    except (OSError, install_ledger.LedgerError):
        return None
    return old if records else None


def is_installed(root: Path) -> bool:
    """Return True when an uninstall for *root* has an install to remove."""
    return (
        detect_install(_HARNESS_NAME, harness_root=root)
        or recorded_unread_install(root) is not None
    )


def uninstall_paths(root: Path) -> list[Path]:
    """Return the ``config.yaml`` of each install that an uninstall cleans.

    Args:
        root: The folder that is uninstalled.

    Returns:
        The one in *root* when it holds an install, then the one in the folder of
        :func:`recorded_unread_install`.
    """
    old = recorded_unread_install(root)
    roots = [root] if detect_install(_HARNESS_NAME, harness_root=root) else []
    if old is not None:
        roots.append(old)
    return [folder / "config.yaml" for folder in roots]


def _removed_with(first: MaterializationRun | None, old: Path) -> MaterializationRun:
    """Remove the install in *old* and return its results after those of *first*.

    A warning naming *old* comes last: the uninstall was asked for the folder
    in use, so the report has to say that a second one was changed.

    When the removal is refused, the error carries the results of *first* too,
    so the report still shows what is gone already.
    """
    done = () if first is None else first.results
    try:
        run = uninstall(old / "config.yaml")
    except MaterializationError as exc:
        both = (*done, *exc.run.results)
        raise MaterializationError(
            str(exc),
            MaterializationRun(harness=_HARNESS_NAME, dry_run=False, results=both),
        ) from exc
    return MaterializationRun(
        harness=run.harness,
        dry_run=run.dry_run,
        results=(
            *done,
            *run.results,
            _result(
                "warning",
                "unread_hermes_home",
                old,
                f"this uninstall also covered the Apothem install recorded in {old}: "
                f"with {HERMES_HOME_ENV} unset, Hermes on Windows does not read "
                "that folder",
            ),
        ),
    )


def uninstall(output_path: Path) -> MaterializationRun:
    """Remove Apothem from the Hermes home.

    An install recorded in a ``~/.hermes`` that Hermes never reads goes too (see
    :func:`recorded_unread_install`). Files Apothem did not write stay in both
    folders. A ``HERMES_HOME`` spelled inside the home that a link leads out of
    it is refused before anything is removed (see
    :func:`~apothem.harnesses._shared.install_driver_homelink.refuse_link_leaving_home`).

    Args:
        output_path: ``config.yaml`` in the folder to clean.

    Returns:
        The run with every removal, then the warnings, such as one for a variable with a
        relative value that names the folder.
    """
    root = output_path.parent
    install_driver_homelink.refuse_link_leaving_home(
        _HARNESS_NAME, root, operation="hermes_home", uninstall=True
    )
    old = recorded_unread_install(root)
    if old is None:
        run = _uninstall(output_path)
    elif detect_install(_HARNESS_NAME, harness_root=root):
        run = _removed_with(_uninstall(output_path), old)
    else:  # nothing at root, so no uninstall is recorded there
        run = _removed_with(None, old)
    if root != hermes_home(Path.home()):
        return run
    return run.extend(
        install_driver_homelink.relative_root_warnings(
            root, hermes_home_note(Path.home()), operation="hermes_home"
        )
    )
