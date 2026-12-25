"""Every staged command cites the stage-files rule it follows.

``rules/stage-files.md`` says each stage of a long piece of work writes the
file the next stage reads. The commands that run those stages (``/plan``,
each ``/plan-*`` stage and ``/goal``) name the rule, and so does the
``incident-runbook`` skill, so a reader of any one finds the discipline it
follows.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

import pytest

_SRC: Final[Path] = Path(__file__).resolve().parents[2] / "src" / "apothem"
_COMMANDS: Final[Path] = _SRC / "commands"
_CITATION: Final[str] = "rules/stage-files.md"

_STAGED_COMMANDS: Final[tuple[Path, ...]] = (
    _COMMANDS / "plan.md",
    *sorted(_COMMANDS.glob("plan-*.md")),
    _COMMANDS / "goal.md",
    _COMMANDS / "release.md",
)

_STAGED_SKILLS: Final[tuple[Path, ...]] = (
    _SRC / "skills" / "incident-runbook" / "SKILL.md",
)


def test_the_staged_command_set_is_complete() -> None:
    names = {path.name for path in _STAGED_COMMANDS}
    assert "plan.md" in names
    assert "goal.md" in names
    assert len([name for name in names if name.startswith("plan-")]) == 10


@pytest.mark.parametrize(
    "path",
    [*_STAGED_COMMANDS, *_STAGED_SKILLS],
    ids=lambda path: f"{path.parent.name}/{path.name}",
)
def test_staged_work_cites_the_stage_files_rule(path: Path) -> None:
    assert _CITATION in path.read_text(encoding="utf-8"), (
        f"{path.name} runs staged work but does not cite {_CITATION}"
    )


def test_the_rule_names_the_signal_file_and_this_test() -> None:
    rule = (_SRC / "rules" / "stage-files.md").read_text(encoding="utf-8")
    assert ".apothem/signals.md" in rule
    assert "tests/unit/test_stage_file_citations.py" in rule
    assert "**Model**" in rule
