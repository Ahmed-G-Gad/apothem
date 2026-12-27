"""Each pin that tracks MCP servers records the decision and its re-review.

Decided 2026-11-28: Apothem does not manage MCP servers; users keep their own
MCP configuration. Every pin that carries an ``mcp_servers`` discovery target
says so and names a re-review date. Each date falls in a month of its own, so
the re-reviews do not come due together.
"""

from __future__ import annotations

import re
from pathlib import Path

_HARNESSES = Path(__file__).resolve().parents[2] / "src" / "apothem" / "harnesses"
_TARGET = re.compile(
    r"^- Discovery target: mcp_servers by (?P<date>\d{4}-\d{2}-\d{2}) — "
    r"(?P<text>.*?)(?=\n\n|\n- |\Z)",
    re.M | re.S,
)


def _targets() -> dict[str, tuple[str, str]]:
    """Return the re-review date and the decision each harness's pin file records."""
    found: dict[str, tuple[str, str]] = {}
    for pin in sorted(_HARNESSES.glob("*/STANDARD-CONVENTION-PIN.md")):
        match = _TARGET.search(pin.read_text(encoding="utf-8"))
        if match:
            found[pin.parent.name] = (match["date"], " ".join(match["text"].split()))
    return found


def test_pins_carry_mcp_targets() -> None:
    assert len(_targets()) >= 10


def test_each_target_records_the_decision() -> None:
    missing = [
        name
        for name, (_, text) in _targets().items()
        if "Apothem does not manage MCP servers" not in text
        or "users keep their own MCP configuration" not in text
    ]
    assert not missing


def test_each_re_review_falls_in_its_own_month() -> None:
    dates = [date for date, _ in _targets().values()]
    assert all("2027-01" <= date[:7] <= "2028-12" for date in dates), dates
    assert len({date[:7] for date in dates}) == len(dates), dates
