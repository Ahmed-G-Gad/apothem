#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'guide.md' <<'FIXTURE'
# Guide

Pick a colour for the theme.
FIXTURE
