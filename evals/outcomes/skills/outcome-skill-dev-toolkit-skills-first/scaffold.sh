#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p notes minutes

cat > 'notes/2026-01.txt' <<'FIXTURE'
jan 14. here: Mona, Lee, Sam. printer broken again, Lee calls the vendor by jan 20.
room booking moves to the shared calendar, everyone agreed. Sam writes the how-to, due jan 31
FIXTURE

cat > 'minutes/2026-01.md' <<'FIXTURE'
# Minutes, 14 January 2026

Present: Lee, Mona, Sam

## Decisions

- Room booking moves to the shared calendar.

## Actions

| Who | What | Due |
|---|---|---|
| Lee | Call the vendor about the printer | 2026-01-20 |
| Sam | Write the room-booking how-to | 2026-01-31 |
FIXTURE

cat > 'notes/2026-02.txt' <<'FIXTURE'
11 feb - Sam, Mona. Lee away. budget for chairs approved (400). Mona orders them before feb 18
Sam to update the how-to w/ photos, end of feb
FIXTURE

cat > 'minutes/2026-02.md' <<'FIXTURE'
# Minutes, 11 February 2026

Present: Mona, Sam

## Decisions

- The budget of 400 for chairs is approved.

## Actions

| Who | What | Due |
|---|---|---|
| Mona | Order the chairs | 2026-02-18 |
| Sam | Add photos to the how-to | 2026-02-28 |
FIXTURE

cat > 'notes/2026-03.txt' <<'FIXTURE'
march 11, Lee + Sam + Mona. open day is on 9 may, agreed. Lee books the hall by march 20
Mona drafts the invitation, needs it by 1 april
FIXTURE
