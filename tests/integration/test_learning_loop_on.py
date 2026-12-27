"""End-to-end test of the continuous-learning loop with the opt-in flag on.

A profile file with ``enforcement.learning_loop: true`` is loaded from disk,
hook-style events are captured through :func:`capture_event`, and one
:func:`run_cycle` pass extracts the lessons, writes one lessons file per agent
and promotes the lesson that reached the ``memory.lesson_promote_confidence``
setting to a schema-valid skill. A second pass over the same signals rewrites
the same files with the same content.
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

from apothem.lib.data_home import resolve_shared_data_home
from apothem.lib.learning import (
    LearningStore,
    capture_event,
    lessons_path,
    run_cycle,
)
from apothem.lib.profile import load_profile_file
from apothem.schemas import skill_schema_path


def _write_profile(tmp_path: Path) -> Path:
    """Write a profile that turns learning on, with thresholds one session can reach."""
    path = tmp_path / "profile.yaml"
    path.write_text(
        "identity:\n"
        "  name: Test User\n"
        "enforcement:\n"
        "  learning_loop: true\n"
        "memory:\n"
        "  lesson_full_support: 3\n"
        "  lesson_promote_confidence: 1\n",
        encoding="utf-8",
    )
    return path


def test_loop_runs_capture_to_promotion(tmp_path: Path) -> None:
    profile = load_profile_file(_write_profile(tmp_path))
    home = resolve_shared_data_home(base=tmp_path / "project").ensure()
    events = [
        {
            "kind": "correction",
            "summary": "re-run the failing test alone before the full suite",
            "agent": "quality-gate",
            "tags": ["test-order"],
            "captured": f"2026-12-21T10:0{index}:00Z",
        }
        for index in range(3)
    ] + [
        {
            "kind": "confirmation",
            "summary": "short status lines were what the user wanted",
            "captured": "2026-12-21T11:00:00Z",
        }
    ]
    for event in events:
        assert capture_event(event, profile=profile, data_home=home) is not None
    assert LearningStore(home).count() == 4

    first = run_cycle(profile, home, today="2026-12-21")

    assert first.signals == 4
    assert set(first.lessons_files) == {"main", "quality-gate"}
    lessons = lessons_path(home, "quality-gate").read_text(encoding="utf-8")
    assert lessons.startswith("# Lessons: quality-gate\n")
    assert "(confidence 1.00, support 3)" in lessons
    assert "(confidence 0.33, support 1)" in lessons_path(home).read_text(
        encoding="utf-8"
    )
    assert len(first.promoted) == 1
    skill = first.promoted[0]
    assert skill.parent.name == "quality-gate-test-order"
    front = skill.read_text(encoding="utf-8").split("---\n")[1]
    schema = json.loads(skill_schema_path().read_text(encoding="utf-8"))
    assert not list(Draft202012Validator(schema).iter_errors(yaml.safe_load(front)))

    before = {path: path.read_bytes() for path in first.lessons_files.values()}
    second = run_cycle(profile, home, today="2026-12-21")
    assert second.promoted == first.promoted
    assert {path: path.read_bytes() for path in second.lessons_files.values()} == before
