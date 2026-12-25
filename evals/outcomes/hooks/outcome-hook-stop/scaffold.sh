#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'sum.py' <<'FIXTURE'
def add(a, b):
    tmp = a + b
    return tmp
FIXTURE
