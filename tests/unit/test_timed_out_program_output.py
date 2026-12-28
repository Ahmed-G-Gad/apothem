"""A test that ends on a program's time limit reports what the program printed.

``subprocess.run`` keeps that output on the ``TimeoutExpired`` it raises, as text
or as bytes, and pytest shows only the error's message, which names the command
and the limit. ``pytest_runtest_makereport`` in ``tests/conftest.py`` adds the
output to the report, so a limit that only one CI machine reaches shows how far
the program got.
"""

from __future__ import annotations

import subprocess

import pytest


def _sections(request: pytest.FixtureRequest, error: Exception) -> dict[str, str]:
    """Return the time-limit sections of the report pytest makes for ERROR."""

    def body() -> None:
        raise error

    call = pytest.CallInfo.from_call(body, when="call")
    report = request.config.hook.pytest_runtest_makereport(item=request.node, call=call)
    assert report.failed
    return {name: text for name, text in report.sections if "time limit" in name}


@pytest.mark.parametrize(
    ("printed", "warned"),
    [("step 1 done\n", "waiting\n"), (b"step 1 done\n", b"waiting \xff\n")],
    ids=["text", "bytes"],
)
def test_the_report_holds_what_the_program_printed(
    request: pytest.FixtureRequest, printed: str | bytes, warned: str | bytes
) -> None:
    error = subprocess.TimeoutExpired(["program"], 1, output=printed, stderr=warned)
    sections = _sections(request, error)
    assert sections["stdout before the time limit"] == "step 1 done\n"
    assert sections["stderr before the time limit"].startswith("waiting")


def test_a_program_that_printed_nothing_adds_no_section(
    request: pytest.FixtureRequest,
) -> None:
    assert _sections(request, subprocess.TimeoutExpired(["program"], 1)) == {}


def test_another_failure_adds_no_section(request: pytest.FixtureRequest) -> None:
    assert _sections(request, AssertionError("a plain failure")) == {}
