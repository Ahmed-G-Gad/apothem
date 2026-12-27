"""Install logic for the DeepSeek Harness adapter.

DeepSeek Harness (``dsh``) reads two user-global instruction files,
``$DSH_HOME/AGENTS.md`` and then ``$DSH_AGENTS_HOME/AGENTS.md``, and scans
skill folders that include ``$DSH_HOME/skills`` and
``$DSH_AGENTS_HOME/skills``; ``DSH_HOME`` defaults to ``~/.dsh`` and
``DSH_AGENTS_HOME`` to ``~/.agents``. The adapter writes its managed block
into ``$DSH_HOME/AGENTS.md`` and its skills, with command prompts wrapped as
skills, into the shared user-level folder ``~/.agents/skills/``, the same
bytes every other install of that folder writes. The rules and templates the
skills cite go to the shared ``~/.config/apothem/`` folders.

Subagents and slash commands are TypeScript plugin code in DeepSeek Harness,
with no Markdown file surface, so the helper definitions and hook helpers land
under the Apothem support subtree ``$DSH_HOME/.apothem/support/`` and the
anchor names them. The MCP servers and plugin rows in ``cordis.patch.yml`` are
the operator's; the adapter writes neither.

When ``DSH_AGENTS_HOME`` names a folder other than ``~/.agents``, DeepSeek
Harness does not read the shared skills folder, so the install adds a warning
that names the folder it reads instead.

The adapter is user-scope: it propagates under the harness root resolved as
``output_path.parent`` (``$DSH_HOME``). Its propagation contract is declared
in the canonical manifest under the ``deepseek_harness`` key and applied by
the shared driver at ``apothem.harnesses._shared.install_driver``.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from apothem.harnesses._shared import install_driver_homelink
from apothem.harnesses._shared.install_driver import (
    MaterializationResult,
    MaterializationRun,
)
from apothem.harnesses._shared.wrapper_factories import (
    make_plan_harness_root,
    make_user_scope_install,
)
from apothem.lib.dsh_home import DSH_AGENTS_HOME_ENV, dsh_agents_home
from apothem.lib.propagation import user_home

# Manifest harness key for this adapter.
_HARNESS_NAME: str = "deepseek_harness"

_base_install = make_user_scope_install(_HARNESS_NAME)

plan = make_plan_harness_root(_HARNESS_NAME)


def _same_folder(first: Path, second: Path) -> bool:
    """Return True when *first* and *second* spell the same folder."""
    return os.path.normcase(os.path.normpath(first)) == os.path.normcase(
        os.path.normpath(second)
    )


def agents_home_warning() -> MaterializationResult | None:
    """Return a warning when ``DSH_AGENTS_HOME`` moves the shared agents root.

    The install writes the skills into ``<home>/.agents/skills``. DeepSeek
    Harness reads ``$DSH_AGENTS_HOME/skills`` instead whenever that variable
    names another folder, so the skills would not reach it. ``None`` when the
    variable is unset, blank, or names ``<home>/.agents``.

    Returns:
        The warning, or ``None``.
    """
    home = user_home()
    shared = home / ".agents"
    agents_home = dsh_agents_home(home)
    if _same_folder(agents_home, shared):
        return None
    skills = shared / "skills"
    return MaterializationResult(
        outcome="warning",
        operation="dsh_agents_home",
        path=skills.as_posix(),
        message=(
            f"{DSH_AGENTS_HOME_ENV} names {agents_home.as_posix()}, so DeepSeek "
            f"Harness reads skills from {(agents_home / 'skills').as_posix()} "
            f"and not from {skills.as_posix()}, where this install wrote them"
        ),
        detail={
            "fix": (
                f"Unset {DSH_AGENTS_HOME_ENV} or set it to {shared.as_posix()}, "
                "then start DeepSeek Harness again."
            )
        },
    )


def install(
    output_path: Path, profile: dict[str, Any], *, dry_run: bool = False
) -> MaterializationRun:
    """Install Apothem into the DeepSeek Harness home.

    A ``DSH_HOME`` spelled inside the home that a link leads out of it is
    refused first, wherever above it the link is (see
    :func:`~apothem.harnesses._shared.install_driver_homelink.refuse_link_leaving_home`).

    Args:
        output_path: The harness's file in that folder.
        profile: The shared profile.
        dry_run: True for a preview, which writes nothing.

    Returns:
        The run of the shared install. A warning comes last when ``DSH_AGENTS_HOME``
        moves the shared agents folder away from the one the skills go to.
    """
    install_driver_homelink.refuse_link_leaving_home(
        _HARNESS_NAME, output_path.parent, operation="dsh_home", dry_run=dry_run
    )
    run = _base_install(output_path, profile, dry_run=dry_run)
    warning = agents_home_warning()
    return run.extend([warning]) if warning is not None else run
