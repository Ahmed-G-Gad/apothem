"""Apothem harness adapter for claude-code — full-surface install.

Writes the canonical ``settings.json`` template and the ``rules/`` folder at
the harness root, and writes and registers the Apothem plugin, which carries
the agents, the skills (command prompts are rendered in as skills) and the
output styles under the ``apothem:`` prefix, as a plugin manager install does
(:mod:`apothem.harnesses.claude_code.plugin`). The bare copies earlier
releases wrote to ``agents/``, ``skills/`` and ``output-styles/`` are retired;
a top-level ``commands/`` directory is swept per the propagation manifest's
stale-sweep list. The install is self-contained: the hook dispatcher and the
conformity gate are materialized under the harness root's shared ``.apothem/``
working directory (``.apothem/support/hooks/`` and ``.apothem/support/conformity/``
with the sibling ``.apothem/support/schemas/`` fixtures)
and invoked by absolute path from ``settings.json``; no pip-installed
package is required. No ``src/apothem/`` mirror is produced; flat-copied
source trees found at the harness root are swept on every install per the
propagation manifest's stale-sweep list. The shared profile is projected into
``~/.claude/CLAUDE.md`` as a sentinel-delimited Apothem managed block — operator
prose outside the sentinels is preserved verbatim — so the Apothem governance
surface reaches Claude Code through that managed block, the propagated ``rules/``
tree, and the SessionStart hook. Delegates install logic to
:mod:`apothem.harnesses.claude_code.install`.

Plugin-alone capability
-----------------------

The Claude Code plugin can be installed alone via the marketplace, with no
separate ``python -m apothem install`` CLI install. In that posture the
plugin's ``.claude-plugin/plugin.json`` ``hooks`` field points at a generated
``hooks.json`` (see :func:`apothem.lib.plugin_tree.build_plugin_hooks_json`)
whose every command drives the shell bootstrap stub under
``${CLAUDE_PLUGIN_ROOT}``. The stub self-locates a CPython interpreter and
execs the bundled dispatcher, so hooks fire without the CLI install's
``${PYTHON_BIN}`` / ``${HARNESS_ROOT}`` substitution. The honest capability
split:

* **Persists plugin-alone.** The SessionStart bootstrap (which emits a lean
  pointer to the bundled ``rules/`` at its resolved path, and on
  ``source: compact`` the post-compaction recovery context), the PreToolUse
  write / edit / notebook / shell context guards (plans-locality,
  dependency and dynamic-eval guards, base context nudges),
  the PostToolUse compaction advisory, and the opt-in Stop protocol. Claude
  Code discards PreCompact and PostCompact output, so neither is registered.
  The output styles ship in the plugin's default ``output-styles/`` folder,
  so they are selectable plugin-alone.
* **Degrades plugin-alone.** The behavioral ``rules/`` are bundled under the
  plugin root but cannot load as always-on context; they degrade to the
  SessionStart pointer plus the still-active mechanical hooks. The conformity
  gate's ``gate.py --hook`` entry is NOT wired plugin-alone — the bootstrap
  stub drives only the dispatcher, and the gate's scope default targets a
  harness root (``~/.claude`` / ``~/.codex``) rather than a plugin-alone
  project write; full conformity-gate enforcement needs the CLI install.
* **Needs the CLI install.** The materialized ``settings.json``
  (permissions allow / deny floor), the statusline renderer under
  ``.apothem/support/statuslines/`` (wired by hand through the ``statusLine``
  setting, which the install never writes), and the
  ``CLAUDE.md`` managed-block projection are CLI-install surfaces with no
  plugin manifest field.
* **Not shipped today.** No MCP server is bundled, so no MCP tools surface
  from the plugin alone.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver import (
    MaterializationResult,
    MaterializationRun,
)
from apothem.harnesses.claude_code import plugin as _claude_plugin
from apothem.harnesses.claude_code.install import install as _install
from apothem.harnesses.claude_code.install import plan as _plan
from apothem.harnesses.claude_code.uninstall import uninstall as _uninstall
from apothem.harnesses.claude_code.update import update as _update
from apothem.harnesses.claude_code.verify import verify as _verify
from apothem.lib.claude_config_dir import claude_config_dir
from apothem.lib.install_ledger import LedgerRecord


class ClaudeCodeAdapter:
    """ClaudeCodeAdapter — implements :class:`~apothem.harnesses.HarnessAdapter`."""

    @property
    def name(self) -> str:
        """Return the canonical kebab-case harness identifier."""
        return "claude-code"

    @property
    def output_path(self) -> Path:
        """Return the always-propagated singleton config file path.

        It is ``settings.json`` in the folder ``CLAUDE_CONFIG_DIR`` names, else
        in ``~/.claude`` (see :mod:`apothem.lib.claude_config_dir`).
        The adapter resolves the harness root as ``output_path.parent``;
        ``is_installed()`` / ``verify()`` resolve against this file. The
        always-written ``settings.json`` is the singleton presence anchor; the
        profile-projected ``CLAUDE.md`` managed block is written alongside it.
        """
        return claude_config_dir(Path.home()) / "settings.json"

    def install(self, profile: dict[str, Any]) -> MaterializationRun:
        """Materialize the harness configuration from the shared profile."""
        return _install(self.output_path, profile)

    def update(self, profile: dict[str, Any]) -> MaterializationRun:
        """Re-materialize the harness configuration from the updated profile."""
        return _update(self.output_path, profile)

    def preview(self, profile: dict[str, Any]) -> MaterializationRun:
        """Return what ``install`` would do, without writing anything."""
        return _install(self.output_path, profile, dry_run=True)

    def plan(self, output_path: Path | None = None) -> list[dict[str, str]]:
        """Return the manifest-driven propagation plan without writing."""
        return _plan(output_path or self.output_path)

    def uninstall(self) -> MaterializationRun:
        """Remove the harness configuration file if present."""
        return _uninstall(self.output_path)

    def is_installed(self) -> bool:
        """Return True if this harness root carries an Apothem install.

        Keyed on Apothem's own artifacts under the harness root, NOT on
        ``output_path``: Claude Code writes ``~/.claude/settings.json`` itself
        for its plugin registrations and notification preferences, so that file
        exists on any machine that has ever run Claude Code. Testing it reported
        an install Apothem had never performed.
        """
        return install_driver.detect_install(
            "claude_code", harness_root=self.output_path.parent
        )

    def verify(self) -> bool:
        """Return True if the installed configuration is valid."""
        return _verify(self.output_path)

    def after_rollback(
        self, record: LedgerRecord, *, harness_root: Path
    ) -> list[MaterializationResult]:
        """Bring Claude Code's own plugin records in line after *record* is rolled back.

        The rollback reverses what the install record holds; the records Claude
        Code keeps for the plugin are its own files, so this takes them out
        when no Apothem plugin is left turned on (see
        :func:`apothem.harnesses.claude_code.plugin.after_rollback`).
        """
        return _claude_plugin.after_rollback(
            harness_root, _claude_plugin.recorded_marketplace(harness_root, record)
        )
