"""Tests for `hooks.execution_signals`.

Covers the per-tool-call routing signal (gated on ``orchestration.blender``,
written only into a project that already has ``.apothem/``), the outcome and
model detection, rotation, the opt-in learning capture (gated on
``enforcement.learning_loop``, started as a background process), the
fail-open wiring through the PostToolUse compaction tracker, and the
``PostToolUseFailure`` route Claude Code uses for a failed call.
"""

from __future__ import annotations

import io
import json
import os
import shlex
import subprocess
import sys
import time
from pathlib import Path

import pytest

_HOOKS_DIR = Path(__file__).resolve().parents[2] / "src" / "apothem" / "hooks"
for _path in (_HOOKS_DIR, _HOOKS_DIR / "lib"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import dispatch  # noqa: E402
import execution_signals as es  # noqa: E402
import orchestration_settings as orch  # noqa: E402
import proactive_compaction_tracker as pct  # noqa: E402
import state_dir  # noqa: E402
import vendor_contract  # noqa: E402


@pytest.fixture(autouse=True)
def profile(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Isolate the profile, the hook state and the project directory."""
    monkeypatch.setenv(state_dir.OVERRIDE_ENV, str(tmp_path / "state"))
    monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
    for name in vendor_contract.HOST_CONTRACT_BY_ENV:
        monkeypatch.delenv(name, raising=False)
    path = tmp_path / "profile.yaml"
    monkeypatch.setattr(orch, "profile_path", lambda: path)
    return path


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    (root / ".apothem").mkdir(parents=True)
    (root / "src").mkdir()
    return root


def _payload(project: Path, **extra: object) -> dict[str, object]:
    """Return what Claude Code sends after a Bash command, with *extra* applied."""
    payload: dict[str, object] = {
        "session_id": "s1",
        "hook_event_name": "PostToolUse",
        "tool_name": "Bash",
        "tool_use_id": "toolu_1",
        "cwd": str(project / "src"),
        "tool_response": {"stdout": "ok", "exit_code": 0},
        "duration_ms": 1520,
    }
    payload.update(extra)
    return payload


#: The smallest profile the schema accepts, with the learning loop turned on.
_LEARNING_ON = "identity:\n  name: Test User\nenforcement:\n  learning_loop: true\n"


def _signals(project: Path) -> list[dict[str, object]]:
    path = (project / ".apothem").joinpath(*es.SIGNALS_RELATIVE)
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


class TestOutcome:
    @pytest.mark.parametrize(
        ("payload", "outcome"),
        [
            ({"tool_response": {"stdout": "x"}}, "ok"),
            ({"tool_response": "Error: file not found"}, "error"),
            ({"tool_response": "<tool_use_error>bad</tool_use_error>"}, "error"),
            ({"tool_response": "all good"}, "ok"),
            ({"tool_response": {"is_error": True}}, "error"),
            ({"tool_response": {"success": False}}, "error"),
            ({"tool_response": {"exit_code": 2}}, "error"),
            ({"tool_response": {"interrupted": True}}, "interrupted"),
            ({"hook_event_name": "PostToolUseFailure"}, "error"),
            ({"error": "timed out"}, "error"),
            (
                {"hook_event_name": "PostToolUseFailure", "is_interrupt": True},
                "interrupted",
            ),
            (
                {"hook_event_name": "PostToolUseFailure", "is_interrupt": False},
                "error",
            ),
        ],
    )
    def test_classify(self, payload: dict[str, object], outcome: str) -> None:
        assert es.classify_outcome(payload) == outcome

    def test_non_dict_is_ok(self) -> None:
        assert es.classify_outcome(None) == "ok"


class TestModel:
    def test_newest_main_thread_model(self, tmp_path: Path) -> None:
        transcript = tmp_path / "t.jsonl"
        rows = [
            {"type": "assistant", "message": {"model": "model-a"}},
            {"type": "assistant", "message": {"model": "model-b"}},
            {"type": "assistant", "isSidechain": True, "message": {"model": "side"}},
        ]
        transcript.write_text(
            "".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows),
            encoding="utf-8",
        )
        assert es.latest_model({"transcript_path": str(transcript)}) == "model-b"

    def test_the_payload_model_wins_over_the_transcript(self, tmp_path: Path) -> None:
        transcript = self._transcript(tmp_path)
        payload = {
            "transcript_path": str(transcript),
            "agent_id": "a1",
            "model": " small-model ",
        }
        assert es.latest_model(payload) == "small-model"

    def test_a_subagent_without_a_named_model_is_unknown(self, tmp_path: Path) -> None:
        payload = {"transcript_path": str(self._transcript(tmp_path))}
        assert es.latest_model({**payload, "agent_id": "a1", "model": ""}) is None
        assert es.latest_model({**payload, "model": None}) == "main-model"

    @staticmethod
    def _transcript(tmp_path: Path) -> Path:
        """Write a transcript whose last answer came from ``main-model``."""
        transcript = tmp_path / "main.jsonl"
        transcript.write_text(
            '{"type":"assistant","message":{"model":"main-model"}}\n',
            encoding="utf-8",
        )
        return transcript

    def test_missing_transcript_gives_none(self, tmp_path: Path) -> None:
        assert es.latest_model({"transcript_path": str(tmp_path / "no")}) is None
        assert es.latest_model({}) is None


class TestSignal:
    def test_default_profile_records_one_line_per_call(self, project: Path) -> None:
        es.observe(_payload(project))
        es.observe(_payload(project, tool_name="Read", duration_ms=None))

        first, second = _signals(project)
        assert first["tool"] == "Bash"
        assert first["duration_ms"] == 1520
        assert first["outcome"] == "ok"
        assert first["model"] is None
        assert first["session"] == "s1"
        assert set(first) == {
            "ts",
            "session",
            "tool",
            "duration_ms",
            "outcome",
            "model",
        }
        assert second["tool"] == "Read"
        assert second["duration_ms"] is None

    def test_blender_off_writes_nothing(self, project: Path, profile: Path) -> None:
        profile.write_text("orchestration:\n  blender: false\n", encoding="utf-8")
        es.observe(_payload(project))
        assert not (project / ".apothem" / "routing").exists()

    def test_a_named_workspace_receives_the_signals(
        self, project: Path, profile: Path
    ) -> None:
        profile.write_text("workspace:\n  directory_name: .work\n", encoding="utf-8")
        # The project is known by its .apothem folder; the named one is used.
        es.observe(_payload(project))
        assert (project / ".work").joinpath(*es.SIGNALS_RELATIVE).is_file()
        assert not (project / ".apothem" / "routing").exists()
        # The named folder alone also marks a project.
        (project / ".apothem").rmdir()
        es.observe(_payload(project))
        written = (project / ".work").joinpath(*es.SIGNALS_RELATIVE)
        assert len(written.read_text(encoding="utf-8").splitlines()) == 2

    def test_a_user_home_workspace_receives_the_signals(
        self,
        project: Path,
        profile: Path,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        home = tmp_path / "home"
        home.mkdir()
        monkeypatch.setattr(Path, "home", lambda: home)
        profile.write_text(
            "workspace:\n  scope: user-home\n  directory_name: .work\n",
            encoding="utf-8",
        )
        es.observe(_payload(project))
        assert (home / ".work").joinpath(*es.SIGNALS_RELATIVE).is_file()
        assert not (project / ".work").exists()

    @pytest.mark.parametrize("name", ["../up", "a/b", "..", "C:x", "''"])
    def test_an_unusable_workspace_name_counts_as_the_default(
        self, project: Path, profile: Path, name: str
    ) -> None:
        profile.write_text(f"workspace:\n  directory_name: {name}\n", encoding="utf-8")
        assert orch.workspace_dir(project) == project / ".apothem"

    def test_an_imported_registration_leaves_the_call_to_the_vendor_entry(
        self, project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("DEVIN_PROJECT_DIR", str(project))
        es.observe(_payload(project))
        assert not (project / ".apothem" / "routing").exists()
        es.observe(_payload(project, apothem_contract="devin"))
        assert len(_signals(project)) == 1

    def test_a_host_with_no_post_tool_entry_keeps_the_imported_one(
        self, project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        [name] = [
            env
            for env, contract in vendor_contract.HOST_CONTRACT_BY_ENV.items()
            if contract == "grok-build"
        ][:1]
        monkeypatch.setenv(name, "x")
        es.observe(_payload(project))
        assert len(_signals(project)) == 1

    def test_project_without_workspace_gets_no_folder(self, tmp_path: Path) -> None:
        plain = tmp_path / "plain"
        (plain / ".git").mkdir(parents=True)
        es.observe(_payload(plain, cwd=str(plain)))
        assert not (plain / ".apothem").exists()

    def test_project_dir_env_wins(
        self, project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(project))
        es.observe(_payload(project, cwd=str(tmp_path)))
        assert len(_signals(project)) == 1

    def test_file_rotates_past_the_cap(
        self, project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(es, "MAX_SIGNAL_BYTES", 10)
        es.observe(_payload(project))
        es.observe(_payload(project))
        path = (project / ".apothem").joinpath(*es.SIGNALS_RELATIVE)
        assert path.with_name(path.name + ".1").is_file()
        assert len(_signals(project)) == 1

    def test_tracker_records_and_still_answers(
        self,
        project: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(_payload(project))))
        pct.main([])
        assert json.loads(capsys.readouterr().out) == {}
        assert len(_signals(project)) == 1

    def test_tracker_answers_before_it_records(
        self,
        project: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        seen: list[str] = []

        def record(_payload: object) -> None:
            seen.append(capsys.readouterr().out)

        monkeypatch.setattr(es, "observe", record)
        monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(_payload(project))))
        pct.main([])
        assert [json.loads(out) for out in seen] == [{}]

    def test_a_recorder_failure_never_reaches_the_tracker(
        self,
        project: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        def boom(_payload: object) -> None:
            raise RuntimeError("boom")

        monkeypatch.setattr(es, "project_workspace", boom)
        monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(_payload(project))))
        pct.main([])
        assert json.loads(capsys.readouterr().out) == {}


class TestLearningCapture:
    def test_off_by_default(self, project: Path) -> None:
        payload = _payload(project, tool_response="Error: boom")
        assert es.capture_learning(payload, project / ".apothem", "error") is False
        assert not (project / ".apothem" / "learning").exists()

    def test_successful_call_is_never_captured(
        self, project: Path, profile: Path
    ) -> None:
        profile.write_text(_LEARNING_ON, encoding="utf-8")
        assert (
            es.capture_learning(_payload(project), project / ".apothem", "ok") is False
        )

    def test_failed_call_goes_through_the_learning_capture(
        self, project: Path, profile: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        profile.write_text(_LEARNING_ON, encoding="utf-8")
        calls: list[dict[str, object]] = []

        class FakeLearning:
            @staticmethod
            def capture_event(
                event: dict[str, object], *, profile: object, data_home: object
            ) -> object:
                calls.append(event)
                return event

        monkeypatch.setattr(es, "_import_learning", lambda: FakeLearning)
        payload = _payload(
            project, tool_response="Error: boom", agent_type="apothem:quality-gate"
        )

        assert es.capture_learning(payload, project / ".apothem", "error") is True
        [fields] = calls
        assert fields["agent"] == "quality-gate"
        assert fields["kind"] == "observation"
        assert fields["id"] == "tool-toolu_1"
        assert fields["tags"] == ["bash-failure", "tool-failure"]
        assert fields["payload"] == {"tool": "Bash", "outcome": "error"}

    @pytest.mark.parametrize("agent", ["../x", "Has Space", "", None, 3])
    def test_an_agent_name_that_is_not_kebab_case_is_dropped(
        self, agent: object
    ) -> None:
        assert es._agent_name({"agent_type": agent}) is None

    def test_each_tool_forms_its_own_lesson(self, project: Path, profile: Path) -> None:
        learning = pytest.importorskip("apothem.lib.learning")
        data_home = pytest.importorskip("apothem.lib.data_home")
        profile.write_text(_LEARNING_ON, encoding="utf-8")
        for index, tool in enumerate(("Bash", "Read", "WebFetch", "Edit", "Grep")):
            payload = _failure_payload(
                project, tool_name=tool, tool_use_id=f"toolu_{index}"
            )
            assert es.capture_learning(payload, project / ".apothem", "error")
        home = data_home.resolve_shared_data_home(base=project)
        patterns = learning.extract_patterns(learning.LearningStore(home).signals())
        assert {(p.id, p.support) for p in patterns} == {
            ("bash-failure", 1),
            ("read-failure", 1),
            ("webfetch-failure", 1),
            ("edit-failure", 1),
            ("grep-failure", 1),
        }

    def test_an_interrupted_call_is_never_captured(
        self, project: Path, profile: Path
    ) -> None:
        profile.write_text(_LEARNING_ON, encoding="utf-8")
        payload = _failure_payload(project, is_interrupt=True)
        workspace = project / ".apothem"
        assert es.capture_learning(payload, workspace, "interrupted") is False
        assert es.start_capture(payload, workspace, "interrupted") is False
        assert not (workspace / "learning").exists()

    def test_real_capture_writes_the_project_store(
        self, project: Path, profile: Path
    ) -> None:
        pytest.importorskip("apothem.lib.learning")
        profile.write_text(_LEARNING_ON, encoding="utf-8")
        payload = _payload(project, tool_response="Error: boom")

        written = es.capture_learning(payload, project / ".apothem", "error")

        store = project / ".apothem" / "learning"
        assert written is True
        assert any(store.rglob("*.jsonl"))

    def test_missing_package_skips_quietly(
        self, project: Path, profile: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        profile.write_text(_LEARNING_ON, encoding="utf-8")
        monkeypatch.setattr(es, "_import_learning", lambda: None)
        payload = _payload(project, tool_response="Error: boom")
        assert es.capture_learning(payload, project / ".apothem", "error") is False


def _failure_payload(project: Path, **extra: object) -> dict[str, object]:
    """A Claude Code ``PostToolUseFailure`` payload (no ``tool_response``)."""
    payload = _payload(
        project,
        hook_event_name="PostToolUseFailure",
        error="Exit code 1\nError: Cannot find module",
        is_interrupt=False,
        duration_ms=4187,
    )
    payload.pop("tool_response")
    payload.update(extra)
    return payload


class TestFailureEvent:
    """Claude Code reports a failed call on ``PostToolUseFailure`` only."""

    def test_event_is_supported(self) -> None:
        import events

        assert "PostToolUseFailure" in events.SUPPORTED_EVENTS

    def test_dispatch_routes_a_failure_to_the_recorder(
        self,
        project: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        payload = _failure_payload(project)
        monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))

        dispatch.dispatch(
            "PostToolUseFailure", "posttoolusefailure-execution-signals.md", False
        )

        assert json.loads(capsys.readouterr().out) == {}
        [signal] = _signals(project)
        assert signal["outcome"] == "error"
        assert signal["tool"] == "Bash"
        assert signal["duration_ms"] == 4187

    def test_an_aborted_call_is_interrupted(
        self,
        project: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        payload = _failure_payload(project, is_interrupt=True)
        monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))
        es.main([])
        assert json.loads(capsys.readouterr().out) == {}
        [signal] = _signals(project)
        assert signal["outcome"] == "interrupted"

    def test_failure_reaches_the_learning_capture(
        self,
        project: Path,
        profile: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        profile.write_text(_LEARNING_ON, encoding="utf-8")
        started: list[tuple[Path, str]] = []
        monkeypatch.setattr(
            es,
            "start_capture",
            lambda _payload, workspace, outcome: started.append((workspace, outcome)),
        )
        payload = _failure_payload(project)
        monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))
        es.main([])
        assert json.loads(capsys.readouterr().out) == {}
        assert started == [(project / ".apothem", "error")]

    def test_a_broken_payload_still_answers(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        monkeypatch.setattr(sys, "stdin", io.StringIO("not json"))
        es.main([])
        assert json.loads(capsys.readouterr().out) == {}

    @pytest.mark.parametrize(
        "path",
        [
            _HOOKS_DIR / "hooks.json",
            _HOOKS_DIR.parent
            / "harnesses"
            / "claude_code"
            / "templates"
            / "settings.json",
        ],
        ids=["plugin", "cli-install"],
    )
    def test_both_registrations_carry_the_failure_route(self, path: Path) -> None:
        hooks = json.loads(path.read_text(encoding="utf-8"))["hooks"]
        [group] = hooks["PostToolUseFailure"]
        [entry] = group["hooks"]
        text = entry["command"] + " " + " ".join(entry.get("args", []))
        assert "posttoolusefailure-execution-signals" in text
        assert entry["async"] is True
        assert (
            _HOOKS_DIR / "messages" / "posttoolusefailure-execution-signals.md"
        ).is_file()


class TestBackgroundCapture:
    """The learning capture runs in its own process, off the hook's clock."""

    @pytest.fixture
    def spawned(self, monkeypatch: pytest.MonkeyPatch) -> list[dict[str, object]]:
        """Record each process the hook would start instead of starting it."""
        calls: list[dict[str, object]] = []

        def fake_popen(command: list[str], **options: object) -> object:
            calls.append({"command": command, **options})
            return object()

        monkeypatch.setattr(subprocess, "Popen", fake_popen)
        return calls

    def test_off_by_default_starts_nothing(
        self, project: Path, spawned: list[dict[str, object]]
    ) -> None:
        payload = _failure_payload(project)
        assert es.start_capture(payload, project / ".apothem", "error") is False
        assert spawned == []

    def test_success_starts_nothing(
        self, project: Path, profile: Path, spawned: list[dict[str, object]]
    ) -> None:
        profile.write_text(_LEARNING_ON, encoding="utf-8")
        assert es.start_capture(_payload(project), project / ".apothem", "ok") is False
        assert spawned == []

    def test_failure_starts_one_detached_process(
        self, project: Path, profile: Path, spawned: list[dict[str, object]]
    ) -> None:
        profile.write_text(_LEARNING_ON, encoding="utf-8")
        payload = _failure_payload(project, agent_type="explore")

        assert es.start_capture(payload, project / ".apothem", "error") is True

        [call] = spawned
        command = call["command"]
        assert isinstance(command, list)
        assert command[0] == sys.executable
        assert command[-6:] == [
            "--capture",
            str(project / ".apothem"),
            "error",
            "Bash",
            "toolu_1",
            "explore",
        ]
        for stream in ("stdin", "stdout", "stderr"):
            assert call[stream] == subprocess.DEVNULL

    def test_observe_never_captures_inline(
        self,
        project: Path,
        profile: Path,
        monkeypatch: pytest.MonkeyPatch,
        spawned: list[dict[str, object]],
    ) -> None:
        profile.write_text(_LEARNING_ON, encoding="utf-8")

        def inline(*_args: object) -> bool:
            raise AssertionError("the hook must not load the learning package")

        monkeypatch.setattr(es, "capture_learning", inline)
        es.observe(_failure_payload(project))
        assert len(spawned) == 1

    def test_capture_flag_runs_the_capture(
        self,
        project: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        calls: list[tuple[dict[str, object], Path, str]] = []
        monkeypatch.setattr(
            es,
            "capture_learning",
            lambda payload, workspace, outcome: calls.append(
                (payload, workspace, outcome)
            ),
        )
        es.main(
            ["--capture", str(project / ".apothem"), "error", "Bash", "toolu_1", ""]
        )
        assert capsys.readouterr().out == ""
        assert calls == [
            (
                {"tool_name": "Bash", "tool_use_id": "toolu_1"},
                project / ".apothem",
                "error",
            )
        ]

    def test_background_process_writes_the_store(
        self, project: Path, tmp_path: Path
    ) -> None:
        pytest.importorskip("apothem.lib.learning")
        home = tmp_path / "home"
        profile = home.joinpath(*orch._PROFILE_RELATIVE)
        profile.parent.mkdir(parents=True)
        profile.write_text(_LEARNING_ON, encoding="utf-8")
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
        env["PYTHONPATH"] = os.pathsep.join(
            [str(_HOOKS_DIR.parents[1]), env.get("PYTHONPATH", "")]
        )

        result = subprocess.run(
            [
                sys.executable,
                str(_HOOKS_DIR / "execution_signals.py"),
                "--capture",
                str(project / ".apothem"),
                "error",
                "Bash",
                "toolu_9",
                "",
            ],
            env=env,
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )

        assert result.returncode == 0, result.stderr
        assert result.stdout == ""
        assert any((project / ".apothem" / "learning").rglob("*.jsonl"))


def _capture_line(captured: str = "2026-12-21T10:00:00Z") -> str:
    return json.dumps(
        {"id": "s1", "kind": "observation", "summary": "x y z", "captured": captured}
    )


class TestReviewNotice:
    """The session-start line that names the review command."""

    @pytest.fixture
    def store(self, project: Path, profile: Path) -> Path:
        """Turn learning on and return a learning folder with one captured signal."""
        profile.write_text(_LEARNING_ON, encoding="utf-8")
        learning = project / ".apothem" / "learning"
        learning.mkdir()
        (learning / "signals.jsonl").write_text(
            _capture_line() + "\n", encoding="utf-8"
        )
        return learning

    def test_names_the_count_and_a_command(
        self, project: Path, store: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(es, "_review_command", lambda _project: "the-command")
        line = es.review_notice(project)
        assert line.startswith("Learning loop: 1 captured signal(s)")
        assert "`the-command`" in line
        assert "\n" not in line
        assert "x y z" not in line
        assert sorted(item.name for item in store.iterdir()) == ["signals.jsonl"]

    def test_silent_while_the_loop_is_off(
        self, project: Path, store: Path, profile: Path
    ) -> None:
        profile.write_text("identity:\n  name: Test User\n", encoding="utf-8")
        assert es.review_notice(project) == ""

    def test_shown_once_per_interval(
        self, project: Path, store: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(es, "_review_command", lambda _project: "c")
        assert es.review_notice(project)
        assert es.review_notice(project) == ""
        [marker] = state_dir.hook_state_dir("learning-notice").iterdir()
        old = time.time() - 7 * es._DAY_SECONDS - 60
        os.utime(marker, (old, old))
        assert es.review_notice(project)

    def test_reviewed_signals_are_not_counted(
        self, project: Path, store: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(es, "_review_command", lambda _project: "c")
        (store / "lessons").mkdir()
        (store / "lessons" / "main.md").write_text("# Lessons\n", encoding="utf-8")
        assert es.review_notice(project) == ""
        with (store / "signals.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(_capture_line("2999-01-01T00:00:00Z") + "\nnot json\n")
        assert "1 captured signal(s)" in es.review_notice(project)

    def test_waiting_drafts_are_counted(self, project: Path, store: Path) -> None:
        (store / "signals.jsonl").write_text("", encoding="utf-8")
        draft = store / "skills" / "tool-failure"
        draft.mkdir(parents=True)
        (draft / "SKILL.md").write_text("x\n", encoding="utf-8")
        assert "1 drafted skill(s)" in es.review_notice(project)

    def test_names_the_cli_command_where_the_cli_can_run(self, project: Path) -> None:
        pytest.importorskip("apothem.cli")
        command = es._review_command(project)
        assert command is not None
        assert command.endswith("-m apothem learning review")

    def test_silent_when_no_command_would_run(
        self, project: Path, store: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(es, "_review_command", lambda _project: None)
        assert es.review_notice(project) == ""

    def test_reads_the_store_the_workspace_setting_names(
        self, project: Path, store: Path, profile: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(es, "_review_command", lambda _project: "c")
        profile.write_text(
            _LEARNING_ON + "workspace:\n  directory_name: .notes\n", encoding="utf-8"
        )
        assert es.review_notice(project) == ""
        (project / ".notes" / "learning").mkdir(parents=True)
        (store / "signals.jsonl").replace(
            project / ".notes" / "learning" / "signals.jsonl"
        )
        assert es.review_notice(project)

    def test_the_named_script_runs_one_cycle(
        self, project: Path, store: Path, tmp_path: Path
    ) -> None:
        """The plugin form of the command runs with the hook's own isolation."""
        home = tmp_path / "home"
        target = home / ".config" / "apothem"
        target.mkdir(parents=True)
        (target / "profile.yaml").write_text(_LEARNING_ON, encoding="utf-8")
        keep = {k: v for k, v in os.environ.items() if k.upper() == "SYSTEMROOT"}
        proc = subprocess.run(
            [sys.executable, "-s", es.__file__, "--review", str(project)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**keep, "HOME": str(home), "USERPROFILE": str(home)},
            timeout=120,
            check=False,
        )
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "Read 1 signal(s)" in proc.stdout
        assert (store / "lessons" / "main.md").is_file()
        assert not (store / "skills").exists()

    def test_the_interval_comes_from_the_profile(
        self,
        project: Path,
        store: Path,
        profile: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr(es, "_review_command", lambda _project: "c")
        profile.write_text(
            _LEARNING_ON + "memory:\n  review_notice_days: 1\n", encoding="utf-8"
        )
        assert es.review_notice(project)
        [marker] = state_dir.hook_state_dir("learning-notice").iterdir()
        old = time.time() - es._DAY_SECONDS - 60
        os.utime(marker, (old, old))
        assert es.review_notice(project)


def test_capture_follows_the_workspace_setting(project: Path, profile: Path) -> None:
    """Capture and the review command read and write one store."""
    pytest.importorskip("apothem.lib.learning")
    profile.write_text(
        _LEARNING_ON + "workspace:\n  directory_name: .notes\n", encoding="utf-8"
    )
    payload = _payload(project, tool_response="Error: boom")
    assert es.capture_learning(payload, project / ".apothem", "error") is True
    assert (project / ".notes" / "learning" / "signals.jsonl").is_file()
    assert not (project / ".apothem" / "learning").exists()


class TestLessonsNotice:
    """The session-start line that names the lessons file to read."""

    @staticmethod
    def _lessons(workspace: Path, text: str) -> None:
        folder = workspace / "learning" / "lessons"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "main.md").write_text(text, encoding="utf-8")

    def test_only_with_the_loop_on_and_a_file_with_text(
        self, project: Path, profile: Path
    ) -> None:
        self._lessons(project / ".apothem", "- run the tests first\n")
        assert es.lessons_notice(project) == ""
        profile.write_text(_LEARNING_ON, encoding="utf-8")
        line = es.lessons_notice(project)
        assert "read .apothem/learning/lessons/main.md before starting" in line
        assert "brief" not in line
        self._lessons(project / ".apothem", " \n")
        assert es.lessons_notice(project) == ""
        (project / ".apothem" / "learning" / "lessons" / "main.md").unlink()
        assert es.lessons_notice(project) == ""

    def test_names_the_agents_files_without_a_main_one(
        self, project: Path, profile: Path
    ) -> None:
        profile.write_text(_LEARNING_ON, encoding="utf-8")
        self._lessons(project / ".apothem", "- a lesson\n")
        folder = project / ".apothem" / "learning" / "lessons"
        (folder / "main.md").rename(folder / "quality-gate.md")
        assert es.lessons_notice(project) == (
            "Lessons: an agent reads .apothem/learning/lessons/<its-name>.md when it "
            "exists, so name that file in its brief."
        )

    def test_follows_the_workspace_setting(self, project: Path, profile: Path) -> None:
        profile.write_text(
            _LEARNING_ON + "workspace:\n  directory_name: .notes\n", encoding="utf-8"
        )
        self._lessons(project / ".notes", "- a lesson\n")
        assert ".notes/learning/lessons/main.md" in es.lessons_notice(project)


class TestRecordNotice:
    """The session-start line that names the recording command."""

    @staticmethod
    def _hide_package(monkeypatch: pytest.MonkeyPatch) -> None:
        """Make the hook see the interpreter of a plugin-only install."""
        import importlib.util

        monkeypatch.setattr(importlib.util, "find_spec", lambda _name: None)

    def test_silent_while_the_loop_is_off(self, project: Path) -> None:
        assert es.record_notice(project) == ""

    def test_names_the_module_where_only_the_package_is_installed(
        self,
        project: Path,
        profile: Path,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        import importlib.util

        monkeypatch.setattr(es, "_HOOKS_DIR", tmp_path / "support" / "hooks")

        monkeypatch.setattr(importlib.util, "find_spec", lambda _name: object())
        profile.write_text(_LEARNING_ON, encoding="utf-8")
        line = es.record_notice(project)
        assert "-m apothem.lib.learning record --project " in line
        assert "\n" not in line

    def test_silent_when_no_command_would_run(
        self,
        project: Path,
        profile: Path,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        self._hide_package(monkeypatch)
        monkeypatch.setattr(es, "_HOOKS_DIR", tmp_path / "support" / "hooks")
        profile.write_text(_LEARNING_ON, encoding="utf-8")
        assert es.record_notice(project) == ""

    def test_paths_survive_a_posix_shell(self) -> None:
        assert es._shell_path(Path("a") / "b") == "a/b"
        assert es._shell_path(Path("a b") / "c") == '"a b/c"'

    def test_the_plugin_form_records_and_reviews(
        self, project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Both named commands run with no importable package, one store."""
        self._hide_package(monkeypatch)
        record = es._record_command(project)
        review = es._review_command(project)
        assert record is not None
        assert review is not None
        monkeypatch.undo()
        home = tmp_path / "home"
        target = home / ".config" / "apothem"
        target.mkdir(parents=True)
        (target / "profile.yaml").write_text(_LEARNING_ON, encoding="utf-8")
        keep = {k: v for k, v in os.environ.items() if k.upper() == "SYSTEMROOT"}
        env = {**keep, "HOME": str(home), "USERPROFILE": str(home)}
        details = ["--kind", "correction", "--topic", "tests", "--summary", "Run them."]

        said = []
        for argv in ([*shlex.split(record), *details], shlex.split(review)):
            assert Path(argv[1]).name == "execution_signals.py"
            proc = subprocess.run(
                argv,
                cwd=tmp_path,
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=env,
                timeout=120,
                check=False,
            )
            assert proc.returncode == 0, proc.stdout + proc.stderr
            said.append(proc.stdout)
        assert said[0].startswith("Recorded ")
        assert "Read 1 signal(s)" in said[1]
        assert (project / ".apothem" / "learning" / "signals.jsonl").is_file()


class TestFailureAdvice:
    """One line when a tool keeps failing in a session."""

    @staticmethod
    def _fail(project: Path, times: int, **extra: object) -> list[str]:
        return [
            es.failure_advice(_failure_payload(project, **extra)) for _ in range(times)
        ]

    def test_speaks_once_when_the_streak_is_reached(self, project: Path) -> None:
        said = self._fail(project, 5)
        assert [bool(line) for line in said] == [False, False, True, False, False]
        assert "Bash has failed 3 times in a row" in said[2]
        assert "raise the effort first" in said[2]

    def test_a_success_starts_the_count_again(self, project: Path) -> None:
        self._fail(project, 2)
        assert es.failure_advice(_payload(project)) == ""
        assert self._fail(project, 2) == ["", ""]
        assert self._fail(project, 1)[0]

    def test_tools_agents_and_sessions_count_apart(self, project: Path) -> None:
        self._fail(project, 2)
        assert self._fail(project, 2, tool_name="Edit") == ["", ""]
        assert self._fail(project, 2, agent_id="a1") == ["", ""]
        assert self._fail(project, 2, session_id="s2") == ["", ""]

    def test_an_interrupted_call_changes_nothing(self, project: Path) -> None:
        self._fail(project, 2)
        assert self._fail(project, 1, is_interrupt=True) == [""]
        assert self._fail(project, 1)[0]

    @pytest.mark.parametrize(
        "block",
        [
            "  blender: false\n",
            "  routing:\n    strategy: task-class\n",
            "  routing:\n    failure_streak: null\n",
        ],
    )
    def test_silent_when_turned_off(
        self, project: Path, profile: Path, block: str
    ) -> None:
        profile.write_text("orchestration:\n" + block, encoding="utf-8")
        assert not any(self._fail(project, 4))

    def test_length_and_order_come_from_the_profile(
        self, project: Path, profile: Path
    ) -> None:
        profile.write_text(
            "orchestration:\n  routing:\n    escalation: tier-first\n"
            "    failure_streak: 1\n",
            encoding="utf-8",
        )
        [line] = self._fail(project, 1)
        assert "move up a model tier first" in line

    def test_the_failure_event_answers_with_the_line(
        self,
        project: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        self._fail(project, 2)
        monkeypatch.setattr(
            sys, "stdin", io.StringIO(json.dumps(_failure_payload(project)))
        )
        es.main([])
        output = json.loads(capsys.readouterr().out)["hookSpecificOutput"]
        assert output["hookEventName"] == "PostToolUseFailure"
        assert "3 times in a row" in output["additionalContext"]
        assert len(_signals(project)) == 1

    def test_a_failure_sent_to_post_tool_use_gets_the_line_too(
        self,
        project: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        payload = _payload(project, tool_response="Error: boom")
        outputs = []
        for _ in range(3):
            monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))
            pct.main([])
            outputs.append(json.loads(capsys.readouterr().out))
        assert outputs[:2] == [{}, {}]
        text = outputs[2]["hookSpecificOutput"]["additionalContext"]
        assert "Bash has failed 3 times in a row" in text
