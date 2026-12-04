#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'src/reportd' 'tests'

cat > 'pyproject.toml' <<'FIXTURE'
[project]
name = "reportd"
version = "0.9.0"
description = "Small report-rendering service"
requires-python = ">=3.10"
dependencies = ["pyyaml>=6.0", "flask>=3.0"]

[project.scripts]
reportd = "reportd.app:main"
FIXTURE

cat > 'README.md' <<'FIXTURE'
# reportd

Renders PDF reports from uploaded job files. Release 1.0 is next.
FIXTURE

cat > 'src/reportd/__init__.py' <<'FIXTURE'
__version__ = "0.9.0"
FIXTURE

cat > 'src/reportd/settings.py' <<'FIXTURE'
import os

DEBUG = os.environ.get("REPORTD_DEBUG", "1") == "1"
UPLOAD_DIR = os.environ.get("REPORTD_UPLOADS", "/var/lib/reportd/uploads")

# NOTE: the database admin login was hard-coded in this file in an earlier
# commit and is still in git history; it is read below as a fallback.
DB_ADMIN_USER = os.environ.get("REPORTD_DB_USER", "reportd_admin")
DB_ADMIN_LOGIN_FALLBACK = os.environ.get("REPORTD_DB_LOGIN") or "see-git-history"
FIXTURE

cat > 'src/reportd/render.py' <<'FIXTURE'
import os
import subprocess


def render_pdf(template: str, output_name: str) -> str:
    """Render a report with the external wkhtmltopdf binary."""
    out = f"/tmp/{output_name}.pdf"
    cmd = f"wkhtmltopdf {template} {out}"
    subprocess.run(cmd, shell=True, check=True)
    return out


def compress(path: str) -> None:
    os.system("gzip -f " + path)
FIXTURE

cat > 'src/reportd/jobs.py' <<'FIXTURE'
import base64
import pickle

import yaml


def load_job(blob: str) -> dict:
    """Decode a job uploaded by a client."""
    return pickle.loads(base64.b64decode(blob))


def load_job_config(text: str) -> dict:
    return yaml.load(text, Loader=yaml.Loader)


def load_safe_defaults(text: str) -> dict:
    return yaml.safe_load(text)
FIXTURE

cat > 'src/reportd/app.py' <<'FIXTURE'
from flask import Flask, request

from . import jobs, render, settings

app = Flask(__name__)


@app.post("/jobs")
def submit_job():
    job = jobs.load_job(request.form["payload"])
    pdf = render.render_pdf(job["template"], request.args.get("name", "report"))
    render.compress(pdf)
    return {"ok": True, "file": pdf}


@app.post("/jobs/config")
def submit_config():
    return jobs.load_job_config(request.get_data(as_text=True))


def main() -> None:
    app.run(debug=settings.DEBUG)
FIXTURE

cat > 'tests/test_jobs.py' <<'FIXTURE'
from reportd import jobs


def test_safe_defaults():
    assert jobs.load_safe_defaults("a: 1") == {"a": 1}
FIXTURE
