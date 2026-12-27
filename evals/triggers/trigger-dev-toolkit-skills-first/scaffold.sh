#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'minutes' 'notes'

cat > 'minutes/2026-09.md' <<'FIXTURE'
# Minutes, September 2026

Present: Amal, Jon, Priya

## Decided

- The stand moves to hall B.
- Tickets stay at 12 euro.

## To do

| Who | What | By |
| --- | --- | --- |
| Jon | Book hall B | 2026-09-20 |
| Priya | Print the posters | 2026-09-25 |
FIXTURE

cat > 'minutes/2026-10.md' <<'FIXTURE'
# Minutes, October 2026

Present: Amal, Priya, Tom

## Decided

- The next fair is on 14 March.
- Volunteers get a meal voucher.

## To do

| Who | What | By |
| --- | --- | --- |
| Tom | Order the vouchers | 2026-10-18 |
FIXTURE

cat > 'minutes/2026-11.md' <<'FIXTURE'
# Minutes, November 2026

Present: Amal, Jon, Tom

## Decided

- The second stand is dropped.

## To do

| Who | What | By |
| --- | --- | --- |
| Amal | Tell the caterer | 2026-11-12 |
| Jon | Cancel the second stand | 2026-11-10 |
FIXTURE

cat > 'notes/2026-12-raw.txt' <<'FIXTURE'
amal jon priya here, tom late
hall B double booked?? jon calls them mon
agreed: open at 9 not 10
vouchers arrived - fine
priya poster draft by 15 dec
maybe a raffle, no decision
FIXTURE
