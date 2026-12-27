"""The commands that need a harness's install record stop when they cannot use it.

The record says what each install wrote. A command that cannot read it, or add
to it when that is its last step, stops before it changes a file, names the
ledger and says what to do.
"""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from pathlib import Path

import pytest
from click.testing import CliRunner, Result

from apothem.cli import main
from apothem.lib import install_ledger

_DAMAGED = "Move it to another folder"
_CLOSED = "Close any program that has that file open"

_WRITES = [
    ("install", "--yes", "--include-absent"),
    ("install", "--yes", "--include-absent", "--clean"),
    ("install", "--dry-run", "--include-absent"),
    ("update",),
    ("update", "--dry-run"),
]


def _run(command: tuple[str, ...], project: Path, *extra: str) -> Result:
    """Run *command* for Windsurf in *project*."""
    verb, *flags = command
    return CliRunner().invoke(
        main, [verb, "--harness", "windsurf", "--project", str(project), *flags, *extra]
    )


def _damage(ledger: Path, _patch: pytest.MonkeyPatch) -> None:
    ledger.write_text("{bad\n" + ledger.read_text(encoding="utf-8"), encoding="utf-8")


def _hold(ledger: Path, patch: pytest.MonkeyPatch) -> None:
    """Refuse every read of *ledger*, as the system does while a program holds it."""
    read_text = Path.read_text

    def refused(self: Path, *args: object, **kwargs: object) -> str:
        if self == ledger:
            raise PermissionError(13, "Permission denied", str(self))
        return read_text(self, *args, **kwargs)  # type: ignore[arg-type]

    patch.setattr(Path, "read_text", refused)


def _replace_with_folder(ledger: Path, _patch: pytest.MonkeyPatch) -> None:
    ledger.unlink()
    ledger.mkdir()


def _cut_off(ledger: Path, _patch: pytest.MonkeyPatch) -> None:
    """Leave the first half of the only record, as a crash or a full disk does."""
    text = ledger.read_text(encoding="utf-8")
    assert text.count("\n") == 1
    ledger.write_text(text[: len(text) // 2], encoding="utf-8")


def _protect(ledger: Path, patch: pytest.MonkeyPatch) -> None:
    """Refuse to open *ledger* for writing, as the system does for a read-only file."""
    path_open, os_open = Path.open, os.open

    def refused(self: Path, mode: str = "r", *args: object, **kwargs: object) -> object:
        if self == ledger and mode != "r":
            raise PermissionError(13, "Permission denied", str(self))
        return path_open(self, mode, *args, **kwargs)  # type: ignore[call-overload]

    def refused_fd(path: object, flags: int, *args: object, **kwargs: object) -> int:
        if path == ledger and flags & os.O_WRONLY:
            raise PermissionError(13, "Permission denied", str(path))
        return os_open(path, flags, *args, **kwargs)  # type: ignore[arg-type]

    patch.setattr(Path, "open", refused)
    patch.setattr(os, "open", refused_fd)


_UNREAD = [
    pytest.param(_damage, _DAMAGED, id="damaged"),
    pytest.param(_hold, _CLOSED, id="held"),
    pytest.param(_replace_with_folder, _DAMAGED, id="folder"),
    pytest.param(_cut_off, _DAMAGED, id="cut-off"),
]
_PROTECTED = pytest.param(_protect, _CLOSED, id="read-only")
_FAULTS = pytest.mark.parametrize(("fault", "fix"), _UNREAD)
_WRITE_FAULTS = pytest.mark.parametrize(("fault", "fix"), [*_UNREAD, _PROTECTED])


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """Return a project with a Windsurf install."""
    folder = tmp_path / "project"
    folder.mkdir()
    done = _run(("install", "--yes", "--include-absent"), folder)
    assert done.exit_code == 0, done.output
    return folder


def _files(*roots: Path) -> dict[Path, bytes]:
    """Return the bytes of every file under *roots*."""
    return {
        path: path.read_bytes()
        for root in roots
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


@_WRITE_FAULTS
@pytest.mark.parametrize("command", _WRITES, ids=" ".join)
def test_a_command_stops_before_it_changes_a_file(
    command: tuple[str, ...],
    fault: Callable[[Path, pytest.MonkeyPatch], None],
    fix: str,
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Install, update and their previews name the ledger and the fix."""
    ledger = install_ledger.ledger_path("windsurf")
    fault(ledger, monkeypatch)
    before = _files(project, Path.home())

    ran = _run(command, project, "--format", "json")

    assert ran.exit_code == 1, ran.output
    error = json.loads(ran.stdout)["error"]
    assert error["code"] == "ledger.unreadable"
    assert str(ledger) in error["reason"]
    assert error["fix"].startswith(fix)
    assert _files(project, Path.home()) == before


@_FAULTS
def test_diff_stops_with_the_fix(
    fault: Callable[[Path, pytest.MonkeyPatch], None],
    fix: str,
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ledger = install_ledger.ledger_path("windsurf")
    fault(ledger, monkeypatch)

    ran = _run(("diff",), project, "--format", "json")

    assert ran.exit_code == 1, ran.output
    error = json.loads(ran.stdout)["error"]
    assert error["code"] == "ledger.unreadable"
    assert str(ledger) in error["reason"]
    assert error["fix"].startswith(fix)


@pytest.mark.parametrize("command", [("diff",), ("verify",)], ids=" ".join)
def test_a_command_that_only_looks_needs_no_write_access(
    command: tuple[str, ...], project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _protect(install_ledger.ledger_path("windsurf"), monkeypatch)

    ran = _run(command, project)

    assert ran.exit_code == 0, ran.output


def test_the_error_says_which_access_is_missing(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _protect(install_ledger.ledger_path("windsurf"), monkeypatch)

    ran = _run(("update",), project, "--format", "json")

    message = json.loads(ran.stdout)["error"]["message"]
    assert message == "Apothem cannot write to the install record of this harness."


@_WRITE_FAULTS
def test_rollback_stops_with_an_error(
    fault: Callable[[Path, pytest.MonkeyPatch], None],
    fix: str,
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Rollback ends with an error, not a traceback, and changes nothing."""
    ledger = install_ledger.ledger_path("windsurf")
    fault(ledger, monkeypatch)
    before = _files(project, Path.home())

    ran = _run(("rollback", "--yes"), project)

    assert ran.exit_code == 1, ran.output
    assert isinstance(ran.exception, SystemExit)
    assert (fix if fix is _CLOSED else "apothem doctor") in ran.output
    assert _files(project, Path.home()) == before


@pytest.mark.parametrize(
    ("command", "fault", "fix"),
    [
        *(pytest.param(("verify",), *p.values, id=f"verify-{p.id}") for p in _UNREAD),
        *(
            pytest.param(("uninstall", "--yes"), *p.values, id=f"uninstall-{p.id}")
            for p in [*_UNREAD, _PROTECTED]
        ),
    ],
)
def test_a_harness_fails_with_the_fix(
    command: tuple[str, ...],
    fault: Callable[[Path, pytest.MonkeyPatch], None],
    fix: str,
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify and uninstall fail the harness, whole files or not, and touch nothing."""
    ledger = install_ledger.ledger_path("windsurf")
    fault(ledger, monkeypatch)
    before = _files(project, Path.home())

    ran = _run(command, project, "--format", "json")
    plain = _run(command, project)

    assert (ran.exit_code, plain.exit_code) == (1, 1), ran.output
    (row,) = json.loads(ran.stdout)["results"]
    assert row["outcome"] == "error"
    assert str(ledger) in row["message"]
    assert fix in row["message"]
    assert fix in " ".join(plain.stderr.split())
    assert _files(project, Path.home()) == before


def test_a_new_record_starts_once_the_damaged_one_is_moved(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The printed fix works: move the ledger away, update, then verify passes."""
    ledger = install_ledger.ledger_path("windsurf")
    _damage(ledger, monkeypatch)
    ledger.rename(ledger.with_name("ledger.damaged"))

    assert _run(("update",), project).exit_code == 0
    assert _run(("verify",), project).exit_code == 0
    assert _run(("uninstall", "--yes"), project).exit_code == 0


@_FAULTS
def test_another_tools_ledger_does_not_stop_an_install(
    fault: Callable[[Path, pytest.MonkeyPatch], None],
    fix: str,
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only the selected harness's own record has to be readable."""
    fault(install_ledger.ledger_path("windsurf"), monkeypatch)
    codex = ["--harness", "codex"]

    installed = CliRunner().invoke(
        main, ["install", *codex, "--yes", "--include-absent"]
    )

    assert installed.exit_code == 0, installed.output
    assert fix not in installed.output
    assert CliRunner().invoke(main, ["verify", *codex]).exit_code == 0


@_FAULTS
def test_another_tools_ledger_is_named_where_it_leaves_a_skill_unknown(
    fault: Callable[[Path, pytest.MonkeyPatch], None],
    fix: str,
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only that ledger can say who wrote the skill, so the way out starts there."""
    codex = ["--harness", "codex", "--include-absent"]
    assert CliRunner().invoke(main, ["install", *codex, "--yes"]).exit_code == 0
    skill = Path.home() / ".agents" / "skills" / "optimize" / "SKILL.md"
    skill.write_text("another version\n", encoding="utf-8")
    ledger = install_ledger.ledger_path("windsurf")
    fault(ledger, monkeypatch)

    updated = CliRunner().invoke(main, ["update", *codex, "--format", "json"])
    removed = CliRunner().invoke(
        main, ["uninstall", "--harness", "codex", "--yes", "--format", "json"]
    )

    (warning,) = [
        item["message"]
        for item in json.loads(updated.stdout)["warnings"]
        if "optimize" in str(item)
    ]
    assert skill.read_text(encoding="utf-8") == "another version\n"
    refusal = json.loads(removed.stdout)["results"][0]["message"]
    for said in (warning, refusal):
        assert str(ledger) in said
        assert "not one Apothem wrote" not in said
    assert removed.exit_code != 0


def _full(record: object, **_kwargs: object) -> None:
    raise OSError(28, "No space left on device")


def test_an_install_the_disk_cannot_record_lists_its_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The files are on disk without a record, so the error says so and names them."""
    folder = tmp_path / "project"
    folder.mkdir()
    install = ("install", "--yes", "--include-absent")
    with monkeypatch.context() as patch:
        patch.setattr(install_ledger, "append_record", _full)
        ran = _run(install, folder, "--format", "json")

    envelope = json.loads(ran.stdout)
    assert ran.exit_code == 2, ran.output
    written = envelope["error"]["files_written"]
    assert written
    assert all(Path(path).exists() for path in written)
    assert "could not be recorded" in envelope["error"]["reason"]
    assert "No space left on device" in envelope["error"]["reason"]
    assert "run the command again" in envelope["error"]["fix"]

    # The fix works: the second run records the files, so an uninstall finds them.
    # Nothing says any more who created the settings file, so its shell stays.
    assert _run(install, folder).exit_code == 0
    assert _run(("uninstall", "--yes"), folder).exit_code == 0
    ((left, text),) = _files(folder).items()
    assert left.name == "config.local.json"
    assert json.loads(text) == {"hooks": {}}


def test_a_rollback_the_disk_cannot_record_says_so(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with monkeypatch.context() as patch:
        patch.setattr(install_ledger, "append_record", _full)
        ran = _run(("rollback", "--yes"), project)

    assert isinstance(ran.exception, SystemExit)
    assert ran.exit_code != 0
    said = " ".join(ran.output.split())
    assert "the rollback could not be recorded" in said
    assert "run the command again" in said
    assert _files(project) == {}
    assert _run(("rollback", "--yes"), project).exit_code == 0
