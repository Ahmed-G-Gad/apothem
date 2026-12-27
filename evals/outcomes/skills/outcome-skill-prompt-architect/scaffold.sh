#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'prompt.txt' <<'FIXTURE'
You are a refund assistant. Read the customer's message and approve a refund when they
deserve it. Customer message: {{message}}
FIXTURE
