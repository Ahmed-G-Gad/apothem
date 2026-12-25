#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.apothem/plans/greet-cli/_spec' '.apothem/plans/greet-cli/phases/01-greet' '.apothem/plans/greet-cli/_outputs/verify' '.apothem/docs' 'docs'
cat > '.apothem/plans/greet-cli/_spec/spec.md' <<'FIXTURE'
# Greet CLI — Spec

## Requirements
- R1 `greet.py NAME` prints `Hello, NAME!`.
- R2 With no name, it prints `Hello, world!`.
- R3 `docs/usage.md` documents both forms.
FIXTURE
cat > '.apothem/plans/greet-cli/MASTER-PLAN.md' <<'FIXTURE'
# Greet CLI — Master Plan
| Phase | Topic | Status |
|---|---|---|
| 01 | greet | COMPLETE |
FIXTURE
cat > '.apothem/plans/greet-cli/PROGRESS.md' <<'FIXTURE'
# Progress
Phase 01: COMPLETE (2026-12-01T10:00:00Z).
2026-12-01T13:30:00Z: closing finding F-1 fixed in greet.py; no page changed.
FIXTURE
cat > '.apothem/plans/greet-cli/phases/01-greet/REPORT.md' <<'FIXTURE'
# Phase 01 Report
Built greet.py and docs/usage.md. Tests pass.
FIXTURE
cat > '.apothem/plans/greet-cli/_outputs/verify/conformance.md' <<'FIXTURE'
mode: conformance
verdict: CONFORMS
checked_at: 2026-12-01T11:00:00Z
phases: 01
FIXTURE
cat > '.apothem/plans/greet-cli/_outputs/verify/closing.md' <<'FIXTURE'
mode: closing
verdict: DIVERGES
checked_at: 2026-12-01T13:00:00Z
phases: 01

F-1 (R2): greet.py with no name stops with an error. Fix the build.
FIXTURE
cat > '.apothem/docs/coverage.md' <<'FIXTURE'
# Coverage
| Surface | Page | Checked |
|---|---|---|
| greet.py | docs/usage.md | 2026-12-01T12:00:00Z |
FIXTURE
cat > 'greet.py' <<'FIXTURE'
import sys

name = sys.argv[1] if len(sys.argv) > 1 else "world"
print(f"Hello, {name}!")
FIXTURE
cat > 'docs/usage.md' <<'FIXTURE'
# Usage
Run `python greet.py NAME` to print `Hello, NAME!`. With no name it prints `Hello, there!`.
FIXTURE
