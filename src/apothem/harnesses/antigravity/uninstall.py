"""Uninstall logic for the antigravity harness adapter."""

from __future__ import annotations

from apothem.harnesses._shared.wrapper_factories import make_uninstall

_HARNESS_NAME: str = "antigravity"

# The ``GEMINI.md`` anchor is a ``sentinel_merge`` manifest target, so the
# shared driver strips only Apothem's managed block (user prose survives) and
# backs the file up under the Apothem backup root. Apothem's files in the plugin
# under ``~/.gemini/config/plugins/apothem/`` are removed.
uninstall = make_uninstall(_HARNESS_NAME)
