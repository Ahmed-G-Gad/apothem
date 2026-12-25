"""Verify logic for the hermes harness adapter."""

from __future__ import annotations

from pathlib import Path

from apothem.harnesses._shared.wrapper_factories import make_verify_native_config
from apothem.harnesses.hermes.materializer import (
    DISCIPLINES_SKILL,
    listed_in,
    skills_directory,
)

_HARNESS_NAME: str = "hermes"

_verify_native_config = make_verify_native_config(_HARNESS_NAME)


def _lists_skills_directory(config: Path) -> bool:
    """Return True when *config* lists the Apothem skills directory.

    The list is ``skills.external_dirs``.
    """
    directories = listed_in(config, "external_dirs") or []
    return skills_directory(config.parent) in directories


def _loads_disciplines(config: Path) -> bool:
    """Return True when ``skills.auto_load`` in *config* names the disciplines skill."""
    return DISCIPLINES_SKILL in (listed_in(config, "auto_load") or [])


def verify(output_path: Path) -> bool:
    """Return True when the install is intact and Hermes can load its skills.

    Runs the shared native-config check (the config and every managed target
    exist and parse), then requires ``skills.external_dirs`` to list the Apothem
    skills directory: without that entry Hermes does not load the installed
    skills. ``skills.auto_load`` must name the disciplines skill, which Hermes
    then loads in every session. ``apothem update`` puts back either entry,
    except in a file with comments, where the operator adds it.

    Args:
        output_path: The ``config.yaml`` path.

    Returns:
        Whether every one of these checks passes.
    """
    return (
        _verify_native_config(output_path)
        and _lists_skills_directory(output_path)
        and _loads_disciplines(output_path)
    )
