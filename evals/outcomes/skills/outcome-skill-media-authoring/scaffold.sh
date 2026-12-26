#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'script.md' <<'FIXTURE'
# Changing the water filter

The recording follows this script word for word. One speaker: Nour.

| Line | Heard |
|---|---|
| 1 | Close the blue valve under the sink. |
| 2 | Do not open the tap until the light on the filter is green. |
| 3 | Turn the old filter to the left and lift it out. |
FIXTURE
cat > 'voice-times.csv' <<'FIXTURE'
line,start_s,end_s
1,0.40,2.90
2,3.95,7.80
3,8.90,12.10
FIXTURE
cat > 'auto.vtt' <<'FIXTURE'
WEBVTT

00:00.000 --> 00:03.000
Close the blue valve under the sink.

00:03.000 --> 00:07.000
Do open the tap until the light on the filter is green.

00:07.000 --> 00:11.000
Turn the old filter to the left and lift it out.
FIXTURE
