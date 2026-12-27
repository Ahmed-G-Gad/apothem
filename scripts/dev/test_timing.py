"""Time the test suite one folder or file at a time, and compare test sets.

Why this exists. The whole suite runs for hours on a small machine, so a
speed change is measured one test folder or file at a time, and the slowest
tests are the ones worth a look. This script runs pytest on each path with
``--durations``, keeps the wall time of each run and the time of each test
(setup, call and teardown added up), and writes one JSON report. The same
report feeds ``slow``, which prints the node ids at or over a time limit, to
choose the entries of ``tests/_shared/slow-tests.txt`` from.

A speed change must leave the collected tests as they were, so ``collect``
writes the sorted node ids pytest collects and ``diff`` compares two such
lists and exits 1 when they differ.

Usage::

    python scripts/dev/test_timing.py run --out timing.json tests/hooks tests/unit/test_cli.py -- -n 2
    python scripts/dev/test_timing.py report timing.json --top 30
    python scripts/dev/test_timing.py slow timing.json --min-seconds 5
    python scripts/dev/test_timing.py collect --out before.txt
    python scripts/dev/test_timing.py diff before.txt after.txt

Arguments after ``--`` go to pytest unchanged. Run it from the repository root
with the development environment active. ``run`` exits 1 when a pytest run did
not pass, since the time of a failing run is not a measurement of the suite.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import TypedDict

# Test paths are relative to this folder, and pytest runs in it.
REPO_ROOT = Path(__file__).resolve().parents[2]

#: One line of pytest's ``--durations`` table: seconds, phase, node id.
_DURATION = re.compile(
    r"^\s*([0-9]+(?:\.[0-9]+)?)s\s+(setup|call|teardown)\s+(\S.*?)\s*$"
)
#: pytest's closing line, for example ``12 passed, 1 skipped in 3.21s``.
_OUTCOME = re.compile(
    r"([0-9]+) (passed|failed|skipped|errors?|xfailed|xpassed|deselected)"
)


class Run(TypedDict):
    """What one pytest run took.

    Attributes:
        wall_seconds: The time from start to exit, start-up included.
        exit_code: pytest's exit code; 0 when every test passed.
        outcomes: Outcome to count, such as ``{"passed": 12}``.
        tests: Node id to seconds (setup, call and teardown added up). A test
            whose every phase is under ``--durations-min`` is left out.
    """

    wall_seconds: float
    exit_code: int
    outcomes: dict[str, int]
    tests: dict[str, float]


class Report(TypedDict):
    """The JSON report ``run`` writes.

    Attributes:
        pytest_args: The arguments after ``--``, which every run got.
        runs: Test path to its :class:`Run`, in the order they ran.
    """

    pytest_args: list[str]
    runs: dict[str, Run]


def _paths(given: list[str]) -> list[str]:
    """Return the *given* test paths, or each folder under ``tests/`` with tests."""
    if given:
        return given
    tests = REPO_ROOT / "tests"
    return sorted(
        f"tests/{child.name}"
        for child in tests.iterdir()
        if child.is_dir() and any(child.rglob("test_*.py"))
    )


def parse_durations(text: str) -> dict[str, float]:
    """Return each node id's setup + call + teardown seconds from pytest output.

    Args:
        text: The output of a run with ``--durations=0``.

    Returns:
        Node id -> seconds.
    """
    totals: dict[str, float] = defaultdict(float)
    for line in text.splitlines():
        match = _DURATION.match(line)
        if match:
            totals[match[3]] += float(match[1])
    return dict(totals)


def parse_outcomes(text: str) -> dict[str, int]:
    """Return the counts on pytest's closing summary line.

    Args:
        text: The output of a pytest run.

    Returns:
        Outcome -> count, such as ``passed``; empty when there is no summary line.

    Example:
        >>> parse_outcomes("3 passed, 1 skipped in 2.10s")
        {'passed': 3, 'skipped': 1}
    """
    lines = [
        line for line in text.splitlines() if " in " in line and _OUTCOME.search(line)
    ]
    if not lines:
        return {}
    return {kind: int(count) for count, kind in _OUTCOME.findall(lines[-1])}


def run_paths(
    paths: list[str], extra: list[str], min_seconds: float, log_stem: Path
) -> Report:
    """Run pytest on each path and return the timing report.

    Each run's whole output goes to ``<log_stem>.<path>.log``, so a failing
    or erroring test can be read after the run.

    Args:
        paths: The test folders and files, each timed in a run of its own.
        extra: More arguments for every pytest run.
        min_seconds: Leave out a test phase shorter than this many seconds.
        log_stem: The path each log's name starts with.

    Returns:
        Each path's wall time, exit code, outcomes and test times.
    """
    runs: dict[str, Run] = {}
    for path in paths:
        command = [
            sys.executable,
            "-m",
            "pytest",
            path,
            "-p",
            "no:cacheprovider",
            "-q",
            "--durations=0",
            f"--durations-min={min_seconds}",
            *extra,
        ]
        print(f"== {path}: {' '.join(command[1:])}", flush=True)
        start = time.monotonic()
        done = subprocess.run(  # noqa: S603 - fixed argv, no shell
            command,
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        wall = time.monotonic() - start
        output = done.stdout + done.stderr
        slug = re.sub(r"[^\w.-]+", "-", path)
        log = log_stem.with_name(f"{log_stem.name}.{slug}.log")
        log.write_text(output, encoding="utf-8")
        tests = parse_durations(output)
        runs[path] = {
            "wall_seconds": round(wall, 2),
            "exit_code": done.returncode,
            "outcomes": parse_outcomes(output),
            "tests": dict(sorted(tests.items(), key=lambda kv: -kv[1])),
        }
        print(
            f"   {wall:.1f}s, exit {done.returncode}, {parse_outcomes(output)}",
            flush=True,
        )
    return {"pytest_args": extra, "runs": runs}


def _all_tests(report: Report) -> dict[str, float]:
    """Return the seconds of every test in *report*, whichever run timed it.

    A test that two runs timed keeps the later run's figure.
    """
    merged: dict[str, float] = {}
    for entry in report["runs"].values():
        merged.update(entry["tests"])
    return merged


def print_report(report: Report, top: int) -> None:
    """Print each run's wall time and the slowest tests and files.

    Args:
        report: What :func:`run_paths` returned.
        top: How many tests and how many files to list.
    """
    for name, entry in report["runs"].items():
        print(
            f"{name:30} {entry['wall_seconds']:9.1f}s  "
            f"exit {entry['exit_code']}  {entry['outcomes']}"
        )
    tests = _all_tests(report)
    files: dict[str, float] = defaultdict(float)
    for node, seconds in tests.items():
        files[node.split("::", 1)[0]] += seconds
    print(f"\nslowest {top} tests:")
    for node, seconds in sorted(tests.items(), key=lambda kv: -kv[1])[:top]:
        print(f"{seconds:9.2f}s  {node}")
    print(f"\nslowest {top} files (sum of their tests):")
    for path, seconds in sorted(files.items(), key=lambda kv: -kv[1])[:top]:
        print(f"{seconds:9.2f}s  {path}")


def collect(extra: list[str]) -> list[str]:
    """Return the sorted node ids pytest collects.

    Args:
        extra: More arguments for pytest.

    Returns:
        The node ids.

    Raises:
        SystemExit: Collection failed; pytest's output was printed.
    """
    command = [
        sys.executable,
        "-m",
        "pytest",
        "-p",
        "no:cacheprovider",
        "-q",
        "-n",
        "0",
        "--collect-only",
        *extra,
    ]
    done = subprocess.run(  # noqa: S603 - fixed argv, no shell
        command,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if done.returncode != 0:
        sys.stderr.write(done.stdout + done.stderr)
        raise SystemExit(done.returncode)
    return sorted(line for line in done.stdout.splitlines() if "::" in line)


def main(argv: list[str] | None = None) -> int:
    """Time test paths, print a saved report, or list and compare the collected tests.

    Args:
        argv: The arguments without the program name, with pytest's own after ``--``;
            None reads the command line.

    Returns:
        0 on success; 1 when a timed run failed or the collected tests differ from the
        saved list.
    """
    args = list(sys.argv[1:] if argv is None else argv)
    extra: list[str] = []
    if "--" in args:
        cut = args.index("--")
        args, extra = args[:cut], args[cut + 1 :]
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="time pytest per path and write a JSON report")
    run.add_argument(
        "paths",
        nargs="*",
        help="test folders or files (default: each folder under tests/ with tests)",
    )
    run.add_argument("--out", type=Path, required=True)
    run.add_argument(
        "--min-seconds",
        type=float,
        default=0.05,
        help="leave out phases shorter than this",
    )
    show = sub.add_parser(
        "report", help="print a JSON report's slowest tests and files"
    )
    show.add_argument("report", type=Path)
    show.add_argument("--top", type=int, default=25)
    slow = sub.add_parser(
        "slow", help="print the node ids that took at least --min-seconds"
    )
    slow.add_argument("report", type=Path)
    slow.add_argument("--min-seconds", type=float, required=True)
    col = sub.add_parser("collect", help="write the sorted node ids pytest collects")
    col.add_argument("--out", type=Path, required=True)
    dif = sub.add_parser(
        "diff", help="compare two collected lists; exit 1 when they differ"
    )
    dif.add_argument("before", type=Path)
    dif.add_argument("after", type=Path)
    ns = parser.parse_args(args)

    if ns.command == "run":
        report = run_paths(
            _paths(ns.paths), extra, ns.min_seconds, ns.out.with_suffix("")
        )
        ns.out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
        print_report(report, 10)
        return int(any(entry["exit_code"] != 0 for entry in report["runs"].values()))
    if ns.command == "report":
        print_report(json.loads(ns.report.read_text(encoding="utf-8")), ns.top)
        return 0
    if ns.command == "slow":
        tests = _all_tests(json.loads(ns.report.read_text(encoding="utf-8")))
        for node in sorted(
            node for node, seconds in tests.items() if seconds >= ns.min_seconds
        ):
            print(node)
        return 0
    if ns.command == "collect":
        ids = collect(extra)
        ns.out.write_text("\n".join(ids) + "\n", encoding="utf-8")
        print(f"{len(ids)} node ids written to {ns.out}")
        return 0
    before = set(filter(None, ns.before.read_text(encoding="utf-8").splitlines()))
    after = set(filter(None, ns.after.read_text(encoding="utf-8").splitlines()))
    for node in sorted(before - after):
        print(f"- {node}")
    for node in sorted(after - before):
        print(f"+ {node}")
    print(f"{len(before)} before, {len(after)} after, {len(before ^ after)} differ")
    return 1 if before != after else 0


if __name__ == "__main__":
    raise SystemExit(main())
