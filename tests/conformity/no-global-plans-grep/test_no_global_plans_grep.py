"""Self-tests for the no-global-plans-grep validator."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Final

import pytest

_REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[3]
_GREP_PATH: Final[Path] = (
    _REPO_ROOT / "src" / "apothem" / "conformity" / "no_global_plans_grep.py"
)


def _load() -> ModuleType:
    """Load the validator from its file, as the module ``no_global_plans_grep``."""
    spec = importlib.util.spec_from_file_location("no_global_plans_grep", _GREP_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["no_global_plans_grep"] = module
    spec.loader.exec_module(module)
    return module


_MOD: Final[ModuleType] = _load()


def _git_init(repo: Path) -> None:
    """Create a minimal git repo at repo with a deterministic identity."""
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"], cwd=repo, check=True
    )
    subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
    subprocess.run(["git", "config", "commit.gpgsign", "false"], cwd=repo, check=True)


def _commit_all(repo: Path, message: str) -> None:
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(
        ["git", "commit", "-q", "-m", message, "--no-verify"], cwd=repo, check=True
    )


def test_clean_repo_with_no_plans_passes(tmp_path: Path) -> None:
    """A repo without any tracked .plans/ path returns passed=True."""
    _git_init(tmp_path)
    (tmp_path / "README.md").write_text("# repo\n", encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("print('hi')\n", encoding="utf-8")
    _commit_all(tmp_path, "init")
    result = _MOD.check(tmp_path)
    assert result.passed is True
    assert result.findings == []
    assert result.tracked_count == 2


def test_gitignored_plans_directory_passes(tmp_path: Path) -> None:
    """The recursion case: the canonical .apothem/plans/ tree exists on disk but
    is gitignored, so git ls-files returns empty for it → validator passes.
    """
    _git_init(tmp_path)
    (tmp_path / ".gitignore").write_text(".apothem/\n", encoding="utf-8")
    plans_dir = tmp_path / ".apothem" / "plans"
    plans_dir.mkdir(parents=True)
    (plans_dir / "draft.md").write_text("# draft plan\n", encoding="utf-8")
    (plans_dir / "notes.md").write_text("notes\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("# repo\n", encoding="utf-8")
    _commit_all(tmp_path, "init with gitignored .apothem/plans/")
    result = _MOD.check(tmp_path)
    assert result.passed is True
    assert result.findings == []
    # Only .gitignore + README.md are tracked; .apothem/* is ignored.
    assert result.tracked_count == 2


def test_tracked_top_level_plans_path_fails(tmp_path: Path) -> None:
    """A .plans/ directory committed at the root is a finding."""
    _git_init(tmp_path)
    plans_dir = tmp_path / ".plans"
    plans_dir.mkdir()
    (plans_dir / "draft.md").write_text("# leaked plan\n", encoding="utf-8")
    _commit_all(tmp_path, "init with leaked .plans/")
    result = _MOD.check(tmp_path)
    assert result.passed is False
    assert len(result.findings) == 1
    assert result.findings[0].path == ".plans/draft.md"
    assert "tracked in git" in result.findings[0].detail


def test_tracked_nested_plans_path_fails(tmp_path: Path) -> None:
    """A nested .plans/ path (subdir/.plans/foo) is also a finding."""
    _git_init(tmp_path)
    nested = tmp_path / "subdir" / ".plans"
    nested.mkdir(parents=True)
    (nested / "draft.md").write_text("# nested leaked plan\n", encoding="utf-8")
    _commit_all(tmp_path, "init with nested leaked .plans/")
    result = _MOD.check(tmp_path)
    assert result.passed is False
    assert len(result.findings) == 1
    assert result.findings[0].path == "subdir/.plans/draft.md"


def test_lookalike_paths_do_not_match(tmp_path: Path) -> None:
    """Paths like docs/plans-discipline.md or my.plans/x are NOT
    findings — the path-segment regex requires `.plans/` as a full
    directory name.
    """
    _git_init(tmp_path)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "plans-discipline.md").write_text(
        "# plans discipline\n", encoding="utf-8"
    )
    (tmp_path / "myplans").mkdir()
    (tmp_path / "myplans" / "x.md").write_text("# not .plans\n", encoding="utf-8")
    _commit_all(tmp_path, "init with lookalike paths")
    result = _MOD.check(tmp_path)
    assert result.passed is True
    assert result.findings == []


def test_multiple_tracked_plans_paths_all_flagged(tmp_path: Path) -> None:
    """Every tracked .plans/ path is reported; counts are accurate."""
    _git_init(tmp_path)
    plans_dir = tmp_path / ".plans"
    plans_dir.mkdir()
    (plans_dir / "a.md").write_text("a\n", encoding="utf-8")
    (plans_dir / "b.md").write_text("b\n", encoding="utf-8")
    nested = tmp_path / "modules" / ".plans"
    nested.mkdir(parents=True)
    (nested / "c.md").write_text("c\n", encoding="utf-8")
    _commit_all(tmp_path, "init with three leaked .plans/")
    result = _MOD.check(tmp_path)
    assert result.passed is False
    assert len(result.findings) == 3
    flagged = {f.path for f in result.findings}
    assert flagged == {".plans/a.md", ".plans/b.md", "modules/.plans/c.md"}


def test_main_cli_returns_exit_zero_on_pass(tmp_path: Path) -> None:
    """The CLI entry point returns EXIT_PASS (0) on a clean repo."""
    _git_init(tmp_path)
    (tmp_path / "README.md").write_text("# repo\n", encoding="utf-8")
    _commit_all(tmp_path, "init")
    rc = _MOD._main([str(_GREP_PATH), str(tmp_path)])
    assert rc == _MOD.EXIT_PASS


def test_main_cli_returns_exit_two_on_findings(tmp_path: Path) -> None:
    """The CLI entry point returns EXIT_FAIL (2) when .plans/ is tracked."""
    _git_init(tmp_path)
    (tmp_path / ".plans").mkdir()
    (tmp_path / ".plans" / "x.md").write_text("x\n", encoding="utf-8")
    _commit_all(tmp_path, "init with .plans/")
    rc = _MOD._main([str(_GREP_PATH), str(tmp_path)])
    assert rc == _MOD.EXIT_FAIL


def test_committed_plans_in_their_own_tree_pass(tmp_path: Path) -> None:
    """The root's .apothem/plans/ can be tracked; a nested one cannot."""
    _git_init(tmp_path)
    for name in (".apothem/plans/2026-12-25-a", "sub/.apothem/plans/2026-12-25-b"):
        (tmp_path / name).mkdir(parents=True)
        (tmp_path / name / "plan.md").write_text("# plan\n", encoding="utf-8")
    _commit_all(tmp_path, "add plans")
    result = _MOD.check(tmp_path)
    assert [f.path for f in result.findings] == [
        "sub/.apothem/plans/2026-12-25-b/plan.md"
    ]


def test_tracked_private_state_is_reported(tmp_path: Path) -> None:
    """Private and machine-local workspace files are findings once tracked."""
    _git_init(tmp_path)
    bad = {
        ".apothem/private/request.md",
        ".apothem/plans/2026-12-25-a/_inputs/private/x.md",
        ".apothem/adopted/2026-12-25/REPORT.md",
        ".apothem/memory/records.json",
    }
    for name in bad | {".apothem/memory/MEMORY.md", ".apothem/open-items.md"}:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("x\n", encoding="utf-8")
    _commit_all(tmp_path, "add state")
    result = _MOD.check(tmp_path)
    assert {f.path for f in result.findings} == bad


def test_a_credential_in_committed_state_is_reported_redacted(tmp_path: Path) -> None:
    """A known credential shape in a staged plan fails, and is not echoed."""
    _git_init(tmp_path)
    token = "ghp_" + "EXAMPLEFIXTURE" + "a1" * 11
    plan = tmp_path / ".apothem" / "plans" / "2026-12-25-a" / "plan.md"
    plan.parent.mkdir(parents=True)
    plan.write_text(f"# plan\n\nuse {token}\n", encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    result = _MOD.check(tmp_path)
    assert result.passed is False
    assert "line 3 holds a credential" in result.findings[0].detail
    assert token not in result.to_json()


# Synthetic, and joined at run time so that no scanner reads a token here.
_TOKEN: Final[str] = "ghp_" + "EXAMPLEFIXTURE" + "a1" * 11
_PLAN: Final[str] = ".apothem/plans/2026-12-25-a/plan.md"
_LAYOUT_PAGE: Final[Path] = (
    _REPO_ROOT / "site" / "content" / "docs" / "reference" / "plans-discipline.mdx"
)


def _write(repo: Path, name: str, data: bytes) -> Path:
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def _stage(repo: Path, *names: str) -> None:
    subprocess.run(["git", "add", "-f", "--", *names], cwd=repo, check=True)


@pytest.mark.parametrize("after", ["cleaned", "deleted"])
def test_a_staged_credential_is_found_when_the_disk_copy_is_clean(
    tmp_path: Path, after: str
) -> None:
    """The commit takes the staged content, so that is what is judged."""
    _git_init(tmp_path)
    plan = _write(tmp_path, _PLAN, f"use {_TOKEN}\n".encode())
    _stage(tmp_path, _PLAN)
    if after == "cleaned":
        plan.write_text("clean\n", encoding="utf-8")
    else:
        plan.unlink()
    result = _MOD.check(tmp_path)
    assert [f.path for f in result.findings] == [_PLAN]
    assert "in the version git holds" in result.findings[0].detail
    assert _TOKEN not in result.to_json()


def test_a_credential_added_on_disk_after_staging_is_found(tmp_path: Path) -> None:
    """The next ``git add`` would take the file on disk."""
    _git_init(tmp_path)
    plan = _write(tmp_path, _PLAN, b"clean\n")
    _stage(tmp_path, _PLAN)
    plan.write_text(f"use {_TOKEN}\n", encoding="utf-8")
    result = _MOD.check(tmp_path)
    assert [f.path for f in result.findings] == [_PLAN]
    assert "in the version git holds" not in result.findings[0].detail


def test_content_git_cannot_give_back_is_a_finding(tmp_path: Path) -> None:
    """A tracked file that could not be read has not earned a pass."""
    _git_init(tmp_path)
    entry = f"100644,{'1' * 40},{_PLAN}"
    subprocess.run(
        ["git", "update-index", "--add", "--cacheinfo", entry],
        cwd=tmp_path,
        check=True,
    )
    result = _MOD.check(tmp_path)
    assert [f.path for f in result.findings] == [_PLAN]
    assert "not checked" in result.findings[0].detail


@pytest.mark.parametrize("name", ["plan é\nx.md", "crlf.md"])
def test_an_unchanged_file_needs_no_second_git_read(
    tmp_path: Path, name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The object id tells that git and the disk hold the same content."""
    if sys.platform == "win32" and "\n" in name:
        pytest.skip("Windows has no such name")
    _git_init(tmp_path)
    path = f".apothem/plans/a/{name}"
    subprocess.run(
        ["git", "config", "core.autocrlf", "false"], cwd=tmp_path, check=True
    )
    _write(tmp_path, path, b"one\r\ntwo\r\n")
    _stage(tmp_path, path)

    def no_read(*_args: object) -> bytes:
        raise AssertionError("git was asked for content that is on disk")

    monkeypatch.setattr(_MOD, "_read_blob", no_read)
    assert _MOD.check(tmp_path).findings == []


@pytest.mark.parametrize("encoding", ["utf-8-sig", "utf-16", "utf-16-le", "utf-32"])
def test_a_credential_is_found_in_any_text_encoding(
    tmp_path: Path, encoding: str
) -> None:
    """A file that is not plain UTF-8 is read, not passed over."""
    _git_init(tmp_path)
    _write(tmp_path, _PLAN, f"# plan\nuse {_TOKEN}\n".encode(encoding))
    _stage(tmp_path, _PLAN)
    result = _MOD.check(tmp_path)
    assert [f.path for f in result.findings] == [_PLAN]
    assert "line 2 holds a credential" in result.findings[0].detail


# Workspace paths, and whether the canonical block lets git hold each one.
_WORKSPACE_PATHS: Final[dict[str, bool]] = {
    ".apothem/.keep": True,
    ".apothem/open-items.md": True,
    ".apothem/signals.md": True,
    ".apothem/plans/a/plan.md": True,
    ".apothem/plans/a/_inputs/figure.png": True,
    ".apothem/goals/a/state.md": True,
    ".apothem/docs/coverage.md": True,
    ".apothem/handoffs/a.md": True,
    ".apothem/memory/MEMORY.md": True,
    ".apothem/plans/a/elevated.md": True,
    ".apothem/memory/records.json": False,
    ".apothem/memory/sub/a.md": False,
    ".apothem/contexts/a.json": False,
    ".apothem/state/a": False,
    ".apothem/support/a": False,
    ".apothem/providers/a.yaml": False,
    ".apothem/ui-design/a.md": False,
    ".apothem/adopted/2026-12-25/REPORT.md": False,
    ".apothem/traces/a.jsonl": False,
    ".apothem/notes.md": False,
    ".apothem/private/a.md": False,
    ".apothem/plans/a/private/a.md": False,
    ".apothem/plans/a/security-audit-findings.md": False,
    ".apothem/plans/a/_outputs/audit-report-2026-12-25.md": False,
    ".apothem/plans/a/elevate-security.md": False,
    ".apothem/plans/a/.env": False,
    ".apothem/plans/a/.env.local": False,
    ".apothem/plans/a/id.key": False,
    ".apothem/plans/a/id.pem": False,
    ".apothem/plans/a/run.log": False,
    ".apothem/plans/a/run.log/part.md": False,
}


def test_the_canonical_block_decides_the_same_paths(tmp_path: Path) -> None:
    """The check and the block on the layout page let the same files in."""
    page = _LAYOUT_PAGE.read_text(encoding="utf-8")
    block = page.split("```text\n# Apothem workspace", 1)[1].split("```", 1)[0]
    _git_init(tmp_path)
    (tmp_path / ".gitignore").write_text(f"#{block}", encoding="utf-8")
    for path, let_in in _WORKSPACE_PATHS.items():
        ignored = subprocess.run(
            ["git", "check-ignore", "-q", "--no-index", path], cwd=tmp_path, check=False
        )
        assert ignored.returncode == int(let_in), path
        assert _MOD._stays_local(path) is not let_in, path


def test_every_forced_local_file_is_reported(tmp_path: Path) -> None:
    """``git add --force`` with no ignore block still meets the check."""
    _git_init(tmp_path)
    names = [name for name in _WORKSPACE_PATHS if name != ".apothem/plans/a/run.log"]
    for name in names:
        _write(tmp_path, name, b"x\n")
    _stage(tmp_path, *names)
    result = _MOD.check(tmp_path)
    assert {f.path for f in result.findings} == {
        name for name in names if not _WORKSPACE_PATHS[name]
    }


@pytest.mark.parametrize(
    ("path", "local"),
    [
        (".apothem/plans/a/Private/a.md", True),
        (".Apothem/PRIVATE/a.md", True),
        (".apothem/plans/a/ID.KEY", True),
        (".apothem/Plans/a/plan.md", False),
    ],
)
def test_letter_case_does_not_hide_a_local_file(
    tmp_path: Path, path: str, local: bool
) -> None:
    """A folder is the same one in any letter case on many disks."""
    _git_init(tmp_path)
    _write(tmp_path, path, b"x\n")
    _stage(tmp_path, path)
    findings = _MOD.check(tmp_path).findings
    assert (path in {f.path for f in findings}) is local


def test_a_conflicted_path_is_judged_on_every_side(tmp_path: Path) -> None:
    """Each side of a merge conflict is read, and the path is reported once."""
    _git_init(tmp_path)
    ids = [
        subprocess.run(
            ["git", "hash-object", "-w", "--stdin"],
            cwd=tmp_path,
            input=text.encode(),
            capture_output=True,
            check=True,
        )
        .stdout.decode()
        .strip()
        for text in ("clean\n", f"use {_TOKEN}\n")
    ]
    entries = "".join(
        f"100644 {object_id} {side}\t{_PLAN}\n"
        for side, object_id in enumerate(ids, start=2)
    )
    subprocess.run(
        ["git", "update-index", "--index-info"],
        cwd=tmp_path,
        input=entries.encode(),
        check=True,
    )
    _write(tmp_path, _PLAN, b"clean\n")
    assert [f.path for f in _MOD.check(tmp_path).findings] == [_PLAN]
