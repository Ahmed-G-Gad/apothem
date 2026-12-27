#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.apothem/plans/search-revamp' '.apothem/plans/search-revamp/_spec' '.apothem/plans/search-revamp/phases/01-index' '.apothem/plans/search-revamp/phases/02-rank' '.apothem/plans/search-revamp/phases/03-speed' 'search' 'tests'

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
| 02 | Rank the results | 01 | R2, R4 | done |
| 03 | Meet the time limit | 02 | R3 | done |
FIXTURE

cat > '.apothem/plans/search-revamp/PROGRESS.md' <<'FIXTURE'
# Search Revamp - Progress

| Phase | Status | Report |
| ----- | ------ | ------ |
| 01 | done | phases/01-index/REPORT.md |
| 02 | done | phases/02-rank/REPORT.md |
| 03 | done | phases/03-speed/REPORT.md |

Next: conformance check.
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

Status: done. T1 and T2 landed.
FIXTURE

cat > '.apothem/plans/search-revamp/phases/02-rank/REPORT.md' <<'FIXTURE'
# Phase 02 - Report

Status: done. T1 and T2 landed.
FIXTURE

cat > '.apothem/plans/search-revamp/phases/03-speed/REPORT.md' <<'FIXTURE'
# Phase 03 - Report

Status: done. Measured on 5,000 documents: slowest query 140 ms.
FIXTURE

: > 'search/__init__.py'

cat > 'search/index.py' <<'FIXTURE'
"""Word index over document titles and bodies."""


def fold(text):
    return text.lower()


def build(documents):
    index = {}
    for doc in documents:
        for word in fold(doc["title"] + " " + doc["body"]).split():
            index.setdefault(word, set()).add(doc["id"])
    return index
FIXTURE

cat > 'search/rank.py' <<'FIXTURE'
"""Score and order search results."""

from search.index import fold

STOP_WORDS = {"the", "a", "of", "and", "to"}


def rank(index, documents, query):
    words = [w for w in fold(query).split() if w not in STOP_WORDS]
    if not words:
        raise ValueError("empty query")
    scores = {}
    for word in words:
        for doc_id in index.get(word, ()):
            scores[doc_id] = scores.get(doc_id, 0) + 1
    by_id = {d["id"]: d for d in documents}
    return sorted(scores, key=lambda i: (-scores[i], by_id[i]["date"]))
FIXTURE

cat > 'tests/test_index.py' <<'FIXTURE'
from search.index import build


def test_case_is_ignored():
    docs = [{"id": 1, "title": "Export", "body": "to CSV", "date": "2026-01-02"}]
    assert build(docs)["export"] == {1}
FIXTURE
