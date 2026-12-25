"""``scripts/dev/test_timing.py`` reads pytest's durations and compares test sets.

The parsers run on captured pytest output, and ``run`` on a stand-in for
``subprocess.run``, so no test here starts a pytest session.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

_SCRIPTS_DEV = Path(__file__).resolve().parents[2] / "scripts" / "dev"
if str(_SCRIPTS_DEV) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DEV))

import test_timing as timing  # noqa: E402

_OUTPUT = """\
....s                                                                    [100%]
============================= slowest durations ==============================
12.30s call     tests/a/test_x.py::test_slow[one two]
1.20s setup    tests/a/test_x.py::test_slow[one two]
0.50s teardown tests/a/test_x.py::test_slow[one two]
0.06s call     tests/a/test_x.py::TestY::test_quick

(3 durations < 0.05s hidden.  Use -vv to show these durations.)
=========================== short test summary info ===========================
SKIPPED [1] tests/a/test_x.py:9: 3 failed in the past
4 passed, 1 skipped in 14.21s
"""


def test_a_tests_time_is_its_setup_call_and_teardown_together() -> None:
    assert timing.parse_durations(_OUTPUT) == pytest.approx(
        {
            "tests/a/test_x.py::test_slow[one two]": 14.0,
            "tests/a/test_x.py::TestY::test_quick": 0.06,
        }
    )


def test_the_outcome_comes_from_the_closing_line() -> None:
    assert timing.parse_outcomes(_OUTPUT) == {"passed": 4, "skipped": 1}
    assert timing.parse_outcomes("no summary here\n") == {}


@pytest.mark.parametrize("exit_code", [0, 1])
def test_run_reports_each_path_and_fails_with_a_failing_run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    exit_code: int,
) -> None:
    commands: list[list[str]] = []

    def fake(command: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        commands.append(command)
        return subprocess.CompletedProcess(command, exit_code, _OUTPUT, "")

    monkeypatch.setattr(timing.subprocess, "run", fake)
    out = tmp_path / "timing.json"
    assert timing.main(["run", "--out", str(out), "tests/a", "--", "-n", "2"]) == (
        exit_code
    )
    [command] = commands
    assert command[3] == "tests/a"
    assert command[-2:] == ["-n", "2"]
    entry = json.loads(out.read_text(encoding="utf-8"))["runs"]["tests/a"]
    assert entry["exit_code"] == exit_code
    assert entry["outcomes"] == {"passed": 4, "skipped": 1}
    assert (tmp_path / "timing.tests-a.log").read_text(encoding="utf-8") == _OUTPUT
    capsys.readouterr()
    assert timing.main(["slow", str(out), "--min-seconds", "14"]) == 0
    assert capsys.readouterr().out == "tests/a/test_x.py::test_slow[one two]\n"


def test_diff_names_what_changed_and_exits_1(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    before = tmp_path / "before.txt"
    after = tmp_path / "after.txt"
    before.write_text("t.py::a\nt.py::b\n", encoding="utf-8")
    after.write_text("t.py::b\nt.py::c\n", encoding="utf-8")
    assert timing.main(["diff", str(before), str(after)]) == 1
    assert capsys.readouterr().out.splitlines() == [
        "- t.py::a",
        "+ t.py::c",
        "2 before, 2 after, 2 differ",
    ]
    assert timing.main(["diff", str(before), str(before)]) == 0
