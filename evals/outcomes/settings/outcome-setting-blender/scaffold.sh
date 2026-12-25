#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'counter.py' <<'FIXTURE'
x = 0


def bump():
    global x
    x += 1
FIXTURE
