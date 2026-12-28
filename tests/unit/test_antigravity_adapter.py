"""Unit tests for the antigravity harness adapter.

Protocol-conformance and install-smoke tests for the adapter, which writes the
Apothem plugin to ``~/.gemini/config/plugins/apothem/``, the folder Antigravity
CLI 1.0.2 and later load plugins from.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
import yaml
from click.testing import CliRunner

from apothem import cli
from apothem.harnesses import HarnessAdapter
from apothem.harnesses import antigravity as antigravity_pkg
from apothem.harnesses._shared import install_driver, install_driver_lifecycle
from apothem.harnesses._shared.install_driver_pathsafety import _is_link
from apothem.harnesses._shared.install_driver_types import _result
from apothem.harnesses.antigravity import AntigravityAdapter

#: The plugin folder Antigravity CLI loads, relative to the harness root
#: ``~/.gemini/``.
_PLUGIN = Path("config") / "plugins" / "apothem"


@pytest.fixture
def adapter() -> AntigravityAdapter:
    return AntigravityAdapter()


@pytest.fixture
def gemini(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point the user home and the backup root into *tmp_path*; return ``~/.gemini``."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.setattr(install_driver, "BACKUP_ROOT", tmp_path / "apothem-backups")
    return home / ".gemini"


def _add_cli_app_data(gemini: Path) -> dict[Path, bytes]:
    """Write files that Antigravity and another plugin keep in ``~/.gemini/``.

    ``~/.gemini/antigravity-cli/`` is the CLI's own app-data folder, and a plugin
    another tool installed there is not Apothem's to remove. ``~/.gemini/antigravity/``
    is the App's app-data folder, where Antigravity also keeps its MCP OAuth
    tokens and session transcripts.
    """
    files = {
        gemini / "antigravity-cli" / "settings.json": b'{"theme": "dark"}\n',
        gemini / "antigravity-cli" / "plugins" / "other" / "plugin.json": (
            b'{"name": "other"}\n'
        ),
        gemini / "antigravity" / "mcp_oauth_tokens.json": b'{"server": "token"}\n',
        gemini / "antigravity" / "brain" / "session" / "transcript.jsonl": b"{}\n",
    }
    for path, data in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return files


def _snapshot(root: Path) -> dict[str, bytes | None]:
    """Map every path under *root* to its bytes (``None`` for a folder)."""
    return {
        path.relative_to(root).as_posix(): None if path.is_dir() else path.read_bytes()
        for path in sorted(root.rglob("*"))
    }


def test_capabilities_declare_native_mcp_surface() -> None:
    """MCP is native via the ``mcpServers`` object in ``mcp_config.json``.

    The capabilities file must name the native MCP surface rather than an
    empty list — Antigravity supports MCP through the operator-owned
    ``mcp_config.json`` ``mcpServers`` object.
    """
    caps_path = Path(antigravity_pkg.__file__).parent / "capabilities.yml"
    caps = yaml.safe_load(caps_path.read_text(encoding="utf-8"))

    assert caps["mcp_servers"], "antigravity MCP surface must not be the empty list"
    assert any("mcp_config.json" in entry for entry in caps["mcp_servers"])


def test_capabilities_commands_route_through_skills() -> None:
    """Command-like prompts migrate to skills on Antigravity CLI.

    The migration convention routes commands through skills, so the
    capability value must reflect the skill-based command surface.
    """
    caps_path = Path(antigravity_pkg.__file__).parent / "capabilities.yml"
    caps = yaml.safe_load(caps_path.read_text(encoding="utf-8"))

    assert caps["custom_command_support"] == "skills"


def test_protocol_conformance(adapter: AntigravityAdapter) -> None:
    assert isinstance(adapter, HarnessAdapter)


def test_name(adapter: AntigravityAdapter) -> None:
    assert adapter.name == "antigravity"


def test_output_path_is_path(adapter: AntigravityAdapter) -> None:
    assert isinstance(adapter.output_path, Path)


def test_is_installed_returns_bool(adapter: AntigravityAdapter) -> None:
    result = adapter.is_installed()
    assert isinstance(result, bool)


def test_install_accepts_empty_profile(
    adapter: AntigravityAdapter,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target = tmp_path / "GEMINI.md"
    monkeypatch.setattr(type(adapter), "output_path", property(lambda self: target))
    adapter.install({})

    plugin_path = tmp_path / _PLUGIN / "plugin.json"
    plugin = json.loads(plugin_path.read_text(encoding="utf-8"))
    assert plugin["name"] == "apothem"
    assert (tmp_path / _PLUGIN / "skills").is_dir()
    assert (tmp_path / _PLUGIN / "rules").is_dir()
    assert not (tmp_path / "antigravity-cli").exists()
    assert adapter.verify()


def test_uninstall_noop_when_not_installed(
    adapter: AntigravityAdapter, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    missing = tmp_path / "nonexistent_config"
    monkeypatch.setattr(type(adapter), "output_path", property(lambda self: missing))
    adapter.uninstall()  # must not raise when output_path does not exist


def test_uninstall_strips_block_and_keeps_operator_prose(
    adapter: AntigravityAdapter, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Surgical uninstall: install the GEMINI.md managed block over user
    # prose, uninstall, and assert the user prose survives, the Apothem block
    # is removed, and no whole-file .bak sibling is left beside the user file.
    monkeypatch.setattr(install_driver, "BACKUP_ROOT", tmp_path / "apothem-backups")
    # The manifest target is ${HARNESS_ROOT}/GEMINI.md and the harness root is
    # output_path.parent, so name the output file GEMINI.md so they coincide.
    target = tmp_path / "GEMINI.md"
    operator_prose = "# Operator notes\n\nKeep my own guidance.\n"
    target.write_text(operator_prose, encoding="utf-8")
    monkeypatch.setattr(type(adapter), "output_path", property(lambda self: target))

    adapter.install({})
    assert "APOTHEM MANAGED BLOCK" in target.read_text(encoding="utf-8")

    adapter.uninstall()

    remainder = target.read_text(encoding="utf-8")
    assert "Keep my own guidance." in remainder
    assert "APOTHEM MANAGED BLOCK" not in remainder
    assert not list(tmp_path.glob("GEMINI.md.*.bak"))


def test_an_install_and_uninstall_leave_other_app_data_alone(
    adapter: AntigravityAdapter, gemini: Path
) -> None:
    app_data = _add_cli_app_data(gemini)

    for action in (adapter.install, adapter.update):
        action({})
        assert all(path.read_bytes() == data for path, data in app_data.items())
    adapter.uninstall()

    assert not (gemini / _PLUGIN).exists()
    assert all(path.read_bytes() == data for path, data in app_data.items())


def test_uninstall_without_an_install_changes_nothing(
    adapter: AntigravityAdapter, gemini: Path
) -> None:
    _add_cli_app_data(gemini)
    other = gemini / "config" / "plugins" / "other" / "plugin.json"
    other.parent.mkdir(parents=True)
    other.write_bytes(b'{"name": "other"}\n')
    before = _snapshot(gemini.parent)

    adapter.uninstall()

    assert _snapshot(gemini.parent) == before
    assert not install_driver.BACKUP_ROOT.exists()


def _link_folder(link: Path, target: Path) -> None:
    """Make *link* a junction to *target* on Windows, else a symbolic link.

    Always a junction on Windows, even where the process may create symbolic
    links (CI runners can): the Windows run covers the junction, which
    ``is_symlink()`` does not see.
    """
    if sys.platform == "win32":
        import _winapi

        _winapi.CreateJunction(str(target), str(link))
    else:
        link.symlink_to(target, target_is_directory=True)


def _uninstall_json() -> tuple[int, dict]:  # type: ignore[type-arg]
    result = CliRunner().invoke(
        cli.main, ["uninstall", "--harness", "antigravity", "--yes", "--format", "json"]
    )
    return result.exit_code, json.loads(result.output)


def test_a_link_inside_an_installed_folder_stays_with_a_warning(
    adapter: AntigravityAdapter, gemini: Path, tmp_path: Path
) -> None:
    adapter.install({})
    skill = sorted(p for p in (gemini / _PLUGIN / "skills").iterdir() if p.is_dir())[0]
    mine = tmp_path / "mine"
    mine.mkdir()
    (mine / "x.md").write_text("mine\n", encoding="utf-8")
    _link_folder(skill / "refs", mine)
    gone = tmp_path / "gone"
    gone.mkdir()
    _link_folder(skill / "broken", gone)
    gone.rmdir()

    run = adapter.uninstall()

    assert not run.errors
    warned = {w.path for w in run.warnings}
    assert {str(skill / "refs"), str(skill / "broken")} <= warned
    assert _is_link(skill / "refs")
    assert (mine / "x.md").read_text(encoding="utf-8") == "mine\n"


def test_a_failed_uninstall_can_be_run_again(
    adapter: AntigravityAdapter, gemini: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    adapter.install({})
    real = install_driver_lifecycle.remove_written
    failed: list[Path] = []

    def fail_once(target: Path, **kwargs: object) -> object:
        if not failed and target.exists():
            failed.append(target)
            return _result("error", "remove_existing", target, "injected failure")
        return real(target, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(install_driver_lifecycle, "remove_written", fail_once)
    first_code, first = _uninstall_json()
    left = [path.exists() for path in failed]
    monkeypatch.setattr(install_driver_lifecycle, "remove_written", real)
    second_code, second = _uninstall_json()

    assert first_code == cli._EXIT_PARTIAL
    assert first["status"] == "partial"
    assert first["results"][0]["operation"] == "uninstall"
    assert first["results"][0]["outcome"] == "error"
    assert "injected failure" in first["results"][0]["message"]
    assert left == [True]
    assert second_code == 0, second
    assert [r["outcome"] for r in second["results"]] == ["updated"]
    assert not failed[0].exists()


def test_a_link_directly_inside_the_plugin_folder_is_named_at_uninstall(
    adapter: AntigravityAdapter, gemini: Path, tmp_path: Path
) -> None:
    adapter.install({})
    plugin = gemini / _PLUGIN
    mine = tmp_path / "mine"
    mine.mkdir()
    _link_folder(plugin / "linked", mine)
    gone = tmp_path / "gone"
    gone.mkdir()
    _link_folder(plugin / "dangling", gone)
    gone.rmdir()

    run = adapter.uninstall()

    warned = {w.path for w in run.warnings}
    assert {str(plugin / "linked"), str(plugin / "dangling")} <= warned
    assert _is_link(plugin / "linked")


def test_the_plugin_ships_what_its_manifest_names(
    adapter: AntigravityAdapter, gemini: Path
) -> None:
    """The listing fields hold, and the logo and README are in the plugin."""
    adapter.install({})
    plugin = gemini / _PLUGIN
    manifest = json.loads((plugin / "plugin.json").read_text(encoding="utf-8"))
    assert (plugin / manifest["logo"]).read_text(encoding="utf-8").startswith("<svg")
    prompts = manifest["suggestedPrompts"]
    assert 1 <= len(prompts) <= 3
    readme = (plugin / "README.md").read_text(encoding="utf-8")
    assert all(prompt in readme for prompt in prompts)
    adapter.uninstall()
    assert not (plugin / manifest["logo"]).exists()
    assert not (plugin / "README.md").exists()
