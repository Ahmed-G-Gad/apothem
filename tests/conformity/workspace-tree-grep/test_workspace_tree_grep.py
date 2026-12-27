"""Tests for the whole-workspace layout check (workspace-tree-grep)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from apothem.conformity import workspace_tree_grep as grep


def _workspace(root: Path) -> Path:
    """Create a ``.apothem`` folder that passes the check and return it."""
    workspace = root / ".apothem"
    for name in ("plans", "goals/auth", "traces", "adopted/2026-12-22", "handoffs"):
        (workspace / name).mkdir(parents=True)
    (workspace / "open-items.md").write_text("- [ ] x\n", encoding="utf-8")
    (workspace / "signals.md").write_text("- x\n", encoding="utf-8")
    (workspace / "traces" / "run-1.jsonl").write_text("{}\n", encoding="utf-8")
    (workspace / "handoffs" / "auth.md").write_text("# h\n", encoding="utf-8")
    return workspace


def test_a_canonical_workspace_passes(tmp_path: Path) -> None:
    _workspace(tmp_path)

    result = grep.check(tmp_path)

    assert result.passed, result.findings
    assert result.files_inspected > 0


def test_no_workspace_is_an_empty_scope(tmp_path: Path) -> None:
    result = grep.check(tmp_path)

    assert result.passed
    assert result.files_inspected == 0


@pytest.mark.parametrize(
    ("relative", "is_dir", "needle"),
    [
        ("goal-spec.md", False, "not part of the workspace layout"),
        ("goal", True, "not part of the workspace layout"),
        ("goals/state.md", False, "goals/ holds folders only"),
        ("adopted/today", True, "YYYY-MM-DD"),
        ("traces/run.txt", False, "traces/ holds files"),
        ("handoffs/notes.txt", False, "handoffs/ holds files"),
        ("open-items.md/x", False, "expected a file"),
    ],
)
def test_entries_outside_the_layout_are_reported(
    tmp_path: Path, relative: str, is_dir: bool, needle: str
) -> None:
    workspace = _workspace(tmp_path)
    if relative.startswith("open-items.md/"):
        (workspace / "open-items.md").unlink()
    target = workspace / relative
    if is_dir:
        target.mkdir(parents=True)
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("x\n", encoding="utf-8")

    result = grep.check(tmp_path)

    assert not result.passed
    assert any(needle in finding.detail for finding in result.findings)


def test_the_cli_is_advisory(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    workspace = _workspace(tmp_path)
    (workspace / "stray.md").write_text("x\n", encoding="utf-8")

    code = grep._main(["workspace-tree-grep", str(tmp_path)])

    payload = json.loads(capsys.readouterr().out)
    assert code == 0
    assert payload["advisory"] is True
    assert payload["passed"] is False
