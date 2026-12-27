"""The conformity gate's ``--hook`` mode answers in the hook envelope.

Claude Code reads a ``PreToolUse`` hook's stdout as a JSON envelope and drops
the stderr of a hook that exits 0. The gate runs advisory by default, so it
exits 0: findings it wrote only to stderr never reached the model, and the
report it printed on stdout was not an envelope. These tests pin the hook
output:

* an advisory finding is printed as ``hookSpecificOutput.additionalContext``
  (plus a one-line ``systemMessage``), bounded in size, with nothing on stderr;
* a pass, including a write outside every configured scope, prints ``{}``;
* ``--json`` keeps the machine report for tooling and tests;
* strict mode exits non-zero with the summary on stderr, the channel Claude
  Code shows for a blocking exit.

They also pin the fast path: a write outside every scope is answered before
the gate imports its matchers, so a project-file write does not pay for them.
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Final

import pytest

_REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
_GATE_PATH: Final[Path] = _REPO_ROOT / "src" / "apothem" / "conformity" / "gate.py"
_MODULE_NAME: Final[str] = "conformity_gate_hook_envelope_under_test"

# Content with findings from an apothem-importing matcher and
# a stdlib-only one (the bare ``except:``).
_TRIPWIRE: Final[str] = "try:\n    pass\nexcept:\n    pass\n"


def _load_gate() -> ModuleType:
    """Load the gate from its file, as a hook that runs the file does."""
    spec = importlib.util.spec_from_file_location(_MODULE_NAME, _GATE_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[_MODULE_NAME] = module
    try:
        spec.loader.exec_module(module)
    except Exception:
        sys.modules.pop(_MODULE_NAME, None)
        raise
    return module


@pytest.fixture(scope="module")
def gate() -> ModuleType:
    return _load_gate()


@pytest.fixture
def scope(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return the folder the gate checks, with its switches unset."""
    root = tmp_path / "scope"
    root.mkdir()
    monkeypatch.setenv("APOTHEM_CONFORMITY_SCOPE", str(root))
    monkeypatch.delenv("APOTHEM_CONFORMITY_STRICT", raising=False)
    monkeypatch.delenv("APOTHEM_HOOKS_DISABLE", raising=False)
    return root


def _run(
    gate: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    file_path: Path,
    content: str,
    *extra: str,
) -> tuple[int, str, str]:
    """Send the gate a hook call that writes *content* to *file_path*.

    Returns:
        The exit code, the standard output and the standard error.
    """
    payload = {
        "hook_event_name": "PreToolUse",
        "tool_name": "Write",
        "tool_input": {"file_path": str(file_path), "content": content},
    }
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))
    code = gate.main(["gate", "--hook", *extra])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def test_advisory_findings_reach_the_model_as_additional_context(
    gate: ModuleType,
    scope: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    code, out, err = _run(gate, monkeypatch, capsys, scope / "x.py", _TRIPWIRE)

    assert code == gate.EXIT_PASS
    envelope = json.loads(out)
    assert "orchestrator" not in envelope
    specific = envelope["hookSpecificOutput"]
    assert specific["hookEventName"] == "PreToolUse"
    context = specific["additionalContext"]
    assert "[bare_except_grep]" in context
    assert "advisory" in context
    assert "conformity" in envelope["systemMessage"]
    assert "\n" not in envelope["systemMessage"]
    # Claude Code drops stderr on exit 0; nothing is written there.
    assert err == ""


def test_each_finding_line_names_the_matched_text_and_its_line(
    gate: ModuleType,
    scope: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # A hedging finding carries the word it matched and its line; the summary
    # names both, so the reader can find what to change.
    content = "# Title\n\nThis is basically fine.\n"
    _code, out, _err = _run(gate, monkeypatch, capsys, scope / "notes.md", content)

    context = json.loads(out)["hookSpecificOutput"]["additionalContext"]
    hedging = [line for line in context.splitlines() if "[hedging_grep]" in line]
    assert hedging, context
    assert "basically (line 3)" in hedging[0], hedging


def test_additional_context_is_bounded(
    gate: ModuleType,
    scope: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    content = "".join(f"try:\n    x{i}()\nexcept:\n    pass\n" for i in range(2000))
    _code, out, _err = _run(gate, monkeypatch, capsys, scope / "big.py", content)

    context = json.loads(out)["hookSpecificOutput"]["additionalContext"]
    assert len(context) <= gate.HOOK_CONTEXT_MAX_CHARS
    assert "more finding" in context


def test_a_write_outside_every_scope_prints_an_empty_object(
    gate: ModuleType,
    scope: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    code, out, err = _run(
        gate, monkeypatch, capsys, tmp_path / "project" / "x.py", _TRIPWIRE
    )

    assert code == gate.EXIT_PASS
    assert json.loads(out) == {}
    assert err == ""


def test_json_flag_keeps_the_machine_report(
    gate: ModuleType,
    scope: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    code, out, _err = _run(
        gate, monkeypatch, capsys, scope / "x.py", _TRIPWIRE, "--json"
    )

    assert code == gate.EXIT_PASS
    report = json.loads(out)
    assert report["orchestrator"] == "conformity-gate"
    assert report["passed"] is False


def test_strict_mode_blocks_with_the_summary_on_stderr(
    gate: ModuleType,
    scope: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    code, out, err = _run(
        gate, monkeypatch, capsys, scope / "x.py", _TRIPWIRE, "--strict"
    )

    assert code == gate.EXIT_FAIL
    assert out == ""
    assert "[bare_except_grep]" in err


def _isolated_env(tmp_path: Path) -> dict[str, str]:
    """Return the host's variables with a home of the test's own and no Apothem ones."""
    home = tmp_path / "home"
    home.mkdir(exist_ok=True)
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"PYTHONPATH", "CODEX_HOME"} and not k.startswith("APOTHEM_")
    }
    env.update(HOME=str(home), USERPROFILE=str(home))
    return env


def _run_script(tmp_path: Path, target: Path) -> subprocess.CompletedProcess[str]:
    """Run the gate as a script on a write to *target* and list what it imports.

    ``-E`` and ``-s`` keep the host's Python settings and user packages out.
    """
    payload = {"tool_input": {"file_path": str(target), "content": _TRIPWIRE}}
    return subprocess.run(
        [sys.executable, "-E", "-s", "-X", "importtime", str(_GATE_PATH), "--hook"],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=False,
        encoding="utf-8",
        env=_isolated_env(tmp_path),
    )


def test_out_of_scope_write_skips_the_matcher_imports(tmp_path: Path) -> None:
    """A project-file write is answered before the gate loads its matchers."""
    completed = _run_script(tmp_path, tmp_path / "project" / "app.py")

    assert completed.returncode == 0, completed.stderr[-2000:]
    assert json.loads(completed.stdout) == {}
    imported = {
        line.rsplit("|", 1)[-1].strip()
        for line in completed.stderr.splitlines()
        if line.startswith("import time:")
    }
    assert imported, "the run printed no import timing"
    for heavy in ("concurrent.futures", "argparse", "pathlib", "apothem.conformity"):
        assert heavy not in imported, heavy


def test_in_scope_write_still_runs_every_matcher(tmp_path: Path) -> None:
    """The fast path hands the payload it read on to the full gate."""
    target = tmp_path / "home" / ".claude" / "rules" / "x.py"
    completed = _run_script(tmp_path, target)

    assert completed.returncode == 0
    envelope = json.loads(completed.stdout)
    context = envelope["hookSpecificOutput"]["additionalContext"]
    assert "[bare_except_grep]" in context
