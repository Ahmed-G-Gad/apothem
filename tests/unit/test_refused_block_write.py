"""A managed-block file Apothem may not write fails the install that needs it.

Claude Code's ``CLAUDE.md`` and the profile document of the native-config
harnesses are written outside the manifest. When one is a link or is not UTF-8
text, ``install`` and ``update`` name the file and the fix, write nothing and
exit 1. ``verify`` and ``doctor`` keep failing until the block is there, and the
steps ``verify`` prints put it there. A write that fails partway is undone.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
from dataclasses import replace
from pathlib import Path

import pytest
from click.testing import CliRunner

import apothem.cli as cli_pkg
from apothem.cli import main
from apothem.harnesses._shared import install_driver
from apothem.harnesses._shared import install_driver_materialize as materialize
from apothem.harnesses._shared.install_driver_blockfiles import REQUIRED_ANCHORS
from apothem.harnesses.claude_code import plugin as claude_plugin
from apothem.lib import install_ledger
from apothem.lib.harness_materializer import complete_managed_block
from apothem.lib.harness_registry import HARNESS_REGISTRY
from apothem.lib.tool_presence import INCLUDE_ABSENT_ENV, ToolPresence
from apothem.schemas import profile_minimal_path
from tests.unit.test_stray_begin_reporting import _Sandbox

_MINE = "# Mine\n\nMy own text.\n"
_PROFILE = str(profile_minimal_path())

#: Each harness that writes a block file outside its manifest, and the file.
_FILES = {
    "claude-code": ".claude/CLAUDE.md",
    "hermes": ".hermes/apothem/rules/00-apothem-profile.md",
    "open-claw": ".openclaw/apothem/rules/00-apothem-profile.md",
    "opencode": ".config/opencode/apothem/rules/00-apothem-profile.md",
    "qwen-code": ".qwen/apothem/rules/00-apothem-profile.md",
}

#: The operator's text as UTF-16, with a byte order mark and without one. The
#: second also decodes as UTF-8.
_UTF16 = {"bom": _MINE.encode("utf-16"), "no-bom": _MINE.encode("utf-16-le")}


@pytest.fixture
def new_box(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Return a maker of an empty sandbox for one harness."""

    def make(harness_id: str) -> _Sandbox:
        entry = next(e for e in HARNESS_REGISTRY if e.public_id == harness_id)
        box = _Sandbox(entry, tmp_path, monkeypatch)
        # The commands verify prints use the default profile.
        default = box.home / ".config" / "apothem" / "profile.yaml"
        default.parent.mkdir(parents=True)
        shutil.copy(_PROFILE, default)
        return box

    return make


def _link_to_mine(path: Path, real: Path) -> None:
    """Replace *path* by a link to *real*, a file of the user's."""
    real.write_text(_MINE, encoding="utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    try:
        path.symlink_to(real)
    except OSError:
        pytest.skip("this machine cannot make a symlink")


def _run(box: _Sandbox, verb: str) -> tuple[int, dict]:
    code, output = box.invoke(verb, "--profile", _PROFILE, "--json")
    return code, json.loads(output)


def _root(box: _Sandbox) -> Path:
    """Return the harness folder of *box*, where its record is kept."""
    parts = _FILES[box.entry.public_id].split("/")
    return box.home.joinpath(*parts[: 2 if parts[0] == ".config" else 1])


def _snapshot(folder: Path) -> dict[str, bytes]:
    return {
        str(path.relative_to(folder)): path.read_bytes()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def _assert_not_verified(box: _Sandbox, path: Path) -> str:
    """Assert verify, verify --profile and doctor fail; return verify's note."""
    code, output = box.invoke("verify", "--json")
    row = json.loads(output)["results"][0]
    assert code == 1
    assert [Path(p) for p in row["missing_block"]["files"]] == [path]
    code, output = box.invoke("verify", "--profile", _PROFILE, "--json")
    assert code == 1
    assert json.loads(output)["results"][0]["drift"] == "drift"
    doctor = CliRunner().invoke(main, ["doctor", "--json", *box.scope()])
    failed = [
        check
        for check in json.loads(doctor.output)["checks"]
        if check["code"] == "harness.verify_failed"
    ]
    assert doctor.exit_code == 1
    assert [str(path) in check["message"] for check in failed] == [True]
    return str(row["missing_block"]["message"])


def _run_printed_command(note: str) -> None:
    """Run the update command *note* ends with, exactly as it is printed."""
    command = note.rpartition("run: ")[2]
    args = shlex.split(command, posix=os.name != "nt")
    assert args[:2] == ["apothem", "update"]
    result = CliRunner().invoke(main, [arg.strip('"') for arg in args[1:]])
    assert result.exit_code == 0, result.output


def test_every_block_file_outside_the_manifest_is_covered() -> None:
    keys = {e.public_id: e.package_key for e in HARNESS_REGISTRY}
    assert {keys[name] for name in _FILES} == set(REQUIRED_ANCHORS)
    for name, path in _FILES.items():
        assert path.endswith(REQUIRED_ANCHORS[keys[name]])


@pytest.mark.parametrize("harness_id", sorted(_FILES))
def test_update_refuses_a_link_and_the_printed_steps_repair_it(
    harness_id: str, new_box, tmp_path: Path
) -> None:
    box = new_box(harness_id)
    box.install()
    path, real = box.home / _FILES[harness_id], tmp_path / "home" / "mine.md"
    _link_to_mine(path, real)
    before = _snapshot(_root(box))

    code, payload = _run(box, "update")

    assert code == 1
    assert payload["status"] == "error"
    assert payload["files_written"] == []
    assert str(path) in payload["error"]["reason"]
    assert "copy of the file" in payload["error"]["fix"]
    assert _snapshot(_root(box)) == before
    assert path.is_symlink()
    assert real.read_text(encoding="utf-8") == _MINE
    note = _assert_not_verified(box, path)
    assert f"replace the link {path} with a copy of the file it leads to" in note

    path.unlink()
    path.write_text(_MINE, encoding="utf-8")
    _run_printed_command(note)
    text = path.read_text(encoding="utf-8")
    assert complete_managed_block(text)
    assert "My own text." in text
    assert box.invoke("verify")[0] == 0


@pytest.mark.parametrize("encoding", sorted(_UTF16))
@pytest.mark.parametrize("harness_id", sorted(_FILES))
def test_install_over_a_utf16_file_writes_nothing(
    harness_id: str, encoding: str, new_box
) -> None:
    box = new_box(harness_id)
    path = box.home / _FILES[harness_id]
    path.parent.mkdir(parents=True)
    path.write_bytes(_UTF16[encoding])
    root = _root(box)

    plain_code, plain = box.invoke("install", "--profile", _PROFILE)
    code, payload = _run(box, "install")

    assert (plain_code, code) == (1, 1)
    assert path.name in plain
    assert "as UTF-8" in plain
    assert payload["error"]["code"] == "config.unparseable"
    assert payload["files_written"] == []
    assert _snapshot(root) == {str(path.relative_to(root)): _UTF16[encoding]}
    assert box.invoke("verify")[0] == 1


@pytest.mark.parametrize("harness_id", sorted(_FILES))
def test_a_nul_character_is_named(harness_id: str, new_box) -> None:
    box = new_box(harness_id)
    box.install()
    path = box.home / _FILES[harness_id]
    path.write_bytes(path.read_bytes() + b"mine \0 text\n")
    before = path.read_bytes()
    line = before[: before.index(b"\0")].count(b"\n") + 1

    code, payload = _run(box, "update")

    assert code == 1
    assert f"a NUL character (U+0000) on line {line}" in payload["error"]["reason"]
    assert payload["error"]["fix"].startswith("Remove the NUL character from ")
    assert "UTF-8" not in payload["error"]["reason"] + payload["error"]["fix"]
    assert path.read_bytes() == before

    path.write_bytes(before.replace(b"\0", b""))
    assert _run(box, "update")[0] == 0


def test_a_file_saved_as_utf16_keeps_failing_verify(new_box) -> None:
    box = new_box("claude-code")
    box.install()
    path = box.home / _FILES["claude-code"]
    path.write_bytes(_UTF16["bom"])

    assert _run(box, "update")[0] == 1
    assert path.read_bytes() == _UTF16["bom"]
    note = _assert_not_verified(box, path)
    assert "before the update, save CLAUDE.md as UTF-8;" in note

    path.write_text(_MINE, encoding="utf-8")
    _run_printed_command(note)
    assert box.invoke("verify")[0] == 0


@pytest.mark.parametrize("harness_id", sorted(_FILES))
def test_a_record_without_the_file_still_fails_verify(harness_id: str, new_box) -> None:
    box = new_box(harness_id)
    box.install()
    path = box.home / _FILES[harness_id]
    record = install_ledger.current_install_record(
        box.entry.package_key, root=_root(box)
    )
    assert record is not None
    install_ledger.append_record(
        replace(
            record,
            install_id=f"{record.install_id}-next",
            targets=tuple(t for t in record.targets if Path(t.path) != path),
        )
    )
    path.write_text(_MINE, encoding="utf-8")

    _assert_not_verified(box, path)


@pytest.mark.parametrize("harness_id", sorted(_FILES))
def test_a_block_write_that_fails_is_undone(
    harness_id: str, new_box, monkeypatch: pytest.MonkeyPatch
) -> None:
    box = new_box(harness_id)
    path = box.home / _FILES[harness_id]
    write = install_driver._write_file_atomically

    def failing(target: Path, content: bytes) -> None:
        if target == path:
            raise OSError("disk full")
        write(target, content)

    monkeypatch.setattr(install_driver, "_write_file_atomically", failing)
    code, payload = _run(box, "install")

    assert code == 1
    assert "disk full" in payload["error"]["reason"]
    assert str(path) in payload["error"]["reason"]
    assert payload["files_written"] == []
    assert _snapshot(_root(box)) == {}
    assert not path.parent.exists()


def _folders(home: Path) -> set[str]:
    return {
        str(path.relative_to(home))
        for path in home.rglob("*")
        if path.is_dir() and path.relative_to(home).parts[0] != ".apothem"
    }


def test_a_utf16_openclaw_rules_file_stops_a_first_install(
    new_box, monkeypatch: pytest.MonkeyPatch
) -> None:
    box = new_box("open-claw")
    config = box.home / ".openclaw" / "openclaw.json"
    config.parent.mkdir()
    first, second = box.home / "a", box.home / "b"
    first.mkdir()
    entries = {"a": {"workspace": str(first)}, "b": {"workspace": str(second)}}
    config.write_text(json.dumps({"agents": {"entries": entries}}), encoding="utf-8")
    path = second / "apothem" / "AGENTS.md"
    path.parent.mkdir(parents=True)
    path.write_bytes(_UTF16["bom"])
    before, folders = _snapshot(box.home), _folders(box.home)
    written: list[Path] = []
    write = install_driver._write_file_atomically

    def noting(target: Path, content: bytes) -> None:
        written.append(target)
        write(target, content)

    monkeypatch.setattr(install_driver, "_write_file_atomically", noting)
    code, payload = _run(box, "install")

    assert code == 1
    assert str(path) in payload["error"]["reason"]
    assert payload["files_written"] == []
    assert written == []
    after = _snapshot(box.home)
    assert {name: after.get(name) for name in before} == before
    assert _folders(box.home) == folders

    path.unlink()
    assert _run(box, "install")[0] == 0
    code, output = box.invoke("uninstall", "--yes")
    assert code == 0, output
    assert _folders(box.home) <= folders


@pytest.mark.parametrize("harness_id", ["kiro", "zed", "codex", "claude-code"])
def test_a_failed_write_leaves_no_new_folder(
    harness_id: str, new_box, monkeypatch: pytest.MonkeyPatch
) -> None:
    box = new_box(harness_id)
    kept = box.project / "mine"
    kept.mkdir()
    before = (_folders(box.home), {p.name for p in box.project.iterdir()})

    def failing(*_args: object, **_kwargs: object) -> None:
        raise OSError("disk full")

    # The last step of the pass, so every folder exists by then.
    monkeypatch.setattr(materialize, "_materialize_data_surfaces", failing)
    code, _output = box.invoke("install", "--profile", _PROFILE)

    assert code != 0
    assert (_folders(box.home), {p.name for p in box.project.iterdir()}) == before
    assert kept.is_dir()


def test_a_refused_manifest_file_leaves_no_new_folder(new_box) -> None:
    box = new_box("kiro")
    path = next(
        Path(entry["target"])
        for entry in install_driver.build_plan("kiro", project_root=box.project)
        if entry["mode"] == "sentinel_merge"
    )
    path.parent.mkdir(parents=True)
    path.write_bytes(_UTF16["bom"])
    before = (_folders(box.home), sorted(box.project.rglob("*")))

    assert _run(box, "install")[0] == 1

    assert (_folders(box.home), sorted(box.project.rglob("*"))) == before


def test_a_utf16_openclaw_rules_file_undoes_the_update(new_box) -> None:
    box = new_box("open-claw")
    (box.home / ".openclaw" / "workspace").mkdir(parents=True)
    box.install()
    path = box.home / ".openclaw" / "workspace" / "apothem" / "AGENTS.md"
    path.write_bytes(_UTF16["bom"])
    profile = box.home / _FILES["open-claw"]
    profile.write_text(_MINE, encoding="utf-8")

    code, payload = _run(box, "update")

    assert code == 1
    assert str(path) in payload["error"]["reason"]
    assert payload["files_written"] == []
    assert profile.read_text(encoding="utf-8") == _MINE
    assert path.read_bytes() == _UTF16["bom"]
    assert box.invoke("verify")[0] == 1


def test_a_plugin_step_that_fails_is_reported(
    new_box, monkeypatch: pytest.MonkeyPatch
) -> None:
    box = new_box("claude-code")

    def broken(*_args: object, **_kwargs: object) -> None:
        raise OSError("disk full")

    monkeypatch.setattr(claude_plugin, "stage", broken)
    code, payload = _run(box, "install")

    assert code == 2
    assert payload["status"] == "partial"
    assert "disk full" in payload["error"]["reason"]
    assert str(box.home / ".claude" / "CLAUDE.md") in payload["files_written"]


@pytest.mark.parametrize("spec", [["--harness", "zed"], ["--harness", "all"]])
def test_the_printed_update_needs_no_tool_when_only_the_block_is_gone(
    spec: list[str], new_box, monkeypatch: pytest.MonkeyPatch
) -> None:
    box = new_box("zed")
    box.install()
    path = box.project / ".rules"
    path.write_text(_MINE, encoding="utf-8")
    monkeypatch.delenv(INCLUDE_ABSENT_ENV, raising=False)
    monkeypatch.setattr(
        cli_pkg,
        "_probe_harness",
        lambda harness_id: ToolPresence(harness_id, False, None, "", (), False),
    )
    code, output = box.invoke("verify", "--json")
    note = json.loads(output)["results"][0]["missing_block"]["message"]
    assert code == 1

    if spec[1] == "all":
        run = ["update", *spec, "--project", str(box.project), "--profile", _PROFILE]
        result = CliRunner().invoke(main, run)
        assert result.exit_code == 0, result.output
    else:
        assert re.search(r"run: apothem update --harness zed --project ", note)
        _run_printed_command(note)

    text = path.read_text(encoding="utf-8")
    assert complete_managed_block(text)
    assert "My own text." in text
    assert box.invoke("verify")[0] == 0
