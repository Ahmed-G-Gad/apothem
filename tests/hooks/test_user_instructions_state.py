"""The session-start line about an old copy of the user's instructions."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

_HOOKS_DIR = Path(__file__).resolve().parents[2] / "src" / "apothem" / "hooks"
for _path in (_HOOKS_DIR, _HOOKS_DIR / "lib"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import session_start_bootstrap as ssb  # noqa: E402
import user_instructions_state as state  # noqa: E402
from vendor_contract import CONTRACTS  # noqa: E402

from apothem.cli import main  # noqa: E402
from apothem.harnesses._shared.install_driver_verify import (  # noqa: E402
    profile_anchor_targets,
)
from apothem.lib.harness_instruction_files import INSTRUCTION_FILES  # noqa: E402
from apothem.lib.harness_materializer import wrap_managed_block  # noqa: E402
from apothem.lib.harness_registry import get_harness_entry  # noqa: E402
from apothem.lib.user_instructions import (  # noqa: E402
    InstructionsConfig,
    digest,
    instruction_lines,
    pointer_lines,
)

_TEXT = "# Style\nPlain words.\n"
#: The hook contract that runs under each tool with a private copy.
_CONTRACT_OF = {"github-copilot": "copilot", "windsurf": "devin"}
_HARNESS_OF = {contract: harness for harness, contract in _CONTRACT_OF.items()}


@pytest.fixture(autouse=True)
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "home"
    (folder / ".config" / "apothem").mkdir(parents=True)
    monkeypatch.setenv("HOME", str(folder))
    monkeypatch.setenv("USERPROFILE", str(folder))
    for name in ("CLAUDE_PLUGIN_ROOT", "CLAUDE_CONFIG_DIR", "COPILOT_HOME"):
        monkeypatch.delenv(name, raising=False)
    return folder


def _save(home: Path, text: str = _TEXT) -> None:
    path = home / ".config" / "apothem" / "user-instructions.md"
    path.write_text(text, encoding="utf-8")


def _block(text: str = _TEXT) -> str:
    config = InstructionsConfig(text=text, path=str(Path.home() / "me.md"))
    return wrap_managed_block("\n".join(instruction_lines(config, "codex", "Codex")))


def _codex(home: Path, content: str) -> Path:
    hooks = home / ".codex" / "hooks"
    hooks.mkdir(parents=True)
    (home / ".codex" / "AGENTS.md").write_text(content, encoding="utf-8")
    return hooks


@pytest.mark.parametrize("raw", ["", "\n\n", _TEXT, "\ufeffa  \r\nb\r\n \r\n", "é\n"])
def test_the_digest_is_the_one_the_install_writes(raw: str) -> None:
    text = raw.removeprefix("\ufeff")
    assert state.text_digest(raw.encode()) == (digest(text) if text.strip() else "")


def test_the_copies_are_the_ones_the_install_writes(home: Path, tmp_path: Path) -> None:
    expected = {
        _CONTRACT_OF.get(harness, harness): entry.path
        for harness, entry in INSTRUCTION_FILES.items()
        if entry.carrier == "copy" and _CONTRACT_OF.get(harness, harness) in CONTRACTS
    }
    assert {
        contract: f"~/{folder}/{name}"
        for contract, (_, folder, name, _) in state.COPIES.items()
    } == expected
    for contract, (*_, project_file) in state.COPIES.items():
        harness = _HARNESS_OF.get(contract, contract)
        root = tmp_path / "project"
        assert root / project_file in profile_anchor_targets(
            get_harness_entry(harness).package_key, harness_root=None, project_root=root
        )
    del home


def test_a_current_copy_says_nothing(home: Path) -> None:
    _save(home)
    assert state.instructions_notice("", _codex(home, _block())) == ""


def test_an_old_or_missing_copy_sends_the_session_to_the_file(home: Path) -> None:
    _save(home, "New words.\n")
    hooks = _codex(home, _block())
    assert "changed since" in state.instructions_notice("", hooks)
    (home / ".codex" / "AGENTS.md").write_text(wrap_managed_block("# Profile"))
    line = state.instructions_notice("", hooks)
    assert "not in this tool's instruction file yet" in line
    assert "user-instructions.md" in line


def test_a_file_that_names_the_users_file_needs_no_line(home: Path) -> None:
    _save(home)
    config = InstructionsConfig(text=_TEXT, path="x")
    hooks = _codex(home, wrap_managed_block("\n".join(pointer_lines(config))))
    assert state.instructions_notice("", hooks) == ""


@pytest.mark.parametrize("profile", ["instructions:\n  file: null\n", ""])
def test_no_instructions_means_no_line(home: Path, profile: str) -> None:
    if profile:
        _save(home)
    (home / ".config/apothem/profile.yaml").write_text(profile, encoding="utf-8")
    assert state.instructions_notice("", _codex(home, _block("Other."))) == ""


def test_the_profile_may_name_another_file(home: Path) -> None:
    (home / "me.md").write_text(_TEXT, encoding="utf-8")
    profile = home / ".config/apothem/profile.yaml"
    profile.write_text('instructions:\n  file: "~/me.md"\n', encoding="utf-8")
    assert "me.md" in state.instructions_notice("", _codex(home, _block("Other.")))


@pytest.mark.parametrize(
    "block",
    [
        "  only_for:\n    Style:\n      - codex\n      - zed\n  file: me.md\n",
        "  only_for:\n    Style:\n    - codex\n  'file': me.md  # mine\n",
        "  file: me.md\n  only_for: {Style: [codex, zed]}\n",
    ],
)
def test_the_rest_of_the_block_may_have_any_shape(home: Path, block: str) -> None:
    folder = home / ".config" / "apothem"
    (folder / "me.md").write_text(_TEXT, encoding="utf-8")
    _save(home, "Not this one.\n")
    profile = f"identity:\n  name: Ada\ninstructions:\n{block}rules: []\n"
    (folder / "profile.yaml").write_text(profile, encoding="utf-8")
    assert "me.md" in state.instructions_notice("", _codex(home, _block("Other.")))


def test_a_block_that_cannot_be_read_means_no_line(home: Path) -> None:
    _save(home)
    profile = "instructions: {file: me.md, only_for: {Style: [codex, zed]}}\n"
    (home / ".config/apothem/profile.yaml").write_text(profile, encoding="utf-8")
    assert state.instructions_notice("", _codex(home, _block("Other."))) == ""


def test_a_copy_that_follows_another_profile_is_left_to_it(home: Path) -> None:
    _save(home)
    config = InstructionsConfig(text="Other.", path="x", another_profile=True)
    block = wrap_managed_block("\n".join(instruction_lines(config, "codex", "Codex")))
    assert state.instructions_notice("", _codex(home, block)) == ""


def test_a_new_file_beside_the_old_one_sends_the_session_to_it(home: Path) -> None:
    _save(home)
    (home / "mine.md").write_text("New words.\n", encoding="utf-8")
    profile = home / ".config/apothem/profile.yaml"
    profile.write_text("instructions:\n  file: ~/mine.md\n", encoding="utf-8")
    line = state.instructions_notice("", _codex(home, _block()))
    assert "changed since" in line
    assert "mine.md" in line


def test_the_users_own_text_around_the_block_is_not_read(home: Path) -> None:
    _save(home)
    pasted = "<!-- user-instructions: 0123456789ab -->\n"
    content = f"{pasted}\n{_block()}\n{pasted}"
    assert state.instructions_notice("", _codex(home, content)) == ""


@pytest.mark.parametrize(
    "name",
    ["é.md", "漢字/a b.md", "it's.md", "me: a.md", "a #1.md", f"{'long ' * 30}.md"],
)
def test_a_name_the_profile_command_writes_is_read(home: Path, name: str) -> None:
    folder = home / ".config" / "apothem"
    (folder / "profile.yaml").write_text("identity:\n  name: Ada\n", encoding="utf-8")
    (folder / name).parent.mkdir(exist_ok=True)
    (folder / name).write_text(_TEXT, encoding="utf-8")
    result = CliRunner().invoke(main, ["profile", "set", "instructions.file", name])
    assert result.exit_code == 0, result.output
    hooks = _codex(home, _block("Older words."))
    assert str(Path(name)) in state.instructions_notice("", hooks)


@pytest.mark.parametrize(
    ("value", "name"),
    [
        ("'it''s.md'", "it's.md"),
        ('"\\xE9.md"  # mine', "é.md"),
        ("me.md # mine", "me.md"),
        ("me#1.md", "me#1.md"),
        ("~", None),
        (">-", None),
        ("&name me.md", None),
        ('"no end', None),
        ("", None),
    ],
)
def test_a_value_is_read_as_yaml_or_not_at_all(value: str, name: str | None) -> None:
    assert (state._string(f" {value}") or None) == name


@pytest.mark.parametrize(
    "profile",
    [
        '"instructions":\n  file: null\n',
        "instructions:\n  {file: me.md, only_for: {Style: [codex, zed]}}\n",
        "{identity: {name: Ada}, instructions: {file: null}}\n",
    ],
)
def test_a_profile_that_cannot_be_read_means_no_line(home: Path, profile: str) -> None:
    _save(home)
    (home / ".config/apothem/profile.yaml").write_text(profile, encoding="utf-8")
    assert state.instructions_notice("", _codex(home, _block("Other."))) == ""


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="named pipes are POSIX")
def test_a_named_pipe_does_not_stop_the_session(home: Path) -> None:
    os.mkfifo(home / ".config" / "apothem" / "user-instructions.md")
    assert state.instructions_notice("", _codex(home, _block())) == ""


@pytest.mark.parametrize("contract", sorted(state.COPIES))
def test_a_project_file_without_the_line_sends_the_session_to_the_file(
    home: Path, contract: str, tmp_path: Path
) -> None:
    _save(home)
    project = tmp_path / "project"
    own = project / state.COPIES[contract][3]
    own.parent.mkdir(parents=True)
    own.write_text(wrap_managed_block("# Profile"), encoding="utf-8")
    hooks = project / ".apothem" / "support" / "hooks"
    assert "not in this tool's" in state.instructions_notice(contract, hooks)
    config = InstructionsConfig(text=_TEXT, path="x")
    own.write_text(wrap_managed_block("\n".join(pointer_lines(config))))
    assert state.instructions_notice(contract, hooks) == ""


@pytest.mark.parametrize("contract", sorted(state.COPIES))
def test_a_tool_in_a_project_is_checked_by_its_private_copy(
    home: Path, contract: str, tmp_path: Path
) -> None:
    _save(home)
    hooks = tmp_path / "project" / ".apothem" / "support" / "hooks"
    assert state.instructions_notice(contract, hooks) == ""
    _, folder, name, _ = state.COPIES[contract]
    copy = home / folder / name
    copy.parent.mkdir(parents=True)
    copy.write_text(_block("Older words."), encoding="utf-8")
    assert "changed since" in state.instructions_notice(contract, hooks)
    copy.write_text(_block(), encoding="utf-8")
    assert state.instructions_notice(contract, hooks) == ""


def test_a_tool_whose_text_may_be_withheld_gets_no_line(
    home: Path, tmp_path: Path
) -> None:
    _save(home)
    profile = "instructions:\n  only_for: {Style: [codex]}\n"
    (home / ".config/apothem/profile.yaml").write_text(profile, encoding="utf-8")
    own = tmp_path / "project" / state.COPIES["kiro"][3]
    own.parent.mkdir(parents=True)
    own.write_text(wrap_managed_block("# Profile"), encoding="utf-8")
    hooks = tmp_path / "project" / ".apothem" / "support" / "hooks"
    assert state.instructions_notice("kiro", hooks) == ""


def test_a_plugin_alone_gets_the_line_until_the_tool_has_the_text(
    home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _save(home)
    monkeypatch.setenv("CLAUDE_PLUGIN_ROOT", "/plugin")
    context = ssb.build_context(_HOOKS_DIR.parent, {"source": "compact"}, home)
    assert "standing instructions are not in this tool's" in context
    (home / ".claude").mkdir()
    (home / ".claude" / "CLAUDE.md").write_text(_block(), encoding="utf-8")
    context = ssb.build_context(_HOOKS_DIR.parent, {"source": "startup"}, home)
    assert "standing instructions" not in context
