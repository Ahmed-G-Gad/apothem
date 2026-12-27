#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'docs'

cat > 'docs/2023-call-centre-trial.md' <<'FIXTURE'
# Home Working in a Call Centre: A Nine-Month Trial

Hartwell Institute, 2023. Randomised, 249 volunteers in one firm.

Calls handled per minute rose 4 percent at home and minutes worked per shift rose 9 percent. Resignations halved. Promotion rates per unit of output fell for the home group. The authors warn that volunteers with a quiet room are not typical staff.
FIXTURE

cat > 'docs/2024-it-services-panel.md' <<'FIXTURE'
# Remote Work and Output in IT Services

Northbank Economics, 2024. Before-and-after records of 10,384 staff in one company.

Total hours rose about 30 percent after the move home while output stayed level, so output per hour fell by 8 to 19 percent. Time in meetings rose. Staff with children at home lost the most. There was no comparison group.
FIXTURE

cat > 'docs/2025-hybrid-experiment.md' <<'FIXTURE'
# Two Days at Home: A Six-Month Experiment

Hartwell Institute, 2025. Randomised by birthday, 1,612 graduates in one firm.

Two days a week at home changed neither performance grades nor promotions over two years. Resignations fell by a third, mostly among women, non-managers and long commuters. Managers first expected a loss of output and later reported none.
FIXTURE

cat > 'docs/2025-new-hires-survey.md' <<'FIXTURE'
# New Starters and Distance

Civic Labour Observatory, 2025. Survey of 4,120 workers in six countries.

Workers in their first year said they got less feedback when their team was remote. Experienced workers said they were more productive at home. Productivity was self-reported. The report gives no result for hybrid schedules on their own.
FIXTURE
