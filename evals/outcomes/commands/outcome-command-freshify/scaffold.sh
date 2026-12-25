#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'README.md' <<'FIXTURE'
# Tally

Tally counts things from the command line.

It used to be a web page. The legacy version kept its counts in a cookie, and the old behaviour was to
lose them.

## Use

Run `tally add apples 3`.
FIXTURE

mkdir -p 'docs'
cat > 'docs/install-v1.md' <<'FIXTURE'
# Install version 1

Version 1 is no longer available. This page is kept from before the rewrite.
FIXTURE

cat > '.gitignore' <<'FIXTURE'
__pycache__/
*.log
FIXTURE

cat > 'pyproject.toml' <<'FIXTURE'
[project]
name = "tally"
version = "2.0.0"
FIXTURE
