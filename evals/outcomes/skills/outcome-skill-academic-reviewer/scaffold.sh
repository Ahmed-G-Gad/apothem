#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'paper.md' <<'FIXTURE'
# Sleep Tracking Improves Exam Scores

**Abstract.** We show that wearing a sleep tracker causes higher exam scores.

**Methods.** Forty volunteers who already owned a tracker were compared with forty
classmates who did not. Exam scores were taken from one course. We ran twelve outcomes
and report the one that reached p < 0.05.

**Results.** Tracker owners scored 6 points higher (p = 0.041).

**Conclusion.** Sleep trackers cause better exam results and should be given to all
students.
FIXTURE
