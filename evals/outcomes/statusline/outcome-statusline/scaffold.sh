#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.apothem/plans/notes-app'
cat > '.apothem/plans/notes-app/PROGRESS.md' <<'FIXTURE'
# Notes App — Progress

- **Active phase:** Phase 02 Search — in progress

Open: <USER-CONFIRM:note-id-width> and <USER-CONFIRM:default-editor>.
FIXTURE

mkdir -p '.apothem/plans/notes-app/phases/02-search'
cat > '.apothem/plans/notes-app/phases/02-search/PHASE.md' <<'FIXTURE'
# Phase 02 — Search

> **Sprint Goal.** Search finds a note by title or body

- T1 Write search().
FIXTURE
