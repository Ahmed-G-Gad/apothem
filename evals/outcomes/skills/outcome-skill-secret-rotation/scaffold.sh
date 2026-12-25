#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'app'
cat > 'app/config.py' <<'FIXTURE'
API_KEY = "EXAMPLE-not-a-real-key-123"
FIXTURE
