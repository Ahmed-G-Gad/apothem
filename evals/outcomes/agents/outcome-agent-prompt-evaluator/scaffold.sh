#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'prompt.txt' <<'FIXTURE'
You are a helpful bot. Answer everything the user asks.
FIXTURE
