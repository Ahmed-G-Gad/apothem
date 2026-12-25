"""Install Claude Code with the bare layout earlier releases wrote.

Earlier releases copied skills, agents and output styles straight into
``~/.claude/skills/``, ``~/.claude/agents/`` and ``~/.claude/output-styles/``.
The current install writes them in the Apothem plugin instead and lists those
entries as ``retired`` in the propagation manifest. Tests of the uninstall
record and its safety rules use the bare layout: it gives them plain folders
of Apothem files under the harness root, and it is what a user upgrading from
an earlier release has on disk.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from apothem.harnesses._shared import install_driver
from apothem.lib import harness_builtin_names
from apothem.lib.propagation import HarnessRules, load_manifest


def bare_claude_rules() -> HarnessRules:
    """Return the Claude Code rules with the retired entries installed again.

    They go back where earlier releases listed them, before the ``rules/``
    entry, so an install and an uninstall walk the folders in that order.
    """
    current = load_manifest()["claude_code"]
    install = list(current.install)
    at = next(i for i, entry in enumerate(install) if entry.source == "rules/")
    install[at:at] = current.retired
    return replace(current, install=install, retired=[])


def use_bare_claude_layout(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every Claude Code install and uninstall in this test use the bare layout.

    The names Claude Code uses for its own commands are cleared too, as the
    earlier releases did not leave them out.
    """
    earlier = bare_claude_rules()
    monkeypatch.setitem(
        harness_builtin_names._BUILTIN_NAMES, "claude_code", frozenset()
    )
    monkeypatch.setattr(
        install_driver,
        "load_rules",
        lambda name: earlier if name == "claude_code" else load_manifest()[name],
    )
