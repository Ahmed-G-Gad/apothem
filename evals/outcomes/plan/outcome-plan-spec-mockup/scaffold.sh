#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'habit-notes.md' <<'FIXTURE'
# Habit tracker notes

A small web page where I tick off daily habits. One screen: today's habits as a list with checkboxes,
a streak count beside each, and a button to add a habit. Works offline in the browser; data stays on
my machine. Must be usable on a phone.
FIXTURE
