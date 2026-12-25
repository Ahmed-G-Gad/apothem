"""An update or uninstall removes what an earlier release wrote for a member it no longer ships.

``lib/retired-names.yaml`` lists, per install source folder, the members an
earlier release shipped and this release does not. An earlier release is
simulated by installing from a copy of the source tree that still holds them;
the install record then lists what that install wrote, with its digests, as
a real earlier install's record does. An update or uninstall from the current
tree then removes those copies, as far as the record shows Apothem wrote them;
a file of the same name that the user wrote or changed stays. So does a path
the current install writes: a member that stopped shipping from one source
folder may still ship from another (``projectify``, now a command only), and
where the harness takes commands as skill folders both map to one path.

Claude Code no longer writes skills, commands, agents or output styles under
bare names (the Apothem plugin carries them; its manifest lists those entries
as ``retired``). An earlier Claude Code release is simulated by also moving
those entries back into its install list, so the earlier install writes the
listed members as earlier releases did, and the update or uninstall must find
them through the ``retired`` entries.
"""

from __future__ import annotations

import dataclasses
import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared.install_driver_planvalidation import (
    generated_targets_for_entry,
)
from apothem.harnesses._shared.install_driver_retire import (
    RETIRE_UNSHIPPED_OPERATION,
    _candidates,
    _parse_retired_names,
    load_retired_names,
    unshipped_targets,
    written_targets,
)
from apothem.lib import install_ledger
from apothem.lib.frontmatter import field_value
from apothem.lib.propagation import HarnessRules, InstallEntry, load_manifest

_SRC = install_driver.APOTHEM_SRC
_REPO = _SRC.parent.parent
_SINGLE_FILE_MODES = {"write_text", "sentinel_merge", "native_hooks"}

#: Harnesses that cover every way a member maps to a path: a user-scope root
#: whose skills, commands and agents an earlier release wrote through entries
#: the manifest now lists as ``retired`` (Claude Code: command skills, agents,
#: plus rendered rules and support files through install entries), a project
#: root (Gemini CLI: TOML commands, copied skills and rules) and a shared
#: folder in the home (Codex: ``~/.agents/skills``, TOML agents).
_HARNESSES = ("claude_code", "gemini_cli", "codex")


# --- an earlier release's source tree ------------------------------------------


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
    target.write_text("earlier release\n", encoding="utf-8")


@pytest.fixture(scope="module")
def earlier_src(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Return a copy of the source tree that still holds every listed member."""
    src = tmp_path_factory.mktemp("earlier-release") / "apothem"
    shutil.copytree(_SRC, src, ignore=shutil.ignore_patterns("__pycache__", "_vendor"))
    for folder, members in load_retired_names().items():
        for member in members:
            _add_member(src / folder, member)
    return src


# --- installs ------------------------------------------------------------------


def _roots(harness: str, base: Path) -> dict[str, Path | None]:
    if harness == "gemini_cli":
        return {"harness_root": None, "project_root": base}
    return {"harness_root": base, "project_root": None}


def _install(harness: str, base: Path) -> install_driver.MaterializationRun:
    run = install_driver.run_install(harness, **_roots(harness, base))
    install_driver.finalize_install(run, root=base)
    return run


def _earlier_rules(harness: str) -> HarnessRules:
    """Return *harness*'s rules as an earlier release applied them.

    A ``retired`` entry is one an earlier release installed, so it goes back
    into the install list.
    """
    current = load_manifest()[harness]
    return dataclasses.replace(
        current, install=[*current.install, *current.retired], retired=[]
    )


def _entries(harness: str) -> list[InstallEntry]:
    """Return the entries whose earlier members the update and uninstall walk."""
    rules = load_manifest()[harness]
    return [*rules.install, *rules.retired]


EarlierInstall = Callable[[str, Path], None]


@pytest.fixture
def earlier_install(
    earlier_src: Path, monkeypatch: pytest.MonkeyPatch
) -> EarlierInstall:
    """Return a function that installs *harness* at *base* as an earlier release."""

    def _earlier(harness: str, base: Path) -> None:
        with monkeypatch.context() as patch:
            patch.setattr(install_driver, "APOTHEM_SRC", earlier_src)
            patch.setattr(install_driver, "load_rules", _earlier_rules)
            _install(harness, base)

    return _earlier


def _written(harness: str, base: Path) -> set[str]:
    """Return the paths of unshipped members the latest record at *base* lists.

    A path the current install writes is not one of them.
    """
    record = install_ledger.latest_record(harness, root=base)
    assert record is not None
    listed = {target.path for target in record.targets}
    roots = _roots(harness, base)
    live = written_targets(load_manifest()[harness], harness_name=harness, **roots)
    return {
        str(target)
        for entry in _entries(harness)
        for target in unshipped_targets(entry, **roots)
        if str(target) in listed and str(target) not in live
    }


def _under_a_retired_entry(harness: str, base: Path) -> set[str]:
    """Return the paths a ``retired`` entry maps a member that ships now to.

    An update removes such a path as that entry's, whatever else maps to it.
    """
    rules = load_manifest()[harness]
    return {
        str(target)
        for entry in rules.retired
        for target in generated_targets_for_entry(
            entry, exclude=rules.exclude, **_roots(harness, base)
        )
    }


def _expected(harness: str, base: Path) -> set[Path]:
    """Return paths an earlier install of *harness* must have written."""
    home = Path.home()
    if harness == "claude_code":
        return {
            base / "skills" / "fortress",
            base / "skills" / "workflow",
            base / "agents" / "test-runner.md",
            base / "agents" / "codebase-explorer.md",
            base / "rules" / "determinism.md",
            base / ".apothem" / "support" / "conformity" / "file_header_grep.py",
            base / ".apothem" / "support" / "schemas" / "header-visibility.yaml",
        }
    if harness == "gemini_cli":
        return {
            base / ".gemini" / "commands" / "fortress.toml",
            base / ".gemini" / "agents" / "codebase-explorer.md",
            base / ".gemini" / "skills" / "multi-source-research",
            base / ".gemini" / "skills" / "projectify",
            base / ".gemini" / ".apothem" / "support" / "rules" / "determinism.md",
        }
    return {
        home / ".agents" / "skills" / "fortress",
        home / ".agents" / "skills" / "source-synthesis",
        home / ".config" / "apothem" / "rules" / "option-annotation.md",
        base / "agents" / "test-runner.toml",
    }


# --- update and uninstall --------------------------------------------------------


def test_claude_code_finds_its_earlier_members_through_retired_entries(
    tmp_path: Path,
) -> None:
    # The skills, commands and agents an earlier Claude Code release wrote are
    # no longer install entries, so only the retired entries map them.
    rules = load_manifest()["claude_code"]
    roots = _roots("claude_code", tmp_path)
    through_install = {
        target
        for entry in rules.install
        for target in unshipped_targets(entry, **roots)
    }
    through_retired = {
        target
        for entry in rules.retired
        for target in unshipped_targets(entry, **roots)
    }
    for path in (
        tmp_path / "skills" / "fortress",
        tmp_path / "skills" / "workflow",
        tmp_path / "agents" / "test-runner.md",
        tmp_path / "agents" / "codebase-explorer.md",
    ):
        assert path in through_retired, path
        assert path not in through_install, path


@pytest.mark.parametrize("harness", _HARNESSES)
def test_an_update_removes_what_an_earlier_release_wrote(
    harness: str, tmp_path: Path, earlier_install: EarlierInstall
) -> None:
    earlier_install(harness, tmp_path)
    written = _written(harness, tmp_path)
    assert {str(path) for path in _expected(harness, tmp_path)} <= written
    for path in written:
        assert Path(path).exists(), path

    run = _install(harness, tmp_path)

    for path in written:
        assert not Path(path).exists(), path
    retired = {
        result.path
        for result in run.results
        if result.operation == RETIRE_UNSHIPPED_OPERATION
    }
    assert retired == written - _under_a_retired_entry(harness, tmp_path)
    record = install_ledger.latest_record(harness, root=tmp_path)
    assert record is not None
    assert not {target.path for target in record.targets} & written


@pytest.mark.parametrize("harness", _HARNESSES)
def test_an_uninstall_removes_what_an_earlier_release_wrote(
    harness: str, tmp_path: Path, earlier_install: EarlierInstall
) -> None:
    earlier_install(harness, tmp_path)
    written = _written(harness, tmp_path)
    assert written

    install_driver.run_uninstall(harness, **_roots(harness, tmp_path))

    for path in written:
        assert not Path(path).exists(), path


@pytest.mark.parametrize("harness", ["gemini_cli", "opencode"])
def test_the_old_skill_of_a_command_goes_where_commands_have_a_folder(
    harness: str, tmp_path: Path, earlier_install: EarlierInstall
) -> None:
    home = tmp_path / ".gemini" if harness == "gemini_cli" else tmp_path
    skill = home / "skills" / "projectify"
    earlier_install(harness, tmp_path)
    assert (skill / "SKILL.md").is_file()

    _install(harness, tmp_path)

    assert not skill.exists()
    assert list((home / "commands").glob("projectify.*"))


def test_the_skill_folder_a_command_is_written_as_stays(
    tmp_path: Path, earlier_install: EarlierInstall
) -> None:
    # Codex takes commands as skill folders, so the command that ships now
    # writes the folder the skill that no longer ships used to fill.
    skill = Path.home() / ".agents" / "skills" / "projectify"
    earlier_install("codex", tmp_path)
    earlier_text = (skill / "SKILL.md").read_text(encoding="utf-8")

    run = _install("codex", tmp_path)

    assert (skill / "SKILL.md").read_text(encoding="utf-8") != earlier_text
    record = install_ledger.latest_record("codex", root=tmp_path)
    assert record is not None
    entry = next(target for target in record.targets if target.path == str(skill))
    assert set(entry.files or {}) == {
        path.relative_to(skill).as_posix()
        for path in skill.rglob("*")
        if path.is_file()
    }
    assert not [
        result
        for result in run.results
        if result.path == str(skill) and result.operation == RETIRE_UNSHIPPED_OPERATION
    ]

    install_driver.run_uninstall("codex", harness_root=tmp_path)
    assert not skill.exists()


def test_a_file_the_user_wrote_under_a_listed_name_stays(tmp_path: Path) -> None:
    _install("claude_code", tmp_path)
    skill = tmp_path / "skills" / "fortress" / "SKILL.md"
    agent = tmp_path / "agents" / "test-runner.md"
    for path in (skill, agent):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("---\nname: mine\n---\nmine\n", encoding="utf-8")

    run = _install("claude_code", tmp_path)
    assert not [r for r in run.results if r.operation == RETIRE_UNSHIPPED_OPERATION]
    install_driver.run_uninstall("claude_code", harness_root=tmp_path)

    for path in (skill, agent):
        assert path.read_text(encoding="utf-8").endswith("mine\n"), path


def test_a_copy_the_user_changed_stays(
    tmp_path: Path, earlier_install: EarlierInstall
) -> None:
    earlier_install("claude_code", tmp_path)
    agent = tmp_path / "agents" / "test-runner.md"
    agent.write_text("changed\n", encoding="utf-8")
    skill = tmp_path / "skills" / "fortress"
    (skill / "notes.md").write_text("mine\n", encoding="utf-8")

    run = _install("claude_code", tmp_path)

    assert agent.read_text(encoding="utf-8") == "changed\n"
    assert (skill / "notes.md").read_text(encoding="utf-8") == "mine\n"
    assert not (skill / "SKILL.md").exists()
    warned = {
        result.path
        for result in run.results
        if result.operation == RETIRE_UNSHIPPED_OPERATION
        and result.outcome == "warning"
    }
    assert {str(agent), str(skill)} <= warned
    record = install_ledger.latest_record("claude_code", root=tmp_path)
    assert record is not None
    assert not {str(agent), str(skill)} & {target.path for target in record.targets}


def test_a_record_without_digests_keeps_the_copy_with_a_warning(
    tmp_path: Path, earlier_install: EarlierInstall
) -> None:
    earlier_install("claude_code", tmp_path)
    record = install_ledger.latest_record("claude_code", root=tmp_path)
    assert record is not None
    install_ledger.append_record(
        install_ledger.LedgerRecord.create(
            harness="claude_code",
            root=tmp_path,
            kind="install",
            targets=tuple(
                dataclasses.replace(target, digest=None, files=None)
                for target in record.targets
            ),
        )
    )
    agent = tmp_path / "agents" / "test-runner.md"

    run = _install("claude_code", tmp_path)

    assert agent.is_file()
    assert any(
        result.path == str(agent)
        and result.operation == RETIRE_UNSHIPPED_OPERATION
        and result.outcome == "warning"
        and "no checksum" in result.message
        for result in run.results
    )


def test_a_shared_folder_stays_while_another_install_lists_it(
    tmp_path: Path, earlier_install: EarlierInstall
) -> None:
    first, second = tmp_path / "first", tmp_path / "second"
    for base in (first, second):
        earlier_install("codex", base)
    shared = Path.home() / ".agents" / "skills" / "fortress"
    assert shared.is_dir()

    _install("codex", first)
    assert shared.is_dir()
    assert not (first / "agents" / "test-runner.toml").exists()

    _install("codex", second)
    assert not shared.exists()


# --- the data file ---------------------------------------------------------------


def test_no_listed_member_ships() -> None:
    for folder, members in load_retired_names().items():
        assert (_SRC / folder).is_dir(), folder
        for member in members:
            assert not (_SRC / folder / member).exists(), f"{folder}/{member}"


@pytest.mark.parametrize("harness", sorted(load_manifest()))
def test_an_update_never_walks_a_path_the_install_writes(
    harness: str, tmp_path: Path
) -> None:
    # A listed member may map to such a path only where the name still ships
    # from another source folder of the same harness.
    rules = load_manifest()[harness]
    roots = {"harness_root": tmp_path / "h", "project_root": tmp_path / "p"}
    live = written_targets(rules, harness_name=harness, **roots)
    # GLM writes one settings file, which this walk leaves out.
    assert bool(live) == (harness != "glm")
    listed = {
        str(target)
        for entry in (*rules.install, *rules.retired)
        for target in unshipped_targets(entry, **roots)
    }
    shipped_elsewhere = {
        Path(member).stem
        for members in load_retired_names().values()
        for member in members
        if any(
            (_SRC / folder / name).exists()
            for folder in ("commands", "skills")
            for name in (Path(member).stem, f"{Path(member).stem}.md")
        )
    }
    assert {Path(path).name for path in listed & live} <= shipped_elsewhere
    walked = {
        str(target)
        for _entry, target, operation in _candidates(
            rules, harness_name=harness, **roots
        )
        if operation == RETIRE_UNSHIPPED_OPERATION
    }
    assert walked == listed - live


def _git(*args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(_REPO), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout


def test_the_list_holds_every_member_a_release_shipped() -> None:
    try:
        tags = _git("tag", "--list", "v*").split()
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("not a git checkout")
    if not tags:
        pytest.skip("the checkout has no release tags")
    sources = {
        entry.source.rstrip("/")
        for rules in load_manifest().values()
        for entry in (*rules.install, *rules.retired)
        if entry.mode not in _SINGLE_FILE_MODES
    }
    listed = load_retired_names()
    for folder in sorted(sources):
        shipped: set[str] = set()
        for tag in tags:
            paths = _git("ls-tree", "--name-only", tag, f"src/apothem/{folder}/")
            shipped.update(Path(path).name for path in paths.split("\n") if path)
        gone = {name for name in shipped if not (_SRC / folder / name).exists()}
        assert gone == set(listed.get(folder, ())), folder


@pytest.mark.parametrize(
    "text",
    [
        "sources: []\n",
        "sources:\n  commands: fortress.md\n",
        "sources:\n  commands:\n    - ../fortress.md\n",
        "sources:\n  commands:\n    - ''\n",
        "sources:\n  commands:\n    - a.md\n    - a.md\n",
    ],
)
def test_a_malformed_list_is_refused(text: str) -> None:
    with pytest.raises(ValueError, match=r"retired-names\.yaml"):
        _parse_retired_names(text)
