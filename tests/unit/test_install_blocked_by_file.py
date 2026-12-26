"""A file where an install needs a folder stops it with the path to move.

The user reads which file is in the way instead of a traceback, and what the
install wrote before it got there is undone.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.lib import install_ledger


def _left(folder: Path) -> list[str]:
    """Return each path under *folder* but Apothem's records and the profile."""
    return sorted(
        path.relative_to(folder).as_posix()
        for path in folder.rglob("*")
        if not {".apothem", ".config"} & set(path.relative_to(folder).parts)
    )


@pytest.mark.parametrize(
    ("harness", "blocker"),
    [
        pytest.param("codex", "home/.codex", id="tool-folder"),
        pytest.param("codex", "home/.codex/agents", id="agents-folder"),
        pytest.param("codex", "home/.agents", id="shared-folder"),
        pytest.param("codex", "home/.apothem", id="record-folder"),
        pytest.param("qwen-code", "home/.apothem", id="record-folder-native-config"),
        pytest.param("qwen-code", "home/.qwen/agents", id="after-the-native-config"),
        pytest.param("windsurf", "project/.devin/agents", id="project-folder"),
    ],
)
def test_a_file_in_the_way_is_named_and_nothing_stays(
    harness: str,
    blocker: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    project = tmp_path / "project"
    project.mkdir()
    place, _, rest = blocker.partition("/")
    in_the_way = (Path.home() if place == "home" else project) / rest
    in_the_way.parent.mkdir(parents=True, exist_ok=True)
    in_the_way.write_text("mine\n", encoding="utf-8")
    monkeypatch.setenv("APOTHEM_INCLUDE_ABSENT", "1")
    # The records sit where a user has them, not in the suite's own folder.
    records = Path.home() / ".apothem" / "state"
    monkeypatch.setattr(install_ledger, "STATE_ROOT", records)
    before = _left(Path.home()) + _left(project)

    result = CliRunner().invoke(
        main,
        [
            "install",
            "--harness",
            harness,
            "--project",
            str(project),
            "--format",
            "json",
        ],
    )

    assert result.exit_code == 1, result.output
    error = json.loads(result.stdout)["error"]
    assert error["code"] == "materialization.failed"
    said = f"{error['reason']} {error['fix']}"
    assert str(in_the_way) in said
    assert "not a folder" in said
    assert "run the command again" in said
    assert "files_written" not in error or error["files_written"] == []
    assert in_the_way.read_text(encoding="utf-8") == "mine\n"
    assert _left(Path.home()) + _left(project) == before
