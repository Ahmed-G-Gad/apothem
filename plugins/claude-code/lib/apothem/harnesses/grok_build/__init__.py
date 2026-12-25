"""Apothem harness adapter for Grok Build — project-scope install.

Grok Build has two apps that read one project: the desktop app (the Agents
Window) and the terminal app (``grok``). The adapter writes each file once, in
the folder both apps read where one exists (https://docs.grok.com/build,
retrieved 2026-12-21):

- the rules file ``<project>/.cursor/rules/apothem-rules.mdc``, the desktop
  app's project rules folder; the terminal app also reads ``.mdc`` files placed
  directly in that folder, and loads one with ``alwaysApply: true`` in full
  (https://docs.grok.com/build/agents-window/rules,
  https://docs.grok.com/build/features/project-rules);
- Apothem's agents as subagents, one Markdown file each, in
  ``<project>/.cursor/agents/`` for the desktop app and in
  ``<project>/.grok/agents/`` for the terminal app, which does not read
  ``.cursor/agents/`` (the ``grok_build_agents`` mode,
  https://docs.grok.com/build/agents-window/subagents). On a name clash the
  desktop app keeps the ``.cursor/`` copy, so it shows each agent once;
- one hook (sessionStart) in ``<project>/.cursor/hooks.json``, the operator's own
  project hook file, which the merge adds to without disturbing their entries
  (the ``native_hooks`` mode). Its command runs the dispatcher in the support
  tree under ``<project>/.apothem/support/grok-build/hooks/`` with ``--contract
  grok-build`` (https://docs.grok.com/build/agents-window/hooks). The terminal
  app reads that file too (https://docs.grok.com/build/features/hooks), so no
  ``.grok/hooks/`` file is written. Grok Build also loads the hooks the Claude
  Code install wrote (see :mod:`apothem.lib.install_advisories`). It writes no
  user-level hooks file.

Ahead of the project files the install also writes the user-level folders: the
skills and the commands wrapped as skills in ``~/.agents/skills/``, the one
skills folder both apps read, and the rules and templates corpus they cite in
``~/.config/apothem/``. Those folders sit in the user home, not in the project,
and every Apothem install that names one writes the same bytes; the install
ledger decides which uninstall removes it.

The adapter opts into the project-scope contract via
``requires_project = True``; the CLI rejects an install / update /
uninstall / verify invocation that omits ``--project <path>``. Delegates
install logic to :mod:`apothem.harnesses.grok_build.install`, which consumes
the canonical propagation manifest at
``src/apothem/lib/propagation-manifest.yaml``.
"""

from __future__ import annotations

from apothem.harnesses._shared.wrapper_factories import make_project_scope_adapter
from apothem.harnesses.grok_build.install import install as _install
from apothem.harnesses.grok_build.install import plan as _plan
from apothem.harnesses.grok_build.uninstall import (
    RELATIVE_TARGET as _SENTINEL_RELATIVE,
)
from apothem.harnesses.grok_build.uninstall import uninstall as _uninstall
from apothem.harnesses.grok_build.update import update as _update
from apothem.harnesses.grok_build.verify import verify as _verify

# The sentinel relative path used by ``output_path`` for display purposes only
# and joined onto ``--project`` by ``resolve_output_path``. Sourced from
# ``uninstall`` so the target path and the uninstall project-root derivation
# share one definition.

GrokBuildAdapter = make_project_scope_adapter(
    "grok-build",
    error_label="grok_build",
    relative_target=_SENTINEL_RELATIVE,
    install_fn=_install,
    plan_fn=_plan,
    uninstall_fn=_uninstall,
    update_fn=_update,
    verify_fn=_verify,
    class_name="GrokBuildAdapter",
)
