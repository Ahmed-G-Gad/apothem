"""verify fails, and names the file, when Apothem's managed block is gone.

A file an install keeps its managed block in is the operator's too, so it can
be there and hold no block: replaced by other text, or with the block cut out.
verify fails for it, the note gives the update that writes the block back, and
that update keeps the operator's text. The manifest lists most of these files;
Claude Code's ``CLAUDE.md`` and the profile document count while an install is
recorded, and OpenClaw's rules files while its record lists them.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
from click.testing import CliRunner

from apothem.cli import main
from apothem.harnesses._shared.install_driver_blockfiles import blockless_files
from apothem.lib import install_ledger
from apothem.lib.harness_materializer import complete_managed_block
from apothem.lib.harness_registry import HARNESS_REGISTRY
from apothem.schemas import profile_minimal_path
from tests.unit.test_stray_begin_reporting import _Sandbox

_MINE = "# Mine\n\nMy own text.\n"

#: Each harness that keeps a managed block, and the files it keeps one in,
#: relative to the home (``~``) or the project.
_FILES = {
    "antigravity": ("~/.gemini/GEMINI.md",),
    "claude-code": ("~/.claude/CLAUDE.md",),
    "cline": ("~/.cline/rules/apothem-rules.md",),
    "codex": ("~/.codex/AGENTS.md",),
    "deepseek-harness": ("~/.dsh/AGENTS.md",),
    "gemini-cli": ("GEMINI.md",),
    "github-copilot": (".github/copilot-instructions.md",),
    "grok-build": (".cursor/rules/apothem-rules.mdc",),
    "hermes": ("~/.hermes/apothem/rules/00-apothem-profile.md",),
    "kimi-code": ("AGENTS.md",),
    "muse-code": (".agents/AGENTS.md",),
    "open-claw": (
        "~/.openclaw/apothem/rules/00-apothem-profile.md",
        "~/.openclaw/workspace/apothem/AGENTS.md",
    ),
    "opencode": ("~/.config/opencode/apothem/rules/00-apothem-profile.md",),
    "qwen-code": (
        "~/.qwen/QWEN.md",
        "~/.qwen/apothem/rules/00-apothem-profile.md",
    ),
    "windsurf": (".devin/rules/apothem-rules.md",),
    "codebuddy": (".codebuddy/rules/apothem-rules.md",),
    "kiro": (".kiro/steering/apothem-rules.md",),
    "trae": (".trae/rules/apothem-rules.md",),
    "zed": (".rules",),
}


@pytest.fixture
def box_of(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Return a maker of an installed sandbox for one harness."""

    def make(harness_id: str) -> _Sandbox:
        entry = next(e for e in HARNESS_REGISTRY if e.public_id == harness_id)
        box = _Sandbox(entry, tmp_path, monkeypatch)
        if harness_id == "open-claw":
            (box.home / ".openclaw" / "workspace").mkdir(parents=True)
        box.install()
        return box

    return make


def _files(box: _Sandbox) -> list[Path]:
    return [
        box.home / name[2:] if name.startswith("~/") else box.project / name
        for name in _FILES[box.entry.public_id]
    ]


def _verify(box: _Sandbox) -> tuple[int, dict]:
    code, output = box.invoke("verify", "--json")
    return code, json.loads(output)["results"][0]


def _same(left: list[str], right: list[Path]) -> bool:
    return {os.path.normcase(p) for p in left} == {
        os.path.normcase(str(p)) for p in right
    }


def test_every_harness_with_a_managed_block_is_covered() -> None:
    assert set(_FILES) == {e.public_id for e in HARNESS_REGISTRY} - {"glm"}


@pytest.mark.parametrize("harness_id", sorted(_FILES))
def test_a_replaced_file_fails_verify_and_the_named_update_repairs_it(
    harness_id: str, box_of
) -> None:
    box = box_of(harness_id)
    files = _files(box)
    assert _verify(box)[0] == 0
    for path in files:
        assert complete_managed_block(path.read_text(encoding="utf-8"))
        path.write_text(_MINE, encoding="utf-8")

    code, row = _verify(box)

    assert code == 1
    assert _same(row["missing_block"]["files"], files)
    assert f"apothem update --harness {harness_id}" in row["message"]
    code, output = box.invoke("update", "--profile", str(profile_minimal_path()))
    assert code == 0, output
    assert _verify(box)[0] == 0
    for path in files:
        text = path.read_text(encoding="utf-8")
        assert complete_managed_block(text)
        assert "My own text." in text


@pytest.mark.parametrize("harness_id", ["claude-code", "gemini-cli", "qwen-code"])
def test_the_plain_line_and_doctor_name_the_file(harness_id: str, box_of) -> None:
    box = box_of(harness_id)
    path = _files(box)[0]
    path.write_text(_MINE, encoding="utf-8")

    _, plain = box.invoke("verify")
    doctor = CliRunner().invoke(main, ["doctor", "--json", *box.scope()])
    checks = json.loads(doctor.output)["checks"]
    [check] = [c for c in checks if c["code"] == "harness.verify_failed"]

    flat = " ".join(plain.split())
    assert f"{path.name} holds no Apothem block" in flat
    assert "expected path" not in flat
    assert doctor.exit_code == 1
    assert f"{path.name} holds no Apothem block" in check["message"]
    assert f"update --harness {harness_id}" in check["fix"]


def test_a_missing_file_outside_the_manifest_is_named(box_of) -> None:
    box = box_of("claude-code")
    path = _files(box)[0]
    path.unlink()

    code, row = _verify(box)

    assert code == 1
    assert _same(row["missing_block"]["files"], [path])
    assert "is missing" in row["missing_block"]["message"]


@pytest.mark.parametrize("form", ["crlf", "bom", "text-around"])
@pytest.mark.parametrize("harness_id", ["claude-code", "gemini-cli"])
def test_a_block_in_another_form_still_verifies(
    harness_id: str, form: str, box_of
) -> None:
    box = box_of(harness_id)
    path = _files(box)[0]
    data = path.read_bytes().replace(b"\r\n", b"\n")
    path.write_bytes(
        {
            "crlf": data.replace(b"\n", b"\r\n"),
            "bom": b"\xef\xbb\xbf" + data,
            "text-around": b"# Before\n\n" + data + b"\nAfter.\n",
        }[form]
    )

    assert _verify(box)[0] == 0


def test_a_claude_md_of_the_operators_does_not_count(tmp_path: Path) -> None:
    root = tmp_path / ".claude"
    root.mkdir()
    (root / "CLAUDE.md").write_text(_MINE, encoding="utf-8")

    assert blockless_files("claude_code", harness_root=root, project_root=None) == []


def test_an_unreadable_ledger_leaves_the_manifest_files(
    box_of, monkeypatch: pytest.MonkeyPatch
) -> None:
    box = box_of("qwen-code")
    for path in _files(box):
        path.write_text(_MINE, encoding="utf-8")

    def broken(*_args: object, **_kwargs: object) -> None:
        raise install_ledger.LedgerError("damaged")

    monkeypatch.setattr(install_ledger, "current_install_record", broken)
    found = blockless_files(
        "qwen_code", harness_root=box.home / ".qwen", project_root=None
    )

    assert _same([str(path) for path in found], [_files(box)[0]])


def test_a_deleted_openclaw_workspace_does_not_fail_verify(box_of) -> None:
    box = box_of("open-claw")
    workspace = box.home / ".openclaw" / "workspace"
    (workspace / "apothem" / "AGENTS.md").unlink()
    (workspace / "apothem").rmdir()
    workspace.rmdir()

    assert _verify(box)[0] == 0


def test_an_uninstalled_harness_names_no_file(box_of) -> None:
    box = box_of("claude-code")
    code, output = box.invoke("uninstall", "--yes")
    assert code == 0, output
    path = _files(box)[0]
    path.parent.mkdir(exist_ok=True)
    path.write_text(_MINE, encoding="utf-8")

    code, row = _verify(box)

    assert code == 1
    assert "missing_block" not in row
