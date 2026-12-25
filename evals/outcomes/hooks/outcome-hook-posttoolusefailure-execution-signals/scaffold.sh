#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'check.sh' <<'FIXTURE'
echo "stock count does not match" >&2
exit 7
FIXTURE
