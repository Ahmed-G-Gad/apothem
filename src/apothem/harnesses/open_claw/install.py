"""Install logic for the open-claw harness adapter.

Besides the native config and the support tree, the install writes the
Apothem rules file into each agent workspace and registers it with OpenClaw's
``bootstrap-extra-files`` hook (see
:mod:`apothem.harnesses.open_claw.rules_file`). How the hook entry is written
depends on what the operator's ``openclaw.json`` already holds, so the config
is rendered from that file as well as the profile; a reason the install left
the hook alone is reported as a warning.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from apothem.harnesses._shared.install_driver import MaterializationResult
from apothem.harnesses._shared.install_driver_ownership import current_target
from apothem.harnesses._shared.wrapper_factories import (
    ExtraWrites,
    make_native_config_install,
)
from apothem.harnesses.open_claw import rules_file
from apothem.harnesses.open_claw.materializer import (
    ENTRY_PATH,
    Registration,
    materialize_native_config,
    plan_registration,
)

_HARNESS_NAME: str = "open_claw"
_HARNESS_ID: str = "open-claw"


def apothem_created_entry(config_path: Path) -> bool:
    """Return True when the install record says Apothem created the hook entry.

    That is the case when the record lists a container Apothem created on the
    way to (or at) the entry: the entry then holds nothing of the operator's.

    Args:
        config_path: The ``openclaw.json`` path.

    Returns:
        ``False`` also when no install record lists the config.
    """
    recorded = current_target(_HARNESS_NAME, config_path.parent, config_path)
    if recorded is None or not recorded.owned:
        return False
    return any(
        owned.kind == "container" and ENTRY_PATH[: len(owned.path)] == owned.path
        for owned in recorded.owned
    )


@dataclass(frozen=True)
class _Plan:
    """What one install pass decided before it wrote anything.

    Attributes:
        registration: What to write under the hook's entry.
        fits: Whether the rules file fits in some workspace.
    """

    registration: Registration
    fits: bool


#: The plan :func:`render_config` made, by config path, for the
#: :func:`_apply_extras` calls of the same install pass. All run inside one
#: locked install, render first; deciding once means the rules files follow
#: the decision the config was written with.
_PLANS: dict[str, _Plan] = {}


def _plan(config_path: Path, profile: dict[str, Any]) -> _Plan:
    """Decide how this pass registers the rules file, from the files on disk."""
    config = rules_file.read_config(config_path)
    # The smallest file a workspace can get decides whether any takes one.
    body, _ = rules_file.rules_text(config_path.parent, profile, disciplines=False)
    fits = rules_file.fits_somewhere(
        body, config, config_path.parent.parent, harness_root=config_path.parent
    )
    registration = plan_registration(
        config,
        apothem_entry=apothem_created_entry(config_path),
        fits=fits,
        editable=rules_file.editable(config_path),
    )
    return _Plan(registration, fits)


def render_config(config_path: Path, profile: dict[str, Any]) -> str:
    """Render the ``openclaw.json`` that an install writes.

    The plan behind it is kept for the rest of the install.

    Args:
        config_path: The user's ``openclaw.json``, which may not exist.
        profile: The shared profile.

    Returns:
        The JSON text.
    """
    _PLANS.pop(str(config_path), None)
    plan = _plan(config_path, profile)
    _PLANS[str(config_path)] = plan
    return materialize_native_config(profile, registration=plan.registration)


def _apply_extras(
    config_path: Path, profile: dict[str, Any], dry_run: bool
) -> tuple[MaterializationResult, ...]:
    """Write the workspace rules files and report a hook left alone."""
    key = str(config_path)
    # A preview runs before the writes of the same pass, so it keeps the plan.
    made = _PLANS.get(key) if dry_run else _PLANS.pop(key, None)
    plan = made or _plan(config_path, profile)
    results = rules_file.apply(config_path, profile, dry_run, register=plan.fits)
    if plan.registration.reason is None:
        return results
    note = MaterializationResult(
        outcome="warning",
        operation="open_claw_hook_registration",
        path=str(config_path),
        message=plan.registration.reason,
    )
    return (note, *results)


install = make_native_config_install(
    _HARNESS_NAME,
    materialize_native_config,
    harness_id=_HARNESS_ID,
    materialize_at=render_config,
    extra_writes=ExtraWrites(targets=rules_file.targets, apply=_apply_extras),
)
