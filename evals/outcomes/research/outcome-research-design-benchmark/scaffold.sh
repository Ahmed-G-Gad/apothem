#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.apothem/plans/fast-sort/_spec'
cat > '.apothem/plans/fast-sort/_spec/mission.md' <<'FIXTURE'
2026-12-01. Show whether the adaptive merge rule sorts faster than the standard library sort, and keep that question.
FIXTURE
cat > '.apothem/plans/fast-sort/_spec/research-spec.md' <<'FIXTURE'
# Research Spec
Question: does the adaptive merge rule sort arrays faster than the standard library sort?
H1: median wall time is lower for the adaptive rule. H0: no difference.
Contribution type: method. Acceptance criteria: faster on most cases of a varied benchmark suite, with effect sizes.
FIXTURE

mkdir -p '.apothem/plans/fast-sort/_inputs'
cat > '.apothem/plans/fast-sort/_inputs/discipline-profile.md' <<'FIXTURE'
# Discipline Profile
Field: algorithm engineering. Method family: computational comparison. Contribution type: method.
Skipped stages: research-theory (no framework needed), research-proposal (no funding step).
FIXTURE
cat > '.apothem/plans/fast-sort/_inputs/synthesis.md' <<'FIXTURE'
# Synthesis
SOTA: adaptive merge sorts gain on presorted runs; on random data they match standard sorts.
Gap: no comparison covers short arrays, many duplicates and adversarial run patterns together.
FIXTURE
