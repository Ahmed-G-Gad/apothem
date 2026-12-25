#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'paper.md' <<'FIXTURE'
# Bloom filters

A Bloom filter answers set membership with no false negatives and a tunable false-positive rate, using k hash functions over an m-bit array.
FIXTURE
