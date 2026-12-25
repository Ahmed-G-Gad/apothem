"""Uninstall logic for the claude-code harness adapter."""

from __future__ import annotations

from pathlib import Path

from apothem.harnesses._shared import install_driver, install_driver_homelink
from apothem.harnesses.claude_code import plugin as claude_plugin
from apothem.harnesses.claude_code.verify import recorded_marketplace
from apothem.lib.claude_config_dir import claude_config_dir, claude_config_dir_note

_HARNESS_NAME: str = "claude_code"


@install_driver.backup_session()
def uninstall(output_path: Path) -> install_driver.MaterializationRun:
    """Remove Apothem-managed Claude Code targets surgically.

    The Apothem plugin goes first: ``claude plugin uninstall`` and ``claude
    plugin marketplace remove`` run when the command is there, the two
    settings entries that turn it on are taken out while they name this
    install's folder, and the folder is removed (see
    :func:`apothem.harnesses.claude_code.plugin.uninstall`).

    ``settings.json`` is an operator-owned ``write_text`` manifest target, so the
    shared driver removes only Apothem's keys and hook handlers (operator-added
    permissions, keys, and non-Apothem hooks survive) and deletes the file only
    when nothing operator-authored remains. The pre-mutation file is copied into
    the Apothem backup root — no whole-file ``.bak`` sibling is left beside it.
    The bare skills, agents and output styles earlier releases wrote are
    walked too, through the manifest's ``retired`` entries. Every backup the
    pass takes shares one backup set, so retention keeps them together.

    Refused, before anything is removed, when ``CLAUDE_CONFIG_DIR`` is spelled
    inside the home and a link leads it out (see
    :func:`~apothem.harnesses._shared.install_driver_homelink.refuse_link_leaving_home`).
    A relative ``CLAUDE_CONFIG_DIR`` gets a warning.

    Args:
        output_path: The ``settings.json`` path; its folder is the harness root.

    Returns:
        The run with every removal.
    """
    harness_root = output_path.parent
    install_driver_homelink.refuse_link_leaving_home(
        _HARNESS_NAME, harness_root, operation="claude_config_dir", uninstall=True
    )
    prior = tuple(
        claude_plugin.uninstall(harness_root, recorded_marketplace(harness_root))
    )
    note = (
        claude_config_dir_note(Path.home())
        if harness_root == claude_config_dir(Path.home())
        else None
    )
    return install_driver.MaterializationRun(
        harness=_HARNESS_NAME,
        dry_run=False,
        results=(
            *prior,
            *install_driver.run_uninstall(
                _HARNESS_NAME, harness_root=harness_root, prior_results=prior
            ),
            *install_driver_homelink.relative_root_warnings(
                harness_root, note, operation="claude_config_dir"
            ),
        ),
    )
