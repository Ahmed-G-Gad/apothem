#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.apothem/plans/2026-11-03-spaced-practice/_inputs' '.apothem/plans/2026-11-03-spaced-practice/_outputs' 'data'

cat > '.apothem/plans/2026-11-03-spaced-practice/_inputs/preregistration.md' <<'FIXTURE'
# Preregistration (frozen 2026-11-03)

- H1: Spaced practice gives higher recall scores than massed practice after 30 days.
- H2: Spaced practice gives higher transfer scores than massed practice after 30 days.
- Design: between subjects, one condition per participant. Unit of analysis: participant.
- Test: Welch's t-test per outcome, two-sided, alpha 0.05, Holm correction over H1 and H2.
- Report: Hedges' g with a 95 percent confidence interval.
- Exclusion: participants who missed the 30-day session.
FIXTURE

cat > '.apothem/plans/2026-11-03-spaced-practice/_outputs/experiment-record.md' <<'FIXTURE'
# Experiment Record

Status: complete. 24 participants enrolled, 22 finished the 30-day session. Data: data/results.csv.
FIXTURE

cat > 'data/results.csv' <<'FIXTURE'
participant,condition,finished,recall,transfer
p01,spaced,yes,16,9
p02,massed,yes,15,9
p03,spaced,yes,15,11
p04,massed,yes,14,7
p05,spaced,yes,14,9
p06,massed,yes,13,9
p07,spaced,no,,
p08,massed,yes,12,7
p09,spaced,yes,17,9
p10,massed,yes,11,9
p11,spaced,yes,16,11
p12,massed,yes,15,7
p13,spaced,yes,15,9
p14,massed,yes,14,9
p15,spaced,yes,14,11
p16,massed,yes,13,7
p17,spaced,yes,18,9
p18,massed,no,,
p19,spaced,yes,17,11
p20,massed,yes,11,7
p21,spaced,yes,16,9
p22,massed,yes,15,9
p23,spaced,yes,15,11
p24,massed,yes,14,7
FIXTURE
