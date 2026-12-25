"""Tests for the hook behaviors the profile's ``orchestration.limits`` drive.

* The compaction tracker's save-state and compact points come from
  ``limits.save_state_at_percent`` and ``limits.compact_at_percent``; ``null``
  turns a point off, and both off silences the tracker.
* A PreToolUse invocation where no guard fires answers the bare ``{}``.
* The plugin's hook table gives every PreToolUse entry 30 seconds and registers
  the usage pause on every tool.
"""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import pytest

_HOOKS_DIR = Path(__file__).resolve().parents[2] / "src" / "apothem" / "hooks"
for _path in (_HOOKS_DIR, _HOOKS_DIR / "lib"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import emit_hook_context as ehc  # noqa: E402
import orchestration_settings as orch  # noqa: E402
import proactive_compaction_tracker as pct  # noqa: E402
import state_dir  # noqa: E402

from apothem.lib.plugin_tree import _PLUGIN_HOOK_ENTRIES  # noqa: E402


@pytest.fixture
def profile(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    monkeypatch.setenv(state_dir.OVERRIDE_ENV, str(tmp_path / "state"))
    path = tmp_path / "profile.yaml"
    monkeypatch.setattr(orch, "profile_path", lambda: path)
    return path


def test_default_points_without_a_profile(profile: Path) -> None:
    assert pct.resolve_context_points() == pct.ContextPoints(0.5, 0.75)


def test_points_come_from_the_profile(profile: Path) -> None:
    profile.write_text(
        "orchestration:\n  limits:\n    save_state_at_percent: 40\n"
        "    compact_at_percent: 60\n",
        encoding="utf-8",
    )
    points = pct.resolve_context_points()
    assert points == pct.ContextPoints(0.4, 0.6)
    assert pct.advisory_level(45_000, 100_000, 0, points) == 1
    assert pct.advisory_level(61_000, 100_000, 1, points) == 2
    assert pct.advisory_level(39_000, 100_000, 0, points) is None


def test_a_null_point_never_fires() -> None:
    points = pct.ContextPoints(save_state=None, compact_now=0.75)
    assert pct.advisory_level(60_000, 100_000, 0, points) is None
    assert pct.advisory_level(80_000, 100_000, 0, points) == 2
    assert pct.advisory_level(300_000, None, 0, pct.ContextPoints(None, None)) is None


def test_both_points_off_silences_the_tracker(
    profile: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    profile.write_text(
        "orchestration:\n  limits:\n    save_state_at_percent: null\n"
        "    compact_at_percent: null\n",
        encoding="utf-8",
    )
    monkeypatch.setenv(pct.TOOL_THRESHOLD_ENV, "1")
    assert pct.evaluate({"session_id": "s", "tool_response": "x"}) == {}


def test_pretooluse_with_no_guard_firing_answers_empty_object(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    message = tmp_path / "silent.md"
    message.write_text("", encoding="utf-8")
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps({"tool_name": "Write"})))
    ehc.run_hook_entry("PreToolUse", [str(message)], False)
    assert json.loads(capsys.readouterr().out) == {}


def test_plugin_pretooluse_entries_allow_thirty_seconds() -> None:
    pre = [entry for entry in _PLUGIN_HOOK_ENTRIES if entry[0] == "PreToolUse"]
    assert pre
    assert all(entry[2] == 30 for entry in pre)
    assert ("PreToolUse", "*", 30, ("pretooluse-usage-pause",), False) in pre


def test_shipped_hook_configs_allow_thirty_seconds_for_pretooluse() -> None:
    src = _HOOKS_DIR.parent
    for path in (
        src / "hooks" / "hooks.json",
        src / "harnesses" / "claude_code" / "templates" / "settings.json",
        src / "harnesses" / "codex" / "templates" / "hooks.json",
    ):
        config = json.loads(path.read_text(encoding="utf-8"))
        for group in config["hooks"]["PreToolUse"]:
            for hook in group["hooks"]:
                assert hook["timeout"] == 30, (path, group.get("matcher"))
