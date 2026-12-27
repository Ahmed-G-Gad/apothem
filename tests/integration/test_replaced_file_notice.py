"""An install names each file it replaced that no Apothem install lists.

A command, agent or skill of the user's with an Apothem name is backed up and
replaced. The run says so in a ``Note:`` line and in the result's
``detail.notice``; a file an earlier install wrote is replaced without one.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result

from apothem.cli import main
from apothem.lib import install_ledger
from apothem.lib.propagation import user_home
from apothem.schemas import profile_minimal_path

MINE = b"my own text\n"
#: The folder each tool reads its commands, agents and skills from.
ROOTS = {"qwen-code": ".qwen", "opencode": ".config/opencode"}


@pytest.fixture(autouse=True)
def _default_homes(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("OPENCODE_CONFIG_DIR", "XDG_CONFIG_HOME", "QWEN_HOME"):
        monkeypatch.delenv(name, raising=False)


def _run(harness: str, *args: str) -> Result:
    """Install *harness* through the CLI, which must exit 0; return the result."""
    result = CliRunner().invoke(
        main,
        [
            "install", "--harness", harness,
            "--profile", str(profile_minimal_path()), *args,
        ],
    )  # fmt: skip
    assert result.exit_code == 0, result.output
    return result


def _mine(harness: str) -> list[Path]:
    """Write a command, an agent and a skill of the user's; return their paths."""
    root = user_home() / ROOTS[harness]
    files = [
        root / "commands" / "elevate.md",
        root / "agents" / "security-scanner.md",
        root / "skills" / "perspectives" / "SKILL.md",
    ]
    for file in files:
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(MINE)
    return [*files[:2], files[2].parent]


def _notices(harness: str) -> dict[str, str]:
    """Install with --json; return the notice of each replaced path."""
    found = {}
    for result in json.loads(_run(harness, "--json").stdout)["results"]:
        notice = result.get("detail", {}).get("notice", "")
        if notice.startswith("replaced "):
            found[result["path"]] = notice
            assert notice.endswith(f"is at {result['backup_path']}")
            backup = Path(result["backup_path"])
            assert (
                backup / "SKILL.md" if backup.is_dir() else backup
            ).read_bytes() == (MINE)
    return found


@pytest.mark.parametrize("harness", sorted(ROOTS))
def test_the_json_result_names_each_file_of_the_users(harness: str) -> None:
    mine = _mine(harness)

    notices = _notices(harness)

    assert {Path(path) for path in notices} == set(mine)
    assert all("which no Apothem install lists" in text for text in notices.values())


def test_the_plain_run_prints_one_line_per_file_once() -> None:
    mine = _mine("qwen-code")

    first = "".join(_run("qwen-code").output.split())
    for path in mine:
        assert first.count("".join(f"replaced {path}, which".split())) == 1

    # Those files are Apothem's now, so replacing them again needs no line.
    mine[0].write_bytes(b"an edit\n")
    again = _run("qwen-code").output
    assert b"an edit" not in mine[0].read_bytes()
    assert "replaced" not in again


def test_an_unreadable_ledger_gives_no_notice(monkeypatch: pytest.MonkeyPatch) -> None:
    from apothem.harnesses._shared import install_driver_replaced

    def unreadable(_harness: str) -> list[install_ledger.LedgerRecord]:
        raise install_ledger.LedgerError("damaged")

    _mine("qwen-code")
    monkeypatch.setattr(
        install_driver_replaced,
        "install_ledger",
        type(
            "Ledger",
            (),
            {
                "read_records": staticmethod(unreadable),
                "LedgerError": install_ledger.LedgerError,
            },
        ),
    )

    assert _notices("qwen-code") == {}
