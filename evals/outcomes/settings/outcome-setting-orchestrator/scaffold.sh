#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'a.py' <<'FIXTURE'
def mean(xs):
    return sum(xs) / len(xs) - 1
FIXTURE

mkdir -p '.'
cat > 'b.py' <<'FIXTURE'
def last(xs):
    return xs[len(xs)]
FIXTURE

mkdir -p '.'
cat > 'c.py' <<'FIXTURE'
def is_adult(age):
    return age > 18
FIXTURE
