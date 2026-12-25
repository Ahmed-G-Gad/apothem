#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'memory'
cat > 'memory/MEMORY.md' <<'FIXTURE'
- Use pytest for tests.
- Tests use pytest.
- Deploy with make release.
FIXTURE
