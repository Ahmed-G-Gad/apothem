"""The commands that need a harness's install record stop when it cannot be read.

The record says what each install wrote. A command that cannot read it stops
before it changes a file, names the ledger and says what to do.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path

import pytest
from click.testing import CliRunner, Result

from apothem.cli import main
from apothem.lib import install_ledger

_DAMAGED = "Move that file to another folder"
_CLOSED = "Close any program that has that file open"

_WRITES = [
    ("install", "--yes", "--include-absent"),
    ("install", "--yes", "--include-absent", "--clean"),
    ("install", "--dry-run", "--include-absent"),
    ("update",),
    ("update", "--dry-run"),
    ("diff",),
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


_FAULTS = pytest.mark.parametrize(
    ("fault", "fix"), [(_damage, _DAMAGED), (_hold, _CLOSED)], ids=["damaged", "held"]
)


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """Return a project with a Windsurf install."""
    folder = tmp_path / "project"
    folder.mkdir()
    done = _run(("install", "--yes", "--include-absent"), folder)
    assert done.exit_code == 0, done.output
    return folder


def _files(*roots: Path) -> dict[Path, bytes]:
    return {
        path: path.read_bytes()
        for root in roots
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


@_FAULTS
@pytest.mark.parametrize("command", _WRITES, ids=" ".join)
def test_a_command_stops_before_it_changes_a_file(
    command: tuple[str, ...],
    fault: Callable[[Path, pytest.MonkeyPatch], None],
    fix: str,
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Install, update, their previews and diff name the ledger and the fix."""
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
def test_rollback_stops_with_an_error(
    fault: Callable[[Path, pytest.MonkeyPatch], None],
    fix: str,
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Rollback ends with an error, not a traceback, and changes nothing."""
    ledger = install_ledger.ledger_path("windsurf")
    fault(ledger, monkeypatch)
    before = _files(project)

    ran = _run(("rollback", "--yes"), project)

    assert ran.exit_code == 1, ran.output
    assert isinstance(ran.exception, SystemExit)
    assert (fix if fault is _hold else "apothem doctor") in ran.output
    assert _files(project) == before


@_FAULTS
@pytest.mark.parametrize("command", [("verify",), ("uninstall", "--yes")], ids=" ".join)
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
