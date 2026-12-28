"""`ci-matrix.yml` leaves out only the cells `ci.yml` runs.

The suite runs on three operating systems and every supported Python version,
split over two workflows: `ci.yml`'s `quality` job has the Ubuntu and Windows
cells, and `ci-matrix.yml` has the macOS ones. `ci-matrix.yml` declares the full
matrix and excludes the cells `quality` runs, so a cell dropped from `quality`
would otherwise run nowhere, with every check green. These tests hold the two
together: every excluded cell runs whole in `quality`, on the same dependency
lock and for every change that starts `ci-matrix.yml`.
"""

from __future__ import annotations

import re
from itertools import product
from pathlib import Path

import pytest
import yaml

_REPO = Path(__file__).resolve().parents[2]
_WORKFLOWS = _REPO / ".github" / "workflows"
_OPERATING_SYSTEMS = ("ubuntu-latest", "macos-latest", "windows-latest")
_DEV_LOCK = "scripts/ci/requirements-ci-dev.txt"


def _load(name: str) -> dict:
    return yaml.safe_load((_WORKFLOWS / name).read_text(encoding="utf-8"))


def _supported_pythons() -> list[str]:
    text = (_REPO / "pyproject.toml").read_text(encoding="utf-8")
    return re.findall(r"Programming Language :: Python :: (\d+\.\d+)", text)


def _cells(matrix: dict) -> list[dict]:
    """Return the matrix's product less its excludes.

    Neither matrix has an `include`; one would add cells this does not model.
    """
    assert "include" not in matrix
    keys = [key for key in matrix if key != "exclude"]
    cells = [
        dict(zip(keys, values, strict=True))
        for values in product(*(matrix[key] for key in keys))
    ]
    return [
        cell
        for cell in cells
        if not any(
            all(cell[key] == value for key, value in rule.items())
            for rule in matrix.get("exclude", [])
        )
    ]


def _run_whole_by_quality() -> set[tuple[str, str]]:
    """Return each (OS, Python) whose `quality` cells run every test."""
    shards: dict[tuple[str, str], set[int]] = {}
    for cell in _cells(_load("ci.yml")["jobs"]["quality"]["strategy"]["matrix"]):
        key = (cell["os"], cell["python-version"])
        shards.setdefault(key, set()).add(cell["shard"])
    # Shard 0 is the whole suite; shards 1 to 3 are its three parts.
    # test_required_check_coverage.py pins the command that reads the value.
    return {key for key, found in shards.items() if found in ({0}, {1, 2, 3})}


def _run_by_ci_matrix() -> set[tuple[str, str]]:
    job = _load("ci-matrix.yml")["jobs"]["test-matrix"]
    return {
        (cell["os"], cell["python-version"])
        for cell in _cells(job["strategy"]["matrix"])
    }


def test_every_os_and_python_pair_runs_the_whole_suite_once() -> None:
    quality = _run_whole_by_quality()
    matrix = _run_by_ci_matrix()
    supported = set(product(_OPERATING_SYSTEMS, _supported_pythons()))
    assert quality | matrix == supported, "a supported pair runs in neither workflow"
    assert not quality & matrix, "both workflows run the same pair"


def test_a_ci_matrix_cell_runs_the_whole_suite() -> None:
    # A shard, a mark or a -k here would leave tests out on macOS alone.
    job = _load("ci-matrix.yml")["jobs"]["test-matrix"]
    command = job["with"]["run-command"]
    assert command.split("; ")[-1].strip() == "python -m pytest -n auto --color=yes"
    assert job["with"]["runs-on"] == "${{ matrix.os }}"
    assert job["with"]["python-version"] == "${{ matrix.python-version }}"


def test_both_workflows_install_the_same_lock() -> None:
    job = _load("ci-matrix.yml")["jobs"]["test-matrix"]
    assert job["with"]["requirements-file"] == _DEV_LOCK
    quality = _load("ci.yml")["jobs"]["quality"]
    installs = "\n".join(step.get("run", "") for step in quality["steps"])
    assert f"-r {_DEV_LOCK}" in installs


@pytest.mark.parametrize("event", ["push", "pull_request"])
def test_every_change_that_starts_ci_matrix_starts_ci(event: str) -> None:
    # YAML 1.1 reads the bare `on:` key as True.
    ci = _load("ci.yml")[True][event]
    matrix = _load("ci-matrix.yml")[True][event]
    assert matrix["branches"] == ci["branches"]
    folders = [path[:-2] for path in ci["paths"] if path.endswith("/**")]
    for path in matrix["paths"]:
        assert path in ci["paths"] or any(path.startswith(f) for f in folders), path
