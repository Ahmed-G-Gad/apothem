#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'data.csv' <<'FIXTURE'
id,name
1,a
2,b
3,c
FIXTURE
