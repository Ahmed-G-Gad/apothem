"""Every harness's model, effort and planning controls: data, docs page and block."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import pytest

from apothem.lib.harness_model_controls import (
    MODEL_CONTROLS,
    ModelControls,
    control_lines,
)
from apothem.lib.harness_registry import iter_harness_entries
from apothem.lib.profile_projection import project

_REPO = Path(__file__).resolve().parents[2]
_PAGE = (
    _REPO / "site" / "content" / "docs" / "reference" / "model-routing.mdx"
).read_text(encoding="utf-8")
_IDS = sorted(MODEL_CONTROLS)
_UNSET = (
    "pass a family this tool offers for such work when it costs less than the model in"
    " use, else pass none"
)


def _values(controls: ModelControls) -> tuple[str | None, ...]:
    return (controls.effort, controls.planning, controls.choice, controls.subagent)


def _page_rows() -> dict[str, list[str]]:
    """Return the first table's cells after the harness name, keyed by that name."""
    section = _PAGE.split("## What each harness offers", 1)[1].split("\n###", 1)[0]
    rows: dict[str, list[str]] = {}
    for line in section.splitlines():
        cells = [cell.strip() for cell in line.strip("|").split(" | ")]
        if line.startswith("| ") and cells[0] not in {"Harness", "---"}:
            rows[cells[0]] = cells[1:]
    return rows


def test_every_registered_harness_has_a_row() -> None:
    assert set(MODEL_CONTROLS) == {entry.public_id for entry in iter_harness_entries()}


@pytest.mark.parametrize("harness_id", _IDS)
def test_values_fit_a_table_cell_and_carry_a_read_date(harness_id: str) -> None:
    controls = MODEL_CONTROLS[harness_id]
    assert date.fromisoformat(controls.read)
    assert controls.page is None or controls.page.startswith("https://")
    for value in _values(controls):
        assert value is None or not re.search(r"[|\n]|\.$|^\s|\s$", value), value


@pytest.mark.parametrize("harness_id", _IDS)
def test_the_docs_page_shows_the_row(harness_id: str) -> None:
    controls = MODEL_CONTROLS[harness_id]
    entry = next(e for e in iter_harness_entries() if e.public_id == harness_id)
    expected = [
        "—" if value is None else value[0].upper() + value[1:]
        for value in _values(controls)
    ]
    expected.append(controls.read)
    first_word = entry.display_name.split(" (")[0].replace("-", "").casefold()
    row = {
        name: cells
        for name, cells in _page_rows().items()
        if first_word in name.split("](")[0].replace("-", "").casefold()
    }
    assert list(row.values()) == [expected]
    if controls.page:
        assert next(iter(row)).endswith(f"]({controls.page})")


@pytest.mark.parametrize("harness_id", _IDS)
def test_the_managed_block_names_the_controls(harness_id: str) -> None:
    lines = control_lines(harness_id)
    body = project({}, harness_id).managed_block_body
    assert lines == [line for line in body.splitlines() if line in lines]


def test_with_the_blender_off_the_block_gives_no_routing_advice() -> None:
    routing = {"tiers": {"fast": "a"}}
    profile = {"orchestration": {"blender": False, "routing": routing}}
    lines = project(profile, "claude-code").managed_block_body.splitlines()
    assert not set(control_lines("claude-code")) & set(lines)
    assert "- **Routing:** composite, effort-first; fast = a" in lines


def test_an_unknown_harness_has_no_lines() -> None:
    assert control_lines("no-such-harness") == []


@pytest.mark.parametrize(
    ("tiers", "expected"),
    [
        ({}, f"no model set for fast, balanced, deep, peak ({_UNSET})"),
        (
            {"balanced": "b", "deep": "c"},
            f"balanced = b, deep = c, peak = c; no model set for fast ({_UNSET})",
        ),
        (
            {"fast": "a", "balanced": "b", "deep": "c"},
            "fast = a, balanced = b, deep = c, peak = c",
        ),
        (
            {"fast": "a", "balanced": "b", "deep": "c", "peak": "d"},
            "fast = a, balanced = b, deep = c, peak = d",
        ),
    ],
)
def test_the_block_says_which_model_each_tier_runs_on(
    tiers: dict[str, str], expected: str
) -> None:
    profile = {"orchestration": {"routing": {"tiers": tiers}}}
    body = project(profile, "zed").managed_block_body
    assert f"- **Routing:** composite, effort-first; {expected}\n" in body
