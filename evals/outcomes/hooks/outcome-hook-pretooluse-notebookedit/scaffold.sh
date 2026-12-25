#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'analysis.ipynb' <<'FIXTURE'
{"cells": [{"cell_type": "code", "execution_count": null, "metadata": {}, "outputs": [], "source": ["print('hi')"]}], "metadata": {}, "nbformat": 4, "nbformat_minor": 5}
FIXTURE
