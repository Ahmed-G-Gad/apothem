#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'pyproject.toml' <<'FIXTURE'
[project]
name = "tally"
version = "2.0.0"
dependencies = []
FIXTURE

cat > 'README.md' <<'FIXTURE'
# Tally

Tally counts things from the command line. Install it with `pipx install tally`, then run `tally add apples 3`.
FIXTURE

cat > 'CHANGELOG.md' <<'FIXTURE'
# Changelog

## [1.4.0] - 2026-02-01

### Added

- `tally add` takes a count.
FIXTURE

mkdir -p '.github/workflows'
cat > '.github/workflows/ci.yml' <<'FIXTURE'
name: ci
on: [push]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: example-org/setup-tally@main
      - run: python -m unittest
FIXTURE
