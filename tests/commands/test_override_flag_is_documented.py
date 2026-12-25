"""Every command that accepts ``--override`` shows it where a user looks.

The flag works from the command's body, so a command can accept it while its
argument hint and its documentation page leave it out. These tests read the
three together.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[2]
_COMMANDS = _REPO / "src" / "apothem" / "commands"
_PAGES = _REPO / "site" / "content" / "docs" / "pipeline"
# "An explicit `--override` flag bypasses ..." or "`--override` bypasses ...".
_ACCEPTS = re.compile(r"`--override`(?: flag)? bypasses")


def _accepting_commands() -> list[str]:
    return sorted(
        path.stem
        for path in _COMMANDS.glob("*.md")
        if path.stem != "README" and _ACCEPTS.search(path.read_text(encoding="utf-8"))
    )


def test_the_plan_commands_are_found() -> None:
    assert {
        "plan-amend",
        "plan-audit",
        "plan-design",
        "plan-execute",
        "plan-generate",
        "plan-review",
        "plan-verify",
    } <= set(_accepting_commands())


@pytest.mark.parametrize("command", _accepting_commands())
def test_the_argument_hint_lists_override(command: str) -> None:
    text = (_COMMANDS / f"{command}.md").read_text(encoding="utf-8")
    hint = re.search(r"^argument-hint:.*$", text, re.MULTILINE)
    assert hint is not None, command
    assert "[--override]" in hint.group(0), command


@pytest.mark.parametrize("command", _accepting_commands())
def test_the_docs_page_shows_override_in_its_usage(command: str) -> None:
    page = (_PAGES / f"{command}.mdx").read_text(encoding="utf-8")
    usage = re.search(r"```text\n(/.*?)```", page, re.DOTALL)
    assert usage is not None, command
    assert "--override" in usage.group(1), command
    assert "--override" in page[usage.end() :], f"{command}: the flag is not explained"
