"""Install logic for the cline harness adapter.

Installs the Apothem convention surface for the Cline CLI. The harness root is
Cline's configuration folder (``$CLINE_DIR``, by default ``~/.cline``), two
levels above the anchor ``rules/apothem-rules.md`` (see :func:`harness_root`):
the one file written in the global rules folder is that anchor, a
``sentinel_merge`` file whose managed block carries the shared profile, and
Apothem's data folder lands at ``.apothem/`` beside the rules folder. The
user-level entries come first: the skills and command skills in
``~/.agents/skills/`` and the rules, templates and agent definitions in
``~/.config/apothem/``. The propagation contract is declared in the canonical
manifest at ``src/apothem/lib/propagation-manifest.yaml`` under the ``cline``
key and applied by the shared driver at
``apothem.harnesses._shared.install_driver``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from apothem.harnesses._shared import install_driver_homelink
from apothem.harnesses._shared.install_driver import MaterializationRun
from apothem.harnesses._shared.wrapper_factories import (
    make_plan_harness_root,
    make_user_scope_install,
)

# Manifest harness key for this adapter.
_HARNESS_NAME: str = "cline"


def harness_root(output_path: Path) -> Path:
    """Return the Cline folder for the anchor *output_path*.

    The anchor is ``<cline folder>/rules/apothem-rules.md``, so the folder is
    two levels above it.
    """
    return output_path.parent.parent


_base_install = make_user_scope_install(_HARNESS_NAME, root_of=harness_root)

plan = make_plan_harness_root(_HARNESS_NAME, root_of=harness_root)


def install(
    output_path: Path, profile: dict[str, Any], *, dry_run: bool = False
) -> MaterializationRun:
    """Install Apothem into the Cline folder.

    A ``CLINE_DIR`` spelled inside the home that a link leads out of it is
    refused before anything is written (see
    :func:`~apothem.harnesses._shared.install_driver_homelink.refuse_link_leaving_home`).

    Args:
        output_path: Apothem's rules file in the Cline folder.
        profile: The shared profile.
        dry_run: True for a preview, which writes nothing.

    Returns:
        The run of the shared install.
    """
    install_driver_homelink.refuse_link_leaving_home(
        _HARNESS_NAME,
        harness_root(output_path),
        operation="cline_dir",
        dry_run=dry_run,
    )
    return _base_install(output_path, profile, dry_run=dry_run)
