"""An install keeps knowing each file that still holds Apothem's managed block.

You can put Apothem's block inside a code block of yours. Its markers then read
as text you quote, and only an install record says that the block is Apothem's.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest

from apothem.harnesses._shared import install_driver, install_driver_evidence
from apothem.harnesses._shared.install_driver_retention import prune_history
from apothem.lib import install_ledger
from apothem.lib.harness_materializer import APOTHEM_BLOCK_BEGIN
from apothem.lib.install_ledger import LedgerRecord, LedgerTarget


@pytest.fixture(autouse=True)
def _backups(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(install_driver, "BACKUP_ROOT", tmp_path / "backups")


def _install(root: Path) -> None:
    """Install Codex in *root* and record the install."""
    with install_driver.backup_session():
        run = install_driver.run_install("codex", harness_root=root)
        install_driver.finalize_install(run, root=root)


def _fence(path: Path) -> str:
    """Put the text of *path* inside a code block and return the file's text."""
    text = path.read_text(encoding="utf-8")
    path.write_text(f"Mine\n\n````text\n{text}````\n", encoding="utf-8")
    return path.read_text(encoding="utf-8")


def test_an_install_under_another_spelling_adds_no_second_block(tmp_path: Path) -> None:
    """The first install through a link to the folder knows the block that is there."""
    home = tmp_path / "users" / "home"
    (home / ".codex").mkdir(parents=True)
    try:
        (tmp_path / "linked").symlink_to(tmp_path / "users", target_is_directory=True)
    except OSError:
        pytest.skip("this host cannot make a symbolic link")
    _install(home / ".codex")
    anchor = home / ".codex" / "AGENTS.md"
    fenced = _fence(anchor)

    _install(tmp_path / "linked" / "home" / ".codex")

    assert anchor.read_text(encoding="utf-8") == fenced
    assert fenced.count(APOTHEM_BLOCK_BEGIN) == 1


def _record(root: Path, *files: Path) -> LedgerRecord:
    """Return an install record that says it created each of *files*."""
    targets = tuple(
        LedgerTarget(
            path=str(path),
            mode="sentinel_merge",
            ownership_class="operator-owned",
            backup_ref=None,
            outcome="created",
            created=True,
        )
        for path in files
    )
    record = LedgerRecord.create(harness="open_claw", root=root, kind="install")
    return replace(record, targets=targets)


def test_an_older_record_in_place_lists_a_file(tmp_path: Path) -> None:
    """The install reads the records the uninstall reads, not only the newest."""
    rules = tmp_path / "workspace" / "apothem" / "AGENTS.md"
    install_ledger.append_record(_record(tmp_path, rules))
    install_ledger.append_record(_record(tmp_path))

    assert install_driver_evidence.listed_in_record("open_claw", tmp_path, rules)


@pytest.mark.parametrize("fenced", [True, False], ids=["in-code", "whole"])
def test_a_file_with_the_block_outlives_its_record(
    fenced: bool, tmp_path: Path
) -> None:
    """The records retention keeps still list it, once, however many installs follow."""
    rules, gone = tmp_path / "AGENTS.md", tmp_path / "gone.md"
    rules.write_text(
        "<!-- BEGIN APOTHEM MANAGED BLOCK -->\nx\n<!-- END APOTHEM MANAGED BLOCK -->\n",
        encoding="utf-8",
    )
    if fenced:
        _fence(rules)
    install_ledger.append_record(_record(tmp_path, rules, gone))
    for _ in range(15):
        install_ledger.append_record(_record(tmp_path))
        prune_history("open_claw", keep=10)

    active = install_ledger.active_install_records("open_claw", root=tmp_path)
    assert len(active) == 10
    listed = [target for record in active for target in record.targets]
    assert [target.path for target in listed] == [str(rules)]
    assert (listed[0].outcome, listed[0].created) == ("unchanged", True)
