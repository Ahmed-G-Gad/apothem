"""Unit tests for the learning loop's hook entry point and end-to-end cycle.

``capture_event`` is the stable function a hook calls with one plain mapping;
``run_cycle`` reads the captured signals, writes one lessons file per agent and
promotes lessons at the ``memory.lesson_promote_confidence`` setting. Both do
nothing while ``enforcement.learning_loop`` is off.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner

from apothem.cli import main as cli_main
from apothem.lib.data_home import DataHome, resolve_shared_data_home
from apothem.lib.learning import (
    DEFAULT_FULL_SUPPORT,
    DEFAULT_PROMOTE_CONFIDENCE,
    LearningError,
    LearningSignal,
    LearningStore,
    capture_event,
    extract_patterns,
    lessons_path,
    main,
    run_cycle,
)
from apothem.lib.profile import CanonicalProfile, setting_defaults, validate_profile

_TODAY = "2026-12-21"


def _profile(*, learning: bool, **memory: object) -> CanonicalProfile:
    """Return a profile with learning on or off and the given memory settings."""
    data: dict[str, Any] = {
        "identity": {"name": "Test"},
        "enforcement": {"learning_loop": learning},
    }
    if memory:
        data["memory"] = memory
    return validate_profile(data)


def _home(tmp_path: Path) -> DataHome:
    return resolve_shared_data_home(base=tmp_path).ensure()


def _event(summary: str, **extra: object) -> dict[str, object]:
    return {"kind": "correction", "summary": summary, **extra}


def test_defaults_match_the_schema() -> None:
    memory = setting_defaults()["memory"]
    assert memory["lesson_full_support"] == DEFAULT_FULL_SUPPORT
    assert memory["lesson_promote_confidence"] == DEFAULT_PROMOTE_CONFIDENCE


def test_capture_event_is_inert_when_the_loop_is_off(tmp_path: Path) -> None:
    home = _home(tmp_path)
    assert (
        capture_event(_event("x"), profile=_profile(learning=False), data_home=home)
        is None
    )
    assert LearningStore(home).count() == 0


def test_capture_event_fills_id_and_time(tmp_path: Path) -> None:
    home = _home(tmp_path)
    now = datetime(2026, 12, 21, 9, 30, tzinfo=timezone.utc)
    signal = capture_event(
        _event("  run the  tests before   committing ", agent="quality-gate"),
        profile=_profile(learning=True),
        data_home=home,
        now=now,
    )
    assert signal is not None
    assert signal.summary == "run the tests before committing"
    assert signal.captured == "2026-12-21T09:30:00Z"
    assert signal.id.startswith("sig-")
    assert signal.agent == "quality-gate"
    again = capture_event(
        _event("run the tests before committing", agent="quality-gate"),
        profile=_profile(learning=True),
        data_home=home,
        now=now,
    )
    assert again is not None
    assert again.id == signal.id
    stored = LearningStore(home).signals()
    assert [item.agent for item in stored] == ["quality-gate", "quality-gate"]


@pytest.mark.parametrize(
    "event",
    [
        {"kind": "guess", "summary": "x"},
        {"kind": "observation", "summary": ""},
        {"kind": "observation", "summary": "x", "agent": "Not Kebab"},
    ],
)
def test_capture_event_rejects_an_invalid_event(
    tmp_path: Path, event: dict[str, object]
) -> None:
    with pytest.raises(LearningError):
        capture_event(event, profile=_profile(learning=True), data_home=_home(tmp_path))


def test_signal_agent_round_trips() -> None:
    signal = LearningSignal(
        id="s1",
        kind="observation",
        summary="x",
        captured="2026-12-21T00:00:00Z",
        agent="memory-auditor",
    )
    assert LearningSignal.from_dict(signal.to_dict()) == signal
    assert (
        "agent"
        not in LearningSignal(
            id="s2", kind="observation", summary="x", captured="2026-12-21T00:00:00Z"
        ).to_dict()
    )


def test_full_support_setting_scales_confidence() -> None:
    signals = [
        LearningSignal(
            id=f"s{index}",
            kind="correction",
            summary="same lesson",
            captured="2026-12-21T00:00:00Z",
        )
        for index in range(2)
    ]
    assert extract_patterns(signals)[0].confidence == pytest.approx(0.4)
    assert extract_patterns(signals, full_support=2)[0].confidence == 1.0


def test_run_cycle_does_nothing_when_off(tmp_path: Path) -> None:
    home = _home(tmp_path)
    result = run_cycle(_profile(learning=False), home, today=_TODAY)
    assert result.signals == 0
    assert not (home.learning / "lessons").exists()


def test_run_cycle_writes_lessons_per_agent_and_promotes(tmp_path: Path) -> None:
    home = _home(tmp_path)
    profile = _profile(learning=True, lesson_full_support=2)
    for minute in (1, 2):
        capture_event(
            _event(
                "cite path:line for every claim",
                agent="quality-gate",
                captured=f"2026-12-21T10:0{minute}:00Z",
            ),
            profile=profile,
            data_home=home,
        )
    capture_event(_event("ask before deleting files"), profile=profile, data_home=home)

    result = run_cycle(profile, home, today=_TODAY)

    assert result.signals == 3
    assert set(result.lessons_files) == {"main", "quality-gate"}
    agent_lessons = lessons_path(home, "quality-gate").read_text(encoding="utf-8")
    assert (
        "cite path:line for every claim (confidence 1.00, support 2)" in agent_lessons
    )
    main_lessons = lessons_path(home).read_text(encoding="utf-8")
    assert "ask before deleting files (confidence 0.50, support 1)" in main_lessons
    assert len(result.promoted) == 1
    promoted = result.promoted[0]
    assert promoted.parent.parent == home.learning / "skills"
    assert promoted.parent.name.startswith("quality-gate-")


def test_run_cycle_respects_the_promote_threshold(tmp_path: Path) -> None:
    home = _home(tmp_path)
    profile = _profile(learning=True, lesson_promote_confidence=0.2)
    capture_event(_event("one lesson"), profile=profile, data_home=home)
    result = run_cycle(profile, home, today=_TODAY, skills_dir=tmp_path / "out")
    assert [path.parent.parent for path in result.promoted] == [tmp_path / "out"]


def test_a_stored_agent_name_cannot_leave_the_lessons_folder(tmp_path: Path) -> None:
    """A hand-edited store line names an agent that is not kebab-case: reading
    it fails before the name can become a path outside ``learning/lessons/``."""
    home = _home(tmp_path)
    store = home.learning / "signals.jsonl"
    store.write_text(
        '{"id": "s1", "kind": "correction", "summary": "x",'
        ' "captured": "2026-12-21T10:00:00Z", "agent": "../../x"}\n'
        '{"id": "s2", "kind": "correction", "summary": "y",'
        ' "captured": "2026-12-21T10:00:00Z"}\n',
        encoding="utf-8",
    )
    with pytest.raises(LearningError, match="kebab-case"):
        LearningStore(home).signals()
    with pytest.raises(LearningError, match="kebab-case"):
        run_cycle(_profile(learning=True), home, today=_TODAY)
    with pytest.raises(LearningError, match="kebab-case"):
        lessons_path(home, "../x")
    assert not (tmp_path / "x.md").exists()


def _write_profile(tmp_path: Path, *, learning: bool) -> Path:
    """Write a profile with learning on or off and return its path."""
    profile = tmp_path / "profile.yaml"
    flag = "true" if learning else "false"
    profile.write_text(
        f"identity:\n  name: Test\nenforcement:\n  learning_loop: {flag}\n",
        encoding="utf-8",
    )
    return profile


def test_main_runs_one_cycle_for_the_project(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    profile_path = _write_profile(tmp_path, learning=True)
    home = _home(tmp_path)
    capture_event(
        _event("ask before deleting files", agent="quality-gate"),
        profile=_profile(learning=True),
        data_home=home,
    )
    code = main(["--profile", str(profile_path), "--project", str(tmp_path)])
    assert code == 0
    assert "Read 1 signal(s); wrote 1 lessons file(s)" in capsys.readouterr().out
    lessons = lessons_path(home, "quality-gate").read_text(encoding="utf-8")
    assert "ask before deleting files" in lessons


def test_the_review_command_runs_one_cycle(tmp_path: Path) -> None:
    profile_path = tmp_path / "profile.yaml"
    profile_path.write_text(
        "identity:\n  name: T\nenforcement:\n  learning_loop: true\n"
        "workspace:\n  directory_name: .notes\n",
        encoding="utf-8",
    )
    home = resolve_shared_data_home(base=tmp_path, directory_name=".notes").ensure()
    capture_event(
        _event("run the tests first", agent="quality-gate"),
        profile=_profile(learning=True),
        data_home=home,
    )
    argv = ["learning", "review", "--project", str(tmp_path)]
    argv += ["--profile", str(profile_path)]

    result = CliRunner().invoke(cli_main, [*argv, "--json"])

    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["learning_loop"] is True
    assert payload["signals"] == 1
    lessons = home.learning / "lessons" / "quality-gate.md"
    assert payload["lessons_files"] == {"quality-gate": str(lessons)}
    assert "run the tests first" in lessons.read_text(encoding="utf-8")
    plain = CliRunner().invoke(cli_main, argv)
    assert "Read 1 signal(s)" in plain.output


def test_the_review_command_is_silent_work_free_when_off(tmp_path: Path) -> None:
    missing = str(tmp_path / "absent.yaml")
    result = CliRunner().invoke(
        cli_main,
        ["learning", "review", "--project", str(tmp_path), "--profile", missing],
    )
    assert result.exit_code == 0, result.output
    assert "The learning loop is off" in result.output
    assert list(tmp_path.iterdir()) == []


def test_the_review_command_reports_a_broken_store(tmp_path: Path) -> None:
    profile_path = tmp_path / "profile.yaml"
    profile_path.write_text(
        "identity:\n  name: T\nenforcement:\n  learning_loop: true\n",
        encoding="utf-8",
    )
    store = _home(tmp_path).learning / "signals.jsonl"
    store.write_text("not json\n{}\n", encoding="utf-8")
    result = CliRunner().invoke(
        cli_main,
        [
            "learning",
            "review",
            "--project",
            str(tmp_path),
            "--profile",
            str(profile_path),
            "--json",
        ],
    )
    assert result.exit_code == 1
    assert "learning.review_failed" in result.output


def test_main_does_nothing_when_off_or_without_a_profile(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    off = _write_profile(tmp_path, learning=False)
    assert main(["--profile", str(off), "--project", str(tmp_path)]) == 0
    missing = tmp_path / "missing.yaml"
    assert main(["--profile", str(missing), "--project", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "learning_loop is off" in out
    assert "No profile at" in out
    assert not (tmp_path / ".apothem" / "learning" / "lessons").exists()


def _record_profile(tmp_path: Path, *, learning: bool) -> Path:
    """Write a profile with learning on or off for the record command."""
    path = tmp_path / "profile.yaml"
    path.write_text(
        "identity:\n  name: Test User\nenforcement:\n"
        f"  learning_loop: {str(learning).lower()}\n",
        encoding="utf-8",
    )
    return path


def test_record_command_stores_a_signal_the_review_reads(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    profile = _record_profile(tmp_path, learning=True)
    project = tmp_path / "project"
    project.mkdir()
    where = ["--profile", str(profile), "--project", str(project)]
    told = ["--summary", "run the tests before committing", "--topic", "test-first"]

    for _ in range(5):
        assert main(["record", *told, *where, "--agent", "quality-gate"]) == 0
    assert "Recorded sig-" in capsys.readouterr().out
    assert main(where) == 0

    learning = project / ".apothem" / "learning"
    lessons = (learning / "lessons" / "quality-gate.md").read_text(encoding="utf-8")
    assert "run the tests before committing (confidence 1.00" in lessons


def test_record_command_writes_nothing_while_the_loop_is_off(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    profile = _record_profile(tmp_path, learning=False)
    where = ["--profile", str(profile), "--project", str(tmp_path)]
    assert main(["record", "--summary", "x", *where]) == 0
    assert "nothing recorded" in capsys.readouterr().out
    assert not (tmp_path / ".apothem").exists()


def test_record_command_reports_an_invalid_signal(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    profile = _record_profile(tmp_path, learning=True)
    where = ["--profile", str(profile), "--project", str(tmp_path)]
    assert main(["record", "--summary", "x", "--agent", "Not Kebab", *where]) == 1
    assert "Nothing recorded" in capsys.readouterr().out
