"""Uninstall logic for the muse-code harness adapter."""

from __future__ import annotations

from pathlib import Path

from apothem.harnesses._shared.wrapper_factories import make_project_scope_uninstall

_HARNESS_NAME: str = "muse_code"

# Sentinel relative path the adapter resolves under ``--project``. The uninstall
# factory derives the project-root ascent depth from its component count, so a
# direct module call (no ``project``) recovers the project root two levels up.
# This is the single source of truth for the target path; ``__init__`` and
# ``install`` import it here.
RELATIVE_TARGET: Path = Path(".agents") / "AGENTS.md"

# The ``.agents/AGENTS.md`` ``sentinel_merge`` anchor is cleaned by the shared
# driver, which strips only Apothem's managed block (operator prose survives),
# deletes an Apothem-only file, and backs the file up under the Apothem backup
# root. The user-level skills and corpus folders are released through the
# install ledger: an uninstall removes one only when no other install holds it.
uninstall = make_project_scope_uninstall(_HARNESS_NAME, relative_target=RELATIVE_TARGET)
