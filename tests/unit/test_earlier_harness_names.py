"""A harness name an earlier release used still addresses that harness.

The ``harnesses`` table of ``lib/retired-names.yaml`` lists, per harness, the
names an earlier release used for it (``cursor`` for Grok Build). A profile
written for that release, and a ``--harness`` value, keep working: the name is
read as the harness's current id, with no message about it.
"""

from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner

from apothem.cli import main
from apothem.cli._helpers import _selected_harness_ids
from apothem.lib import harness_registry as hr
from apothem.lib.profile import load_profile_file

_IDENTITY = "identity:\n  name: Test User\n"


def _profile(tmp_path: Path, body: str) -> Path:
    path = tmp_path / "profile.yaml"
    path.write_text(_IDENTITY + body, encoding="utf-8")
    return path


def test_the_earlier_name_addresses_the_current_entry() -> None:
    entry = hr.get_harness_entry("grok-build")
    assert hr.get_harness_entry("cursor") is entry
    assert hr.get_harness_entry(" Cursor ") is entry
    assert hr.current_harness_id("cursor") == "grok-build"
    assert hr.current_harness_id("grok-build") is None
    assert hr.current_harness_id("claude-code") is None


def test_every_earlier_name_maps_to_a_registered_harness() -> None:
    for name, public_id in hr.earlier_harness_ids().items():
        assert name not in hr.SUPPORTED_HARNESS_IDS
        assert name not in hr.SUPPORTED_PACKAGE_KEYS
        assert public_id in hr.SUPPORTED_HARNESS_IDS


def test_a_profile_override_under_the_earlier_name_validates(tmp_path: Path) -> None:
    path = _profile(tmp_path, "harnesses:\n  cursor:\n    identity:\n      role: a\n")
    loaded = load_profile_file(path)
    assert loaded.harnesses == {"grok-build": {"identity": {"role": "a"}}}
    assert loaded.for_harness("grok-build")["identity"]["role"] == "a"


def test_the_current_key_wins_over_the_earlier_one(tmp_path: Path) -> None:
    path = _profile(
        tmp_path,
        "harnesses:\n"
        "  cursor:\n    identity:\n      role: earlier\n"
        "  grok-build:\n    identity:\n      role: current\n",
    )
    loaded = load_profile_file(path)
    assert loaded.harnesses == {"grok-build": {"identity": {"role": "current"}}}


def test_an_exclusion_under_the_earlier_name_excludes_the_harness(
    tmp_path: Path,
) -> None:
    path = _profile(tmp_path, "exclude_harnesses:\n  - cursor\n  - codex\n")
    loaded = load_profile_file(path)
    assert loaded.exclude_harnesses == ("codex", "grok-build")
    selected = _selected_harness_ids(
        "all", shared_profile=loaded.to_dict(), apply_excludes=True
    )
    assert "grok-build" not in selected
    assert "codex" not in selected
    assert "claude-code" in selected


def test_an_exclusion_under_both_names_is_listed_once(tmp_path: Path) -> None:
    for body in (
        "exclude_harnesses:\n  - cursor\n  - grok-build\n",
        "exclude_harnesses:\n  - grok-build\n  - cursor\n",
    ):
        loaded = load_profile_file(_profile(tmp_path, body))
        assert loaded.exclude_harnesses == ("grok-build",)


def test_the_cli_accepts_the_earlier_name(runner: CliRunner, tmp_path: Path) -> None:
    profile = _profile(tmp_path, "harnesses:\n  cursor:\n    rules: []\n")
    project = tmp_path / "project"
    project.mkdir()
    assert _selected_harness_ids(
        "cursor", shared_profile=None, apply_excludes=False
    ) == ["grok-build"]

    result = runner.invoke(
        main,
        [
            "install",
            "--harness",
            "cursor",
            "--profile",
            str(profile),
            "--project",
            str(project),
            "--dry-run",
            "--json",
        ],
    )

    assert result.exit_code == 0, result.output
    assert json.loads(result.output)["status"] == "dry_run"
    assert "renamed" not in result.output
    assert "no longer" not in result.output
