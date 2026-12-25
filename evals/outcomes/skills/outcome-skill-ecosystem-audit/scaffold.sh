#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'CLAUDE.md' <<'FIXTURE'
# Project

Follow rules/style.md and rules/missing-rule.md.
FIXTURE

mkdir -p 'rules'
cat > 'rules/style.md' <<'FIXTURE'
# Style

Use four-space indents.
FIXTURE
