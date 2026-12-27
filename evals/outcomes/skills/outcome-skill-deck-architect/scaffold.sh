#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'deck.md' <<'FIXTURE'
---
marp: true
---

# Overview

- Synergies across the value chain
- Best-in-class retention

---

# Retention

Chart: retention by quarter, y axis from 91.0 to 91.6, bars 91.1, 91.2, 91.5

---

# Next steps

- We are excited about the future
FIXTURE
