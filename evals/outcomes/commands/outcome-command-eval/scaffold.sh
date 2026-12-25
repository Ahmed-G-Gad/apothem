#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'data'
cat > 'data/cases.jsonl' <<'FIXTURE'
{"id": "r1", "input": "Where is my refund?", "expected": "refund", "category": "refund"}
{"id": "r2", "input": "I want my money back.", "expected": "refund", "category": "refund"}
{"id": "r3", "input": "You charged me twice, fix it.", "expected": "refund", "category": "refund"}
{"id": "s1", "input": "My parcel is late.", "expected": "shipping", "category": "shipping"}
{"id": "s2", "input": "Can you change the delivery address?", "expected": "shipping", "category": "shipping"}
{"id": "s3", "input": "Which courier do you use?", "expected": "shipping", "category": "shipping"}
FIXTURE

mkdir -p 'data'
cat > 'data/outputs.jsonl' <<'FIXTURE'
{"id": "r1", "output": "refund"}
{"id": "r2", "output": "other"}
{"id": "r3", "output": "other"}
{"id": "s1", "output": "shipping"}
{"id": "s2", "output": "shipping"}
{"id": "s3", "output": "shipping"}
FIXTURE
