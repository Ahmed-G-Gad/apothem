"""Unit tests for the DeepSeek Harness adapter.

Protocol conformance, the ``DSH_HOME`` and ``DSH_AGENTS_HOME`` folders, and
install smoke tests for the adapter.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from apothem.harnesses import HarnessAdapter
from apothem.harnesses import deepseek_harness as deepseek_pkg
from apothem.harnesses.deepseek_harness import DeepSeekHarnessAdapter
from apothem.harnesses.deepseek_harness import install as install_mod
from apothem.lib import propagation
from apothem.lib.dsh_home import dsh_agents_home, dsh_home
from apothem.lib.harness_builtin_names import builtin_names


@pytest.fixture
def adapter() -> DeepSeekHarnessAdapter:
    return DeepSeekHarnessAdapter()


@pytest.fixture
def installed(
    adapter: DeepSeekHarnessAdapter,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Path:
    """Install into ``tmp_path/dsh`` and return the harness root."""
    root = tmp_path / "dsh"
    monkeypatch.setenv("DSH_HOME", str(root))
    adapter.install({})
    return root


def test_protocol_conformance(adapter: DeepSeekHarnessAdapter) -> None:
    assert isinstance(adapter, HarnessAdapter)


def test_name(adapter: DeepSeekHarnessAdapter) -> None:
    assert adapter.name == "deepseek-harness"


def test_output_path_defaults_to_dot_dsh(adapter: DeepSeekHarnessAdapter) -> None:
    assert adapter.output_path == Path.home() / ".dsh" / "AGENTS.md"


def test_output_path_honors_dsh_home(
    adapter: DeepSeekHarnessAdapter,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DSH_HOME", str(tmp_path / "dsh-home"))

    assert adapter.output_path == tmp_path / "dsh-home" / "AGENTS.md"


@pytest.mark.parametrize("value", ["", "   ", "\t"])
def test_blank_dsh_home_counts_as_unset(
    value: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DSH_HOME", value)

    assert dsh_home(tmp_path) == tmp_path / ".dsh"


@pytest.mark.parametrize("value", ["~", "~/custom-dsh", "~\\custom-dsh"])
def test_dsh_home_expands_a_leading_tilde(
    value: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DSH_HOME", value)
    expected = tmp_path if value == "~" else tmp_path / "custom-dsh"

    assert dsh_home(tmp_path) == expected


def test_dsh_home_keeps_a_named_user_form(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``~alice/x`` is not expanded, as in the vendor's home-paths package."""
    monkeypatch.setenv("DSH_HOME", "~alice/x")
    monkeypatch.chdir(tmp_path)

    assert dsh_home(tmp_path) == tmp_path / "~alice" / "x"


def test_relative_dsh_home_resolves_against_the_current_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DSH_HOME", "relative-dsh")
    monkeypatch.chdir(tmp_path)

    assert dsh_home(tmp_path / "home") == tmp_path / "relative-dsh"


def test_dsh_agents_home_defaults_to_dot_agents(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("DSH_AGENTS_HOME", raising=False)

    assert dsh_agents_home(tmp_path) == tmp_path / ".agents"


def test_is_installed_returns_bool(adapter: DeepSeekHarnessAdapter) -> None:
    assert isinstance(adapter.is_installed(), bool)


def test_install_accepts_empty_profile(
    adapter: DeepSeekHarnessAdapter, installed: Path
) -> None:
    anchor = installed / "AGENTS.md"
    assert anchor.is_file()
    text = anchor.read_text(encoding="utf-8")
    assert "Apothem — DeepSeek Harness Bootstrap" in text
    assert "## Apothem support files" in text
    support = (installed / ".apothem" / "support").as_posix()
    assert f"- `agents/<path>` is `{support}/agents/<path>`" in text
    assert f"- `hooks/<path>` is `{support}/hooks/<path>`" in text
    assert any((installed / ".apothem" / "support" / "agents").iterdir())
    assert any((installed / ".apothem" / "support" / "hooks").iterdir())
    skills = propagation.user_home() / ".agents" / "skills"
    assert any(path.name == "SKILL.md" for path in skills.rglob("SKILL.md"))
    assert adapter.verify()


def test_install_writes_no_cordis_patch(installed: Path) -> None:
    """The MCP and plugin rows in ``cordis.patch.yml`` stay the operator's."""
    assert not (installed / "cordis.patch.yml").exists()


def test_install_keeps_operator_prose(
    adapter: DeepSeekHarnessAdapter,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "dsh"
    root.mkdir()
    (root / "AGENTS.md").write_text("# My notes\n\nKeep this.\n", encoding="utf-8")
    monkeypatch.setenv("DSH_HOME", str(root))

    adapter.install({})
    text = (root / "AGENTS.md").read_text(encoding="utf-8")
    assert "Keep this." in text
    assert "Apothem — DeepSeek Harness Bootstrap" in text

    adapter.uninstall()
    after = (root / "AGENTS.md").read_text(encoding="utf-8")
    assert "Keep this." in after
    assert "Apothem — DeepSeek Harness Bootstrap" not in after


def test_uninstall_without_install_is_a_no_op(
    adapter: DeepSeekHarnessAdapter,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DSH_HOME", str(tmp_path / "dsh"))

    adapter.uninstall()  # must not raise

    assert not (tmp_path / "dsh" / "AGENTS.md").exists()


def test_no_warning_when_dsh_agents_home_is_unset(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("DSH_AGENTS_HOME", raising=False)

    assert install_mod.agents_home_warning() is None


def test_no_warning_when_dsh_agents_home_names_the_shared_root(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DSH_AGENTS_HOME", str(propagation.user_home() / ".agents"))

    assert install_mod.agents_home_warning() is None


def test_install_warns_when_dsh_agents_home_moves_the_skills(
    adapter: DeepSeekHarnessAdapter,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """DeepSeek Harness reads ``$DSH_AGENTS_HOME/skills``, not the shared folder."""
    monkeypatch.setenv("DSH_HOME", str(tmp_path / "dsh"))
    monkeypatch.setenv("DSH_AGENTS_HOME", str(tmp_path / "elsewhere"))

    run = adapter.install({})

    warnings = [r for r in run.results if r.operation == "dsh_agents_home"]
    assert len(warnings) == 1
    assert warnings[0].outcome == "warning"
    assert "DSH_AGENTS_HOME" in warnings[0].message
    assert "elsewhere" in warnings[0].message


def test_capabilities_name_an_operator_owned_mcp_surface() -> None:
    caps_path = Path(deepseek_pkg.__file__).parent / "capabilities.yml"
    caps = yaml.safe_load(caps_path.read_text(encoding="utf-8"))

    assert caps["mcp_servers_authored"] is False
    assert any("cordis.patch.yml" in entry for entry in caps["mcp_servers"])


def test_builtin_names_cover_the_documented_commands() -> None:
    names = builtin_names("deepseek_harness")

    assert {"compact", "goal", "plan", "office", "dsh-badge"} <= names
