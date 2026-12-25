#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'requirements.txt' <<'FIXTURE'
requests==2.32.3
FIXTURE
