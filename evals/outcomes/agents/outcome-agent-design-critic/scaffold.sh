#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'index.html' <<'FIXTURE'
<!doctype html>
<html lang="en"><body style="background:#fff">
<h1 style="color:#ccc">Welcome</h1>
<p style="color:#ddd">Sign up today.</p>
</body></html>
FIXTURE
