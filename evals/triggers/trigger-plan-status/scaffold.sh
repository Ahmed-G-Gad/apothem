#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.apothem/plans/search-revamp' '.apothem/plans/search-revamp/_spec' '.apothem/plans/search-revamp/phases/01-index' '.apothem/plans/search-revamp/phases/02-rank' '.apothem/plans/search-revamp/phases/03-speed'

cat > '.apothem/plans/search-revamp/_spec/spec.md' <<'FIXTURE'
# Search Revamp - Specification

## Requirements
- R1: Search matches titles and bodies, ignoring case and accents.
- R2: Results are ranked by relevance, newest first on a tie.
- R3: A search returns within 200 ms on the 50,000-document sample.
- R4: A query of only stop words returns an empty list, not an error.

## Out of scope
- Search inside attachments.
FIXTURE

cat > '.apothem/plans/search-revamp/PREAMBLE.md' <<'FIXTURE'
# Search Revamp - Preamble

Replace the substring search with an indexed, ranked one. Owner: docs team.
FIXTURE

cat > '.apothem/plans/search-revamp/MASTER-PLAN.md' <<'FIXTURE'
# Search Revamp - Master Plan

| Phase | Title | Depends on | Covers | Status |
| ----- | ----- | ---------- | ------ | ------ |
| 01 | Index the documents | - | R1 | done |
| 02 | Rank the results | 01 | R2, R4 | in progress |
| 03 | Meet the time limit | 02 | R3 | not started |
FIXTURE

cat > '.apothem/plans/search-revamp/PROGRESS.md' <<'FIXTURE'
# Search Revamp - Progress

| Phase | Status | Report |
| ----- | ------ | ------ |
| 01 | done | phases/01-index/REPORT.md |
| 02 | in progress | - |
| 03 | not started | - |

Next: phase 02, task T2 (stop words).
FIXTURE

cat > '.apothem/plans/search-revamp/PLAN-NOTES.md' <<'FIXTURE'
# Search Revamp - Plan Notes

- D1: Keep the index in memory; rebuild it at start.
- D2: Fold accents with the standard library, no new dependency.
FIXTURE

cat > '.apothem/plans/search-revamp/phases/01-index/PHASE.md' <<'FIXTURE'
# Phase 01 - Index the documents

- T1: search/index.py builds a word index over title and body.
- T2: Case and accents are folded at build and at query time.

Acceptance: tests/test_index.py passes.
FIXTURE

cat > '.apothem/plans/search-revamp/phases/02-rank/PHASE.md' <<'FIXTURE'
# Phase 02 - Rank the results

- T1: search/rank.py scores matches and breaks ties by date, newest first.
- T2: A query of only stop words returns an empty list.

Acceptance: tests/test_rank.py passes.
FIXTURE

cat > '.apothem/plans/search-revamp/phases/03-speed/PHASE.md' <<'FIXTURE'
# Phase 03 - Meet the time limit

- T1: Measure 100 queries on the 50,000-document sample.
- T2: Bring the slowest under 200 ms.

Acceptance: the measurement is in REPORT.md.
FIXTURE

cat > '.apothem/plans/search-revamp/phases/01-index/REPORT.md' <<'FIXTURE'
# Phase 01 - Report

Status: done. T1 and T2 landed; tests/test_index.py passes (6 tests).
FIXTURE
