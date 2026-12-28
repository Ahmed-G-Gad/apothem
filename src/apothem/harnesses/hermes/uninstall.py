"""Uninstall logic for the hermes harness adapter."""

from __future__ import annotations

from pathlib import Path

from apothem.harnesses._shared import install_driver_homelink
from apothem.harnesses._shared.install_driver import MaterializationRun
from apothem.harnesses._shared.wrapper_factories import make_native_config_uninstall
from apothem.harnesses.hermes.materializer import (
    materialize_at,
    materialize_native_config,
)
from apothem.lib.hermes_home import hermes_home, hermes_home_note

_HARNESS_NAME: str = "hermes"

# The native ``config.yaml`` is rendered by the materializer rather than the
# manifest, so it is cleaned surgically: only the entries the install ledger
# records as Apothem's (the MCP servers it wrote, the skills directory it added
# to ``skills.external_dirs`` and the skill it added to ``skills.auto_load``)
# are stripped from the parsed user YAML — user keys, including the rest of an
# ``auxiliary`` block and the user's own ``external_dirs`` and ``auto_load``
# entries, survive — and the file is deleted only when Apothem created it and
# nothing user-authored remains. The pre-mutation file is copied into the
# Apothem backup root; no whole-file ``.bak`` sibling is left beside the user's
# file. The manifest support subtree is then cleaned child-by-child by the
# shared driver.
_uninstall = make_native_config_uninstall(
    _HARNESS_NAME,
    materialize_native_config,
    materialize_at=materialize_at,
)


def uninstall(output_path: Path) -> MaterializationRun:
    """Remove Apothem from the Hermes home.

    Files Apothem did not write stay. A ``HERMES_HOME`` spelled inside the home
    that a link leads out of it is refused before anything is removed (see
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
    run = _uninstall(output_path)
    if root != hermes_home(Path.home()):
        return run
    return run.extend(
        install_driver_homelink.relative_root_warnings(
            root, hermes_home_note(Path.home()), operation="hermes_home"
        )
    )
