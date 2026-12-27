"""Uninstall logic for the DeepSeek Harness adapter."""

from __future__ import annotations

from pathlib import Path

from apothem.harnesses._shared import install_driver, install_driver_homelink
from apothem.harnesses._shared.wrapper_factories import make_uninstall

# AGENTS.md is a ``sentinel_merge`` anchor, so the shared driver strips only
# Apothem's managed block (operator prose survives) and backs the file up under
# the Apothem backup root. The support subtree and the shared user-level folders
# lose only the files the install record shows Apothem wrote.
_HARNESS_NAME: str = "deepseek_harness"

_uninstall = make_uninstall(_HARNESS_NAME)


def uninstall(output_path: Path) -> install_driver.MaterializationRun:
    """Remove Apothem from the DeepSeek Harness home.

    A ``DSH_HOME`` spelled inside the home that a link leads out of it is
    refused before anything is removed (see
    :func:`~apothem.harnesses._shared.install_driver_homelink.refuse_link_leaving_home`).

    Args:
        output_path: The harness's file in that folder.

    Returns:
        The run of the shared uninstall.
    """
    install_driver_homelink.refuse_link_leaving_home(
        _HARNESS_NAME, output_path.parent, operation="dsh_home", uninstall=True
    )
    return _uninstall(output_path)
