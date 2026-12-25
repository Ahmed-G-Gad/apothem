#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'app.py' <<'FIXTURE'
def handler(items):
    return sorted(items)[0]
FIXTURE
