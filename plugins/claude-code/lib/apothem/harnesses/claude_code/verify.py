"""Verify logic for the claude-code harness adapter."""

from __future__ import annotations

from pathlib import Path

from apothem.harnesses._shared import install_driver
from apothem.harnesses.claude_code import plugin as claude_plugin
from apothem.lib import install_ledger

_HARNESS_NAME: str = "claude_code"


def recorded_marketplace(harness_root: Path) -> Path:
    """Return the marketplace folder that the latest install recorded.

    Without a readable record it is the one in ``<harness_root>/.apothem`` (see
    :func:`apothem.harnesses.claude_code.plugin.recorded_marketplace`).

    Args:
        harness_root: The Claude Code folder.

    Returns:
        The folder, which may no longer exist.
    """
    try:
        record = install_ledger.current_install_record(_HARNESS_NAME, root=harness_root)
    except (OSError, install_ledger.LedgerError):
        record = None
    return claude_plugin.recorded_marketplace(harness_root, record)


def verify(output_path: Path) -> bool:
    """Return True when every manifest target is valid and the plugin is turned on.

    The manifest targets are checked as for every harness-root install (see
    :func:`install_driver.verify_install`); the Apothem plugin must also be in
    its folder and enabled from it in the user settings (see
    :func:`apothem.harnesses.claude_code.plugin.verify`).

    Args:
        output_path: The ``settings.json`` path; its folder is the harness root.

    Returns:
        ``False`` when a target or the plugin is missing or invalid.
    """
    harness_root = output_path.parent
    return install_driver.verify_install(
        _HARNESS_NAME, harness_root=harness_root
    ) and claude_plugin.verify(harness_root, recorded_marketplace(harness_root))
