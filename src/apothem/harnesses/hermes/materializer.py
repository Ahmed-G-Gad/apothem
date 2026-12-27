"""Materializer for the hermes harness — renders YAML config."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Final

import yaml

from apothem.harnesses._shared.install_driver_jsonmerge import (
    _yaml_has_operator_comments,
)
from apothem.lib.install_ledger import OwnedEntry
from apothem.lib.profile import coerce_profile
from apothem.lib.profile_projection import mcp_servers_for, render_mcp_standard

#: The manifest's ``skills/`` target for this harness, relative to its root; a
#: test keeps the two in step.
_SKILLS_TARGET: Final[str] = ".apothem/support/skills"

#: The directory the install fills with Apothem's skills, listed under
#: ``skills.external_dirs``, for the harness root ``~/.hermes`` in the
#: home-anchored form the vendor docs use (``~/``).
SKILLS_DIRECTORY: Final[str] = f"~/.hermes/{_SKILLS_TARGET}"


#: The skill that carries the shared disciplines section. Hermes loads each
#: skill ``skills.auto_load`` names in full at the start of a session
#: (https://hermesagent.com/docs/user-guide/cli, read 2026-12-25). Its source is
#: ``templates/skills/`` in this folder; a test keeps the name in step.
DISCIPLINES_SKILL: Final[str] = "apothem-disciplines"

#: The comment that opens a ``config.yaml`` Apothem writes.
_HEADER: Final[str] = (
    "# Hermes settings. Apothem adds an entry in skills.external_dirs, one in\n"
    "# skills.auto_load, and the profile's servers under mcp_servers; every other\n"
    "# key is yours to edit.\n"
)


def skills_directory(root: Path) -> str:
    """Return the ``skills.external_dirs`` entry for an install.

    :data:`SKILLS_DIRECTORY` for ``~/.hermes``, else the absolute path below
    *root* with forward slashes.

    Args:
        root: The Hermes folder.

    Returns:
        :data:`SKILLS_DIRECTORY` for ``~/.hermes``, else the absolute path of the skills
        folder, with ``/``.
    """
    if root == Path.home() / ".hermes":
        return SKILLS_DIRECTORY
    return (root / _SKILLS_TARGET).as_posix()


def materialize_native_config(profile: dict[str, Any]) -> str:
    """Render the hermes native configuration for an install at ``~/.hermes``."""
    return _render(profile, SKILLS_DIRECTORY, [DISCIPLINES_SKILL])


def materialize_at(output_path: Path, profile: dict[str, Any]) -> str:
    """Render the hermes native configuration for the ``config.yaml`` *output_path*."""
    return _render(profile, skills_directory(output_path.parent), [DISCIPLINES_SKILL])


def listed_in(config: Path, key: str) -> list[object] | None:
    """Return one list under ``skills`` in a Hermes configuration.

    Args:
        config: The ``config.yaml``.
        key: The list's key.

    Returns:
        The list, or None when the file cannot be read or holds no list there.
    """
    try:
        node: object = yaml.safe_load(config.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return None
    for name in ("skills", key):
        if not isinstance(node, dict):
            return None
        node = node.get(name)
    return node if isinstance(node, list) else None


def auto_load_left_to_operator(output_path: Path) -> bool:
    """Return True when only the operator can add the ``skills.auto_load`` entry.

    That is a ``config.yaml`` with comments, which a rewrite would lose, that
    lists the skills directory but not the disciplines skill. The skills load
    without that entry, so the install goes on and names it in a warning.

    Args:
        output_path: The ``config.yaml`` path.

    Returns:
        ``False`` also when the file does not exist yet.
    """
    directories = listed_in(output_path, "external_dirs") or []
    if skills_directory(output_path.parent) not in directories:
        return False
    if DISCIPLINES_SKILL in (listed_in(output_path, "auto_load") or []):
        return False
    return _yaml_has_operator_comments(output_path.read_text(encoding="utf-8"), _HEADER)


def render_for_install(output_path: Path, profile: dict[str, Any]) -> str:
    """Render the ``config.yaml`` that an install writes.

    This is :func:`materialize_at`, except for a file whose ``skills.auto_load``
    entry is the user's to add (:func:`auto_load_left_to_operator`). That list
    is rendered as the file holds it, so the merge changes nothing there.

    Args:
        output_path: The ``config.yaml``.
        profile: The shared profile.

    Returns:
        The YAML text, ending with a newline.
    """
    if not auto_load_left_to_operator(output_path):
        return materialize_at(output_path, profile)
    return _render(
        profile,
        skills_directory(output_path.parent),
        listed_in(output_path, "auto_load"),
    )


def _render(profile: dict[str, Any], skills: str, auto_load: list[Any] | None) -> str:
    """Render the hermes native configuration from *profile*.

    Renders ``skills.external_dirs`` with one entry, *skills*:
    the documented list of extra skill directories. Hermes lists it last in its
    precedence order (project skills, ``~/.hermes/skills/``,
    ``skills.create_dir``, then ``external_dirs``). A skill of the same name in
    an earlier location hides the Apothem copy, and Hermes logs it as shadowed;
    the adapter writes into no earlier location.
    The entry goes after the operator's own ``external_dirs`` entries and is the
    only one an uninstall removes. *auto_load* is rendered as
    ``skills.auto_load`` the same way; ``None`` leaves the key out.

    Also renders the profile's MCP inventory under the top-level ``mcp_servers``
    map Hermes reads its MCP servers from. (``auxiliary.mcp`` is a different
    setting: the auxiliary model Hermes uses for MCP tool dispatch.)
    Apothem does NOT author ``skills.config`` — per the convention pin that key
    stores per-skill settings the operator owns. Apothem's other shared cohorts
    land under ``.apothem/support/`` in the harness root (support subtree) and the profile
    reaches Hermes through the projected managed-block document. Returns a YAML
    string ready to be written to ``output_path``.
    """
    for_harness = coerce_profile(profile).for_harness("hermes")
    entries: dict[str, object] = {"external_dirs": [skills]}
    if auto_load is not None:
        entries["auto_load"] = auto_load
    config: dict[str, object] = {"skills": entries}
    mcp = render_mcp_standard(mcp_servers_for(for_harness), variant="hermes")
    if mcp:
        config["mcp_servers"] = mcp
    return _HEADER + yaml.safe_dump(config, sort_keys=False, allow_unicode=True)


def retired_entries(profile: dict[str, Any]) -> tuple[OwnedEntry, ...]:
    """Return what earlier releases wrote under ``auxiliary.mcp``.

    They put the profile's MCP servers into the ``auxiliary.mcp`` model slot. An
    update over such an install removes that value, only while it is exactly
    what was written, and the ``auxiliary`` mapping when nothing of the user's
    is left in it. The value has the shape those releases wrote, with a ``type``
    key on every remote server.

    Args:
        profile: The shared profile.

    Returns:
        The two entries, or an empty tuple when the profile names no MCP server.
    """
    for_harness = coerce_profile(profile).for_harness("hermes")
    mcp = render_mcp_standard(mcp_servers_for(for_harness))
    if not mcp:
        return ()
    return (
        OwnedEntry(("auxiliary", "mcp"), "key", mcp),
        OwnedEntry(("auxiliary",), "container"),
    )
