"""Apothem harness adapter for muse_code — project-scope install.

Muse Code (Meta, executable ``muse``) loads project instructions by walking up
from the workspace root to the nearest ``.git`` folder and, in each folder,
reading the first file that exists of ``AGENTS.md``, ``CLAUDE.md``,
``.agents/AGENTS.md`` and ``.claude/CLAUDE.md``
(https://dev.meta.ai/docs/muse-code/configuration, retrieved 2026-12-21). The
adapter writes its sentinel-delimited managed block into
``<project>/.agents/AGENTS.md``: the project ``AGENTS.md`` already carries the
Kimi Code install's block, and a file holds one Apothem block, so the two
installs would replace each other's block there. The install warns when a
project ``AGENTS.md`` or ``CLAUDE.md`` hides ``.agents/AGENTS.md`` from Muse Code
(see :mod:`apothem.harnesses.muse_code.install`).

Ahead of the project file the install writes the user-level folders: the skills
and the commands wrapped as skills in ``~/.agents/skills/``, a folder Muse Code
documents as a user skills folder
(https://dev.meta.ai/docs/muse-code/extending) and that the Codex, GitHub
Copilot, Windsurf and Zed installs write with the same bytes, and the rules and
templates corpus they cite in ``~/.config/apothem/``. The install ledger decides
which uninstall removes those folders.

The adapter writes no agents, hooks or MCP servers. Muse Code documents that a
JSON agent definition with a key it does not know is invalid, says nothing of
unknown keys in Markdown agent files, and documents no tool names, so the tool
limits of Apothem's agents cannot be carried over; its hook file schema is not
documented; and ``mcp_servers`` lives in the user's own
``~/.config/muse/settings.json``, which the adapter leaves alone.

The adapter opts into the project-scope contract via ``requires_project =
True``; the CLI rejects an install / update / uninstall / verify invocation that
omits ``--project <path>``.
"""

from __future__ import annotations

from apothem.harnesses._shared.wrapper_factories import make_project_scope_adapter
from apothem.harnesses.muse_code.install import install as _install
from apothem.harnesses.muse_code.install import plan as _plan
from apothem.harnesses.muse_code.uninstall import RELATIVE_TARGET as _SENTINEL_RELATIVE
from apothem.harnesses.muse_code.uninstall import uninstall as _uninstall
from apothem.harnesses.muse_code.update import update as _update
from apothem.harnesses.muse_code.verify import verify as _verify

MuseCodeAdapter = make_project_scope_adapter(
    "muse-code",
    error_label="muse_code",
    relative_target=_SENTINEL_RELATIVE,
    install_fn=_install,
    plan_fn=_plan,
    uninstall_fn=_uninstall,
    update_fn=_update,
    verify_fn=_verify,
    class_name="MuseCodeAdapter",
)
