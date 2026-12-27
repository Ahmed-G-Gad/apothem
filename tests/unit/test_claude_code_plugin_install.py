"""``apothem install --harness claude-code`` registers the Apothem plugin.

The CLI install gives Claude Code what a plugin manager install gives it: the
skills, commands and agents load from the Apothem plugin under the
``apothem:`` prefix, never under a bare name. The plugin is written to the
install's data home and registered as a local marketplace, through the
``claude`` command when it is there and through the user settings otherwise.
The command is stood in for here; ``tests/conftest.py`` sets
``APOTHEM_CLAUDE_CLI`` to ``none``, so no test starts a real one.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

import pytest

import apothem
from apothem.harnesses.claude_code import plugin as claude_plugin
from apothem.harnesses.claude_code.install import install
from apothem.harnesses.claude_code.uninstall import uninstall
from apothem.harnesses.claude_code.verify import verify
from apothem.lib.plugin_tree import PLUGIN_NAME

_SRC = Path(apothem.__file__).resolve().parent
_REPO = Path(__file__).resolve().parents[2]
_ASSEMBLED = _REPO / "plugins" / "claude-code"


def _settings(root: Path) -> dict[str, object]:
    data = json.loads((root / "settings.json").read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _plugin(root: Path) -> Path:
    return claude_plugin.plugin_root(root / ".apothem")


def _names(folder: Path, pattern: str) -> set[str]:
    return {
        path.parent.name if path.name == "SKILL.md" else path.stem
        for path in folder.glob(pattern)
    }


@pytest.fixture
def root(tmp_path: Path) -> Path:
    return tmp_path / ".claude"


def test_without_the_command_the_settings_entries_turn_the_plugin_on(
    root: Path,
) -> None:
    run = install(root / "settings.json", {})
    settings = _settings(root)
    marketplace = claude_plugin.marketplace_root(root / ".apothem")
    assert settings["enabledPlugins"] == {claude_plugin.PLUGIN_KEY: True}
    assert settings["extraKnownMarketplaces"] == {
        claude_plugin.MARKETPLACE_NAME: {
            "source": {"source": "directory", "path": str(marketplace)}
        }
    }
    notes = [r for r in run.results if r.message == claude_plugin.NEXT_START]
    assert len(notes) == 1
    assert verify(root / "settings.json")


def test_no_bare_skill_agent_or_output_style_is_written(root: Path) -> None:
    install(root / "settings.json", {})
    for folder in ("skills", "agents", "output-styles", "commands"):
        assert not (root / folder).exists(), folder
    assert (root / "rules").is_dir()
    assert (root / "CLAUDE.md").is_file()


def test_the_plugin_carries_the_same_names_as_the_published_plugin(
    root: Path,
) -> None:
    install(root / "settings.json", {})
    plugin = _plugin(root)
    for pattern in ("skills/*/SKILL.md", "agents/*.md", "output-styles/*.md"):
        assert _names(plugin, pattern) == _names(_ASSEMBLED, pattern), pattern
    manifest = json.loads(
        (plugin / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    assert manifest["name"] == PLUGIN_NAME
    # settings.json registers the hooks; the plugin copy registers none.
    assert "hooks" not in manifest
    assert not (plugin / "hooks").exists()
    assert not (plugin / "lib").exists()


def test_the_command_registers_the_plugin_when_it_is_there(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[list[str]] = []
    envs: list[dict[str, str]] = []

    def fake(args: list[str], env: dict[str, str]) -> tuple[int, str]:
        calls.append(args)
        envs.append(env)
        return 0, ""

    monkeypatch.setenv(claude_plugin.CLI_ENV, "claude-stand-in")
    monkeypatch.setattr(claude_plugin, "run_cli", fake)
    run = install(root / "settings.json", {})
    marketplace = claude_plugin.marketplace_root(root / ".apothem")
    assert calls == [
        [
            "claude-stand-in",
            "plugin",
            "marketplace",
            "add",
            str(marketplace),
            "--scope",
            "user",
        ],
        [
            "claude-stand-in",
            "plugin",
            "install",
            claude_plugin.PLUGIN_KEY,
            "--scope",
            "user",
        ],
    ]
    # The command writes where this install wrote settings.json.
    assert all(env["CLAUDE_CONFIG_DIR"] == str(root) for env in envs)
    assert not [r for r in run.results if r.message == claude_plugin.NEXT_START]
    # The stand-in wrote nothing, so the settings entries make it verifiable.
    assert verify(root / "settings.json")

    calls.clear()
    again = install(root / "settings.json", {})
    assert calls == []
    assert not [r for r in again.results if r.changed]


def test_a_failing_command_falls_back_to_the_settings_entries(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(claude_plugin.CLI_ENV, "claude-stand-in")
    monkeypatch.setattr(claude_plugin, "run_cli", lambda args, env: (1, "no"))
    run = install(root / "settings.json", {})
    assert [r for r in run.results if "exited 1" in r.message]
    assert [r for r in run.results if r.message == claude_plugin.NEXT_START]
    assert verify(root / "settings.json")


def test_a_second_install_changes_nothing(root: Path) -> None:
    install(root / "settings.json", {})
    again = install(root / "settings.json", {})
    assert not [r for r in again.results if r.changed]


def test_a_dry_run_writes_nothing(root: Path) -> None:
    run = install(root / "settings.json", {}, dry_run=True)
    assert not root.exists()
    staged = [r for r in run.results if r.operation == claude_plugin.OPERATION]
    assert {r.outcome for r in staged} == {"created"}


def test_the_uninstall_round_trip_leaves_the_users_settings(
    root: Path,
) -> None:
    root.mkdir(parents=True)
    (root / "settings.json").write_text(
        json.dumps(
            {
                "theme": "dark",
                "enabledPlugins": {"other@market": True},
            }
        ),
        encoding="utf-8",
    )
    install(root / "settings.json", {})
    assert _settings(root)["enabledPlugins"] == {
        "other@market": True,
        claude_plugin.PLUGIN_KEY: True,
    }
    uninstall(root / "settings.json")
    settings = _settings(root)
    assert settings["theme"] == "dark"
    assert settings["enabledPlugins"] == {"other@market": True}
    assert "extraKnownMarketplaces" not in settings
    assert not claude_plugin.marketplace_root(root / ".apothem").exists()
    assert not verify(root / "settings.json")


def _write_claude_records(root: Path, marketplace: Path) -> None:
    """Write the two records Claude Code keeps once it knows the plugin."""
    records = root / "plugins"
    records.mkdir(parents=True, exist_ok=True)
    (records / "installed_plugins.json").write_text(
        json.dumps(
            {
                "version": 2,
                "plugins": {
                    claude_plugin.PLUGIN_KEY: [
                        {"scope": "user", "installPath": str(marketplace)}
                    ]
                },
            }
        ),
        encoding="utf-8",
    )
    (records / "known_marketplaces.json").write_text(
        json.dumps(
            {
                claude_plugin.MARKETPLACE_NAME: {
                    "source": {"source": "directory", "path": str(marketplace)},
                    "installLocation": str(marketplace),
                }
            }
        ),
        encoding="utf-8",
    )


def _recording_cli(
    monkeypatch: pytest.MonkeyPatch, *, status: int = 0
) -> list[list[str]]:
    """Replace the ``claude`` CLI by one that exits *status*; return its calls."""
    calls: list[list[str]] = []

    def fake(args: list[str], env: dict[str, str]) -> tuple[int, str]:
        calls.append(args[1:])
        return status, "" if status == 0 else "not found"

    monkeypatch.setenv(claude_plugin.CLI_ENV, "claude-stand-in")
    monkeypatch.setattr(claude_plugin, "run_cli", fake)
    return calls


def test_the_uninstall_runs_the_command_when_it_is_there(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    install(root / "settings.json", {})
    _write_claude_records(root, claude_plugin.marketplace_root(root / ".apothem"))
    calls = _recording_cli(monkeypatch)
    uninstall(root / "settings.json")
    assert calls == [
        ["plugin", "uninstall", claude_plugin.PLUGIN_KEY, "--scope", "user"],
        ["plugin", "marketplace", "remove", claude_plugin.MARKETPLACE_NAME],
    ]


def test_the_uninstall_skips_records_claude_code_never_wrote(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Registered through the settings entries, and Claude Code has not started
    # since: its records do not name the plugin, so no command runs and the
    # uninstall gives no warning.
    install(root / "settings.json", {})
    calls = _recording_cli(monkeypatch, status=1)
    run = uninstall(root / "settings.json")
    assert calls == []
    assert not [r for r in run.results if r.outcome == "warning"]
    assert not claude_plugin.marketplace_root(root / ".apothem").exists()


def test_an_unreadable_record_still_runs_the_command(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    install(root / "settings.json", {})
    (root / "plugins").mkdir()
    (root / "plugins" / "installed_plugins.json").write_text("{", encoding="utf-8")
    calls = _recording_cli(monkeypatch)
    uninstall(root / "settings.json")
    assert calls == [
        ["plugin", "uninstall", claude_plugin.PLUGIN_KEY, "--scope", "user"]
    ]


def test_without_the_command_a_left_record_is_named(root: Path) -> None:
    install(root / "settings.json", {})
    _write_claude_records(root, claude_plugin.marketplace_root(root / ".apothem"))
    run = uninstall(root / "settings.json")
    warnings = [r.message for r in run.results if r.outcome == "warning"]
    assert len(warnings) == 1
    assert (
        f"claude plugin marketplace remove {claude_plugin.MARKETPLACE_NAME}"
        in (warnings[0])
    )


def test_the_settings_registration_is_not_a_warning(root: Path) -> None:
    run = install(root / "settings.json", {})
    registration = [
        r
        for r in run.results
        if r.operation == claude_plugin.OPERATION
        and r.detail.get("registration") == "settings"
    ]
    assert [r.outcome for r in registration] == ["created"]
    assert registration[0].detail[claude_plugin.NOTICE_KEY] == claude_plugin.NEXT_START
    assert not [r for r in run.warnings if r.operation == claude_plugin.OPERATION]


def test_a_rollback_takes_the_records_out_when_no_plugin_is_left(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data_home = root / ".apothem"
    install(root / "settings.json", {})
    marketplace = claude_plugin.marketplace_root(data_home)
    _write_claude_records(root, marketplace)
    calls = _recording_cli(monkeypatch)
    # The plugin is still in place and turned on: nothing to change.
    assert claude_plugin.after_rollback(root, marketplace) == []
    assert calls == []
    # The rollback removed the folder: Claude Code's records go too.
    shutil.rmtree(marketplace)
    assert claude_plugin.after_rollback(root, marketplace) == []
    assert calls == [
        ["plugin", "uninstall", claude_plugin.PLUGIN_KEY, "--scope", "user"],
        ["plugin", "marketplace", "remove", claude_plugin.MARKETPLACE_NAME],
    ]


@pytest.mark.parametrize(
    ("value", "seconds"),
    [
        (None, claude_plugin.DEFAULT_CLI_TIMEOUT_SECONDS),
        ("30", 30),
        ("0", claude_plugin.DEFAULT_CLI_TIMEOUT_SECONDS),
        ("soon", claude_plugin.DEFAULT_CLI_TIMEOUT_SECONDS),
    ],
)
def test_the_command_timeout_is_a_setting(
    monkeypatch: pytest.MonkeyPatch, value: str | None, seconds: int
) -> None:
    if value is None:
        monkeypatch.delenv(claude_plugin.CLI_TIMEOUT_ENV, raising=False)
    else:
        monkeypatch.setenv(claude_plugin.CLI_TIMEOUT_ENV, value)
    assert claude_plugin.cli_timeout_seconds() == seconds


def test_a_failed_swap_puts_the_old_plugin_back(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    install(root / "settings.json", {})
    marketplace = claude_plugin.marketplace_root(root / ".apothem")
    before = sorted(p.relative_to(marketplace) for p in marketplace.rglob("*"))
    staging_name = marketplace.name + ".staging"
    real_rename = Path.rename

    def locked(self: Path, target: Path) -> Path:
        if self.name == staging_name:
            raise PermissionError("locked")
        return real_rename(self, target)

    monkeypatch.setattr(Path, "rename", locked)
    # A change in the catalog copy makes the install swap the folder.
    (marketplace / "stray.txt").write_text("x", encoding="utf-8")
    with pytest.raises(PermissionError):
        claude_plugin.stage(marketplace, grants=None, harness_root=root)
    monkeypatch.setattr(Path, "rename", real_rename)
    after = sorted(p.relative_to(marketplace) for p in marketplace.rglob("*"))
    assert after == sorted([*before, Path("stray.txt")])
    assert not marketplace.with_name(marketplace.name + ".staging").exists()
    assert not marketplace.with_name(marketplace.name + ".previous").exists()


def test_a_failed_move_back_keeps_the_old_plugin_for_the_next_run(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    install(root / "settings.json", {})
    marketplace = claude_plugin.marketplace_root(root / ".apothem")
    previous = marketplace.with_name(marketplace.name + ".previous")
    staging = marketplace.with_name(marketplace.name + ".staging")
    before = sorted(p.relative_to(marketplace) for p in marketplace.rglob("*"))
    real_rename = Path.rename

    # The same lock stops the new folder moving in and the old one moving back.
    def locked(self: Path, target: Path) -> Path:
        if self.name in {staging.name, previous.name}:
            raise PermissionError("locked")
        return real_rename(self, target)

    monkeypatch.setattr(Path, "rename", locked)
    (marketplace / "stray.txt").write_text("x", encoding="utf-8")
    with pytest.raises(PermissionError):
        claude_plugin.stage(marketplace, grants=None, harness_root=root)
    monkeypatch.setattr(Path, "rename", real_rename)
    # The plugin folder is missing, so the old copy is kept whole.
    assert not marketplace.exists()
    kept = sorted(p.relative_to(previous) for p in previous.rglob("*"))
    assert kept == sorted([*before, Path("stray.txt")])
    assert not staging.exists()

    # The next run moves the old copy back first, then swaps as usual.
    outcome, backup = claude_plugin.stage(marketplace, grants=None, harness_root=root)
    assert outcome == "updated"
    assert backup is not None
    after = sorted(p.relative_to(marketplace) for p in marketplace.rglob("*"))
    assert after == before
    assert not previous.exists()
    assert not staging.exists()


@pytest.mark.parametrize("plugin_folder_left", [False, True])
def test_the_uninstall_removes_a_copy_a_failed_update_left(
    root: Path, plugin_folder_left: bool
) -> None:
    install(root / "settings.json", {})
    marketplace = claude_plugin.marketplace_root(root / ".apothem")
    previous = marketplace.with_name(marketplace.name + ".previous")
    staging = marketplace.with_name(marketplace.name + ".staging")
    # A failed move back leaves only the old copy; a later failed removal can
    # leave it beside a plugin folder that is in place, and a staging folder.
    if plugin_folder_left:
        shutil.copytree(marketplace, previous)
        staging.mkdir()
        (staging / "partial.txt").write_text("x", encoding="utf-8")
    else:
        marketplace.rename(previous)

    run = uninstall(root / "settings.json")

    assert not marketplace.exists()
    assert not previous.exists()
    assert not staging.exists()
    assert not marketplace.parent.exists()
    removed = [
        r
        for r in run.results
        if r.operation == claude_plugin.OPERATION and Path(r.path) == previous
    ]
    assert [r.outcome for r in removed] == ["updated"]
    assert removed[0].backup_path is not None
    assert Path(removed[0].backup_path).exists()


def test_the_uninstall_keeps_a_previous_folder_it_did_not_write(root: Path) -> None:
    install(root / "settings.json", {})
    marketplace = claude_plugin.marketplace_root(root / ".apothem")
    previous = marketplace.with_name(marketplace.name + ".previous")
    previous.mkdir()
    (previous / "notes.txt").write_text("mine", encoding="utf-8")

    uninstall(root / "settings.json")

    assert not marketplace.exists()
    assert (previous / "notes.txt").read_text(encoding="utf-8") == "mine"


def test_an_agent_grant_lands_in_the_plugin_copy(root: Path) -> None:
    agent = next(
        path
        for path in sorted((_SRC / "agents").glob("*.md"))
        if path.name not in {"README.md", "AGENTS.md"}
        and "\ntools: " in path.read_text(encoding="utf-8")
    )
    install(root / "settings.json", {"agent_mcp_servers": {agent.stem: ["docs"]}})
    text = (_plugin(root) / "agents" / agent.name).read_text(encoding="utf-8")
    assert "mcp__docs__*" in text


def test_another_apothem_plugin_is_reported(root: Path) -> None:
    root.mkdir(parents=True)
    (root / "settings.json").write_text(
        json.dumps({"enabledPlugins": {"apothem@apothem": True}}), encoding="utf-8"
    )
    run = install(root / "settings.json", {})
    assert [r for r in run.results if "apothem@apothem is also turned on" in r.message]


@pytest.mark.parametrize("stream", ["stdout", "stderr"])
def test_the_command_output_is_read_as_utf8(stream: str) -> None:
    # The arrow is not in Windows' ANSI code pages, and 0x9D alone has no
    # meaning in cp1252 or in UTF-8.
    code = f"import sys; sys.{stream}.buffer.write(b'\\xe2\\x9d\\xaf ok \\x9d')"
    status, output = claude_plugin._run([sys.executable, "-c", code], dict(os.environ))
    assert (status, output) == (0, "\u276f ok \ufffd")
