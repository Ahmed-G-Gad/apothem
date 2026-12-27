"""Unit tests for the claude-code harness adapter.

Protocol-conformance and install-smoke tests for the adapter.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml

from apothem.harnesses import HarnessAdapter
from apothem.harnesses import claude_code as claude_code_pkg
from apothem.harnesses._shared.install_driver import MaterializationRun
from apothem.harnesses.claude_code import ClaudeCodeAdapter


@pytest.fixture
def adapter() -> ClaudeCodeAdapter:
    return ClaudeCodeAdapter()


def test_capabilities_mcp_and_permission_surfaces() -> None:
    """MCP registers outside settings.json; permissions carry three tiers.

    MCP servers register via ``claude mcp add`` into ``~/.claude.json``
    (user/local scope) and project ``.mcp.json`` — not ``settings.json``.
    Permissions carry three tiers (``allow``/``ask``/``deny``).
    """
    caps_path = Path(claude_code_pkg.__file__).parent / "capabilities.yml"
    caps = yaml.safe_load(caps_path.read_text(encoding="utf-8"))

    mcp = " ".join(caps["mcp_servers"])
    assert "claude.json" in mcp
    assert ".mcp.json" in mcp
    assert "settings.json" not in mcp

    permissions = caps["context_ignore_surface"]
    assert "ask" in permissions
    assert "deny" in permissions


def test_protocol_conformance(adapter: ClaudeCodeAdapter) -> None:
    assert isinstance(adapter, HarnessAdapter)


def test_name(adapter: ClaudeCodeAdapter) -> None:
    assert adapter.name == "claude-code"


def test_output_path_is_path(adapter: ClaudeCodeAdapter) -> None:
    assert isinstance(adapter.output_path, Path)


def test_is_installed_returns_bool(adapter: ClaudeCodeAdapter) -> None:
    result = adapter.is_installed()
    assert isinstance(result, bool)


def test_install_accepts_empty_profile(
    adapter: ClaudeCodeAdapter,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target = tmp_path / "config"
    monkeypatch.setattr(type(adapter), "output_path", property(lambda self: target))
    adapter.install({})  # must not raise


def test_install_renders_hook_paths_and_propagates_support_trees(
    adapter: ClaudeCodeAdapter,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A full install writes settings.json with rendered absolute hook paths.

    The template's ``${HARNESS_ROOT}`` tokens resolve to the forward-slash
    absolute harness root, the permissions deny secret files and allow
    reads of the installed rule and support folders only, and the conformity gate plus schema fixtures land under the Apothem support subtree the hook entries point at.
    """
    target = tmp_path / "CLAUDE.md"
    monkeypatch.setattr(type(adapter), "output_path", property(lambda self: target))

    adapter.install({})

    text = (tmp_path / "settings.json").read_text(encoding="utf-8")
    assert "${HARNESS_ROOT}" not in text
    settings = json.loads(text)
    root_posix = tmp_path.resolve().as_posix()
    session_args = settings["hooks"]["SessionStart"][0]["hooks"][0]["args"]
    assert session_args == [
        "-E",
        "-s",
        f"{root_posix}/.apothem/support/hooks/dispatch.py",
        "SessionStart",
    ]
    deny = set(settings["permissions"]["deny"])
    assert "Read(~/.ssh/**)" in deny
    assert "Read" not in settings["permissions"]["allow"]
    # The rendered hook paths resolve to on-disk scripts of the same install.
    assert (tmp_path / ".apothem" / "support" / "hooks" / "dispatch.py").is_file()
    assert (tmp_path / ".apothem" / "support" / "conformity" / "gate.py").is_file()
    assert (tmp_path / ".apothem" / "support" / "schemas").is_dir()


def test_install_projects_profile_into_claude_md_managed_block(
    adapter: ClaudeCodeAdapter,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Two distinct profiles yield distinct CLAUDE.md managed blocks.

    The profile-derived identity/rule content appears verbatim inside the
    Apothem sentinels; the block differs across profiles; operator prose outside
    the sentinels survives; and re-install with the same profile is idempotent.
    """
    target = tmp_path / "settings.json"
    monkeypatch.setattr(type(adapter), "output_path", property(lambda self: target))
    claude_md = tmp_path / "CLAUDE.md"

    # Operator prose authored before any install must survive the merge.
    claude_md.write_text("# My Notes\n\nKeep my own instructions.\n", encoding="utf-8")

    profile_a = {"identity": {"name": "Ada Lovelace"}, "rules": ["rule-alpha"]}
    adapter.install(profile_a)
    text_a = claude_md.read_text(encoding="utf-8")

    assert "BEGIN APOTHEM MANAGED BLOCK" in text_a
    assert "Keep my own instructions." in text_a  # operator prose preserved
    assert "Ada Lovelace" in text_a
    assert "rule-alpha" in text_a

    # Idempotent re-install with the same profile is byte-identical.
    adapter.install(profile_a)
    assert claude_md.read_text(encoding="utf-8") == text_a

    # A distinct profile yields a distinct managed block.
    profile_b = {"identity": {"name": "Grace Hopper"}, "rules": ["rule-beta"]}
    adapter.install(profile_b)
    text_b = claude_md.read_text(encoding="utf-8")

    assert text_a != text_b
    assert "Grace Hopper" in text_b
    assert "rule-beta" in text_b
    # The replaced block no longer carries profile A's distinctive content.
    block_b = text_b.split("BEGIN APOTHEM MANAGED BLOCK")[1]
    assert "Ada Lovelace" not in block_b
    assert "rule-alpha" not in block_b
    # Exactly one managed block; operator prose still present.
    assert text_b.count("BEGIN APOTHEM MANAGED BLOCK") == 1
    assert "Keep my own instructions." in text_b


def test_install_interpreter_failure_leaves_no_literal_python_bin(
    adapter: ClaudeCodeAdapter,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A hook-interpreter resolution failure never leaves literal ${PYTHON_BIN}.

    H8 regression: ``resolve_python_bin`` is resolved BEFORE the manifest tree is
    written, so when it raises (no real CPython >= 3.10 on the host) the install
    aborts with nothing on disk — never a half-written ``settings.json`` whose
    every hook ``command`` still carries the unresolved ``${PYTHON_BIN}`` token
    (which would then invoke a nonexistent binary at hook-run time).
    """
    from apothem.harnesses.claude_code import install as install_mod

    target = tmp_path / "settings.json"
    monkeypatch.setattr(type(adapter), "output_path", property(lambda self: target))

    def _boom() -> Path:
        raise RuntimeError("no real CPython >= 3.10 interpreter found for hook wiring")

    monkeypatch.setattr(install_mod, "resolve_python_bin", _boom)

    with pytest.raises(RuntimeError):
        adapter.install({})

    # No tree was written at all — resolution precedes every write.
    assert not target.exists()
    # And, defensively, no file anywhere under the harness root carries the token.
    for path in tmp_path.rglob("*"):
        if path.is_file():
            assert "${PYTHON_BIN}" not in path.read_text(encoding="utf-8")


def test_uninstall_noop_when_not_installed(
    adapter: ClaudeCodeAdapter, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    missing = tmp_path / "nonexistent_config"
    monkeypatch.setattr(type(adapter), "output_path", property(lambda self: missing))
    adapter.uninstall()  # must not raise when output_path does not exist


def test_uninstall_keeps_operator_keys_and_strips_apothem(
    adapter: ClaudeCodeAdapter, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Surgical uninstall: install a real settings.json, add an operator key
    # and an operator-added deny permission, uninstall, and assert the operator
    # content survives while Apothem's keys and hook handlers are removed — with
    # NO whole-file .bak sibling in the operator directory (the pre-mutation file
    # is captured under the Apothem backup root instead).
    from apothem.harnesses._shared import install_driver

    monkeypatch.setattr(install_driver, "BACKUP_ROOT", tmp_path / "apothem-backups")
    # The manifest write_text target is ${HARNESS_ROOT}/settings.json and the
    # harness root is output_path.parent, so output_path must be settings.json.
    target = tmp_path / "settings.json"
    monkeypatch.setattr(type(adapter), "output_path", property(lambda self: target))

    adapter.install({})
    installed = json.loads(target.read_text(encoding="utf-8"))
    assert "hooks" in installed  # Apothem wired hook handlers
    # The operator augments the Apothem-installed config.
    installed["operatorCustom"] = {"keep": True}
    installed["permissions"]["deny"].append("Read(operator-secret/**)")
    target.write_text(json.dumps(installed, indent=2), encoding="utf-8")

    adapter.uninstall()

    assert target.is_file()  # operator content remains, so the file is kept
    remaining = json.loads(target.read_text(encoding="utf-8"))
    assert remaining["operatorCustom"] == {"keep": True}
    assert remaining["permissions"]["deny"] == ["Read(operator-secret/**)"]
    assert "hooks" not in remaining  # Apothem hook handlers stripped
    assert "allow" not in remaining.get("permissions", {})
    # No destructive whole-file .bak sibling in the operator directory.
    assert not list(tmp_path.glob("settings.json.*.bak"))
    # The pre-mutation file is recoverable from the Apothem backup root.
    assert list((tmp_path / "apothem-backups").rglob("settings.json"))


_SRC_ROOT = Path(claude_code_pkg.__file__).resolve().parents[2]
_TASK_READ_TOOLS = ("TaskGet", "TaskList")
_TASK_WRITE_TOOLS = ("TaskCreate", "TaskUpdate")


def test_settings_template_declares_the_schemastore_schema() -> None:
    """The settings template names its JSON schema for editor validation."""
    template = Path(claude_code_pkg.__file__).parent / "templates" / "settings.json"
    settings = json.loads(template.read_text(encoding="utf-8"))
    assert settings["$schema"] == (
        "https://json.schemastore.org/claude-code-settings.json"
    )


def _frontmatter(path: Path) -> dict[str, object]:
    """Return the frontmatter of *path*, or an empty mapping when it has none."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}
    block = text.split("---\n", 2)[1]
    loaded = yaml.safe_load(block)
    return loaded if isinstance(loaded, dict) else {}


def _tool_names(value: object) -> set[str]:
    if isinstance(value, list):
        return {str(item).strip() for item in value}
    if isinstance(value, str):
        return {part.strip() for part in value.split(",") if part.strip()}
    return set()


def test_frontmatter_names_task_tools_beside_todowrite() -> None:
    """Every tool list that names TodoWrite also names the Task tools.

    Claude Code disables TodoWrite by default in favour of TaskCreate,
    TaskGet, TaskList and TaskUpdate
    (https://code.claude.com/docs/en/tools-reference.md). The skills and agents
    install verbatim into ~/.claude/, so a grant or denial that names only
    TodoWrite no longer covers the tool the session actually has.
    """
    stale: list[str] = []
    for folder in ("skills", "agents", "commands"):
        for path in sorted((_SRC_ROOT / folder).rglob("*.md")):
            meta = _frontmatter(path)
            for field in ("allowed-tools", "tools"):
                names = _tool_names(meta.get(field))
                wanted = {*_TASK_READ_TOOLS, *_TASK_WRITE_TOOLS}
                if "TodoWrite" in names and not wanted <= names:
                    stale.append(f"{path.relative_to(_SRC_ROOT)}:{field}")
            denied = _tool_names(meta.get("disallowedTools"))
            if "TodoWrite" in denied and not set(_TASK_WRITE_TOOLS) <= denied:
                stale.append(f"{path.relative_to(_SRC_ROOT)}:disallowedTools")
    assert not stale, stale


class TestStatuslineInterpreter:
    """The interpreter the unquoted statusline command runs on Windows.

    A path with a space is written as its 8.3 short form; any other path is kept.
    The end-to-end install check proves the hook entries keep the full path.
    """

    def test_path_without_space_is_unchanged(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from apothem.harnesses.claude_code import install as install_mod

        def _no_lookup(_path: Path) -> Path:
            raise AssertionError("no short-name lookup for a path without a space")

        monkeypatch.setattr(install_mod, "windows_short_path", _no_lookup)
        python = Path(
            "C:/Users/User/AppData/Local/Programs/Python/Python314/python.exe"
        )

        assert install_mod._statusline_interpreter(python) == python

    def test_spaced_path_uses_short_form_when_available(
        self, windows_short_names: Callable[[dict[str, str | None]], Any]
    ) -> None:
        from apothem.harnesses.claude_code import install as install_mod

        python = Path("C:/Program Files/Python314/python.exe")
        short = Path("C:/PROGRA~1/PYTHON~1/python.exe")
        windows_short_names({str(python): str(short)})

        assert install_mod._statusline_interpreter(python) == short

    def test_spaced_path_without_short_form_is_unchanged(
        self, windows_short_names: Callable[[dict[str, str | None]], Any]
    ) -> None:
        from apothem.harnesses.claude_code import install as install_mod

        python = Path("C:/Program Files/Python314/python.exe")
        windows_short_names({})

        assert install_mod._statusline_interpreter(python) == python

    def test_install_gives_statusline_the_short_form_and_hooks_the_full_path(
        self,
        adapter: ClaudeCodeAdapter,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        windows_short_names: Callable[[dict[str, str | None]], Any],
    ) -> None:
        from apothem.harnesses.claude_code import install as install_mod

        python = tmp_path / "Program Files" / "Python314" / "python.exe"
        short = tmp_path / "PROGRA~1" / "PYTHON~1" / "python.exe"
        windows_short_names({str(python): str(short)})
        monkeypatch.setattr(install_mod, "resolve_python_bin", lambda: python)
        target = tmp_path / "settings.json"
        monkeypatch.setattr(type(adapter), "output_path", property(lambda self: target))

        adapter.install({})

        root_posix = tmp_path.resolve().as_posix()
        support = tmp_path / ".apothem" / "support" / "statuslines"
        statusline = json.loads(
            (support / "conformity.json").read_text(encoding="utf-8")
        )
        assert statusline["command"] == (
            f"{short.as_posix()} -E -s "
            f'"{root_posix}/.apothem/support/statuslines/render.py"'
        )
        settings = json.loads((tmp_path / "settings.json").read_text(encoding="utf-8"))
        hook = settings["hooks"]["SessionStart"][0]["hooks"][0]
        assert hook["command"] == python.as_posix()


class TestStatuslineLayout:
    """The statusline renderer lives in the support subtree, unwired.

    Claude Code runs a status line only from the ``statusLine`` settings key and
    reads no ``statuslines/`` folder, so the renderer and its snippet are support
    files, kept with the other support files under ``.apothem/support/``.
    Settings stay the user's: the install never writes ``statusLine``.
    """

    @staticmethod
    def _install(
        adapter: ClaudeCodeAdapter,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> MaterializationRun:
        """Install Claude Code with its settings file in *tmp_path*."""
        target = tmp_path / "settings.json"
        monkeypatch.setattr(type(adapter), "output_path", property(lambda self: target))
        return adapter.install({})

    def test_renderer_and_snippet_ship_under_the_support_subtree(
        self,
        adapter: ClaudeCodeAdapter,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        self._install(adapter, tmp_path, monkeypatch)

        support = tmp_path / ".apothem" / "support" / "statuslines"
        assert (support / "render.py").is_file()
        assert not (tmp_path / "statuslines").exists()
        snippet = json.loads((support / "conformity.json").read_text(encoding="utf-8"))
        # Only the keys Claude Code documents for statusLine.
        assert set(snippet) <= {"type", "command", "padding", "refreshInterval"}
        assert snippet["type"] == "command"
        root_posix = tmp_path.resolve().as_posix()
        assert snippet["command"].endswith(
            f'"{root_posix}/.apothem/support/statuslines/render.py"'
        )
        settings = json.loads((tmp_path / "settings.json").read_text(encoding="utf-8"))
        assert "statusLine" not in settings

    @staticmethod
    def _legacy(tmp_path: Path, files: dict[str, str]) -> Path:
        """Write an earlier release's statusline copies and its install record."""
        from apothem.harnesses._shared.install_driver_digests import file_digest
        from apothem.lib import install_ledger

        legacy = tmp_path / "statuslines"
        legacy.mkdir()
        for name, text in files.items():
            (legacy / name).write_text(text, encoding="utf-8")
        recorded = {name: file_digest(legacy / name) for name in files}
        record = install_ledger.LedgerRecord.create(
            harness="claude_code",
            root=tmp_path,
            kind="install",
            targets=(
                install_ledger.LedgerTarget(
                    path=str(legacy),
                    mode="merge_tree_entries",
                    ownership_class="apothem-owned",
                    files={k: v for k, v in recorded.items() if v is not None},
                ),
            ),
        )
        install_ledger.append_record(record)
        return legacy

    def test_an_update_removes_the_copies_an_earlier_release_wrote(
        self,
        adapter: ClaudeCodeAdapter,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        legacy = self._legacy(
            tmp_path, {"render.py": "old renderer\n", "statusline.md": "old doc\n"}
        )

        run = self._install(adapter, tmp_path, monkeypatch)

        assert not legacy.exists()
        # Only the user settings file is read for a statusLine that runs the
        # renderer, so the removal says so and names the new path.
        warnings = [r.message for r in run.results if r.outcome == "warning"]
        notice = [m for m in warnings if "removed" in m and "render.py" in m]
        assert len(notice) == 1
        assert str(tmp_path / "settings.json") in notice[0]
        assert ".apothem/support/statuslines/render.py" in notice[0]

    def test_a_rollback_restores_the_copies_the_update_removed(
        self,
        adapter: ClaudeCodeAdapter,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        from apothem.harnesses._shared import install_driver
        from apothem.lib import install_ledger

        monkeypatch.setattr(install_driver, "BACKUP_ROOT", tmp_path / "backups")
        legacy = self._legacy(
            tmp_path, {"render.py": "old renderer\n", "statusline.md": "old doc\n"}
        )
        self._install(adapter, tmp_path, monkeypatch)
        assert not legacy.exists()
        record = install_ledger.current_install_record("claude_code", root=tmp_path)
        assert record is not None

        install_driver.rollback_install(
            record, harness_name="claude_code", harness_root=tmp_path
        )

        assert (legacy / "render.py").read_text(encoding="utf-8") == "old renderer\n"
        assert (legacy / "statusline.md").read_text(encoding="utf-8") == "old doc\n"

    def test_a_changed_copy_or_a_wired_one_stays_with_a_warning(
        self,
        adapter: ClaudeCodeAdapter,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        legacy = self._legacy(
            tmp_path, {"render.py": "old renderer\n", "statusline.md": "old doc\n"}
        )
        (legacy / "statusline.md").write_text("my notes\n", encoding="utf-8")
        (tmp_path / "settings.json").write_text(
            json.dumps(
                {
                    "statusLine": {
                        "type": "command",
                        "command": f'python3 "{legacy.as_posix()}/render.py"',
                    }
                }
            ),
            encoding="utf-8",
        )

        run = self._install(adapter, tmp_path, monkeypatch)

        assert (legacy / "render.py").is_file()
        assert (legacy / "statusline.md").read_text(encoding="utf-8") == "my notes\n"
        warnings = [r.message for r in run.results if r.outcome == "warning"]
        assert any("statusLine" in m and "render.py" in m for m in warnings)
        assert any("statusline.md" in m for m in warnings)
        settings = json.loads((tmp_path / "settings.json").read_text(encoding="utf-8"))
        assert settings["statusLine"]["command"].endswith('/render.py"')
