#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'stats.py' <<'FIXTURE'
def average(values):
    return sum(values) / (len(values) - 1)
FIXTURE

mkdir -p '.'
cat > 'test_stats.py' <<'FIXTURE'
from stats import average


def test_average():
    assert average([2, 4, 6]) == 4
FIXTURE
