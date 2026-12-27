"""An uninstall that cannot finish says so, and says what to do.

A file Apothem wrote alone that another program holds open cannot be
deleted: the step is an error, so the uninstall is unfinished and keeps the
install recorded for the next run. A rules file saved in another encoding
than UTF-8 reaches the step that says how to fix it, instead of a decoding
error before anything is looked at.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from click.testing import CliRunner, Result

from apothem.cli import main
from apothem.cli._cmd_uninstall import _no_record_message
from apothem.harnesses._shared.install_driver_backup import _guarded_unlink
from apothem.harnesses._shared.install_driver_blocks import MARKER_LEFT
from apothem.harnesses._shared.install_driver_types import MaterializationRun, _result


def _cli(*args: str) -> Result:
    return CliRunner().invoke(main, list(args))


def _install(project: Path, tmp_path: Path) -> None:
    """Install Grok Build into *project* through the CLI with a new profile."""
    profile = tmp_path / "prof" / "profile.yaml"
    made = _cli("profile", "init", "--profile", str(profile))
    assert made.exit_code == 0, made.output
    installed = _cli(
        "install",
        "--harness",
        "grok-build",
        "--project",
        str(project),
        "--profile",
        str(profile),
        "--yes",
    )
    assert installed.exit_code == 0, installed.output


def test_an_apothem_only_file_that_cannot_be_deleted_is_an_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = tmp_path / "apothem-rules.mdc"
    target.write_text("x", encoding="utf-8")

    def unlink(self: Path, missing_ok: bool = False) -> None:
        raise PermissionError(13, "The file is in use")

    monkeypatch.setattr(Path, "unlink", unlink)

    result = _guarded_unlink(
        target, allowed_root=tmp_path, operation="surgical_uninstall"
    )

    assert result.outcome == "error"
    assert f"could not remove {target}, an Apothem-only file" in result.message
    assert "run the uninstall again" in result.message


def test_an_apothem_only_file_already_gone_is_not_counted_removed(
    tmp_path: Path,
) -> None:
    result = _guarded_unlink(
        tmp_path / "gone.mdc", allowed_root=tmp_path, operation="surgical_uninstall"
    )

    assert result.outcome == "unchanged"


def test_a_rules_file_that_is_not_utf8_gets_the_fix_not_a_decoding_error(
    tmp_path: Path,
) -> None:
    project = tmp_path / "X"
    project.mkdir()
    _install(project, tmp_path)
    rules = project / ".cursor" / "rules" / "apothem-rules.mdc"
    rules.write_bytes(rules.read_bytes() + b"\nnotes in cp1252: caf\xe9\n")

    result = _cli(
        "uninstall", "--harness", "grok-build", "--project", str(project), "--yes"
    )

    text = " ".join(result.output.split())
    assert result.exit_code == 2, result.output
    assert "codec" not in text, text
    assert "not UTF-8 text" in text
    assert "Save it as UTF-8" in text
    assert rules.exists()


@pytest.mark.parametrize(
    ("name", "on_windows", "elsewhere"),
    [
        ("my proj", '--project "work\\my proj"', "--project 'work/my proj'"),
        (
            "a & b;c(1)",
            '--project "work\\a & b;c(1)"',
            "--project 'work/a & b;c(1)'",
        ),
        # With no space, PowerShell and Git Bash pass the folder to the
        # apothem.cmd shim without its quotes, and cmd acts on the &, so on
        # Windows this folder is named as it is.
        (
            "a&b;c(1)",
            "the --project folder work\\a&b;c(1)",
            "--project 'work/a&b;c(1)'",
        ),
        # The apostrophe ends single quotes; the $ expands inside double
        # quotes, so neither shell's quotes can carry this folder.
        (
            "it's $site",
            "the --project folder work\\it's $site",
            "the --project folder work/it's $site",
        ),
    ],
)
def test_the_no_record_note_quotes_the_folder_as_commands_do(
    name: str, on_windows: str, elsewhere: str
) -> None:
    # The Note names the --project folder to check; it is quoted as every
    # printed command quotes a folder, or named as it is when the quotes
    # cannot carry it.
    folder = Path("work") / name
    kept = _result(
        "warning",
        "keep_unrecorded",
        folder / "a.md",
        "kept",
        detail={"kept_reason": "no-record"},
    )
    run = MaterializationRun(harness="grok_build", dry_run=False, results=(kept,))

    note = _no_record_message(run, "grok-build", project=folder)

    named = on_windows if os.name == "nt" else elsewhere
    assert note.endswith(
        f"; before you run apothem update, check that {named} is the folder you "
        "installed into"
    ), note
    assert note.startswith("no install record matched"), note


def test_the_no_record_note_puts_a_file_with_a_marker_left_first() -> None:
    # An update rewrites a managed block from a BEGIN marker with no END to
    # the end of the file, so the Note's check before the update also names
    # the files whose warnings say an Apothem marker was left.
    folder = Path("work") / "proj"
    kept = _result(
        "warning",
        "keep_unrecorded",
        folder / "a.md",
        "kept",
        detail={"kept_reason": "no-record"},
    )
    endless = _result(
        "warning",
        "surgical_uninstall",
        folder / "AGENTS.md",
        "BEGIN marker with no END marker",
        detail={MARKER_LEFT: "1"},
    )
    run = MaterializationRun(
        harness="grok_build", dry_run=False, results=(kept, endless)
    )

    note = _no_record_message(run, "grok-build", project=folder)
    plain = _no_record_message(
        MaterializationRun(harness="grok_build", dry_run=False, results=(kept,)),
        "grok-build",
        project=folder,
    )

    assert note.endswith(
        "is the folder you installed into, and fix the 1 file(s) whose warnings "
        "name an Apothem marker"
    ), note
    assert "Apothem marker" not in plain, plain
