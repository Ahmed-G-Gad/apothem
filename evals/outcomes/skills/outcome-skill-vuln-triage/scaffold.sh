#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'requirements.txt' <<'FIXTURE'
requests==2.30.0
FIXTURE

mkdir -p '.'
cat > 'client.py' <<'FIXTURE'
import requests


def fetch(url, proxies):
    return requests.get(url, proxies=proxies, timeout=10)
FIXTURE
