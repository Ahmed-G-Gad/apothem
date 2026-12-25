"""Uninstall logic for the antigravity harness adapter."""

from __future__ import annotations

from pathlib import Path

from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver_backup import (
    refuse_bookkeeping_in_real_home,
)

_HARNESS_NAME: str = "antigravity"


@install_driver.backup_session()
def uninstall(output_path: Path) -> install_driver.MaterializationRun:
    """Remove the Apothem install from the Antigravity harness root.

    The ``GEMINI.md`` anchor is a ``sentinel_merge`` manifest target, so the
    shared driver strips only Apothem's managed block (operator prose survives)
    and backs the file up under the Apothem backup root; no whole-file ``.bak``
    sibling is left beside the operator's file. Apothem's files in the plugin
    under ``~/.gemini/config/plugins/apothem/`` are removed.

    The shared uninstall reverses only the layout the current manifest declares.
    An install from before the plugin moved to ``~/.gemini/config/plugins/``
    holds it at ``~/.gemini/antigravity-cli/plugins/apothem/``, a path no install
    entry targets any longer. The manifest's ``stale-sweep`` list names it, so it
    is swept first (backed up, then removed; a link in it is left in place
    with a warning) and its backup is passed on as
    ``prior_results``: the uninstall record then references it and retention
    keeps it. The same sweep removes a retired ``~/.antigravity/profile.yaml``,
    also after a backup. ``~/.gemini/antigravity/`` is never swept: Antigravity
    keeps its MCP OAuth tokens and session transcripts there.

    A stale path that resolves onto the plugin under ``config/plugins/`` (a
    link between the two folders, a junction on Windows) is the live folder
    under another name, so the sweep leaves it in place. Any other link at or
    below a stale path is left in place too, with a warning.

    Args:
        output_path: The ``GEMINI.md`` anchor; its folder is the harness root.

    Returns:
        The run: what the sweep did, then what the shared uninstall did.
    """
    harness_root = output_path.parent
    # Before the sweep: a refusal at the record would leave it unrecorded.
    refuse_bookkeeping_in_real_home(_HARNESS_NAME, operation="uninstall")
    legacy = install_driver.sweep_stale(
        install_driver.load_rules(_HARNESS_NAME).stale_sweep,
        harness_root,
        harness_name=_HARNESS_NAME,
        allowed_root=install_driver._allowed_write_root(harness_root, None),
        protect=install_driver._protected_targets(
            install_driver.load_rules(_HARNESS_NAME),
            harness_root=harness_root,
            project_root=None,
        ),
    )
    removed = install_driver.run_uninstall(
        _HARNESS_NAME, harness_root=harness_root, prior_results=tuple(legacy)
    )
    return install_driver.MaterializationRun(
        harness=_HARNESS_NAME, dry_run=False, results=(*legacy, *removed)
    )
