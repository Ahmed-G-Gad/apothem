#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'claims.md' <<'FIXTURE'
- Python was first released in 1995.
- Git was created by Linus Torvalds.
FIXTURE
