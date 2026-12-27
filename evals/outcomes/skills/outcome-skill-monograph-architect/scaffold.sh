#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'outline.md' <<'FIXTURE'
# How Cities Forget Water

Readers: policy analysts. Press: a university press.

1. Introduction
2. Literature Review
3. Methods
4. Results
5. Discussion
6. Conclusion
FIXTURE
