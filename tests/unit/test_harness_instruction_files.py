"""Where each harness reads the standing instructions: data and docs page."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from apothem.lib.harness_instruction_files import (
    HOME_PATHS,
    INSTRUCTION_FILES,
    copies,
)
from apothem.lib.harness_registry import iter_harness_entries

_REPO = Path(__file__).resolve().parents[2]
_PAGE = (
    _REPO / "site" / "content" / "docs" / "reference" / "personal-instructions.mdx"
).read_text(encoding="utf-8")
_HOW = {
    "anchor": "In the installed file",
    "copy": "Private copy",
    "pointer": "Named in the project's file",
}
_NAMES = {entry.public_id: entry.display_name for entry in iter_harness_entries()}


def _page_rows() -> dict[str, list[str]]:
    """Return the table's cells after the harness name, keyed by the vendor link."""
    section = _PAGE.split("## Where each tool reads them", 1)[1].split("\n## ", 1)[0]
    rows: dict[str, list[str]] = {}
    for line in section.splitlines():
        if line.startswith("| ["):
            cells = [cell.strip() for cell in line.strip("|").split(" | ")]
            rows[cells[0].replace("Open", "Open-")] = cells[1:]
    return rows


def test_every_harness_with_a_file_of_its_own_has_a_row() -> None:
    assert set(_NAMES) - set(INSTRUCTION_FILES) == {"glm"}
    assert set(INSTRUCTION_FILES) <= set(_NAMES)
    assert len(_page_rows()) == len(INSTRUCTION_FILES)


@pytest.mark.parametrize("harness_id", sorted(INSTRUCTION_FILES))
def test_the_docs_page_shows_the_row(harness_id: str) -> None:
    entry = INSTRUCTION_FILES[harness_id]
    assert date.fromisoformat(entry.read)
    assert entry.page.startswith("https://")
    rows = [cells for name, cells in _page_rows().items() if entry.page in name]
    limit = "—" if entry.limit is None else f"{entry.limit:,} {entry.unit}"
    path = entry.path.removeprefix("<project>/")
    assert rows == [[_HOW[entry.carrier], f"`{path}`", limit, entry.read]]


@pytest.mark.parametrize("harness_id", sorted(INSTRUCTION_FILES))
def test_the_row_names_the_harness(harness_id: str) -> None:
    word = _NAMES[harness_id].split(" (")[0].replace("-", "").casefold()
    entry = INSTRUCTION_FILES[harness_id]
    name = next(name for name in _page_rows() if entry.page in name)
    assert word in name.split("](")[0].replace("-", "").casefold()


def test_a_project_file_never_holds_the_text() -> None:
    for harness_id, entry in INSTRUCTION_FILES.items():
        in_project = entry.path.startswith("<project>/")
        assert in_project == (entry.carrier == "pointer"), harness_id


def test_the_copies_are_the_home_paths_an_install_may_write() -> None:
    expected = {h for h, entry in INSTRUCTION_FILES.items() if entry.carrier == "copy"}
    assert set(copies()) == expected
    for harness_id in expected:
        assert INSTRUCTION_FILES[harness_id].path in HOME_PATHS
