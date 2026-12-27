"""validate_ecosystem accepts each plan folder a plan command writes."""

from __future__ import annotations

import importlib.util
import io
import sys
from pathlib import Path
from types import ModuleType

import pytest

VALIDATOR = Path(__file__).resolve().parents[2] / "scripts/dev/validate_ecosystem.py"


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


def _check(root: Path) -> tuple[int, str]:
    stream = io.StringIO()
    reporter = VE.Reporter(stream=stream)
    VE.validate_self_application(root, reporter)
    return reporter.failed, stream.getvalue()


@pytest.mark.parametrize("home", [".apothem/plans", ".plans"])
@pytest.mark.parametrize(
    "file", ["_inputs/forge.md", "_spec/spec.md", "plan.md"], ids=lambda f: f[:6]
)
def test_each_documented_layout_passes(tmp_path: Path, home: str, file: str) -> None:
    path = tmp_path / home / "2026-01-01-topic" / file
    path.parent.mkdir(parents=True)
    path.write_text("x\n", encoding="utf-8")

    failed, output = _check(tmp_path)

    assert failed == 0, output


def test_a_folder_with_none_of_them_fails(tmp_path: Path) -> None:
    (tmp_path / ".apothem" / "plans" / "2026-01-01-topic" / "_prose").mkdir(
        parents=True
    )

    failed, output = _check(tmp_path)

    assert failed == 1
    assert "2026-01-01-topic" in output
