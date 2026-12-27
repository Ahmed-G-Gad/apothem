#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'paper'

cat > 'paper/abstract.md' <<'FIXTURE'
# Cache-Aware Batching for Small Retrieval Models

Abstract. Small retrieval models spend much of their serving time re-encoding passages they have already seen. We group incoming queries by the passages they are likely to share and reuse the encodings inside a batch. On two public question sets the method lowers median latency by 38 percent at equal recall.
FIXTURE

cat > 'paper/contributions.md' <<'FIXTURE'
# Contributions

1. The first batching method for retrieval models that groups queries by shared passages.
2. A cost model that predicts when grouping pays for its own overhead.
3. An open benchmark of query streams with realistic repetition.
FIXTURE
