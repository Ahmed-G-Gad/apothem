"""The install-plan regenerator writes the committed fixture, byte for byte."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_SCRIPT = _REPO_ROOT / "scripts" / "dev" / "regen-golden-plans.py"
_FIXTURE = _REPO_ROOT / "tests" / "fixtures" / "harness-golden-plans.json"


def test_a_regeneration_reproduces_the_committed_plans(tmp_path: Path) -> None:
    dest = tmp_path / "plans.json"
    done = subprocess.run(
        [sys.executable, str(_SCRIPT), "--dest", str(dest)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=300,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    assert dest.read_text(encoding="utf-8") == _FIXTURE.read_text(encoding="utf-8"), (
        "the install plans changed: run python scripts/dev/regen-golden-plans.py "
        "and review the diff"
    )
