"""Tests for adopting unfinished work into ``.apothem/`` (``apothem adopt``)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from datetime import date
from pathlib import Path

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.lib import workspace_adoption as adoption

_DAY = date(2026, 12, 22)


def _project(tmp_path: Path) -> Path:
    """Write a project with two planning files and three others, and return it."""
    project = tmp_path / "proj"
    project.mkdir()
    (project / "PLAN.md").write_text("# plan\n", encoding="utf-8")
    (project / "auth-spec.md").write_text("# spec\n", encoding="utf-8")
    (project / "notes.md").write_text("notes\n", encoding="utf-8")
    (project / "README.md").write_text("# readme\n", encoding="utf-8")
    (project / "main.py").write_text("print(1)\n", encoding="utf-8")
    return project


def _git(folder: Path, *arguments: str) -> None:
    """Run git in *folder*, or skip the test where git is not installed."""
    git = shutil.which("git")
    if git is None:
        pytest.skip("git is not available")
    subprocess.run([git, *arguments], cwd=folder, check=True, capture_output=True)


def _link(link: Path, target: Path) -> None:
    """Make *link* lead to the folder *target*: a junction on Windows."""
    target.mkdir(parents=True, exist_ok=True)
    link.parent.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        import _winapi

        _winapi.CreateJunction(str(target), str(link))
    else:
        link.symlink_to(target, target_is_directory=True)


def _names(items: list[adoption.AdoptionItem]) -> set[str]:
    return {item.source.name for item in items}


def _memory(home: Path, project: Path) -> Path:
    """Write the memory that Claude Code keeps for *project*, and return its folder."""
    folder = (
        home
        / ".claude"
        / "projects"
        / adoption.claude_project_slug(project.resolve())
        / "memory"
    )
    folder.mkdir(parents=True)
    (folder / "MEMORY.md").write_text("- [fact](fact.md)\n", encoding="utf-8")
    (folder / "fact.md").write_text("a fact\n", encoding="utf-8")
    return folder


def test_slug_matches_the_claude_code_project_folder_name() -> None:
    assert adoption.claude_project_slug(Path("/home/u/a.b")) == "-home-u-a-b"
    assert (
        adoption.claude_project_slug(Path("C:\\Users\\me\\Projects\\x"))
        == "C--Users-me-Projects-x"
    )


def test_discover_finds_loose_files_and_memories_only(tmp_path: Path) -> None:
    project = _project(tmp_path)
    home = tmp_path / "home"
    _memory(home, project)

    items = adoption.discover_adoptable(project, home=home, environ={}, today=_DAY)

    files = {i.source.name for i in items if i.kind == "file"}
    memories = {i.source.name for i in items if i.kind == "memory"}
    assert files == {"auth-spec.md", "notes.md", "PLAN.md"}
    assert memories == {"fact.md", "MEMORY.md"}
    folder = project / ".apothem" / "adopted" / "2026-12-22"
    assert all(i.target.is_relative_to(folder) for i in items)
    # Reading only: nothing was written.
    assert not (project / ".apothem").exists()


def test_claude_config_dir_moves_the_memory_source(tmp_path: Path) -> None:
    project = _project(tmp_path)
    config = tmp_path / "cfg"
    folder = config / "projects" / adoption.claude_project_slug(project.resolve())
    (folder / "memory").mkdir(parents=True)
    (folder / "memory" / "m.md").write_text("m\n", encoding="utf-8")

    items = adoption.discover_adoptable(
        project,
        home=tmp_path / "nohome",
        environ={"CLAUDE_CONFIG_DIR": str(config)},
        today=_DAY,
    )

    assert [i.source.name for i in items if i.kind == "memory"] == ["m.md"]


def test_git_tracked_files_are_never_adopted(tmp_path: Path) -> None:
    project = _project(tmp_path)
    try:
        subprocess.run(["git", "init", "-q"], cwd=project, check=True)
        subprocess.run(["git", "add", "PLAN.md"], cwd=project, check=True)
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("git is not available")

    items = adoption.discover_adoptable(
        project, home=tmp_path / "h", environ={}, today=_DAY
    )

    assert "PLAN.md" not in {i.source.name for i in items}


def test_adopt_copies_writes_a_report_and_keeps_sources(tmp_path: Path) -> None:
    project = _project(tmp_path)
    home = tmp_path / "home"
    memory = _memory(home, project)

    outcome = adoption.adopt_workspace(project, home=home, environ={}, today=_DAY)

    assert len(outcome.adopted) == 5
    assert outcome.report is not None
    report = outcome.report.read_text(encoding="utf-8")
    assert "auth-spec.md" in report
    assert "memories/claude-code/fact.md" in report
    assert (outcome.folder / "files" / "PLAN.md").read_text(encoding="utf-8") == (
        "# plan\n"
    )
    assert (project / "PLAN.md").is_file()
    assert (memory / "fact.md").is_file()


def test_adopt_is_idempotent_and_reports_conflicts(tmp_path: Path) -> None:
    project = _project(tmp_path)
    home = tmp_path / "home"
    adoption.adopt_workspace(project, home=home, environ={}, today=_DAY)
    (project / "notes.md").write_text("changed\n", encoding="utf-8")

    again = adoption.adopt_workspace(project, home=home, environ={}, today=_DAY)

    assert not again.adopted
    assert {i.source.name for i in again.skipped} == {"PLAN.md", "auth-spec.md"}
    assert [i.source.name for i in again.conflicts] == ["notes.md"]
    # The conflicting copy keeps its first content.
    copy = again.folder / "files" / "notes.md"
    assert copy.read_text(encoding="utf-8") == "notes\n"


def test_move_removes_project_files_but_never_memories(tmp_path: Path) -> None:
    project = _project(tmp_path)
    home = tmp_path / "home"
    memory = _memory(home, project)

    outcome = adoption.adopt_workspace(
        project, home=home, environ={}, today=_DAY, move=True
    )

    assert not (project / "PLAN.md").exists()
    assert (outcome.folder / "files" / "PLAN.md").is_file()
    assert (memory / "fact.md").is_file()
    assert len(outcome.moved) == 3


def test_nothing_to_adopt_writes_nothing(tmp_path: Path) -> None:
    project = tmp_path / "empty"
    project.mkdir()

    outcome = adoption.adopt_workspace(
        project, home=tmp_path / "h", environ={}, today=_DAY
    )

    assert outcome.report is None
    assert not (project / ".apothem").exists()


def test_no_project_file_is_adopted_when_git_cannot_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = _project(tmp_path)
    _git(project, "init", "-q")
    _git(project, "add", "PLAN.md")
    sub = project / "sub"
    sub.mkdir()
    (sub / "notes.md").write_text("n\n", encoding="utf-8")

    (project / ".git" / "index").write_bytes(b"broken")
    broken = adoption.survey_adoptable(project, home=tmp_path, environ={}, today=_DAY)
    monkeypatch.setattr(adoption.shutil, "which", lambda _name: None)
    missing = adoption.survey_adoptable(sub, home=tmp_path, environ={}, today=_DAY)

    for survey in (broken, missing):
        assert survey.items == []
        assert "git could not list" in survey.notes[0]
    adoption.adopt_workspace(project, home=tmp_path, environ={}, today=_DAY, move=True)
    assert (project / "PLAN.md").is_file()


def test_nothing_is_copied_where_git_would_see_it(tmp_path: Path) -> None:
    project = _project(tmp_path)
    home = tmp_path / "home"
    _memory(home, project)
    _git(project, "init", "-q")

    with pytest.raises(adoption.WorkspaceAdoptionError, match="gitignore"):
        adoption.adopt_workspace(project, home=home, environ={}, today=_DAY)
    assert not (project / ".apothem").exists()

    (project / ".gitignore").write_text(
        ".apothem/*\n!.apothem/.keep\n", encoding="utf-8"
    )
    outcome = adoption.adopt_workspace(project, home=home, environ={}, today=_DAY)
    assert len(outcome.adopted) == 5


def test_the_refusal_names_the_gitignore_that_would_help(tmp_path: Path) -> None:
    project = _project(tmp_path)
    ignore = ".apothem/*\n!.apothem/.keep\n"
    (tmp_path / ".gitignore").write_text(ignore, encoding="utf-8")
    _git(tmp_path, "init", "-q")

    with pytest.raises(adoption.WorkspaceAdoptionError) as refused:
        adoption.check_workspace(project)
    assert str(project / ".gitignore") in str(refused.value)

    (project / ".gitignore").write_text(ignore, encoding="utf-8")
    adoption.check_workspace(project)


@pytest.mark.parametrize("pattern", ["*", ".env*"])
def test_files_that_may_hold_a_secret_are_never_adopted(
    pattern: str, tmp_path: Path
) -> None:
    project = tmp_path / "proj"
    project.mkdir()
    for name in (".env", ".env.local", "server.pem", "TLS.KEY", "id_ed25519"):
        (project / name).write_text("secret", encoding="utf-8")

    survey = adoption.survey_adoptable(
        project, home=tmp_path, environ={}, patterns=[pattern], today=_DAY
    )

    assert survey.items == []
    assert any(".env.local may hold a secret" in note for note in survey.notes)


def test_memory_links_are_not_entered(tmp_path: Path) -> None:
    project = _project(tmp_path)
    home = tmp_path / "home"
    memory = _memory(home, project)
    outside = tmp_path / "outside"
    _link(memory / "linked", outside)
    (outside / "private.md").write_text("p", encoding="utf-8")

    inner = adoption.survey_adoptable(project, home=home, environ={}, today=_DAY)
    assert "private.md" not in _names(inner.items)
    assert "fact.md" in _names(inner.items)

    shutil.move(memory, tmp_path / "real")
    _link(memory, tmp_path / "real")
    whole = adoption.survey_adoptable(project, home=home, environ={}, today=_DAY)
    assert not [i for i in whole.items if i.kind == "memory"]
    assert "is a link" in whole.notes[0]


@pytest.mark.parametrize(
    "part", [".apothem", ".apothem/adopted", ".apothem/adopted/2026-12-22"]
)
def test_a_linked_workspace_is_refused(part: str, tmp_path: Path) -> None:
    project = _project(tmp_path)
    outside = tmp_path / "outside"
    _link(project / part, outside)

    with pytest.raises(adoption.WorkspaceAdoptionError, match="is a link"):
        adoption.adopt_workspace(
            project, home=tmp_path / "h", environ={}, today=_DAY, move=True
        )

    assert list(outside.iterdir()) == []
    assert (project / "PLAN.md").is_file()


def test_a_linked_target_folder_fails_only_its_files(tmp_path: Path) -> None:
    project = _project(tmp_path)
    home = tmp_path / "home"
    _memory(home, project)
    outside = tmp_path / "outside"
    _link(project / ".apothem" / "adopted" / "2026-12-22" / "files", outside)

    outcome = adoption.adopt_workspace(
        project, home=home, environ={}, today=_DAY, move=True
    )

    assert list(outside.iterdir()) == []
    assert _names(outcome.adopted) == {"fact.md", "MEMORY.md"}
    assert len(outcome.failed) == 3
    assert outcome.moved == []


def test_one_failing_copy_is_reported_and_the_rest_go_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = _project(tmp_path)
    real_write = adoption.write_bytes_atomically

    def write(path: Path, data: bytes) -> None:
        if path.name == "auth-spec.md":
            raise PermissionError(13, "in use")
        real_write(path, data)

    monkeypatch.setattr(adoption, "write_bytes_atomically", write)
    outcome = adoption.adopt_workspace(
        project, home=tmp_path / "h", environ={}, today=_DAY, move=True
    )

    assert [f.path.name for f in outcome.failed] == ["auth-spec.md"]
    assert (project / "auth-spec.md").is_file()
    assert {p.name for p in outcome.moved} == {"PLAN.md", "notes.md"}
    assert outcome.report is not None
    report = outcome.report.read_text(encoding="utf-8")
    assert "### Failed (1)" in report
    assert "### Moved (2)" in report


def test_no_source_is_removed_when_the_report_cannot_be_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = _project(tmp_path)

    def fail(_report: Path, _text: str) -> None:
        raise OSError(28, "no space left")

    monkeypatch.setattr(adoption, "_append_report", fail)
    with pytest.raises(OSError, match="no space"):
        adoption.adopt_workspace(
            project, home=tmp_path / "h", environ={}, today=_DAY, move=True
        )
    assert (project / "PLAN.md").is_file()


def test_the_report_takes_a_name_that_is_not_text(tmp_path: Path) -> None:
    folder = tmp_path / ".apothem" / "adopted" / "2026-12-22"
    folder.mkdir(parents=True)
    item = adoption.AdoptionItem(
        "file", tmp_path / "a\udcff|.md", folder / "files" / "a\udcff|.md", "x"
    )
    outcome = adoption.AdoptionOutcome(base=tmp_path, folder=folder, adopted=[item])

    adoption._write_run(outcome, _DAY)

    data = (folder / "REPORT.md").read_bytes()
    assert b"a\\udcff\\|.md" in data
    assert b"\r" not in data


def test_a_copy_from_an_earlier_day_counts_as_adopted(tmp_path: Path) -> None:
    project = _project(tmp_path)
    home = tmp_path / "home"
    adoption.adopt_workspace(project, home=home, environ={}, today=_DAY)
    (project / "notes.md").write_text("changed\n", encoding="utf-8")

    later = adoption.adopt_workspace(
        project, home=home, environ={}, today=date(2026, 12, 23)
    )

    assert _names(later.adopted) == {"notes.md"}
    assert _names(later.skipped) == {"PLAN.md", "auth-spec.md"}
    assert not (later.folder / "files" / "PLAN.md").exists()
    assert later.report is not None
    assert "`../2026-12-22/files/PLAN.md`" in later.report.read_text(encoding="utf-8")


def test_a_later_run_keeps_the_report(tmp_path: Path) -> None:
    project = _project(tmp_path)
    home = tmp_path / "home"
    first = adoption.adopt_workspace(project, home=home, environ={}, today=_DAY)
    assert first.report is not None
    with first.report.open("a", encoding="utf-8") as handle:
        handle.write("My own remark")
    before = first.report.read_text(encoding="utf-8")

    same = adoption.adopt_workspace(project, home=home, environ={}, today=_DAY)
    assert same.report is None
    assert first.report.read_text(encoding="utf-8") == before

    (project / "todo.md").write_text("t\n", encoding="utf-8")
    adoption.adopt_workspace(project, home=home, environ={}, today=_DAY)
    after = first.report.read_text(encoding="utf-8")
    assert after.startswith(before)
    assert "\n## Run 2\n" in after
    assert "todo.md" in after


def test_subfolders_and_worktrees_share_the_repository_memories(
    tmp_path: Path,
) -> None:
    project = _project(tmp_path)
    home = tmp_path / "home"
    _memory(home, project)
    _git(project, "init", "-q")
    identity = ("-c", "user.name=t", "-c", "user.email=t@example.com")
    _git(project, *identity, "commit", "-q", "--allow-empty", "-m", "x")
    worktree = tmp_path / "tree"
    _git(project, "worktree", "add", "-q", str(worktree))
    sub = project / "sub"
    sub.mkdir()

    for base in (sub, worktree):
        items = adoption.discover_adoptable(base, home=home, environ={}, today=_DAY)
        assert _names(items) == {"fact.md", "MEMORY.md"}


def test_cli_refuses_yes_without_move(runner: CliRunner, tmp_path: Path) -> None:
    result = runner.invoke(main, ["adopt", "--project", str(tmp_path), "--yes"])
    assert result.exit_code == 64, result.output
    assert "works only with --move" in result.output


def test_cli_with_nothing_to_adopt_succeeds(
    runner: CliRunner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")
    project = tmp_path / "proj"
    project.mkdir()

    text = runner.invoke(main, ["adopt", "--project", str(project)])
    assert text.exit_code == 0, text.output
    assert "No unfinished work to adopt" in text.output
    assert not (project / ".apothem").exists()

    machine = runner.invoke(main, ["adopt", "--project", str(project), "--json"])
    payload = json.loads(machine.output)
    assert payload["command"] == "adopt"
    assert payload["status"] == "success"
    assert payload["adopted"] == []


def test_cli_missing_project_root_is_an_expected_error(
    runner: CliRunner, tmp_path: Path
) -> None:
    missing = tmp_path / "missing"
    result = runner.invoke(main, ["adopt", "--project", str(missing), "--json"])
    assert result.exit_code == 1
    payload = json.loads(result.output)
    assert payload["command"] == "adopt"
    assert payload["error"]["field"] == "project"


def test_cli_dry_run_names_what_move_would_remove(
    runner: CliRunner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = _project(tmp_path)
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")
    argv = ["adopt", "--project", str(project), "--dry-run", "--move"]

    text = runner.invoke(main, argv)
    assert "Would then remove 3 file(s)" in text.output
    payload = json.loads(runner.invoke(main, [*argv, "--json"]).output)
    assert {Path(p).name for p in payload["would_remove"]} == {
        "PLAN.md",
        "auth-spec.md",
        "notes.md",
    }


def test_cli_refuses_a_workspace_that_cannot_hold_the_copies(
    runner: CliRunner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = _project(tmp_path)
    _git(project, "init", "-q")
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")
    argv = ["adopt", "--project", str(project), "--json"]

    refused = runner.invoke(main, argv)
    assert refused.exit_code == 1
    assert json.loads(refused.output)["error"]["code"] == "workspace.adoption_refused"
    assert not (project / ".apothem").exists()

    dry = json.loads(runner.invoke(main, [*argv, "--dry-run"]).output)
    assert any(".gitignore" in note for note in dry["notes"])


def test_cli_reports_a_folder_it_cannot_read(
    runner: CliRunner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(*_args: object, **_kwargs: object) -> None:
        raise PermissionError(13, "denied")

    monkeypatch.setattr("apothem.cli._cmd_adopt.survey_adoptable", fail)
    result = runner.invoke(main, ["adopt", "--project", str(tmp_path), "--json"])
    assert result.exit_code == 1
    assert "workspace.adoption_failed" in result.output


def test_cli_exits_2_when_a_file_failed(
    runner: CliRunner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = _project(tmp_path)
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")

    def fail(_path: Path, _data: bytes) -> None:
        raise PermissionError(13, "in use")

    monkeypatch.setattr(adoption, "write_bytes_atomically", fail)
    result = runner.invoke(main, ["adopt", "--project", str(project), "--json"])
    assert result.exit_code == 2
    payload = json.loads(result.output)
    assert payload["status"] == "partial"
    assert len(payload["failed"]) == 3


def test_cli_adopt_dry_run_lists_and_writes_nothing(
    runner: CliRunner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = _project(tmp_path)
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")

    result = runner.invoke(
        main,
        ["adopt", "--project", str(project), "--dry-run", "--json"],
    )

    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert {Path(i["source"]).name for i in payload["adoptable"]} == {
        "PLAN.md",
        "auth-spec.md",
        "notes.md",
    }
    assert not (project / ".apothem").exists()


def test_cli_adopt_copies_and_leaves_the_originals(
    runner: CliRunner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = _project(tmp_path)
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")

    result = runner.invoke(main, ["adopt", "--project", str(project), "--json"])

    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["status"] == "success"
    assert len(payload["adopted"]) == 3
    assert payload["moved"] == []
    assert Path(payload["report"]).is_file()
    assert (project / "PLAN.md").is_file()


def test_cli_move_under_json_needs_yes(
    runner: CliRunner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = _project(tmp_path)
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")

    refused = runner.invoke(
        main,
        ["adopt", "--project", str(project), "--move", "--json"],
    )
    assert "workspace.confirmation_required" in refused.output
    assert (project / "PLAN.md").is_file()

    done = runner.invoke(
        main,
        ["adopt", "--project", str(project), "--move", "--yes", "--json"],
    )
    assert done.exit_code == 0, done.output
    assert not (project / "PLAN.md").exists()


def test_cli_move_prompt_declined_copies_only(
    runner: CliRunner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = _project(tmp_path)
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")

    result = runner.invoke(
        main,
        ["adopt", "--project", str(project), "--move"],
        input="n\n",
    )

    assert result.exit_code == 0, result.output
    assert (project / "PLAN.md").is_file()
    assert "Adopted 3 file(s)" in result.output


def _memory_origins(
    project: Path, home: Path, environ: dict[str, str]
) -> dict[str, str]:
    items = adoption.discover_adoptable(project, home=home, environ=environ, today=_DAY)
    return {i.origin: i.source.name for i in items if i.kind == "memory"}


def test_gemini_memory_is_found_through_its_project_registry(tmp_path: Path) -> None:
    project = _project(tmp_path)
    home = tmp_path / "home"
    folder = home / ".gemini" / "tmp" / "proj-1" / "memory"
    folder.mkdir(parents=True)
    (folder / "g.md").write_text("g\n", encoding="utf-8")
    assert _memory_origins(project, home, {}) == {}

    registry = home / ".gemini" / "projects.json"
    key = adoption._vendor_project_path(project)
    registry.write_text(json.dumps({"projects": {key: "proj-1"}}), encoding="utf-8")
    assert _memory_origins(project, home, {}) == {"gemini-cli": "g.md"}
    moved = {"GEMINI_CLI_HOME": str(home)}
    assert _memory_origins(project, tmp_path / "x", moved) == {"gemini-cli": "g.md"}

    registry.write_text(json.dumps({"projects": {key: "../out"}}), encoding="utf-8")
    assert _memory_origins(project, home, {}) == {}


def test_qwen_memory_folder_is_the_path_and_its_hash(tmp_path: Path) -> None:
    project = _project(tmp_path)
    folder = adoption._qwen_memory(project, home=tmp_path / "home", environ={})
    prefix, _, digest = folder.parent.name.rpartition("-")
    slug = adoption.claude_project_slug(project.resolve()).lower()
    assert prefix.lower() == slug[:120]
    assert len(digest) == 16
    assert folder.parents[2] == tmp_path / "home" / ".qwen"
    folder.mkdir(parents=True)
    (folder / "q.md").write_text("q\n", encoding="utf-8")
    assert _memory_origins(project, tmp_path / "home", {}) == {"qwen-code": "q.md"}
    base = adoption._qwen_memory(
        project, home=tmp_path, environ={"QWEN_HOME": str(tmp_path / "qh")}
    )
    assert base.is_relative_to(tmp_path / "qh")
