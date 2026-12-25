#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'question.md' <<'FIXTURE'
Question: did one port's customs ledgers under-record coastal trade after the 1840 tariff change?
Sources: the ledgers (1830-1850) and a separate series of cargo manifests held in the same archive.
No experiment is possible; this is a reading of documents.
FIXTURE

mkdir -p '.apothem/plans/port-ledgers/_inputs'
cat > '.apothem/plans/port-ledgers/_inputs/ideation.md' <<'FIXTURE'
# Ideation
Problem space: reliability of customs records around tariff changes. Chosen: ledger versus manifest counts after 1840.
FIXTURE
