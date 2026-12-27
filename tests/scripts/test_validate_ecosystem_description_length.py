"""validate_ecosystem caps skill, command and agent descriptions at 250 characters.

Every tool loads each installed artifact's description into the session's
skill or agent list, so the check keeps them short. It reads the real corpus
under ``src/apothem`` and fails on a description over the cap, or when it
finds nothing to check.
"""

from __future__ import annotations

import importlib.util
import io
import sys
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = REPO_ROOT / "scripts" / "dev" / "validate_ecosystem.py"
CONTENT_ROOT = REPO_ROOT / "src" / "apothem"


def _load() -> ModuleType:
    """Load the script from its file, as the module ``validate_ecosystem``."""
    spec = importlib.util.spec_from_file_location("validate_ecosystem", VALIDATOR)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("validate_ecosystem", module)
    spec.loader.exec_module(module)
    return module


VE = _load()


def _check(content_root: Path) -> tuple[int, int, str]:
    stream = io.StringIO()
    reporter = VE.Reporter(stream=stream)
    VE.validate_description_length(content_root, reporter)
    return reporter.passed, reporter.failed, stream.getvalue()


def _artifact(root: Path, rel: str, description: str) -> None:
    """Write a file at *rel* whose frontmatter has *description*."""
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f'---\nname: "x"\ndescription: "{description}"\n---\n\nBody.\n',
        encoding="utf-8",
    )


def test_cap_is_250() -> None:
    assert VE._DESCRIPTION_MAX_CHARS == 250


def _shipped_artifact_count() -> int:
    """Count the shipped skills, commands and agents that have frontmatter."""
    paths = (
        list(CONTENT_ROOT.glob("skills/*/SKILL.md"))
        + list(CONTENT_ROOT.glob("commands/*.md"))
        + list(CONTENT_ROOT.glob("agents/*.md"))
    )
    return sum(
        1 for path in paths if path.read_text(encoding="utf-8").startswith("---")
    )


def test_shipped_descriptions_fit() -> None:
    passed, failed, out = _check(CONTENT_ROOT)
    assert failed == 0, out
    assert passed == 1
    count = int(out.split(": ")[-1].split()[0])
    assert count == _shipped_artifact_count() > 0


@pytest.mark.parametrize(
    "rel",
    ["skills/demo/SKILL.md", "commands/demo.md", "agents/demo.md"],
)
def test_description_over_the_cap_fails(tmp_path: Path, rel: str) -> None:
    _artifact(tmp_path, rel, "a" * 251)
    _passed, failed, out = _check(tmp_path)
    assert failed == 1
    assert "demo" in out
    assert "(251)" in out


def test_description_at_the_cap_passes(tmp_path: Path) -> None:
    _artifact(tmp_path, "skills/demo/SKILL.md", "a" * 250)
    _artifact(tmp_path, "commands/demo.md", "b" * 10)
    passed, failed, out = _check(tmp_path)
    assert (passed, failed) == (1, 0), out
    assert "2 artifacts" in out


def test_folded_block_scalar_is_measured_parsed(tmp_path: Path) -> None:
    # A folded scalar spread over lines is measured as YAML reads it.
    path = tmp_path / "agents" / "demo.md"
    path.parent.mkdir(parents=True)
    words = " ".join(["word"] * 60)
    path.write_text(
        f"---\nname: demo\ndescription: >-\n  {words}\n---\n", encoding="utf-8"
    )
    _passed, failed, out = _check(tmp_path)
    assert failed == 1, out
    assert f"({len(words)})" in out


def test_readme_without_frontmatter_is_skipped(tmp_path: Path) -> None:
    _artifact(tmp_path, "commands/demo.md", "short")
    (tmp_path / "commands" / "README.md").write_text("# Commands\n", "utf-8")
    passed, failed, _ = _check(tmp_path)
    assert (passed, failed) == (1, 0)


def test_unparseable_frontmatter_fails(tmp_path: Path) -> None:
    # A long description behind broken YAML must not pass by being unread.
    path = tmp_path / "commands" / "bad.md"
    path.parent.mkdir(parents=True)
    description = "a" * 400
    path.write_text(
        f'---\nname: [bad\ndescription: "{description}"\n---\n', encoding="utf-8"
    )
    passed, failed, out = _check(tmp_path)
    assert (passed, failed) == (0, 1), out
    assert "commands/bad.md" in out
    assert "does not parse" in out


def test_missing_description_fails(tmp_path: Path) -> None:
    _artifact(tmp_path, "commands/demo.md", "short")
    path = tmp_path / "agents" / "nodesc.md"
    path.parent.mkdir(parents=True)
    path.write_text("---\nname: nodesc\n---\n\nBody.\n", encoding="utf-8")
    passed, failed, out = _check(tmp_path)
    assert (passed, failed) == (0, 1), out
    assert "agents/nodesc.md" in out
    assert "no description field" in out


def test_empty_root_fails(tmp_path: Path) -> None:
    _passed, failed, out = _check(tmp_path)
    assert failed == 1
    assert "No skill, command or agent description" in out
