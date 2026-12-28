"""The hooks of the directory edition, run the way Claude Code runs them.

Each test takes the command out of the edition's ``hooks.json``, puts the plugin's
folder in it, and starts it with a tool call on standard input. The plugin sits in a
folder with a space in its name, and stand-ins for ``python3``, ``python`` and
``py`` come first on ``PATH``, so the host's own Pythons play no part.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tests._shared.bash_resolver import SKIP_REASON, find_test_bash
from tests._shared.python_shim import write_python_shim

_REPO_ROOT = Path(__file__).resolve().parents[2]
_EDITION = _REPO_ROOT / "plugins" / "claude-directory"
_BASH = find_test_bash()
_PYTHONS = ("python3", "python", "py")

pytestmark = pytest.mark.skipif(_BASH is None, reason=SKIP_REASON)


class Host:
    """A project, the installed plugin, and the Pythons on ``PATH``."""

    def __init__(self, tmp_path: Path) -> None:
        self.plugin = tmp_path / "plug in"
        shutil.copytree(_EDITION / "hooks", self.plugin / "hooks")
        self.project = tmp_path / "project"
        (self.project / ".git").mkdir(parents=True)
        self.bin = tmp_path / "bin"
        self.bin.mkdir()
        self.env: dict[str, str] = {}
        for name in _PYTHONS:
            self.stub(name, "exit 127")

    def stub(self, name: str, line: str) -> None:
        path = self.bin / name
        path.write_text(f"#!/bin/sh\n{line}\n", encoding="utf-8", newline="\n")
        path.chmod(0o755)

    def python(self, name: str = "python3") -> None:
        write_python_shim(self.bin / name)

    def run(
        self, event: str, matcher: str, call: dict[str, object]
    ) -> subprocess.CompletedProcess[str]:
        config = json.loads(
            (self.plugin / "hooks" / "hooks.json").read_text(encoding="utf-8")
        )
        (group,) = [g for g in config["hooks"][event] if g["matcher"] == matcher]
        command = group["hooks"][0]["command"]
        assert command.startswith('bash "${CLAUDE_PLUGIN_ROOT}/hooks/')
        script = command.split('"')[1].replace(
            "${CLAUDE_PLUGIN_ROOT}", self.plugin.as_posix()
        )
        assert _BASH is not None
        return subprocess.run(
            [_BASH, script],
            input=json.dumps({"cwd": str(self.project), **call}),
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=self.project,
            env={
                **os.environ,
                "PATH": os.pathsep.join([str(self.bin), os.environ["PATH"]]),
                "CLAUDE_PLUGIN_ROOT": str(self.plugin),
                "CLAUDE_PROJECT_DIR": str(self.project),
                **self.env,
            },
            timeout=60,
            check=False,
        )

    def write(self, name: str, content: str) -> subprocess.CompletedProcess[str]:
        target = {"file_path": str(self.project / name), "content": content}
        return self.run(
            "PreToolUse", "Write", {"tool_name": "Write", "tool_input": target}
        )


@pytest.fixture
def host(tmp_path: Path) -> Host:
    return Host(tmp_path)


def _advice(done: subprocess.CompletedProcess[str]) -> str:
    assert done.returncode == 0, done.stderr
    answer = json.loads(done.stdout)
    assert "permissionDecision" not in done.stdout
    return str(answer.get("hookSpecificOutput", {}).get("additionalContext", ""))


def _files(root: Path) -> set[Path]:
    return {path for path in root.rglob("*") if path.is_file()}


def test_a_plan_identifier_in_a_file_is_named(host: Host) -> None:
    host.python()
    advice = _advice(host.write("app.py", "# TM-10 says so\n"))
    assert "`TM-10`" in advice
    assert "Full procedure" not in advice


def test_an_edit_is_checked(host: Host) -> None:
    host.python()
    change = {
        "file_path": str(host.project / "package.json"),
        "old_string": "a",
        "new_string": "b",
    }
    done = host.run("PreToolUse", "Edit", {"tool_name": "Edit", "tool_input": change})
    assert "package.json" in _advice(done)


def test_a_notebook_cell_is_checked(host: Host) -> None:
    host.python()
    cell = {
        "notebook_path": str(host.project / "n.ipynb"),
        "new_source": "# TM-10 says so",
    }
    done = host.run(
        "PreToolUse", "NotebookEdit", {"tool_name": "NotebookEdit", "tool_input": cell}
    )
    assert "`TM-10`" in _advice(done)


@pytest.mark.parametrize("tool", ["Bash", "PowerShell"])
def test_a_shell_command_is_checked(host: Host, tool: str) -> None:
    host.python()
    call = {"tool_name": tool, "tool_input": {"command": "python -c 'eval(text)'"}}
    assert "`eval(`" in _advice(host.run("PreToolUse", "Bash|PowerShell", call))


def test_a_commit_with_a_credit_line_gets_no_advice(host: Host) -> None:
    host.python()
    command = "git commit -m 'fix: x' -m 'Co-Authored-By: Claude <a@example.com>'"
    call = {"tool_name": "Bash", "tool_input": {"command": command}}
    done = host.run("PreToolUse", "Bash|PowerShell", call)
    assert json.loads(done.stdout) == {}


def test_a_question_without_a_marked_option_gets_advice(host: Host) -> None:
    host.python()
    options = [{"label": "First", "description": "a"}, {"label": "Second"}]
    question = {"question": "Which?", "header": "Choice", "options": options}
    call = {
        "tool_name": "AskUserQuestion",
        "tool_input": {"questions": [question]},
    }
    done = host.run("PreToolUse", "AskUserQuestion", call)
    assert "(Recommended)" in _advice(done)


@pytest.mark.parametrize("strict", ["", "1"])
def test_only_the_strict_setting_stops_a_question(host: Host, strict: str) -> None:
    host.python()
    host.env["APOTHEM_CONFORMITY_STRICT"] = strict
    options = [{"label": "First (Recommended)"}, {"label": "Second (Recommended)"}]
    question = {"question": "Which?", "header": "Choice", "options": options}
    call = {
        "tool_name": "AskUserQuestion",
        "tool_input": {"questions": [question]},
    }
    done = host.run("PreToolUse", "AskUserQuestion", call)
    answer = json.loads(done.stdout)["hookSpecificOutput"]
    assert done.returncode == 0
    assert answer.get("permissionDecision") == ("deny" if strict else None)


def test_plain_work_gets_an_empty_answer_and_leaves_no_file(host: Host) -> None:
    host.python()
    before = _files(host.plugin), _files(host.project)
    done = host.write("app.py", "print('é')\n")
    assert (done.returncode, json.loads(done.stdout), done.stderr) == (0, {}, "")
    assert (_files(host.plugin), _files(host.project)) == before


@pytest.mark.parametrize("name", _PYTHONS[1:])
def test_an_old_python_leaves_the_call_to_the_next_one(host: Host, name: str) -> None:
    host.stub("python3", "exit 3")
    if name == "py":  # the launcher takes the version first
        real = Path(sys.executable).as_posix()
        host.stub("py", f'shift\nexec "{real}" "$@"')
    else:
        host.python(name)
    assert "`TM-10`" in _advice(host.write("app.py", "# TM-10\n"))


def test_check_program_ends_with_3_on_an_old_python(host: Host) -> None:
    program = (host.plugin / "hooks" / "check.py").read_text(encoding="utf-8")
    start = program[: program.index("import json")]
    code = f"import sys\nsys.version_info = (3, 9)\n{start}"
    assert subprocess.run([sys.executable, "-c", code], check=False).returncode == 3


def test_without_python_the_call_goes_on(host: Host) -> None:
    done = host.write("app.py", "# TM-10\n")
    assert (done.returncode, done.stdout) == (0, "")


@pytest.mark.skipif(
    sys.platform == "win32" or not Path("/usr/bin/python3").is_file(),
    reason="needs the path where macOS keeps its python3",
)
def test_a_mac_without_command_line_tools_is_not_asked_to_get_them(host: Host) -> None:
    (host.bin / "python3").unlink()
    host.stub("xcode-select", "exit 2")
    host.python("python")
    host.env["PATH"] = f"{host.bin}:/usr/bin:/bin"
    done = host.write("app.py", "# TM-10\n")
    assert (done.returncode, done.stdout) == (0, "")


def test_the_checks_can_be_turned_off(host: Host) -> None:
    host.python()
    host.env["APOTHEM_HOOKS_DISABLE"] = "1"
    done = host.write("app.py", "# TM-10\n")
    assert (done.returncode, done.stdout) == (0, "")


def test_a_check_that_cannot_run_says_so(host: Host) -> None:
    host.python()
    (host.plugin / "hooks" / "emit_hook_context.py").unlink()
    done = host.write("app.py", "# TM-10\n")
    assert done.returncode == 0
    assert "could not run a check" in json.loads(done.stdout)["systemMessage"]


@pytest.mark.parametrize(
    ("matcher", "expected"),
    [
        ("startup|clear|compact", "Skills by task."),
        ("compact", "The conversation was compacted."),
    ],
)
def test_a_session_start_prints_its_text(
    host: Host, matcher: str, expected: str
) -> None:
    done = host.run("SessionStart", matcher, {"source": "startup"})
    assert (done.returncode, done.stderr) == (0, "")
    assert expected in done.stdout
    assert "plug in" in done.stdout.splitlines()[0]
    # Claude Code shows Claude at most 10,000 characters of a hook's answer.
    assert len(done.stdout) < 10_000
