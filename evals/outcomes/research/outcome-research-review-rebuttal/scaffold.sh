#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.apothem/plans/typed-python/_spec'
cat > '.apothem/plans/typed-python/_spec/research-spec.md' <<'FIXTURE'
# Research Spec
Question: does adopting type hints in a Python project change the rate of bug reports?
H1: projects reduce bug reports per 1,000 commits after adopting type hints. H0: no change.
Contribution type: empirical-finding. Acceptance: the drop holds on two independent project samples.
FIXTURE

mkdir -p 'paper'
cat > 'paper/main.md' <<'FIXTURE'
# Type Hints and Bug Reports in Open-Source Python

## Abstract
Across 40 projects, adopting type hints cut bug reports per 1,000 commits by a median of 0.7
(95% CI -1.4 to -0.1). We show that typing causes fewer bugs.

## Method
Interrupted time series on 40 projects; Wilcoxon signed-rank; Holm across two outcomes.

## Results
Median difference -0.7 (95% CI -1.4 to -0.1); Holm-adjusted p = 0.04.

## Limitations
Observational design; projects chose when to adopt.
FIXTURE

mkdir -p '.'
cat > 'reviews.md' <<'FIXTURE'
Decision: major revision. Editor: the causal wording and the single sample are the main issues.

Reviewer 1
R1.1 The abstract says typing "causes" fewer bugs; the design is observational.
R1.2 Results rest on one sample of 40 projects. Please replicate on an independent sample.
R1.3 Typo in the Method heading.

Reviewer 2
R2.1 Cite the closest prior mining study of annotation coverage.
R2.2 Report the effect for type-related bugs separately from all bugs.

Response rules: at most 2,000 words; anonymous; revised manuscript with changes tracked.
FIXTURE
