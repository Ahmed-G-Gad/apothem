"""Unit tests for the cline harness adapter.

Protocol-conformance and install-smoke tests for the adapter.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

import apothem.harnesses.cline as cline_pkg
from apothem.harnesses import HarnessAdapter
from apothem.harnesses.cline import ClineAdapter, cline_dir
from apothem.lib.harness_builtin_names import builtin_names, reserved_names
from apothem.lib.propagation import load_manifest, user_home

_ADAPTER_DIR = Path(cline_pkg.__file__).resolve().parent


def _capabilities() -> dict[str, object]:
    return yaml.safe_load(
        (_ADAPTER_DIR / "capabilities.yml").read_text(encoding="utf-8")
    )


@pytest.fixture
def adapter() -> ClineAdapter:
    return ClineAdapter()


@pytest.fixture
def rules_file(
    adapter: ClineAdapter, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Path:
    """Point the adapter at a rules folder under *tmp_path*."""
    from apothem.harnesses._shared import install_driver

    monkeypatch.setattr(install_driver, "BACKUP_ROOT", tmp_path / "apothem-backups")
    target = tmp_path / ".cline" / "rules" / "apothem-rules.md"
    monkeypatch.setattr(type(adapter), "output_path", property(lambda self: target))
    return target


def test_protocol_conformance(adapter: ClineAdapter) -> None:
    assert isinstance(adapter, HarnessAdapter)


def test_name(adapter: ClineAdapter) -> None:
    assert adapter.name == "cline"


def test_output_path_is_the_global_rules_file(
    adapter: ClineAdapter, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Cline reads global rules from ~/.cline/rules/; the adapter writes its own
    # file there (https://docs.cline.bot/customization/cline-rules.md).
    monkeypatch.delenv("CLINE_DIR", raising=False)
    assert adapter.output_path == Path.home() / ".cline" / "rules" / "apothem-rules.md"


def test_output_path_honors_cline_dir(
    adapter: ClineAdapter, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # CLINE_DIR replaces ~/.cline/ (https://docs.cline.bot/getting-started/config.md).
    monkeypatch.setenv("CLINE_DIR", str(tmp_path / "cline-config"))
    assert (
        adapter.output_path == tmp_path / "cline-config" / "rules" / "apothem-rules.md"
    )


@pytest.mark.parametrize("value", ["", "   "])
def test_a_blank_cline_dir_keeps_the_default_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv("CLINE_DIR", value)
    assert cline_dir(tmp_path) == tmp_path / ".cline"


def test_cline_dir_drops_surrounding_blanks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("CLINE_DIR", f"  {tmp_path / 'custom'}  ")
    assert cline_dir(Path("/unused")) == tmp_path / "custom"


def test_is_installed_returns_bool(adapter: ClineAdapter) -> None:
    assert isinstance(adapter.is_installed(), bool)


def test_install_writes_an_always_active_rules_file(
    adapter: ClineAdapter, rules_file: Path
) -> None:
    adapter.install({})

    text = rules_file.read_text(encoding="utf-8")
    # A rule file with no frontmatter is always active in Cline.
    assert not text.startswith("---")
    assert "APOTHEM MANAGED BLOCK" in text
    assert "~/.config/apothem/agents/" in text
    assert adapter.is_installed()
    assert adapter.verify()


def test_harness_root_is_the_cline_folder(
    adapter: ClineAdapter, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The data folder follows the harness root, so the root is the Cline
    # folder and not its rules folder.
    monkeypatch.setenv("CLINE_DIR", str(tmp_path / "cline-config"))
    assert adapter.harness_root_for(adapter.output_path) == tmp_path / "cline-config"


def test_install_writes_nothing_else_into_the_rules_folder(
    adapter: ClineAdapter, rules_file: Path
) -> None:
    # Cline's docs do not say how a rules folder's other files or subfolders
    # are read, so the rules file is the only thing the install puts there.
    adapter.install({})

    assert [path.name for path in rules_file.parent.iterdir()] == ["apothem-rules.md"]


def test_install_keeps_the_data_folder_beside_the_rules_folder(
    adapter: ClineAdapter, rules_file: Path
) -> None:
    adapter.install({})

    data = rules_file.parent.parent / ".apothem"
    assert (data / "memory").is_dir()
    assert not (rules_file.parent / ".apothem").exists()


def test_uninstall_leaves_no_apothem_file_in_the_cline_folder(
    adapter: ClineAdapter, rules_file: Path
) -> None:
    adapter.install({})
    adapter.uninstall()

    cline_root = rules_file.parent.parent
    leftover = [path for path in cline_root.rglob("*") if path.is_file()]
    assert leftover == []
    assert not (cline_root / ".apothem").exists()


def test_install_places_skills_agents_and_corpus_in_user_folders(
    adapter: ClineAdapter, rules_file: Path
) -> None:
    adapter.install({})

    home = user_home()
    assert (home / ".agents" / "skills" / "plan-suite" / "SKILL.md").is_file()
    assert (home / ".config" / "apothem" / "agents" / "fact-checker.md").is_file()
    assert (home / ".config" / "apothem" / "rules" / "apothem-rule-index.md").is_file()
    assert (home / ".config" / "apothem" / "templates").is_dir()


def test_install_writes_no_hooks_and_no_cline_settings(
    adapter: ClineAdapter, rules_file: Path
) -> None:
    # Cline documents hooks only as plugin code, and its settings and MCP
    # files are operator-owned.
    adapter.install({})

    cline_root = rules_file.parent.parent
    assert sorted(path.name for path in cline_root.iterdir()) == [".apothem", "rules"]
    assert not (cline_root / "hooks").exists()
    assert not (cline_root / "data").exists()
    entries = load_manifest()["cline"].install
    assert not any(entry.source.rstrip("/") == "hooks" for entry in entries)


def test_preview_writes_nothing(adapter: ClineAdapter, rules_file: Path) -> None:
    adapter.preview({})
    assert not rules_file.exists()


def test_uninstall_noop_when_not_installed(
    adapter: ClineAdapter, rules_file: Path
) -> None:
    adapter.uninstall()  # must not raise when the rules file does not exist


def test_uninstall_strips_block_and_keeps_operator_prose(
    adapter: ClineAdapter, rules_file: Path
) -> None:
    rules_file.parent.mkdir(parents=True)
    rules_file.write_text(
        "# Operator rules\n\nKeep my own guidance.\n", encoding="utf-8"
    )

    adapter.install({})
    assert "APOTHEM MANAGED BLOCK" in rules_file.read_text(encoding="utf-8")

    adapter.uninstall()

    remainder = rules_file.read_text(encoding="utf-8")
    assert "Keep my own guidance." in remainder
    assert "APOTHEM MANAGED BLOCK" not in remainder
    assert not list(rules_file.parent.glob("apothem-rules.md.*.bak"))


def test_uninstall_removes_an_apothem_only_rules_file(
    adapter: ClineAdapter, rules_file: Path
) -> None:
    adapter.install({})
    adapter.uninstall()
    assert not rules_file.exists()


def test_skill_entries_leave_out_the_cline_builtin_names() -> None:
    # The slash commands the Cline docs list stay Cline's own.
    names = builtin_names("cline")
    assert {"newtask", "smol", "compact", "newrule", "deep-planning"} <= names
    assert {"reportbug", "settings", "model", "help", "quit"} <= names
    for entry in load_manifest()["cline"].install:
        if entry.source.rstrip("/") in {"skills", "commands"}:
            assert names <= reserved_names("cline", entry)


def test_capabilities_template_path_resolves_to_existing_file() -> None:
    template_rel = _capabilities()["system_prompt_template_path"]
    assert isinstance(template_rel, str)
    assert (_ADAPTER_DIR / template_rel).is_file()


def test_capabilities_names_the_operator_owned_mcp_file() -> None:
    capabilities = _capabilities()
    mcp = capabilities["mcp_servers"]
    assert isinstance(mcp, list)
    assert any("cline_mcp_settings.json" in str(entry) for entry in mcp)
    assert capabilities["mcp_servers_authored"] is False
