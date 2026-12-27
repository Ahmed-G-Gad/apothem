"""Uninstall logic for the kimi-code harness adapter."""

from __future__ import annotations

from pathlib import Path

from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver_backup import (
    refuse_bookkeeping_in_real_home,
)
from apothem.harnesses._shared.user_instructions_copy import remove_user_instructions
from apothem.lib import home_write_guard
from apothem.lib.install_ledger import move_install, uninstall_spelling

_HARNESS_NAME: str = "kimi_code"

# Sentinel relative path the adapter resolves under ``--project``; the project
# root of a direct module call (no ``project``) is recovered by ascending as
# many parents as the path has components, so a manifest-depth change cannot
# leave a hardcoded ``parents[N]`` index pointing at the wrong root. This is the
# single source of truth for the target path — ``__init__`` imports it here.
RELATIVE_TARGET: Path = Path("AGENTS.md")

_PROJECT_DEPTH: int = len(RELATIVE_TARGET.parts) - 1


@install_driver.backup_session()
def uninstall(
    output_path: Path, *, project: Path | None = None
) -> install_driver.MaterializationRun:
    """Remove Apothem from a project's Kimi Code files.

    From ``AGENTS.md`` only Apothem's managed block goes. In
    ``.kimi-code/skills/`` and ``.kimi-code/agents/`` only what has the name of
    an Apothem skill or agent goes, after a backup, so the user's own stay. The
    support files under ``.kimi-code/.apothem/support/`` are removed.

    An install from an earlier layout holds skills and agents among the support
    files, where no manifest entry points. The manifest's ``stale-sweep`` list
    names those paths, so they are swept first. Their backups go to the shared
    uninstall as ``prior_results``, so that its record refers to them and they
    are kept.

    Args:
        output_path: The adapter's file in the project, from which the root is found
            when *project* is None.
        project: The project folder.

    Returns:
        What the sweep did, then the shared uninstall, then the removal of the private
        copy of the user's instructions once no project needs it.
    """
    # Spelled as the install records spell it, so an install made through a
    # link, or with the folder resolved, is found either way. One recorded
    # under a link moves to the folder resolved first, as the shared
    # uninstall moves it, before anything is swept or removed.
    project_root, moving = uninstall_spelling(
        _HARNESS_NAME,
        project if project is not None else output_path.parents[_PROJECT_DEPTH],
    )
    home_write_guard.refuse_project_root_at_home(project_root, operation="uninstall")
    # Before the move and the sweep: a refusal at the record would leave them
    # unrecorded.
    refuse_bookkeeping_in_real_home(_HARNESS_NAME, operation="uninstall")
    if moving is not None:
        move_install(_HARNESS_NAME, moving, project_root)
    legacy = install_driver.sweep_stale(
        install_driver.load_rules(_HARNESS_NAME).stale_sweep,
        project_root,
        harness_name=_HARNESS_NAME,
        allowed_root=install_driver._allowed_write_root(None, project_root),
    )
    removed = install_driver.run_uninstall(
        _HARNESS_NAME, project_root=project_root, prior_results=tuple(legacy)
    )
    return install_driver.MaterializationRun(
        harness=_HARNESS_NAME,
        dry_run=False,
        results=(*legacy, *removed, *remove_user_instructions(_HARNESS_NAME)),
    )
