#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'flow.md' <<'FIXTURE'
# Order flow

1. The customer places an order.
2. The API validates it.
3. The payment service charges the card.
4. The warehouse ships it.
5. The customer gets an email.
FIXTURE
