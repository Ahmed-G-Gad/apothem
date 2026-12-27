"""Install logic for the hermes harness adapter.

The adapter is user-scope: it installs under the Hermes home, resolved as
``output_path.parent`` (see :mod:`apothem.lib.hermes_home`). Where Hermes never
reads ``~/.hermes``, an install recorded there is removed afterwards (see
:mod:`apothem.harnesses.hermes.retire`).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from apothem.harnesses._shared import install_driver_homelink
from apothem.harnesses._shared.install_driver import (
    MaterializationResult,
    MaterializationRun,
)
from apothem.harnesses._shared.install_driver_types import NOTICE, _result
from apothem.harnesses._shared.wrapper_factories import make_native_config_install
from apothem.harnesses.hermes.materializer import (
    DISCIPLINES_SKILL,
    auto_load_left_to_operator,
    materialize_native_config,
    render_for_install,
    retired_entries,
)
from apothem.harnesses.hermes.retire import retire_unread_install
from apothem.lib.hermes_home import (
    hermes_home,
    hermes_home_note,
    hermes_home_problem,
    hermes_home_source,
)

_HARNESS_NAME: str = "hermes"
_HARNESS_ID: str = "hermes"

_base_install = make_native_config_install(
    _HARNESS_NAME,
    materialize_native_config,
    harness_id=_HARNESS_ID,
    retired_fn=retired_entries,
    materialize_at=render_for_install,
)


def _auto_load_warning(output_path: Path) -> list[MaterializationResult]:
    """Return the warning for a ``skills.auto_load`` entry the operator must add.

    It is empty unless the install left that entry out (see
    :func:`~apothem.harnesses.hermes.materializer.auto_load_left_to_operator`).
    """
    if not auto_load_left_to_operator(output_path):
        return []
    return [
        _result(
            "warning",
            "hermes_auto_load",
            output_path,
            f"{output_path.name} holds comments, which Apothem cannot keep when it "
            "rewrites the file, so Hermes does not load Apothem's working "
            f'disciplines yet. Add "{DISCIPLINES_SKILL}" to the skills.auto_load '
            "list there by hand; `apothem verify --harness hermes` passes once it "
            "is in.",
        )
    ]


def _folder_notice(root: Path) -> list[MaterializationResult]:
    """Return the line that names the install folder and what set it.

    A warning comes first when a relative value set it.
    """
    message = f"Hermes home: {root} ({hermes_home_source()})."
    return [
        *install_driver_homelink.relative_root_warnings(
            root, hermes_home_note(Path.home()), operation="hermes_home"
        ),
        _result("unchanged", "hermes_home", root, message, detail={NOTICE: message}),
    ]


def install(
    output_path: Path, profile: dict[str, Any], *, dry_run: bool = False
) -> MaterializationRun:
    """Install Apothem into the Hermes home.

    Two refusals come first: a Hermes home that is the home itself, a folder
    above it or a whole drive, and a ``HERMES_HOME`` spelled inside the home
    that a link leads out of it (see
    :func:`~apothem.harnesses._shared.install_driver_homelink.refuse_link_leaving_home`).
    Once the install succeeded, one recorded in a ``~/.hermes`` that Hermes
    never reads is removed, after its data is copied to the new one. A
    configuration with comments that lacks only the ``skills.auto_load`` entry
    stays as it is, with a warning that names the entry.

    A folder that a caller names, which is not the Hermes home, gets the shared
    install alone: nothing elsewhere is removed, and no line is added.

    Args:
        output_path: ``config.yaml`` in the folder to install into.
        profile: The shared profile.
        dry_run: True for a preview, which writes nothing.

    Returns:
        The run. What was removed elsewhere, and a line that names the folder and what
        set it, come last.
    """
    root = output_path.parent
    install_driver_homelink.refuse_link_leaving_home(
        _HARNESS_NAME, root, operation="hermes_home", dry_run=dry_run
    )
    resolved = root == hermes_home(Path.home())
    if resolved:
        install_driver_homelink.refuse_wide_root(
            _HARNESS_NAME,
            root,
            hermes_home_problem(Path.home()),
            operation="hermes_home",
            dry_run=dry_run,
        )
    run = _base_install(output_path, profile, dry_run=dry_run)
    run = run.extend(_auto_load_warning(output_path))
    if not resolved:
        return run
    # After the record: neither is a file of this install.
    retired = retire_unread_install(root, dry_run=dry_run)
    return run.extend([*retired, *_folder_notice(root)])
