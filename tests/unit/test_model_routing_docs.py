"""The model-routing page covers every harness and every orchestration setting."""

from __future__ import annotations

import json
import re
from pathlib import Path

from apothem.lib.harness_registry import iter_harness_entries

_REPO = Path(__file__).resolve().parents[2]
_PAGE = (
    _REPO / "site" / "content" / "docs" / "reference" / "model-routing.mdx"
).read_text(encoding="utf-8")
_SCHEMA = json.loads(
    (_REPO / "src" / "apothem" / "schemas" / "profile.schema.json").read_text(
        encoding="utf-8"
    )
)


def _table(heading: str) -> str:
    start = _PAGE.index(heading)
    end = _PAGE.find("\n#", start + len(heading))
    return _PAGE[start : end if end != -1 else None]


def test_the_harness_table_names_every_registered_harness() -> None:
    table = _table("## What each harness offers").casefold()
    missing = [
        spec.display_name
        for spec in iter_harness_entries()
        if spec.display_name.casefold().split(" (")[0].replace("-", "")
        not in table.replace("-", "")
    ]
    assert not missing


def test_every_row_states_a_read_date_or_the_pin() -> None:
    rows = [
        line
        for line in _table("## What each harness offers").splitlines()
        if line.startswith("|")
    ][2:]
    assert rows
    for row in rows:
        assert re.search(r"\| (\d{4}-\d{2}-\d{2}|Pin) \|$", row), row


def test_the_settings_table_lists_every_orchestration_setting() -> None:
    settings = _table("## Settings")
    keys = _SCHEMA["$defs"]["orchestration"]["properties"]
    assert not [key for key in keys if f"`{key}" not in settings]
