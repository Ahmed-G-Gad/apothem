#!/usr/bin/env python

"""Regenerate the recorded install plan of every registered harness.

``tests/unit/test_harness_golden_contract.py`` compares each harness's install
plan (the mode, source and target of every propagation-manifest entry, in
order) with ``tests/fixtures/harness-golden-plans.json``. This script rebuilds
that file from the harness registry with the test's own normalization, so the
two cannot disagree on the format. It only reads the plan: nothing is
installed, and no home folder is written.

Workflow, after an intended change to the propagation manifest or the registry:

    python scripts/dev/regen-golden-plans.py
    git diff tests/fixtures/harness-golden-plans.json      # review every line
    python -m pytest tests/unit/test_harness_golden_contract.py -k "golden"

``--dest FILE`` writes to another file instead of the committed one.
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
GOLDEN_PLANS = REPO_ROOT / "tests" / "fixtures" / "harness-golden-plans.json"


def golden_plans() -> dict[str, list[dict[str, str]]]:
    """Return the normalized plan of each harness, in registry order.

    The user home and the install roots are placeholder folders that are never
    created, so the result does not depend on the machine.

    Returns:
        The install plan of each harness, keyed by its public ID.
    """
    for entry in (REPO_ROOT, REPO_ROOT / "src"):
        if str(entry) not in sys.path:
            sys.path.insert(0, str(entry))

    from apothem.lib import propagation
    from apothem.lib.harness_registry import HARNESS_REGISTRY
    from tests.unit.test_harness_golden_contract import _normalize_plan

    base = Path(tempfile.gettempdir()).resolve() / "apothem-golden-plans"
    saved = propagation.USER_HOME
    propagation.USER_HOME = base / "home"
    try:
        return {
            entry.public_id: _normalize_plan(
                entry,
                harness_root=base / "user-root",
                project_root=base / "project-root",
            )
            for entry in HARNESS_REGISTRY
        }
    finally:
        propagation.USER_HOME = saved


def main(argv: list[str] | None = None) -> int:
    """Write the plans to ``--dest``.

    Args:
        argv: The command-line arguments; ``None`` reads ``sys.argv``.

    Returns:
        0, the exit code of a finished run.
    """
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument(
        "--dest",
        type=Path,
        default=GOLDEN_PLANS,
        help="file to write (default: the committed fixture)",
    )
    dest: Path = parser.parse_args(argv).dest
    plans = golden_plans()
    text = json.dumps(plans, indent=2, ensure_ascii=False) + "\n"
    dest.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {len(plans)} install plans to {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
