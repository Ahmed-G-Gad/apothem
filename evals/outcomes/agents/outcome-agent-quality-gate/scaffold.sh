#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'calc.py' <<'FIXTURE'
def add(a, b):
    return a - b
FIXTURE

mkdir -p '.'
cat > 'test_calc.py' <<'FIXTURE'
from calc import add


def test_add():
    assert add(2, 3) == 5
FIXTURE
