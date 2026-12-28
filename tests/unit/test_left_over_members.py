"""An update or uninstall removes what the last install wrote and this one does not.

The install record lists every path an install wrote. A member of an install
source folder (a skill, command, agent, rule or support file) can stop being
written: it no longer ships, or the harness now uses its name for a feature of
its own. The first case is simulated by installing from a copy of the source
tree that holds extra members, the second by emptying Qwen Code's list of its
own names for one install.

Each path goes only as far as the record shows Apothem wrote it (see
:mod:`apothem.harnesses._shared.install_driver_retire`): a file of the same name
that the user wrote or changed stays. So does a path the current install writes:
a member can move from one source folder to another, and where the harness takes
commands as skill folders both map to one path.
"""

from __future__ import annotations

import dataclasses
import fnmatch
import shutil
from collections.abc import Callable
from pathlib import Path

import pytest

from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver_retire import (
    RETIRE_OPERATION,
    left_over_targets,
    written_targets,
)
from apothem.harnesses._shared.install_driver_types import literal_glob, member_name
from apothem.lib import harness_builtin_names, install_ledger
from apothem.lib.frontmatter import field_value
from apothem.lib.propagation import InstallEntry, load_manifest

_SRC = install_driver.APOTHEM_SRC

#: Members the copied source tree holds and the shipped one does not, one per
#: source folder. ``projectify`` ships as a command, so its extra skill shares
#: a name with it.
_EXTRA: dict[str, tuple[str, ...]] = {
    "agents": ("extra-agent.md",),
    "commands": ("extra-command.md",),
    "conformity": ("extra_grep.py",),
    "rules": ("extra-rule.md",),
    "skills": ("extra-skill", "projectify"),
}

#: Harnesses that cover every way a member maps to a path: a user-scope root
#: (Claude Code: rendered rules and support files), a project root (Gemini CLI:
#: TOML commands, copied skills and rules) and a shared folder in the home
#: (Codex: ``~/.agents/skills``, TOML agents).
_HARNESSES = ("claude_code", "gemini_cli", "codex")


def _with_name(text: str, name: str) -> str:
    """Return *text* with its frontmatter ``name:`` set to *name*."""
    lines = text.splitlines(keepends=True)
    for index, line in enumerate(lines):
        if line.startswith("name:"):
            lines[index] = f"name: {name}\n"
            break
    return "".join(lines)


def _add_member(folder: Path, member: str) -> None:
    """Write a stand-in for *member* into the source *folder*.

    A folder member is a copy of a shipped skill folder and a Markdown member
    a copy of a shipped one (an on-demand rule, for a rule), each renamed in
    its frontmatter; any other file gets a line of text.
    """
    target = folder / member
    if "." not in member:
        model = next(p for p in sorted(folder.iterdir()) if (p / "SKILL.md").is_file())
        shutil.copytree(model, target)
        skill = target / "SKILL.md"
        skill.write_text(
            _with_name(skill.read_text(encoding="utf-8"), member), encoding="utf-8"
        )
        return
    if member.endswith(".md"):
        model = next(
            p
            for p in sorted(folder.glob("*.md"))
            if p.name != "README.md"
            and (field_value(p, "alwaysApply") or "").strip().lower() != "true"
        )
        target.write_text(
            _with_name(model.read_text(encoding="utf-8"), member[:-3]),
            encoding="utf-8",
        )
        return
    target.write_text("# extra\n", encoding="utf-8")


@pytest.fixture(scope="module")
def larger_src(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Return a copy of the source tree that also holds the extra members."""
    src = tmp_path_factory.mktemp("larger-source") / "apothem"
    shutil.copytree(_SRC, src, ignore=shutil.ignore_patterns("__pycache__", "_vendor"))
    for folder, members in _EXTRA.items():
        for member in members:
            _add_member(src / folder, member)
    return src


def _roots(harness: str, base: Path) -> dict[str, Path | None]:
    if harness == "gemini_cli":
        return {"harness_root": None, "project_root": base}
    return {"harness_root": base, "project_root": None}


def _install(harness: str, base: Path) -> install_driver.MaterializationRun:
    run = install_driver.run_install(harness, **_roots(harness, base))
    install_driver.finalize_install(run, root=base)
    return run


LargerInstall = Callable[[str, Path], None]


@pytest.fixture
def larger_install(larger_src: Path, monkeypatch: pytest.MonkeyPatch) -> LargerInstall:
    """Return a function that installs a harness from the larger source tree."""

    def _larger(harness: str, base: Path) -> None:
        with monkeypatch.context() as patch:
            patch.setattr(install_driver, "APOTHEM_SRC", larger_src)
            _install(harness, base)

    return _larger


def _targets(harness: str, base: Path) -> tuple[install_ledger.LedgerTarget, ...]:
    """Return what the latest install record at *base* lists."""
    record = install_ledger.latest_record(harness, root=base)
    assert record is not None
    return record.targets


def _left_over(harness: str, base: Path) -> set[Path]:
    """Return the recorded paths that an install from the shipped tree leaves out."""
    return set(
        left_over_targets(
            load_manifest()[harness],
            _targets(harness, base),
            harness_name=harness,
            **_roots(harness, base),
        )
    )


def _expected(harness: str, base: Path) -> set[Path]:
    """Return the paths of the extra members *harness* writes."""
    support = base / ".apothem" / "support"
    if harness == "claude_code":
        return {base / "rules" / "extra-rule.md", support / "conformity/extra_grep.py"}
    if harness == "gemini_cli":
        home = base / ".gemini"
        return {
            home / "commands" / "extra-command.toml",
            home / "agents" / "extra-agent.md",
            home / "skills" / "extra-skill",
            home / "skills" / "projectify",
            home / ".apothem" / "support" / "rules" / "extra-rule.md",
        }
    skills = Path.home() / ".agents" / "skills"
    return {
        skills / "extra-skill",
        skills / "extra-command",
        Path.home() / ".config" / "apothem" / "rules" / "extra-rule.md",
        base / "agents" / "extra-agent.toml",
    }


@pytest.mark.parametrize("harness", _HARNESSES)
def test_an_update_removes_what_it_does_not_write(
    harness: str, tmp_path: Path, larger_install: LargerInstall
) -> None:
    larger_install(harness, tmp_path)
    left_over = _left_over(harness, tmp_path)
    assert _expected(harness, tmp_path) <= left_over
    for path in left_over:
        assert path.exists(), path

    run = _install(harness, tmp_path)

    for path in left_over:
        assert not path.exists(), path
    removed = [r for r in run.results if r.operation == RETIRE_OPERATION]
    assert {Path(r.path) for r in removed} == left_over
    assert all(r.backup_path for r in removed)
    assert not {Path(t.path) for t in _targets(harness, tmp_path)} & left_over


@pytest.mark.parametrize("harness", _HARNESSES)
def test_an_uninstall_removes_what_an_install_would_not_write(
    harness: str, tmp_path: Path, larger_install: LargerInstall
) -> None:
    larger_install(harness, tmp_path)
    left_over = _left_over(harness, tmp_path)
    assert left_over

    install_driver.run_uninstall(harness, **_roots(harness, tmp_path))

    for path in left_over:
        assert not path.exists(), path


def test_the_skill_folder_a_command_is_written_as_stays(
    tmp_path: Path, larger_install: LargerInstall
) -> None:
    # Codex takes commands as skill folders, so the command that ships writes
    # the same folder as the extra skill of that name.
    skill = Path.home() / ".agents" / "skills" / "projectify"
    larger_install("codex", tmp_path)
    before = (skill / "SKILL.md").read_text(encoding="utf-8")
    assert skill not in _left_over("codex", tmp_path)

    run = _install("codex", tmp_path)

    assert (skill / "SKILL.md").read_text(encoding="utf-8") != before
    entry = next(t for t in _targets("codex", tmp_path) if t.path == str(skill))
    assert set(entry.files or {}) == {
        path.relative_to(skill).as_posix()
        for path in skill.rglob("*")
        if path.is_file()
    }
    assert not [
        r
        for r in run.results
        if r.path == str(skill) and r.operation == RETIRE_OPERATION
    ]

    install_driver.run_uninstall("codex", harness_root=tmp_path)
    assert not skill.exists()


def test_a_file_the_record_does_not_list_stays(tmp_path: Path) -> None:
    _install("gemini_cli", tmp_path)
    skill = tmp_path / ".gemini" / "skills" / "extra-skill" / "SKILL.md"
    agent = tmp_path / ".gemini" / "agents" / "extra-agent.md"
    for path in (skill, agent):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("---\nname: mine\n---\nmine\n", encoding="utf-8")

    run = _install("gemini_cli", tmp_path)
    assert not [r for r in run.results if r.operation == RETIRE_OPERATION]
    install_driver.run_uninstall("gemini_cli", project_root=tmp_path)

    for path in (skill, agent):
        assert path.read_text(encoding="utf-8").endswith("mine\n"), path


def test_a_copy_the_user_changed_stays(
    tmp_path: Path, larger_install: LargerInstall
) -> None:
    larger_install("gemini_cli", tmp_path)
    agent = tmp_path / ".gemini" / "agents" / "extra-agent.md"
    agent.write_text("changed\n", encoding="utf-8")
    skill = tmp_path / ".gemini" / "skills" / "extra-skill"
    (skill / "notes.md").write_text("mine\n", encoding="utf-8")

    run = _install("gemini_cli", tmp_path)

    assert agent.read_text(encoding="utf-8") == "changed\n"
    assert (skill / "notes.md").read_text(encoding="utf-8") == "mine\n"
    assert not (skill / "SKILL.md").exists()
    warned = {
        result.path
        for result in run.results
        if result.operation == RETIRE_OPERATION and result.outcome == "warning"
    }
    assert {str(agent), str(skill)} <= warned
    listed = {target.path for target in _targets("gemini_cli", tmp_path)}
    assert not {str(agent), str(skill)} & listed


def test_a_record_without_a_checksum_keeps_the_copy_with_a_warning(
    tmp_path: Path, larger_install: LargerInstall
) -> None:
    larger_install("gemini_cli", tmp_path)
    install_ledger.append_record(
        install_ledger.LedgerRecord.create(
            harness="gemini_cli",
            root=tmp_path,
            kind="install",
            targets=tuple(
                dataclasses.replace(target, digest=None, files=None)
                for target in _targets("gemini_cli", tmp_path)
            ),
        )
    )
    agent = tmp_path / ".gemini" / "agents" / "extra-agent.md"

    run = _install("gemini_cli", tmp_path)

    assert agent.is_file()
    assert any(
        result.path == str(agent)
        and result.operation == RETIRE_OPERATION
        and result.outcome == "warning"
        and "no checksum" in result.message
        for result in run.results
    )


def test_a_shared_folder_stays_while_another_install_lists_it(
    tmp_path: Path, larger_install: LargerInstall
) -> None:
    first, second = tmp_path / "first", tmp_path / "second"
    for base in (first, second):
        larger_install("codex", base)
    shared = Path.home() / ".agents" / "skills" / "extra-skill"
    assert shared.is_dir()

    _install("codex", first)
    assert shared.is_dir()
    assert not (first / "agents" / "extra-agent.toml").exists()

    _install("codex", second)
    assert not shared.exists()


@pytest.mark.parametrize("harness", sorted(load_manifest()))
def test_nothing_is_left_over_after_an_install(harness: str, tmp_path: Path) -> None:
    # Every member path a record lists is one the same install writes, so a
    # second install removes nothing.
    scopes = {entry.target.split("/")[0] for entry in load_manifest()[harness].install}
    roots: dict[str, Path | None] = (
        {"harness_root": None, "project_root": tmp_path}
        if "${PROJECT_ROOT}" in scopes
        else {"harness_root": tmp_path, "project_root": None}
    )
    run = install_driver.run_install(harness, **roots)
    install_driver.finalize_install(run, root=tmp_path)
    rules = load_manifest()[harness]
    # GLM writes one settings file, which this walk leaves out.
    live = written_targets(rules, harness_name=harness, **roots)
    assert bool(live) == (harness != "glm")
    assert not left_over_targets(
        rules, _targets(harness, tmp_path), harness_name=harness, **roots
    )


# Names a harness uses for its own commands


def _install_with_reserved_names(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Install Qwen Code as if it had no commands of its own."""
    with monkeypatch.context() as patch:
        patch.setitem(harness_builtin_names._BUILTIN_NAMES, "qwen_code", frozenset())
        _install("qwen_code", root)
    assert (root / "skills").is_dir()
    assert (root / "commands" / "plan.md").is_file()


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


def test_an_update_removes_a_command_whose_name_the_harness_took(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _install_with_reserved_names(tmp_path, monkeypatch)
    run = _install("qwen_code", tmp_path)
    retired = {
        Path(r.path).name for r in run.results if r.operation == RETIRE_OPERATION
    }
    # The Markdown command keeps its .md suffix: the mode decides the file name.
    assert {"plan.md", "goal.md"} <= retired
    for name in retired:
        assert not (tmp_path / "commands" / name).exists(), name
    names = {Path(target.path).name for target in _targets("qwen_code", tmp_path)}
    assert not names & retired


def test_a_command_the_user_changed_stays(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _install_with_reserved_names(tmp_path, monkeypatch)
    command = tmp_path / "commands" / "plan.md"
    command.write_text("mine\n", encoding="utf-8")
    _install("qwen_code", tmp_path)
    assert command.read_text(encoding="utf-8") == "mine\n"


def test_an_uninstall_removes_a_command_whose_name_the_harness_took(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _install_with_reserved_names(tmp_path, monkeypatch)
    install_driver.run_uninstall("qwen_code", harness_root=tmp_path)
    assert not (tmp_path / "commands" / "plan.md").exists()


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


def test_the_manifest_names_what_the_claude_code_plugin_carries(
    tmp_path: Path,
) -> None:
    # The plugin key is the gate's evidence that the cohorts reach Claude Code;
    # the plugin copy must carry each one.
    from apothem.harnesses.claude_code import plugin as claude_plugin

    rules = load_manifest()["claude_code"]
    assert sorted(rules.plugin) == ["agents/", "commands/", "output-styles/", "skills/"]
    installed = {entry.source for entry in rules.install}
    assert not installed & set(rules.plugin)
    marketplace = tmp_path / "marketplace"
    claude_plugin.stage(marketplace, grants=None, harness_root=tmp_path / ".claude")
    carried = marketplace / "apothem"
    for source in ("agents", "skills", "output-styles"):
        assert any((carried / source).iterdir()), source
    # Commands ship as skills, one folder per command.
    assert (carried / "skills" / "plan-spec" / "SKILL.md").is_file()
