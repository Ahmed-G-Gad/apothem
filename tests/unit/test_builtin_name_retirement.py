"""An install removes the copies an earlier release wrote that it no longer writes.

Two kinds of copy are retired (see ``install_driver_retire``):

* A command or skill an earlier release wrote under a name the harness uses
  for its own feature. Qwen Code is the example: it writes skill folders and
  Markdown command files under their bare names, and ``plan`` and ``goal`` are
  its own commands. An earlier release is simulated by emptying Qwen Code's
  list of its own names for one install.
* What a manifest ``retired`` entry names. Claude Code is the example: earlier
  releases wrote bare skills, agents and output styles to ``~/.claude``, which
  the Apothem plugin now carries. An earlier release is simulated by
  installing with those entries moved back into the install list.

Each copy goes only as far as the install record shows Apothem wrote it.
"""

from __future__ import annotations

import fnmatch
from dataclasses import replace
from pathlib import Path

import pytest

from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver_retire import (
    RETIRE_ENTRY_OPERATION,
    RETIRE_OPERATION,
    member_name,
)
from apothem.harnesses._shared.install_driver_types import literal_glob
from apothem.harnesses._shared.install_driver_written import KEPT_FILES
from apothem.lib import harness_builtin_names, install_ledger
from apothem.lib.propagation import InstallEntry, _parse_manifest_text, load_manifest


def _install(harness: str, root: Path) -> install_driver.MaterializationRun:
    run = install_driver.run_install(harness, harness_root=root)
    install_driver.finalize_install(run, root=root)
    return run


def _earlier_qwen_install(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    with monkeypatch.context() as patch:
        patch.setitem(harness_builtin_names._BUILTIN_NAMES, "qwen_code", frozenset())
        _install("qwen_code", root)
    assert (root / "skills").is_dir()
    assert (root / "commands" / "plan.md").is_file()


def _earlier_claude_install(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Install Claude Code as a release that still had the colliding names did."""
    current = load_manifest()["claude_code"]
    earlier = replace(current, install=[*current.install, *current.retired], retired=[])
    with monkeypatch.context() as patch:
        patch.setitem(harness_builtin_names._BUILTIN_NAMES, "claude_code", frozenset())
        patch.setattr(
            install_driver,
            "load_rules",
            lambda name: earlier if name == "claude_code" else load_manifest()[name],
        )
        _install("claude_code", root)
    assert (root / "skills" / "plan-spec" / "SKILL.md").is_file()
    assert (root / "skills" / "plan" / "SKILL.md").is_file()
    assert any((root / "agents").glob("*.md"))
    assert any((root / "output-styles").glob("*.md"))


def test_member_name_follows_the_mode() -> None:
    folder = InstallEntry(source="skills/", target="x/", mode="native_skills")
    command = InstallEntry(source="commands/", target="x/", mode="markdown_commands")
    toml = InstallEntry(source="commands/", target="x/", mode="gemini_commands")
    assert member_name(folder, Path("x/plan")) == "plan"
    assert member_name(command, Path("x/plan.md")) == "plan"
    assert member_name(toml, Path("x/plan.toml")) == "plan"
    # A folder keeps its whole name: plan.v2 is not plan.
    assert member_name(folder, Path("x/plan.v2")) == "plan.v2"


def test_the_install_leaves_out_qwen_code_names(tmp_path: Path) -> None:
    _install("qwen_code", tmp_path)
    for name in ("plan", "goal"):
        assert not (tmp_path / "commands" / f"{name}.md").exists(), name
        assert not (tmp_path / "skills" / name).exists(), name
    assert (tmp_path / "commands" / "plan-spec.md").is_file()


def test_an_update_removes_the_copy_an_earlier_release_wrote(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _earlier_qwen_install(tmp_path, monkeypatch)
    run = _install("qwen_code", tmp_path)
    retired = {
        Path(r.path).name for r in run.results if r.operation == RETIRE_OPERATION
    }
    # The Markdown command keeps its .md suffix: the mode decides the file name.
    assert {"plan.md", "goal.md"} <= retired
    for name in retired:
        assert not (tmp_path / "commands" / name).exists(), name
    record = install_ledger.latest_record("qwen_code", root=tmp_path)
    assert record is not None
    names = {Path(target.path).name for target in record.targets}
    assert not names & retired


def test_a_file_the_user_changed_stays(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _earlier_qwen_install(tmp_path, monkeypatch)
    command = tmp_path / "commands" / "plan.md"
    command.write_text("mine\n", encoding="utf-8")
    _install("qwen_code", tmp_path)
    assert command.read_text(encoding="utf-8") == "mine\n"


def test_a_file_no_install_recorded_stays(tmp_path: Path) -> None:
    own = tmp_path / "commands" / "plan.md"
    own.parent.mkdir(parents=True)
    own.write_text("mine\n", encoding="utf-8")
    run = _install("qwen_code", tmp_path)
    assert not [r for r in run.results if r.operation == RETIRE_OPERATION]
    assert own.read_text(encoding="utf-8") == "mine\n"


def test_an_uninstall_removes_the_earlier_qwen_copy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _earlier_qwen_install(tmp_path, monkeypatch)
    install_driver.run_uninstall("qwen_code", harness_root=tmp_path)
    assert not (tmp_path / "commands" / "plan.md").exists()


def test_an_update_retires_the_bare_claude_code_copies(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _earlier_claude_install(tmp_path, monkeypatch)
    run = _install("claude_code", tmp_path)
    retired = [r for r in run.results if r.operation == RETIRE_ENTRY_OPERATION]
    assert retired
    assert all(r.backup_path for r in retired if r.changed)
    assert not any((tmp_path / "skills").glob("*/SKILL.md"))
    assert not any((tmp_path / "agents").glob("*.md"))
    assert not any((tmp_path / "output-styles").glob("*.md"))
    # The built-in names an earlier release wrote go the same way.
    assert not (tmp_path / "skills" / "plan").exists()
    record = install_ledger.latest_record("claude_code", root=tmp_path)
    assert record is not None
    listed = {target.path for target in record.targets}
    assert not listed & {r.path for r in retired}


def test_a_bare_claude_code_copy_the_user_changed_stays(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _earlier_claude_install(tmp_path, monkeypatch)
    skill = tmp_path / "skills" / "plan-spec" / "SKILL.md"
    skill.write_text("mine\n", encoding="utf-8")
    run = _install("claude_code", tmp_path)
    assert skill.read_text(encoding="utf-8") == "mine\n"
    kept = [
        r
        for r in run.results
        if r.operation == RETIRE_ENTRY_OPERATION and Path(r.path).name == "plan-spec"
    ]
    assert kept
    assert str(skill) in kept[0].detail.get(KEPT_FILES, "")


def test_an_uninstall_removes_the_bare_claude_code_copies(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _earlier_claude_install(tmp_path, monkeypatch)
    install_driver.run_uninstall("claude_code", harness_root=tmp_path)
    assert not any((tmp_path / "skills").glob("*/SKILL.md"))
    assert not any((tmp_path / "agents").glob("*.md"))


@pytest.mark.parametrize(
    ("name", "pattern"),
    [("plan", "plan"), ("?", "[?]"), ("a*b", "a[*]b"), ("[x]", "[[]x]")],
)
def test_a_reserved_name_is_matched_exactly(name: str, pattern: str) -> None:
    # Copilot lists "?" as a command; as a glob it would match every
    # one-character name, so each reserved name is escaped first.
    assert literal_glob(name) == pattern
    assert fnmatch.fnmatchcase(name, literal_glob(name))
    if name == "?":
        assert not fnmatch.fnmatchcase("a", literal_glob(name))


def test_the_claude_code_manifest_retires_the_plugin_cohorts() -> None:
    rules = load_manifest()["claude_code"]
    sources = {entry.source.rstrip("/") for entry in rules.retired}
    assert sources == {"agents", "commands", "skills", "output-styles"}
    installed = {entry.source.rstrip("/") for entry in rules.install}
    assert not installed & sources


@pytest.mark.parametrize(
    ("entry", "message"),
    [
        (
            "{source: skills/, target: '${USER_HOME}/.agents/skills/', mode: native_skills}",
            "user-level",
        ),
        ("{source: rules/, target: rules/, mode: claude_rules}", "uses mode"),
        (
            "{source: skills/, target: skills/, mode: native_skills,"
            " ownership_class: operator-owned}",
            "apothem-owned",
        ),
    ],
)
def test_a_retired_entry_must_be_walkable(entry: str, message: str) -> None:
    text = (
        f"harnesses:\n  claude_code:\n    install: []\n    retired:\n      - {entry}\n"
    )
    with pytest.raises(ValueError, match=message):
        _parse_manifest_text(text)


def test_the_manifest_names_what_the_claude_code_plugin_carries(
    tmp_path: Path,
) -> None:
    # The plugin key is the gate's evidence that the cohorts still reach
    # Claude Code; the plugin copy must carry each one.
    from apothem.harnesses.claude_code import plugin as claude_plugin

    rules = load_manifest()["claude_code"]
    assert sorted(rules.plugin) == sorted(e.source for e in rules.retired)
    marketplace = tmp_path / "marketplace"
    claude_plugin.stage(marketplace, grants=None, harness_root=tmp_path / ".claude")
    carried = marketplace / "apothem"
    for source in ("agents", "skills", "output-styles"):
        assert any((carried / source).iterdir()), source
    # Commands ship as skills, one folder per command.
    assert (carried / "skills" / "plan-spec" / "SKILL.md").is_file()
