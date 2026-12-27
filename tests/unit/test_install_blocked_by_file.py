"""A file where an install needs a folder stops it with the path to move.

The user reads which file is in the way instead of a traceback, and what the
install wrote before it got there is undone. A preview says the same.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.cli._helpers import _refused_by_system
from apothem.harnesses._shared import install_driver_materialize
from apothem.lib import install_ledger
from apothem.lib.hermes_home import hermes_home


def _left(folder: Path) -> list[str]:
    """Return each path under *folder* but Apothem's records and the profile."""
    return sorted(
        path.relative_to(folder).as_posix()
        for path in folder.rglob("*")
        if not {".apothem", ".config"} & set(path.relative_to(folder).parts)
    )


#: The harness, and the path a file is at: below the home or the project. The
#: Hermes folder is elsewhere on Windows, so its own lookup gives it.
_BLOCKED = [
    pytest.param("codex", "home/.codex", id="tool-folder"),
    pytest.param("codex", "home/.codex/agents", id="agents-folder"),
    pytest.param("codex", "home/.agents", id="shared-folder"),
    pytest.param("hermes", "hermes/", id="native-config-folder"),
    pytest.param("qwen-code", "home/.qwen/agents", id="after-the-native-config"),
    pytest.param("qwen-code", "home/.qwen/skills", id="skills-folder"),
    pytest.param("windsurf", "project/.devin", id="project-tool-folder"),
    pytest.param("windsurf", "project/.devin/agents", id="project-folder"),
    pytest.param("windsurf", "project/.devin/rules", id="anchor-folder"),
]


@pytest.mark.parametrize("preview", [False, True], ids=["install", "dry-run"])
@pytest.mark.parametrize(
    ("harness", "blocker"),
    [
        *_BLOCKED,
        pytest.param("codex", "home/.apothem", id="record-folder"),
        pytest.param("qwen-code", "home/.apothem", id="record-folder-native-config"),
    ],
)
def test_a_file_in_the_way_is_named_and_nothing_stays(
    harness: str,
    blocker: str,
    preview: bool,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    project = tmp_path / "project"
    project.mkdir()
    place, _, rest = blocker.partition("/")
    folders = {
        "home": Path.home(),
        "project": project,
        "hermes": hermes_home(Path.home()),
    }
    in_the_way = folders[place] / rest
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
            *(["--dry-run"] if preview else []),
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


def test_a_missing_permission_is_not_called_a_file_in_the_way(tmp_path: Path) -> None:
    """The refused path is a file, as it should be: moving it would not help."""
    settings = tmp_path / "settings.json"
    settings.write_text("{}", encoding="utf-8")

    said = _refused_by_system(PermissionError(13, "Permission denied", str(settings)))

    assert "not a folder" not in f"{said['reason']} {said['fix']}"
    assert str(settings) in str(said["reason"])


def test_a_preview_the_system_stops_names_the_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``diff`` reads folders it may have no permission for (``~/.agents``, say)."""
    project = tmp_path / "project"
    project.mkdir()
    assert CliRunner().invoke(main, ["profile", "init"]).exit_code == 0
    locked = str(Path.home() / ".agents" / "skills")

    def refuse(*_args: object, **_kwargs: object) -> None:
        raise PermissionError(13, "Permission denied", locked)

    monkeypatch.setattr(install_driver_materialize, "_validate_install_plan", refuse)
    args = ["--harness", "windsurf", "--project", str(project), "--format", "json"]

    result = CliRunner().invoke(main, ["diff", *args])

    error = json.loads(result.stdout)["error"]
    assert result.exit_code == 1, result.output
    assert locked in error["reason"]
    assert "you can read it" in error["fix"]
