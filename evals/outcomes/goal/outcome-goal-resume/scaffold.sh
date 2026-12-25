#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.apothem/goals/greeting'
cat > '.apothem/goals/greeting/spec.md' <<'FIXTURE'
# Greeting Module — Spec

## Requirements
- R1 `greeting.py` defines `greet(name: str) -> str` that returns `Hello, <name>!`.
- R2 `greet("")` returns `Hello, world!`.

## Constraints
- Python 3.11, standard library only.
FIXTURE
cat > '.apothem/goals/greeting/state.md' <<'FIXTURE'
# State
Source: .apothem/goals/greeting/spec.md
| Item | Status | Evidence | Next action |
|---|---|---|---|
| R1 | done | greeting.py:1 | none |
| R2 | open | | write the empty-name case |
| C1 | open | | |
FIXTURE
