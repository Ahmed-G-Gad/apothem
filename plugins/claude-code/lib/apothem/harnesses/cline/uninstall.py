"""Uninstall logic for the cline harness adapter."""

from __future__ import annotations

from pathlib import Path

from apothem.harnesses._shared import install_driver, install_driver_homelink
from apothem.harnesses._shared.wrapper_factories import make_uninstall
from apothem.harnesses.cline.install import harness_root

# apothem-rules.md is a ``sentinel_merge`` anchor, so the shared driver strips
# only Apothem's managed block (operator prose survives), deletes an
# Apothem-only file, and backs the file up under the Apothem backup root. The
# user-level folders are removed only when no other install still lists them.
_HARNESS_NAME: str = "cline"

_uninstall = make_uninstall(_HARNESS_NAME, root_of=harness_root)


def uninstall(output_path: Path) -> install_driver.MaterializationRun:
    """Remove Apothem from the Cline folder.

    A ``CLINE_DIR`` spelled inside the home that a link leads out of it is
    refused before anything is removed (see
    :func:`~apothem.harnesses._shared.install_driver_homelink.refuse_link_leaving_home`).

    Args:
        output_path: Apothem's rules file in the Cline folder.

    Returns:
        The run of the shared uninstall.
    """
    install_driver_homelink.refuse_link_leaving_home(
        _HARNESS_NAME,
        harness_root(output_path),
        operation="cline_dir",
        uninstall=True,
    )
    return _uninstall(output_path)
