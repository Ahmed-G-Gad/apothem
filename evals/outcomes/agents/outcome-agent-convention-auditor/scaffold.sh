#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'pkg'
cat > 'pkg/io_utils.py' <<'FIXTURE'
"""I/O helpers."""
FIXTURE

mkdir -p 'pkg'
cat > 'pkg/text_utils.py' <<'FIXTURE'
"""Text helpers."""
FIXTURE

mkdir -p 'pkg'
cat > 'pkg/MyHelpers.py' <<'FIXTURE'
"""Misc helpers."""
FIXTURE
