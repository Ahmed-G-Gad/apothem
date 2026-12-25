#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'cases.jsonl' <<'FIXTURE'
{"text": "I love it", "label": "positive"}
{"text": "Terrible", "label": "negative"}
{"text": "Great value", "label": "positive"}
FIXTURE

mkdir -p '.'
cat > 'classify.py' <<'FIXTURE'
def classify(text):
    return "positive" if "o" in text else "negative"
FIXTURE
