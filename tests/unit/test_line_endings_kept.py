"""A file of yours that Apothem writes into keeps its line endings and its mark.

An editor on Windows saves a file with CRLF line endings, and some put a UTF-8
byte order mark at its start. An install and an uninstall change only the lines
they are about, so the rest of the file stays byte for byte as it was and no
version-control tool shows it as changed.
"""

from __future__ import annotations

import codecs
import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.harnesses._shared.install_driver_jsonmerge import in_own_newlines
from apothem.lib.hermes_home import hermes_home

_PROSE = "# Mine\n\nFirst line.\nSecond line.\n"
_SETTINGS = json.dumps({"mine": {"kept": True}}, indent=2) + "\n"
_HOOKS = (
    json.dumps({"version": 1, "hooks": {"stop": [{"command": "mine"}]}}, indent=2)
    + "\n"
)

#: One file per harness and kind: "~" is the home, "." the project, and "$" the
#: Hermes folder, which is elsewhere on Windows.
_FILES = [
    ("claude-code", "~/.claude/CLAUDE.md", _PROSE),
    ("claude-code", "~/.claude/settings.json", _SETTINGS),
    ("codex", "~/.codex/AGENTS.md", _PROSE),
    ("codex", "~/.codex/hooks.json", _SETTINGS),
    ("codebuddy", "~/.codebuddy/settings.json", _SETTINGS),
    ("gemini-cli", "./GEMINI.md", _PROSE),
    ("grok-build", "./.cursor/hooks.json", _HOOKS),
    ("hermes", "$/config.yaml", "mine:\n  kept: 'yes'\n"),
    ("kimi-code", "./AGENTS.md", _PROSE),
    ("muse-code", "./.agents/AGENTS.md", _PROSE),
    ("open-claw", "~/.openclaw/openclaw.json", _SETTINGS),
    ("opencode", "~/.config/opencode/opencode.json", _SETTINGS),
    ("qwen-code", "~/.qwen/settings.json", _SETTINGS),
    ("windsurf", "./.devin/config.local.json", _SETTINGS),
    ("zed", "./.rules", _PROSE),
]


def _run(verb: str, harness: str, project: Path, *flags: str) -> None:
    done = CliRunner().invoke(
        main, [verb, "--harness", harness, "--project", str(project), *flags]
    )
    assert done.exit_code == 0, done.output


def _target(name: str, project: Path) -> Path:
    """Return the path *name* stands for (see :data:`_FILES`), its folder made."""
    roots = {"~": Path.home(), ".": project, "$": hermes_home(Path.home())}
    target = roots[name[0]] / name[2:]
    target.parent.mkdir(parents=True, exist_ok=True)
    return target


def _crlf(text: str) -> bytes:
    return text.replace("\n", "\r\n").encode("utf-8")


@pytest.mark.parametrize(("harness", "name", "text"), _FILES)
def test_a_crlf_file_stays_crlf(
    tmp_path: Path, harness: str, name: str, text: str
) -> None:
    """Install, a second install and uninstall each leave no bare LF."""
    project = tmp_path / "project"
    project.mkdir()
    target = _target(name, project)
    target.write_bytes(_crlf(text))

    _run("install", harness, project, "--yes", "--include-absent")

    installed = target.read_bytes()
    assert installed != _crlf(text), "the install left this file alone"
    assert installed.count(b"\n") == installed.count(b"\r\n")
    assert b"\r\r" not in installed

    _run("install", harness, project, "--yes", "--include-absent")
    assert target.read_bytes() == installed

    _run("uninstall", harness, project, "--yes")
    assert target.read_bytes() == _crlf(text)


@pytest.mark.parametrize(("harness", "name", "text"), _FILES)
def test_a_byte_order_mark_stays(
    tmp_path: Path, harness: str, name: str, text: str
) -> None:
    """The file is merged as one without the mark is, and the mark stays first."""
    project = tmp_path / "project"
    project.mkdir()
    target = _target(name, project)
    before = codecs.BOM_UTF8 + text.encode("utf-8")
    target.write_bytes(before)

    _run("install", harness, project, "--yes", "--include-absent")

    installed = target.read_bytes()
    assert installed != before, "the install left this file alone"
    assert installed.startswith(codecs.BOM_UTF8)
    assert installed.count(codecs.BOM_UTF8) == 1

    _run("verify", harness, project)
    _run("install", harness, project, "--yes", "--include-absent")
    assert target.read_bytes() == installed

    _run("uninstall", harness, project, "--yes")
    assert target.read_bytes() == before


@pytest.mark.parametrize(
    ("current", "expected"),
    [
        (b"a\r\nb\r\n", b"x\r\ny\r\n"),
        (b"a\r\nb", b"x\r\ny\r\n"),
        (b"a\nb\n", b"x\ny\n"),
        (b"a\r\nb\n", b"x\ny\n"),
        (b"a", b"x\ny\n"),
        (b"", b"x\ny\n"),
        (None, b"x\ny\n"),
    ],
)
def test_the_file_decides_its_line_ends(
    tmp_path: Path, current: bytes | None, expected: bytes
) -> None:
    """CRLF only where every line of the file ends in it, also for CRLF text."""
    target = tmp_path / "file.txt"
    if current is not None:
        target.write_bytes(current)

    assert in_own_newlines(target, "x\ny\n") == expected
    if expected == b"x\r\ny\r\n":
        assert in_own_newlines(target, "x\r\ny\n") == expected
