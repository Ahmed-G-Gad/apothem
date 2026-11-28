# SPDX-License-Identifier: MIT

"""The Claude Code hooks stay fail-open, and the pin says why.

Claude Code lets a hook set ``onFailure: "block"`` so that a hook which cannot
start, exits with an unexpected code or times out blocks the action
(https://code.claude.com/docs/en/hooks#block-the-action-when-a-hook-fails,
retrieved 2026-11-28; v2.1.295 or later). Decided 2026-11-28: Apothem's
blocking PreToolUse guards leave it unset. These tests keep the settings
template and the pin's record of that choice in step.
"""

from __future__ import annotations

import json
from pathlib import Path

_HARNESS = (
    Path(__file__).resolve().parents[2]
    / "src"
    / "apothem"
    / "harnesses"
    / "claude_code"
)


def _hooks() -> list[dict[str, object]]:
    settings = json.loads((_HARNESS / "templates" / "settings.json").read_text("utf-8"))
    return [
        hook
        for groups in settings["hooks"].values()
        for group in groups
        for hook in group["hooks"]
    ]


def test_the_template_has_pre_tool_use_guards() -> None:
    settings = json.loads((_HARNESS / "templates" / "settings.json").read_text("utf-8"))
    assert settings["hooks"]["PreToolUse"]


def test_no_hook_sets_on_failure() -> None:
    assert not [hook for hook in _hooks() if "onFailure" in hook]


def test_the_pin_records_the_option_its_version_and_the_reason() -> None:
    pin = " ".join((_HARNESS / "STANDARD-CONVENTION-PIN.md").read_text("utf-8").split())
    assert "`onFailure`" in pin
    assert "v2.1.295" in pin
    assert "fail-open" in pin
    assert "hooks#block-the-action-when-a-hook-fails" in pin
