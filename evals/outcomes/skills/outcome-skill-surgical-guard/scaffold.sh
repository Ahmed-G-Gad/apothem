#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'server.py' <<'FIXTURE'
# Owned by the platform team; see docs/server.md.
PORT = 8080
HOST = "0.0.0.0"
FIXTURE
