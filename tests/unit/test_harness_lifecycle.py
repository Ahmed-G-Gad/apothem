# SPDX-License-Identifier: MIT

"""The registry marks Gemini CLI as legacy and points new users to Antigravity.

Google stopped serving Gemini CLI to free, Google AI Pro and Google AI Ultra
accounts on 2026-06-18 and moved them to Antigravity CLI; Gemini Code Assist
Standard or Enterprise and paid API keys keep it
(https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/,
read 2026-11-28). The adapter stays installable for those accounts. The
registry, the CLI, the generated reference and the harness page all say so.
"""

from __future__ import annotations

import dataclasses
import json
import re
from pathlib import Path
from unittest.mock import MagicMock, patch

from click.testing import CliRunner

from apothem.cli import main
from apothem.cli.reference_export import export_harnesses
from apothem.lib.harness_registry import (
    HARNESS_REGISTRY,
    get_harness_entry,
    lifecycle_errors,
)

_ROOT = Path(__file__).resolve().parents[2]


def test_gemini_cli_is_legacy_with_antigravity_as_successor() -> None:
    entry = get_harness_entry("gemini-cli")
    assert entry.lifecycle == "legacy"
    assert entry.successor == "antigravity"
    assert "2026-06-18" in entry.lifecycle_note
    assert "Antigravity CLI" in entry.lifecycle_note


def test_every_other_adapter_is_active() -> None:
    legacy = {e.public_id for e in HARNESS_REGISTRY if e.lifecycle != "active"}
    assert legacy == {"gemini-cli"}
    assert lifecycle_errors(HARNESS_REGISTRY) == []


def test_lifecycle_errors_catch_a_bad_entry() -> None:
    entries = list(HARNESS_REGISTRY)
    index = next(i for i, e in enumerate(entries) if e.public_id == "gemini-cli")
    entries[index] = dataclasses.replace(entries[index], successor="gemini-cli")
    assert lifecycle_errors(tuple(entries))
    entries[index] = dataclasses.replace(
        entries[index], successor="antigravity", lifecycle_note=""
    )
    assert lifecycle_errors(tuple(entries))
    codex = next(i for i, e in enumerate(entries) if e.public_id == "codex")
    entries[codex] = dataclasses.replace(entries[codex], successor="antigravity")
    assert any(m.startswith("codex:") for m in lifecycle_errors(tuple(entries)))


def test_the_reference_export_carries_the_lifecycle() -> None:
    rows = {row["id"]: row for row in export_harnesses()["harnesses"]}  # type: ignore[union-attr]
    assert rows["gemini-cli"]["lifecycle"] == "legacy"
    assert rows["gemini-cli"]["successor"] == "antigravity"
    assert rows["antigravity"]["lifecycle"] == "active"
    assert rows["antigravity"]["successor"] is None


def _adapter(name: str) -> MagicMock:
    adapter = MagicMock()
    adapter.name = name
    adapter.is_installed.return_value = False
    adapter.output_path = Path("GEMINI.md")
    return adapter


def test_harnesses_show_names_the_successor() -> None:
    runner = CliRunner()
    with patch(
        "apothem.cli._load_adapter_for_entry", return_value=_adapter("gemini-cli")
    ):
        text = runner.invoke(main, ["harnesses", "show", "gemini-cli", "--no-color"])
        data = runner.invoke(main, ["harnesses", "show", "gemini-cli", "--json"])
    assert text.exit_code == 0, text.output
    assert "legacy" in text.output
    assert "antigravity" in text.output
    payload = json.loads(data.output)
    assert payload["lifecycle"] == "legacy"
    assert payload["successor"] == "antigravity"


def test_harnesses_list_marks_the_legacy_adapter() -> None:
    runner = CliRunner()
    adapters = ([_adapter("gemini-cli"), _adapter("antigravity")], [])
    with patch("apothem.cli._all_adapters", return_value=adapters):
        text = runner.invoke(main, ["harnesses", "list", "--no-color"])
        data = runner.invoke(main, ["harnesses", "list", "--json"])
    assert text.exit_code == 0, text.output
    assert "gemini-cli is legacy" in " ".join(text.output.split())
    lifecycles = {row["name"]: row["lifecycle"] for row in json.loads(data.output)}
    assert lifecycles == {"gemini-cli": "legacy", "antigravity": "active"}


def test_the_gemini_cli_page_points_new_users_to_antigravity() -> None:
    page = (
        _ROOT / "site" / "content" / "docs" / "harnesses" / "gemini-cli.mdx"
    ).read_text(encoding="utf-8")
    head = page.split("\n## ", 1)[0]
    assert "legacy" in head.lower()
    assert "/docs/harnesses/antigravity" in head
    assert re.search(r"\]\(https://developers\.googleblog\.com/", head)


def test_the_pin_records_the_vendor_status_and_its_sources() -> None:
    pin = (
        _ROOT
        / "src"
        / "apothem"
        / "harnesses"
        / "gemini_cli"
        / "STANDARD-CONVENTION-PIN.md"
    )
    text = " ".join(pin.read_text(encoding="utf-8").split())
    assert "Lifecycle (re-read 2026-11-28" in text
    assert "github.com/google-gemini/gemini-cli/releases" in text
