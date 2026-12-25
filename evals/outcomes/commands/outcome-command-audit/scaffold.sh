#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'app'
cat > 'app/ops.py' <<'FIXTURE'
import subprocess


def ping(host: str) -> str:
    """Return the output of one ping to the host the web form sent."""
    return subprocess.run(
        f"ping -c 1 {host}", shell=True, capture_output=True, text=True
    ).stdout
FIXTURE

cat > 'README.md' <<'FIXTURE'
# Host Check

A web form that pings a host.

## Install

Run `./setup.sh`, then open http://localhost:8000.
FIXTURE
