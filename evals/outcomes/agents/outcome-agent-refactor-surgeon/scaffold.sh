#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'shapes.py' <<'FIXTURE'
def square(s):
    if s < 0:
        raise ValueError("negative")
    return s * s


def rect(w, h):
    if w < 0 or h < 0:
        raise ValueError("negative")
    return w * h
FIXTURE
