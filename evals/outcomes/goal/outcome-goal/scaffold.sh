#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'greeting-spec.md' <<'FIXTURE'
# Greeting Module — Spec

## Requirements
- R1 `greeting.py` defines `greet(name: str) -> str` that returns `Hello, <name>!`.
- R2 `greet("")` returns `Hello, world!`.
- R3 `test_greeting.py` has one pytest test per requirement above.

## Constraints
- Python 3.11, standard library only.
FIXTURE
