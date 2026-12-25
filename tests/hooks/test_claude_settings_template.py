"""The Claude Code settings template: attribution and hook time limits.

``attribution`` is Claude Code's documented switch for the text it adds to
commits and pull requests (settings reference, read 2026-12-21). The template
sets each field to its "add nothing" value in the object form, which every
supported Claude Code version reads; the bare ``false`` form needs v2.1.281 or
later, and an earlier version would skip the whole settings file. The
deprecated ``includeCoAuthoredBy`` key is not used.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
_TEMPLATE = (
    _ROOT
    / "src"
    / "apothem"
    / "harnesses"
    / "claude_code"
    / "templates"
    / "settings.json"
)
_COPILOT = (
    _ROOT
    / "src"
    / "apothem"
    / "harnesses"
    / "github_copilot"
    / "templates"
    / "apothem-hooks.json"
)


def _settings() -> dict[str, object]:
    data = json.loads(_TEMPLATE.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def test_attribution_adds_nothing_in_the_object_form() -> None:
    assert _settings()["attribution"] == {"commit": "", "pr": "", "sessionUrl": False}


def test_the_deprecated_switch_is_not_used() -> None:
    assert "includeCoAuthoredBy" not in _settings()


@pytest.mark.parametrize("event", ["PostToolUse", "PostToolUseFailure"])
def test_after_tool_hooks_are_async_with_a_cap(event: str) -> None:
    # Claude Code runs these in the background and enforces no time limit on
    # them once they run; Grok Build and Devin Local read this file and run its
    # hooks in the foreground, where a cold Python start on a busy Windows
    # computer can pass 10 seconds, so they get the 30 every other hook has.
    hooks = _settings()["hooks"]
    assert isinstance(hooks, dict)
    for group in hooks[event]:
        for hook in group["hooks"]:
            assert hook["async"] is True, hook
            assert hook["timeout"] == 30, hook


def test_every_synchronous_hook_gets_at_least_thirty_seconds() -> None:
    hooks = _settings()["hooks"]
    assert isinstance(hooks, dict)
    for groups in hooks.values():
        for group in groups:
            for hook in group["hooks"]:
                if hook.get("async") is not True:
                    assert hook["timeout"] >= 30, hook


def test_copilot_post_tool_use_gets_thirty_seconds() -> None:
    data = json.loads(_COPILOT.read_text(encoding="utf-8"))
    for entry in data["hooks"]["postToolUse"]:
        assert entry["timeoutSec"] >= 30


def test_install_merge_keeps_the_users_attribution() -> None:
    from apothem.harnesses._shared.install_driver_jsonmerge import (
        _merge_json_settings,
    )

    template = _settings()
    user = {"attribution": {"commit": "Reviewed-by: Sam", "sessionUrl": True}}
    merged = _merge_json_settings(user, template)
    assert isinstance(merged, dict)
    # The user's own values stay; only the field the user left unset is filled.
    assert merged["attribution"] == {
        "commit": "Reviewed-by: Sam",
        "sessionUrl": True,
        "pr": "",
    }


def test_install_leaves_attribution_out_beside_the_older_switch(
    tmp_path: Path,
) -> None:
    """``attribution`` would overrule the value the user set in the older key."""
    from apothem.harnesses._shared.install_driver_jsonmerge import (
        _merge_json_settings,
    )
    from apothem.harnesses._shared.install_driver_ownership import (
        _merge_native_content,
    )

    user = {"includeCoAuthoredBy": True}
    merged = _merge_json_settings(user, _settings())
    assert isinstance(merged, dict)
    assert merged["includeCoAuthoredBy"] is True
    assert "attribution" not in merged

    # The path an install takes, and an update that finds the block an earlier
    # install added beside the older switch.
    content = _TEMPLATE.read_text(encoding="utf-8")
    target = tmp_path / "settings.json"
    first = _merge_native_content(target, content, before=json.dumps(user))
    assert "attribution" not in json.loads(first.text)
    fresh = _merge_native_content(target, content, before=None)
    assert fresh.owned
    later = _merge_native_content(
        target,
        content,
        before=json.dumps({**json.loads(fresh.text), **user}),
        prior=fresh.owned,
    )
    assert "attribution" not in json.loads(later.text)


def test_install_merge_adds_attribution_when_absent() -> None:
    from apothem.harnesses._shared.install_driver_jsonmerge import (
        _merge_json_settings,
    )

    merged = _merge_json_settings({"model": "opus"}, _settings())
    assert isinstance(merged, dict)
    assert merged["model"] == "opus"
    assert merged["attribution"] == {"commit": "", "pr": "", "sessionUrl": False}
