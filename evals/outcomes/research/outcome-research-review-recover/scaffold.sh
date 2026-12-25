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
cat > 'decision.md' <<'FIXTURE'
Decision: reject after review.
Editor: both reviewers find the causal claim unsupported by an observational design with one sample.
Reviewer 1: the effect may reflect projects that were already maturing when they adopted typing.
Reviewer 2: well written; the contribution would be stronger with a second, independent sample.
Transfer offer: the publisher suggests its open-access sister journal; reviews would carry over.
FIXTURE
