#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'app.py' <<'FIXTURE'
import subprocess


def ping(host):
    return subprocess.call("ping -c 1 " + host, shell=True)
FIXTURE
