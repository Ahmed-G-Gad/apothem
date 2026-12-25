#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'requirements.txt' <<'FIXTURE'
flask
requests>=2
click==8.1.7
FIXTURE
