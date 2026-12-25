#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'notes.md' <<'FIXTURE'
# Cache notes

- Read-through cache in front of the catalog API.
- TTL 300 s; invalidated on product update events.
- Hit rate 92% in staging; p95 latency 40 ms to 6 ms.
FIXTURE
