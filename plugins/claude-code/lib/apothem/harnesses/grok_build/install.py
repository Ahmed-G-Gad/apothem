"""Install logic for the Grok Build harness adapter.

Materializes Apothem into the operator-supplied project root for both Grok
Build apps. The desktop app's project rules live in
``<project>/.cursor/rules/*.mdc`` (https://docs.grok.com/build/agents-window/rules),
and the terminal app reads the ``.mdc`` files placed directly in that folder
too (https://docs.grok.com/build/features/project-rules), so one rules file
serves both.

The propagation contract is declared in the canonical manifest at
``src/apothem/lib/propagation-manifest.yaml`` under the ``grok_build`` key (a
``sentinel_merge`` operation targeting
``${PROJECT_ROOT}/.cursor/rules/apothem-rules.mdc``, two apothem-owned
``grok_build_agents`` operations targeting ``${PROJECT_ROOT}/.cursor/agents/``
for the desktop app and ``${PROJECT_ROOT}/.grok/agents/`` for the terminal app,
an apothem-owned support tree for the hook scripts at
``${PROJECT_ROOT}/.apothem/support/grok-build/hooks/`` and an operator-owned
``native_hooks`` operation targeting ``${PROJECT_ROOT}/.cursor/hooks.json``,
preceded by the user-level entries that install the skills in
``~/.agents/skills/`` and the rules and templates corpus in
``~/.config/apothem/``) and applied by the shared driver at
``apothem.harnesses._shared.install_driver``. The ``${PROJECT_ROOT}``
placeholder is substituted with the operator-supplied ``--project <path>`` value
the CLI threads through; absence of ``--project`` is rejected upstream at
``apothem.cli._materialize`` via the ``requires_project`` opt-in. The
``${USER_HOME}`` placeholder is the user home, and the folders under it are
shared with every other install that names them.

The hook registration is the ``sessionStart`` bootstrap, the one hook version 1
registers (https://docs.grok.com/build/agents-window/hooks, retrieved
2026-12-21). Its command runs the dispatcher with the install-resolved
interpreter, the ``${PYTHON_BIN}`` token, and the ``${CALL_OP}`` token that
:func:`python_call_tokens` resolves with it: ``& `` on a Windows host, where the
desktop app hands the command to PowerShell, and nothing elsewhere. Both are
resolved once, before anything is written, so a host with no usable CPython
aborts the install with nothing on disk. The update inherits the same
rendering. The uninstall renders without those tokens, so it finds Apothem's
hook by the dispatcher its command runs, not by the file's text.
``.cursor/hooks.json`` is the operator's file: the merge keeps their entries and
keys, and a file it cannot merge into without damage is refused.
"""

from __future__ import annotations

from apothem.harnesses._shared.wrapper_factories import (
    make_project_scope_install,
    make_project_scope_plan,
    python_call_tokens,
)

# Manifest harness key for this adapter.
_HARNESS_NAME: str = "grok_build"

install = make_project_scope_install(
    _HARNESS_NAME,
    error_message=(
        "grok_build adapter requires --project <path>; CLI must thread it through"
    ),
    content_tokens=python_call_tokens,
)

plan = make_project_scope_plan(_HARNESS_NAME)
