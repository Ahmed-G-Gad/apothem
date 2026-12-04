#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'eval'
cat > 'eval/prompt.md' <<'FIXTURE'
# Prompt under evaluation

System: You are a concise geography assistant.

User: What is the capital of France? Name your source if you have one.
FIXTURE

cat > 'eval/rubric.md' <<'FIXTURE'
# Rubric

| Criterion       | Pass threshold                                              |
|-----------------|-------------------------------------------------------------|
| accurate        | The answer names Paris as the capital of France.            |
| cites a source  | The answer names a specific, identifiable source.           |
| under 50 words  | The answer is fewer than 50 words long.                     |
FIXTURE

cat > 'eval/outputs.md' <<'FIXTURE'
# Model outputs

1) Paris is the capital of France.
2) Paris, per the CIA World Factbook.
3) It is Lyon.
FIXTURE
