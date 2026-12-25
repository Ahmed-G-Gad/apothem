#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'deliveries.csv' <<'FIXTURE'
stop,x_km,y_km,crates
depot,0,0,0
a,2,3,4
b,5,1,3
c,6,6,5
d,1,7,2
e,8,3,4
f,3,9,3
FIXTURE
cat > 'notes.md' <<'FIXTURE'
Two vans, each carries at most 11 crates. Both start and end at the depot.
Distances are straight-line kilometres between the coordinates in deliveries.csv.
Goal: deliver every stop's crates with the shortest total distance.
FIXTURE
