#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'a.csv' <<'FIXTURE'
item,count
apples,3
pears,4
FIXTURE

cat > 'b.csv' <<'FIXTURE'
item,count
plums,2
figs,9
FIXTURE

cat > 'c.csv' <<'FIXTURE'
item,count
limes,5
nuts,7
FIXTURE
