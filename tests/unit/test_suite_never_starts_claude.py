"""No test can start the developer's own ``claude`` command.

``claude plugin marketplace add`` and ``claude plugin install`` write into the
real Claude Code folder, whatever home a test redirected. ``tests/conftest.py``
stops that three ways, and these tests pin each one:

- ``APOTHEM_CLAUDE_CLI`` is ``none`` from the moment pytest imports the
  conftest, in every test and in every child process a test starts (an empty
  value would not reach a child on Windows), so a Claude Code install writes
  the plugin settings entries and runs no command;
- the session replaces :data:`apothem.harnesses.claude_code.plugin.run_cli`
  with a runner that refuses, so a test that names a command through the
  setting without standing in for the runner fails instead of starting it;
- an install that reaches the plugin step with the setting off writes the
  settings entries.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from apothem.harnesses.claude_code import plugin as claude_plugin

_REFUSAL = "Tests never start a real `claude` command"


def test_the_claude_command_setting_is_off_in_each_test() -> None:
    assert os.environ.get(claude_plugin.CLI_ENV) == claude_plugin.CLI_OFF
    assert claude_plugin.find_claude_cli() is None


@pytest.mark.parametrize("value", ["", "none", "NONE", "  none  "])
def test_an_off_value_runs_no_command(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv(claude_plugin.CLI_ENV, value)
    assert claude_plugin.find_claude_cli() is None


def test_a_child_process_runs_no_claude_command() -> None:
    # The child imports Apothem from this checkout; the rest of its
    # environment is inherited, as any child process a test starts.
    source = str(Path(claude_plugin.__file__).resolve().parents[3])
    path = os.pathsep.join(filter(None, [source, os.environ.get("PYTHONPATH")]))
    done = subprocess.run(
        [
            sys.executable,
            "-c",
            "import json\n"
            "from apothem.harnesses.claude_code import plugin\n"
            "print(json.dumps([plugin.find_claude_cli(),"
            f" __import__('os').environ.get({claude_plugin.CLI_ENV!r})]))",
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
        env={**os.environ, "PYTHONPATH": path},
    )
    assert json.loads(done.stdout) == [None, claude_plugin.CLI_OFF]


def test_the_runner_refuses_every_command() -> None:
    with pytest.raises(AssertionError, match=_REFUSAL):
        claude_plugin.run_cli(["claude", "--version"], dict(os.environ))


def test_naming_a_command_without_a_stand_in_stops_the_test(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(claude_plugin.CLI_ENV, "claude")
    harness_root = tmp_path / ".claude"
    harness_root.mkdir()
    with pytest.raises(AssertionError, match=_REFUSAL):
        claude_plugin.register(harness_root, tmp_path / "marketplace")


def test_registration_writes_the_settings_entries(tmp_path: Path) -> None:
    harness_root = tmp_path / ".claude"
    harness_root.mkdir()
    marketplace = tmp_path / "marketplace"
    results = claude_plugin.register(harness_root, marketplace)
    assert [r.detail.get("registration") for r in results] == ["settings"]
    settings = json.loads((harness_root / "settings.json").read_text("utf-8"))
    assert claude_plugin.registered(settings, marketplace)
