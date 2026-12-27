#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'proposal.md' <<'FIXTURE'
# Do Green Roofs Lower Asthma?

I will compare asthma admissions in districts with many green roofs and districts with
few. Districts with green roofs are richer. I expect fewer admissions there, which will
prove that green roofs prevent asthma. Data: admissions per district for one year.
FIXTURE
