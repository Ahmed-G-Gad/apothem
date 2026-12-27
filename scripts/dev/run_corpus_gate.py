#!/usr/bin/env python3

"""Repo-root entry point for the per-Write conformity corpus runner.

Why this wrapper exists. The pre-commit hook ``conformity-corpus-perwrite`` runs
in an environment of its own, where the ``apothem`` package is not installed.
This script puts the checkout's ``src/`` folder first on ``sys.path`` and calls
``gate.main``, so the hook runs from a plain checkout as the engine does.

Every argument goes to ``gate.main`` unchanged: ``python
scripts/dev/run_corpus_gate.py --all-perwrite . --strict`` does the same as
``python -m apothem.conformity.gate --all-perwrite . --strict`` where Apothem
can be imported.
"""

from __future__ import annotations

import sys
from pathlib import Path

# The checkout's ``src/`` directory sits two parents above this file
# (scripts/dev/run_corpus_gate.py -> scripts/dev -> scripts -> repo root).
_REPO_ROOT = Path(__file__).resolve().parents[2]
_SRC = _REPO_ROOT / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

# The import sits after the sys.path bootstrap above on purpose: the package is
# importable only once src/ is on the path. pyproject.toml exempts this file from
# E402 (late import) and I001 (import sorting would move it above the bootstrap).
from apothem.conformity.gate import main

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
