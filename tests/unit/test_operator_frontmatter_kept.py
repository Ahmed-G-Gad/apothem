"""An uninstall keeps frontmatter you wrote right above Apothem's block.

Apothem writes frontmatter only into its own ``apothem-rules`` files. In a file it
shares with you, the lines above the block are yours, also with no blank line
between.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver_blockfiles import without_block
from apothem.lib.harness_materializer import APOTHEM_BLOCK_BEGIN, APOTHEM_BLOCK_END

_HEAD = "---\ndescription: my notes\n---\n"
_BLOCK = f"{APOTHEM_BLOCK_BEGIN}\nrule\n{APOTHEM_BLOCK_END}\n"


@pytest.mark.parametrize("name", ["AGENTS.md", "CLAUDE.md", ".rules"])
def test_a_shared_file_keeps_its_head(name: str) -> None:
    assert without_block(Path(name), _HEAD + _BLOCK) == _HEAD


@pytest.mark.parametrize("name", ["apothem-rules.md", "apothem-rules.mdc"])
def test_a_rules_file_of_apothem_loses_its_head(name: str) -> None:
    assert without_block(Path(name), _HEAD + _BLOCK) == ""


def test_an_uninstall_leaves_the_file_with_the_head(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The file stays, with your head and nothing of Apothem's."""
    monkeypatch.setattr(install_driver, "BACKUP_ROOT", tmp_path / "backups")
    root = tmp_path / "home" / ".codex"
    root.mkdir(parents=True)
    with install_driver.backup_session():
        run = install_driver.run_install("codex", harness_root=root)
        install_driver.finalize_install(run, root=root)
    anchor = root / "AGENTS.md"
    anchor.write_text(_HEAD + anchor.read_text(encoding="utf-8"), encoding="utf-8")

    install_driver.run_uninstall("codex", harness_root=root)

    assert anchor.read_text(encoding="utf-8") == _HEAD
