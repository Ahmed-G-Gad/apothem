"""Uninstall logic for the kimi-code harness adapter."""

from __future__ import annotations

from pathlib import Path

from apothem.harnesses._shared.wrapper_factories import make_project_scope_uninstall

_HARNESS_NAME: str = "kimi_code"

# Sentinel relative path the adapter resolves under ``--project``. The uninstall
# factory derives the project-root ascent depth from its component count, so a
# direct module call (no ``project``) recovers the correct root under any
# manifest-depth change. This is the single source of truth for the target path;
# ``__init__`` imports it here.
RELATIVE_TARGET: Path = Path("AGENTS.md")

# From ``AGENTS.md`` only Apothem's managed block goes. In
# ``.kimi-code/skills/`` and ``.kimi-code/agents/`` only what has the name of an
# Apothem skill or agent goes, after a backup, so the user's own stay. The
# support files under ``.kimi-code/.apothem/support/`` are removed.
uninstall = make_project_scope_uninstall(_HARNESS_NAME, relative_target=RELATIVE_TARGET)
