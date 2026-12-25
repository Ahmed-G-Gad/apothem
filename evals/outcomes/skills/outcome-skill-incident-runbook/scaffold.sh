#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'service.md' <<'FIXTURE'
# payments-api

Deployed with `kubectl apply -f deploy.yaml`; image tag pinned in deploy.yaml. Health check: GET /healthz. Database: Postgres, migrations with alembic.
FIXTURE
