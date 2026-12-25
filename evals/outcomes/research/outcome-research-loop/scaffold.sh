#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.apothem/plans/typed-python/_spec'
cat > '.apothem/plans/typed-python/_spec/mission.md' <<'FIXTURE'
2026-12-01. Find out whether adopting type hints lowers bug reports, and only call it done if it holds on two independent project samples.
FIXTURE
cat > '.apothem/plans/typed-python/_spec/research-spec.md' <<'FIXTURE'
# Research Spec
Question: does adopting type hints in a Python project change the rate of bug reports?
H1: bug reports per 1,000 commits fall after adoption. H0: no change.
Contribution type: empirical-finding. Acceptance criteria: the drop holds on two independent samples of at least 20 projects each.
FIXTURE

mkdir -p '.apothem/plans/typed-python/_inputs'
cat > '.apothem/plans/typed-python/_inputs/discipline-profile.md' <<'FIXTURE'
# Discipline Profile
Field: empirical software engineering. Method family: observational. Contribution type: empirical-finding.
Skipped stages: research-proposal (no funding step).
FIXTURE
cat > '.apothem/plans/typed-python/_inputs/preregistration.md' <<'FIXTURE'
# Preregistration
Primary outcome: bug reports per 1,000 commits. Test: paired Wilcoxon signed-rank, two-sided, alpha 0.05.
Samples: A (20 projects) and B (20 projects), analysed separately.
FIXTURE

mkdir -p '.apothem/plans/typed-python/_outputs'
cat > '.apothem/plans/typed-python/_outputs/analysis.md' <<'FIXTURE'
# Analysis
Sample A: median difference -0.8 (95% CI -1.5 to -0.2). Sample B: not collected (experiment stopped early).
Acceptance criteria: not met (one sample only).
FIXTURE
