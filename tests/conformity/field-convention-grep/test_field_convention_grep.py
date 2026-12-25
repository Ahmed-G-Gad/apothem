"""Tests for the style-ban report (field-convention-grep)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from apothem.conformity import field_convention_grep as grep


@pytest.mark.parametrize(
    ("text", "match"),
    [
        ("- No em dashes.", "No em dashes"),
        ("Do not use semicolons in prose.", "Do not use semicolons"),
        ("Papers MUST use APA style.", "MUST use APA style"),
        ("Never write in the\n\nAlways use sentence case.", "Always use sentence case"),
        ("The passive voice is forbidden.", "The passive voice is forbidden"),
        ("Code must use camelCase.", "must use camelCase"),
    ],
)
def test_a_ban_with_no_default_or_reason_is_reported(text: str, match: str) -> None:
    assert [f.match for f in grep.check_text(text, "x.md")] == [match]


@pytest.mark.parametrize(
    "text",
    [
        "- By default no em dashes.",
        "- No em dashes, because the venue's guide bans them.",
        "- No emojis unless the user asks for them.",
        "Always use sentence case\nexcept in a title page.",
        "## Defaults\n\n- No semicolons.",
        "Do not flag `no semicolons` as a rule.",
        'The guide says "never use semicolons" and means it.',
        "```text\nNo em dashes.\n```",
        "Guides differ on semicolons and em dashes.",
        "There is no rule on semicolons.",
        "- MUST NOT use emoji as icons.",
        "Use a third-person reference, never a first-person one.",
        "Never log a secret.",
        "Always read the em dash rule of the venue.",
    ],
)
def test_a_grounded_or_unrelated_sentence_is_quiet(text: str) -> None:
    assert grep.check_text(text, "x.md") == []


def test_the_line_number_is_the_one_of_the_ban() -> None:
    text = "# Title\n\nA paragraph that goes on\nand says no emojis.\n"
    assert [f.line for f in grep.check_text(text, "x.md")] == [4]


def test_the_sweep_reads_the_four_folders_and_is_advisory(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    for name in (*grep.SCOPE_DIRS, "templates"):
        folder = tmp_path / "src" / "apothem" / name
        folder.mkdir(parents=True)
        (folder / "a.md").write_text("No semicolons.\n", encoding="utf-8")

    assert grep._main(["x", str(tmp_path)]) == 0

    report = json.loads(capsys.readouterr().out)
    assert report["advisory"] is True
    assert report["passed"] is False
    assert report["inspected"] == len(grep.SCOPE_DIRS)
    assert {f["path"].split("/")[2] for f in report["findings"]} == set(grep.SCOPE_DIRS)


def test_a_project_without_the_folders_is_an_expected_empty_scope(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert grep._main(["x", str(tmp_path)]) == 0
    assert json.loads(capsys.readouterr().out)["empty_scope_expected"] is True
