"""``pytest --fast`` leaves out the listed slow tests, and CI never does.

``tests/_shared/slow-tests.txt`` names the slow tests and ``tests/conftest.py``
marks them. ``--fast`` is for a quick local pass, so three things have to hold:
the tests it keeps and the tests it leaves out are together every test, every
entry of the list still names a test, and no CI job runs without the slow tests.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[2]
_LIST = _REPO / "tests" / "_shared" / "slow-tests.txt"


def _entries() -> list[str]:
    lines = [line.strip() for line in _LIST.read_text(encoding="utf-8").splitlines()]
    return [line for line in lines if line and not line.startswith("#")]


def _collect(*args: str) -> set[str]:
    """Return the ids of the tests that pytest would run with *args*."""
    env = {
        name: value
        for name, value in os.environ.items()
        if not name.startswith("PYTEST_")
    }
    command = [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q"]
    done = subprocess.run(
        [*command, "-n", "0", "--collect-only", *args],
        cwd=_REPO,
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=600,
        check=False,
    )
    # 5: every collected test was deselected.
    assert done.returncode in (0, 5), f"{done.stdout}\n{done.stderr}"
    return {line for line in done.stdout.splitlines() if "::" in line}


def test_fast_and_slow_tests_are_together_every_test() -> None:
    # One file the list names whole, one it names a single test of, and one it
    # does not name.
    entries = _entries()
    whole = next(entry for entry in entries if "::" not in entry)
    single = next(entry for entry in entries if "::" in entry)
    files = [whole, single.split("::", 1)[0], "tests/scripts/test_test_timing.py"]
    every = _collect(*files)
    fast = _collect("--fast", *files)
    slow = _collect("-m", "slow", *files)
    assert fast | slow == every
    assert not fast & slow
    assert slow == {
        node
        for node in every
        if any(
            node == entry or node.startswith((f"{entry}::", f"{entry}["))
            for entry in entries
        )
    }
    assert {node.split("::", 1)[0] for node in slow} == set(files[:2])
    assert {node.split("::", 1)[0] for node in fast} >= {files[2]}


@pytest.mark.parametrize("entry", _entries())
def test_every_entry_names_a_test(entry: str) -> None:
    # A renamed test would drop out of the slow list without a word. The source
    # is read rather than collected: some of the files collect nothing on an
    # operating system they do not test.
    name, *inner = entry.split("::")
    path = _REPO / name
    assert path.is_file(), entry
    source = path.read_text(encoding="utf-8")
    for part in inner:
        found = re.search(rf"^\s*(?:def|class) {re.escape(part)}\b", source, re.M)
        assert found, f"{entry}: {name} defines no {part}"


def test_no_ci_job_leaves_the_slow_tests_out() -> None:
    for workflow in sorted((_REPO / ".github" / "workflows").glob("*.yml")):
        text = workflow.read_text(encoding="utf-8")
        assert not re.search(r"--fast\b|\btest-fast\b|\bnot slow\b", text), (
            workflow.name
        )
    config = (_REPO / "pyproject.toml").read_text(encoding="utf-8")
    [addopts] = re.findall(r"^addopts = (.*)$", config, re.MULTILINE)
    assert "--fast" not in addopts
    assert "slow" not in addopts
