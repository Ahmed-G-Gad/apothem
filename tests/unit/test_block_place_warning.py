"""An install says when text around its block makes the block read as code, or repeats it.

Apothem reads past a code fence no line closes, so it finds its block below
one. A tool that reads the file as Markdown takes that block for code. A block of
Apothem's inside a code block looks like text you quote, so an install with no
record of it writes another one.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver_materialize import MaterializationRun
from apothem.lib import install_ledger
from apothem.lib.harness_materializer import whole_blocks


@pytest.fixture
def root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return a Codex folder."""
    monkeypatch.setattr(install_driver, "BACKUP_ROOT", tmp_path / "backups")
    folder = tmp_path / "home" / ".codex"
    folder.mkdir(parents=True)
    return folder


def _install(root: Path) -> MaterializationRun:
    with install_driver.backup_session():
        run = install_driver.run_install("codex", harness_root=root)
        install_driver.finalize_install(run, root=root)
    return run


def _notes(run: MaterializationRun, anchor: Path) -> list[str]:
    return [one.message for one in run.warnings if one.path == str(anchor)]


def test_a_block_below_an_open_code_block_is_named(root: Path) -> None:
    """The printed fix works: with the closing line the next update has no warning."""
    anchor = root / "AGENTS.md"
    anchor.write_text("Mine\n\n```sh\nmake test\n", encoding="utf-8")

    [note] = _notes(_install(root), anchor)

    begin, _ = whole_blocks(anchor.read_text(encoding="utf-8"))[0]
    assert "line 3 opens a code block that no line closes" in note
    assert note.endswith(f"Add a line of 3 backticks above line {begin}.")
    lines = anchor.read_text(encoding="utf-8").splitlines(keepends=True)
    lines.insert(begin - 1, "```\n")
    anchor.write_text("".join(lines), encoding="utf-8")
    assert _notes(_install(root), anchor) == []


def test_an_old_block_in_code_with_no_record_is_named(root: Path) -> None:
    """The printed fix works: with those lines gone one block is left."""
    anchor = root / "AGENTS.md"
    _install(root)
    text = anchor.read_text(encoding="utf-8").replace("Bootstrap", "Setup")
    anchor.write_text(f"Mine\n\n````text\n{text}````\n", encoding="utf-8")
    install_ledger.ledger_path("codex").unlink()

    [note] = _notes(_install(root), anchor)

    last = 3 + len(text.splitlines())
    assert f"lines 4 to {last} hold another block of Apothem's in a code block" in note
    lines = anchor.read_text(encoding="utf-8").splitlines(keepends=True)
    anchor.write_text("".join([*lines[:3], *lines[last:]]), encoding="utf-8")
    assert _notes(_install(root), anchor) == []


def test_a_quoted_pair_of_yours_gets_no_warning(root: Path) -> None:
    """A quote of the markers with your own words between them is not Apothem's."""
    anchor = root / "AGENTS.md"
    _install(root)
    quote = "<!-- BEGIN APOTHEM MANAGED BLOCK -->\nrules\n<!-- END APOTHEM MANAGED BLOCK -->"
    text = anchor.read_text(encoding="utf-8")
    anchor.write_text(f"```md\n{quote}\n```\n\n{text}", encoding="utf-8")

    assert _notes(_install(root), anchor) == []
