#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'src/shopsearch'
cat > 'pyproject.toml' <<'FIXTURE'
[project]
name = "shopsearch"
version = "0.4.0"
requires-python = ">=3.11"
dependencies = ["fastapi>=0.110", "psycopg[binary]>=3.1"]
FIXTURE

cat > 'src/shopsearch/search.py' <<'FIXTURE'
"""Current search: a single SQL LIKE query against the products table."""


def search_products(conn, text: str, limit: int = 20) -> list[dict]:
    rows = conn.execute(
        "SELECT id, title, price FROM products WHERE title ILIKE %s LIMIT %s",
        (f"%{text}%", limit),
    ).fetchall()
    return [{"id": r[0], "title": r[1], "price": r[2]} for r in rows]
FIXTURE

mkdir -p '.apothem/plans/search-revamp/_spec'
cat > '.apothem/plans/search-revamp/_spec/spec.md' <<'FIXTURE'
# Search Revamp -- Spec

## Goal
Replace the SQL LIKE product search with a dedicated search service: relevance ranking,
typo tolerance, facets, and near-real-time index updates when a product changes.

## Requirements
- R1 A search API `GET /v2/search?q=&facets=&page=` returns ranked results within 150 ms p95.
- R2 Typo tolerance: one edit per word of five or more letters still matches.
- R3 Facets for category, brand and price band, with counts.
- R4 A product change in Postgres appears in search results within 5 seconds.
- R5 A full reindex of 2 million products completes in under 30 minutes without downtime.
- R6 The old `/v1/search` endpoint keeps working until clients migrate.

## Constraints
- Python 3.11 services; Postgres stays the source of truth.
- Search engine choice is open (OpenSearch or Meilisearch); see PLAN-NOTES Q1.

## Out of scope
- Personalised ranking.
FIXTURE

cat > '.apothem/plans/search-revamp/PREAMBLE.md' <<'FIXTURE'
# Search Revamp -- Preamble
Mission: ship the search service described in _spec/spec.md. Seriousness: SHARED.
Phases: 01 indexer, 02 query API, 03 change feed, 04 v1 compatibility and cutover.
FIXTURE

cat > '.apothem/plans/search-revamp/MASTER-PLAN.md' <<'FIXTURE'
# Search Revamp -- Master Plan

| Phase | Topic | Depends on | Covers |
| --- | --- | --- | --- |
| 01 | indexer: document schema, bulk reindex with alias swap | -- | R2, R3, R5 |
| 02 | query API service `/v2/search` | 01 | R1, R2, R3 |
| 03 | change feed: Postgres outbox to index updater | 01 | R4 |
| 04 | v1 compatibility shim and cutover | 02 | R6 |

## Risks
- K1 Change feed lag under bulk price imports may break R4.
- K2 Index document schema shared by indexer, updater and query API can drift.
FIXTURE

cat > '.apothem/plans/search-revamp/PROGRESS.md' <<'FIXTURE'
# Search Revamp -- Progress

| Phase | Status | Report |
| --- | --- | --- |
| 01 indexer | pending | -- |
| 02 query API | pending | -- |
| 03 change feed | pending | -- |
| 04 cutover | pending | -- |

Next: architecture design, then phase 01.
FIXTURE

cat > '.apothem/plans/search-revamp/PLAN-NOTES.md' <<'FIXTURE'
# Search Revamp -- Plan Notes (decision ledger, append-only)

- D1 Postgres remains the source of truth; the index is rebuildable at any time.
- D2 Product changes are captured with a transactional outbox table, not triggers.
- D3 Reindex writes to a new versioned index and swaps an alias when complete.
- Q1 (open) Search engine: OpenSearch or Meilisearch.
- Q2 (open) Does the query API read the index directly or through a shared client library?

## Review Scorecards
| Dimension | Result | Note |
| --- | --- | --- |
| Fidelity | PASS | every R-line maps to a phase |
| Consistency | PASS | |
| Completeness | PASS | Q1 and Q2 deferred to design |
| Risk | PASS | K1, K2 recorded |
FIXTURE

mkdir -p '.apothem/plans/search-revamp/_inputs'
cat > '.apothem/plans/search-revamp/_inputs/handoff-manifest.yml' <<'FIXTURE'
suite: search-revamp
stage: plan-review
review_scorecards: PLAN-NOTES.md#review-scorecards
architecture_bearing: true
FIXTURE

mkdir -p '.apothem/plans/search-revamp/phases/01-indexer'
cat > '.apothem/plans/search-revamp/phases/01-indexer/PHASE.md' <<'FIXTURE'
# Phase 01 -- Indexer
Outputs: index document schema; src/shopsearch/indexer/ package; bulk reindex job with alias swap.
Acceptance: 2M-product reindex under 30 minutes on staging; no failed queries during swap.
FIXTURE

mkdir -p '.apothem/plans/search-revamp/phases/02-query-api'
cat > '.apothem/plans/search-revamp/phases/02-query-api/PHASE.md' <<'FIXTURE'
# Phase 02 -- Query API
Outputs: `/v2/search` FastAPI service; request/response contract; facet aggregation.
Acceptance: p95 under 150 ms at 200 requests per second on staging.
FIXTURE

mkdir -p '.apothem/plans/search-revamp/phases/03-change-feed'
cat > '.apothem/plans/search-revamp/phases/03-change-feed/PHASE.md' <<'FIXTURE'
# Phase 03 -- Change Feed
Outputs: outbox table migration; updater worker that batches outbox rows into index updates.
Acceptance: a product edit is searchable within 5 seconds; worker restarts lose no events.
FIXTURE

mkdir -p '.apothem/plans/search-revamp/phases/04-cutover'
cat > '.apothem/plans/search-revamp/phases/04-cutover/PHASE.md' <<'FIXTURE'
# Phase 04 -- v1 Compatibility and Cutover
Outputs: `/v1/search` shim mapping onto `/v2/search`; traffic switch plan.
FIXTURE
