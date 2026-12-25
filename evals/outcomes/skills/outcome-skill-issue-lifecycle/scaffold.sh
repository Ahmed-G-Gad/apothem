#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'slug.py' <<'FIXTURE'
import re


def slugify(title):
    return re.sub(r"[^a-z]+", "-", title.lower()).strip("-")
FIXTURE
