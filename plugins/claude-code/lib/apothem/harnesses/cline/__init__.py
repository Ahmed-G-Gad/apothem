"""Apothem harness adapter for cline — user-scope install.

Materializes the Apothem rules surface for the open-source Cline CLI (``cline``)
at ``~/.cline/rules/apothem-rules.md``, a dedicated Apothem file in the global
rules folder Cline shares across its CLI, IDE extension and SDK, per
https://docs.cline.bot/getting-started/config.md and
https://docs.cline.bot/customization/cline-rules.md. A rule file with no
frontmatter is always active, so the file carries none. The ``CLINE_DIR``
environment variable replaces ``~/.cline/``, and the adapter follows it.
Rule files the operator wrote in that folder are never touched: Apothem writes
only its own ``apothem-rules.md``, and inside it only its managed block.

The adapter's harness root is the Cline folder itself (``~/.cline`` or
``$CLINE_DIR``), with the anchor at ``rules/apothem-rules.md`` under it, so
Apothem's working folder lands at ``~/.cline/.apothem/``, as it lands at
``~/.claude/.apothem/`` for Claude Code, and the rules folder holds only the
anchor. Every other cohort lands outside the rules folder. Ahead of the rules file the install
writes the user-level folders: the skills and the commands wrapped as skills in
the cross-tool ``~/.agents/skills/``, which Cline reads, and the rules,
templates and agent definitions they cite in ``~/.config/apothem/``. Cline
documents no file format for ``.cline/agents/``, so the agent definitions stay
reference files the rules file points at. Cline's hooks run as JavaScript or
TypeScript plugin code, and its ``hooks/`` folder has no documented file
format, so the adapter writes no hooks. ``global-settings.json`` and
``cline_mcp_settings.json`` stay operator-owned.

Delegates install logic to :mod:`apothem.harnesses.cline.install`, which
consumes the canonical propagation manifest at
``src/apothem/lib/propagation-manifest.yaml``.
"""

from __future__ import annotations

import os
from pathlib import Path

from apothem.harnesses._shared.wrapper_factories import make_user_scope_adapter
from apothem.harnesses.cline.install import harness_root as _harness_root
from apothem.harnesses.cline.install import install as _install
from apothem.harnesses.cline.install import plan as _plan
from apothem.harnesses.cline.uninstall import uninstall as _uninstall
from apothem.harnesses.cline.update import update as _update
from apothem.harnesses.cline.verify import verify as _verify

#: The environment variable that replaces Cline's ``~/.cline/`` folder.
CLINE_DIR_VARIABLE: str = "CLINE_DIR"

#: The Apothem rules file inside the Cline global rules folder.
RULES_FILE_NAME: str = "apothem-rules.md"


def cline_dir(home: Path) -> Path:
    """Return the Cline configuration folder of a user.

    ``CLINE_DIR`` replaces ``~/.cline`` when it holds more than blanks, and
    blanks around the value are dropped, as Cline does. A leading ``~`` stays as
    it is: the shell expands it before Cline sees the value, so a ``~`` that is
    still there names a folder of that name.

    Args:
        home: The user's home.

    Returns:
        The folder, as an absolute path when the variable names it.
    """
    configured = os.environ.get(CLINE_DIR_VARIABLE, "").strip()
    return Path(configured).absolute() if configured else home / ".cline"


def _rules_file() -> Path:
    """Return the Apothem rules file in the Cline global rules folder."""
    return cline_dir(Path.home()) / "rules" / RULES_FILE_NAME


ClineAdapter = make_user_scope_adapter(
    "cline",
    target_factory=_rules_file,
    install_fn=_install,
    plan_fn=_plan,
    uninstall_fn=_uninstall,
    update_fn=_update,
    verify_fn=_verify,
    class_name="ClineAdapter",
    root_of=_harness_root,
)
