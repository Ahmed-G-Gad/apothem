#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'method.md' <<'FIXTURE'
# Arctic Fox Optimizer

Foxes hunt under snow. Each fox remembers its best den and hears the pack leader.

    v = w * v + c1 * rand() * (best_den - x) + c2 * rand() * (leader - x)
    x = x + v

We tested on the sphere and Rastrigin functions in 10 dimensions, 5 runs, against the
standard genetic algorithm, and report the mean and the standard deviation.
FIXTURE
