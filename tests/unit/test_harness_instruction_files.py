"""Where each harness reads the standing instructions: data and docs page."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.harnesses._shared.install_driver_verify import profile_anchor_targets
from apothem.lib import harness_instruction_files, hermes_home
from apothem.lib.harness_instruction_files import (
    HOME_PATHS,
    INSTRUCTION_FILES,
    copies,
)
from apothem.lib.harness_registry import get_harness_entry, iter_harness_entries
from apothem.lib.private_folder import active_roots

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


def test_the_docs_page_names_each_file_that_windows_keeps_elsewhere() -> None:
    line = " ".join(_PAGE.split("- **On Windows** ", 1)[1].split("\n- ", 1)[0].split())
    paths = [entry.windows_path for entry in INSTRUCTION_FILES.values()]
    expected = {path.replace("/", "\\") for path in paths if path}
    assert set(line.split("`")[1::2]) == expected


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


@pytest.mark.parametrize(
    "harness_id",
    [name for name, entry in INSTRUCTION_FILES.items() if entry.carrier == "anchor"],
)
def test_a_moved_tool_folder_holds_the_file_an_install_writes(harness_id: str) -> None:
    """The size limit and the check of the folder look at the file at that root."""
    entry = INSTRUCTION_FILES[harness_id]
    (Path.home() / ".openclaw" / "workspace").mkdir(parents=True, exist_ok=True)
    result = CliRunner().invoke(
        main, ["install", "--harness", harness_id, "--include-absent"]
    )
    assert result.exit_code == 0, result.output
    key = get_harness_entry(harness_id).package_key
    root = active_roots(key)[-1]
    assert entry.file(root=root) == entry.file()
    assert not entry.moved(root)
    assert entry.file(root=root) in profile_anchor_targets(
        key, harness_root=root, project_root=None
    )


@pytest.mark.parametrize("local", [None, "local"])
def test_hermes_on_windows_has_its_folder_where_the_install_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, local: str | None
) -> None:
    monkeypatch.delenv("HERMES_HOME", raising=False)
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    if local:
        monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / local))
    for module in (harness_instruction_files, hermes_home):
        monkeypatch.setattr(module, "sys", SimpleNamespace(platform="win32"))
    entry = INSTRUCTION_FILES["hermes"]
    root = hermes_home.hermes_home(Path.home())
    assert root.name == "hermes"
    assert entry.tool_folder() == root
    assert entry.file() == entry.file(root=root)
    assert not entry.moved(root)
    assert entry.moved(Path.home() / ".hermes")


def test_windows_line_ends_take_their_room() -> None:
    entry = INSTRUCTION_FILES["antigravity"]
    path = entry.file()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"My own line.\n" * 400)
    room = entry.room() or 0
    path.write_bytes(b"My own line.\r\n" * 400)
    assert entry.room() == room - 400
    assert entry.measure()("a\nb") == 4


def test_a_variable_moves_the_file_and_is_told_from_the_default(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for entry in INSTRUCTION_FILES.values():
        if entry.root_variable is None:
            continue
        monkeypatch.setenv(entry.root_variable, str(tmp_path))
        assert entry.file().is_relative_to(tmp_path)
        assert entry.tool_folder() == tmp_path
        assert entry.moved(tmp_path)
        assert entry.misplaced() is None
        (tmp_path / ".git").mkdir(exist_ok=True)
        assert str(tmp_path) in (entry.misplaced() or "")
        (tmp_path / ".git").rmdir()
