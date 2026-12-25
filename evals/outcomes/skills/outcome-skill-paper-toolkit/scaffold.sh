#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'draft.md' <<'FIXTURE'
# Fast Sort

Our method sorts 3x faster. We ran it once on our laptop.
FIXTURE
