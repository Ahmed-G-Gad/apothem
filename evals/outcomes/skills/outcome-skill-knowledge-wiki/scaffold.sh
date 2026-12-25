#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'sources'
cat > 'sources/caching.md' <<'FIXTURE'
# Caching basics

A read-through cache loads a value on a miss and keeps it for a time to live.
FIXTURE
