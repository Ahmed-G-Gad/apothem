#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'pricing.py' <<'FIXTURE'
def discount(price, percent):
    if not 0 <= percent <= 100:
        raise ValueError("percent")
    return round(price * (1 - percent / 100), 2)
FIXTURE
