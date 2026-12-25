"""Apothem harness adapter for DeepSeek Harness (``dsh``) — raw propagation.

Propagates the Apothem convention surface into ``$DSH_HOME`` (default
``~/.dsh/``) per the canonical manifest at
``src/apothem/lib/propagation-manifest.yaml``. DeepSeek Harness reads
``$DSH_HOME/AGENTS.md`` as the first file of its user-global instruction
chain, so that file receives the shared profile as a sentinel-delimited
Apothem managed block, preserving operator prose outside the sentinels.
Skills, and command prompts wrapped as skills, go to the shared
``~/.agents/skills/`` folder, which DeepSeek Harness reads from its shared
agents root. Subagents and slash commands are plugin code in DeepSeek
Harness, so the helper definitions land under the Apothem support subtree
``$DSH_HOME/.apothem/support/`` and the anchor names them.
"""

from __future__ import annotations

from pathlib import Path

from apothem.harnesses._shared.wrapper_factories import make_user_scope_adapter
from apothem.harnesses.deepseek_harness.install import install as _install
from apothem.harnesses.deepseek_harness.install import plan as _plan
from apothem.harnesses.deepseek_harness.uninstall import uninstall as _uninstall
from apothem.harnesses.deepseek_harness.update import update as _update
from apothem.harnesses.deepseek_harness.verify import verify as _verify
from apothem.lib.dsh_home import dsh_home


def _dsh_home() -> Path:
    """Return the DeepSeek Harness home folder."""
    return dsh_home(Path.home())


DeepSeekHarnessAdapter = make_user_scope_adapter(
    "deepseek-harness",
    target_factory=lambda: _dsh_home() / "AGENTS.md",
    install_fn=_install,
    plan_fn=_plan,
    uninstall_fn=_uninstall,
    update_fn=_update,
    verify_fn=_verify,
    class_name="DeepSeekHarnessAdapter",
)
