#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'chapters'
cat > 'chapters/03-methodology.tex' <<'FIXTURE'
\chapter{Methodology}
\label{ch:methodology}

We sample districts at random. First we list all districts. Then we draw one, check that it
has at least 5,000 residents, and keep it. We repeat until we have 40 districts.
FIXTURE
