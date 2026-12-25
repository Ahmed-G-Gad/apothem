#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'essay.md' <<'FIXTURE'
# Essay

Caching cuts latency [1]. Most caches use LRU [2].

## References

[1] Smith, J. (2020). Caching. ACM Queue 18(3).
FIXTURE
