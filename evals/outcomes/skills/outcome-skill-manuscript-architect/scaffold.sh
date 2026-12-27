#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'sections'
cat > 'sections/03_results.tex' <<'FIXTURE'
\section{Results}
The new drug was very effective and improved outcomes significantly (p < 0.05). There were
some side effects. Overall the results are really promising and prove that the drug works.
FIXTURE
