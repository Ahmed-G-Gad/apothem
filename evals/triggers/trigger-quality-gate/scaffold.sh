#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'src/invoicer' 'tests' '.github/workflows'

cat > 'pyproject.toml' <<'FIXTURE'
[project]
name = "invoicer"
version = "0.3.1"
description = "Small invoice totals and export helper."
requires-python = ">=3.10"
dependencies = []

[project.optional-dependencies]
dev = ["ruff", "mypy", "pytest", "bandit"]

[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[tool.setuptools.packages.find]
where = ["src"]

[tool.ruff]
line-length = 88
src = ["src", "tests"]

[tool.ruff.lint]
select = ["E", "F", "I", "B"]

[tool.mypy]
strict = true
files = ["src/invoicer"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]

[tool.bandit]
exclude_dirs = ["tests"]
FIXTURE

cat > '.github/workflows/ci.yml' <<'FIXTURE'
name: CI
on: [push, pull_request]
jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -e .[dev]
      - run: ruff check .
      - run: mypy
      - run: pytest -q
      - run: bandit -c pyproject.toml -r src
FIXTURE

cat > 'src/invoicer/__init__.py' <<'FIXTURE'
"""Invoice totals and export helper."""

from invoicer.totals import line_total, invoice_total

__all__ = ["line_total", "invoice_total"]
FIXTURE

cat > 'src/invoicer/totals.py' <<'FIXTURE'
"""Money arithmetic for invoice lines."""

import os
from decimal import Decimal, ROUND_HALF_UP


def line_total(quantity: int, unit_price: Decimal, discount_pct: int = 0) -> Decimal:
    gross = unit_price * quantity
    discount = gross * Decimal(discount_pct) / 100
    return (gross - discount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def invoice_total(lines: list[tuple[int, Decimal]], tax_rate: Decimal) -> Decimal:
    subtotal = sum(line_total(q, p) for q, p in lines)
    # Tax is applied to the subtotal, then rounded once.
    total: Decimal = subtotal + subtotal * tax_rate
    return total.quantize(Decimal("0.01"))


def format_amount(amount: Decimal) -> str:
    return "%.2f" % amount


def parse_amount(text: str) -> Decimal:
    cleaned = text.replace(",", "").strip()
    if not cleaned:
        return None
    return Decimal(cleaned)
FIXTURE

cat > 'src/invoicer/export.py' <<'FIXTURE'
"""Export invoices to PDF through an external converter."""

import subprocess
from pathlib import Path


def export_pdf(html_path: Path, out_name: str) -> Path:
    out = html_path.parent / out_name
    cmd = f"wkhtmltopdf {html_path} {out}"
    subprocess.run(cmd, shell=True, check=True)
    return out


def load_template(path: str):
    with open(path) as fh:
        return fh.read()
FIXTURE

cat > 'tests/test_totals.py' <<'FIXTURE'
from decimal import Decimal

from invoicer.totals import invoice_total, line_total, parse_amount


def test_line_total_without_discount() -> None:
    assert line_total(3, Decimal("2.50")) == Decimal("7.50")


def test_line_total_with_discount() -> None:
    assert line_total(4, Decimal("10.00"), discount_pct=25) == Decimal("30.00")


def test_invoice_total_applies_tax() -> None:
    lines = [(1, Decimal("10.00")), (2, Decimal("5.00"))]
    assert invoice_total(lines, Decimal("0.075")) == Decimal("21.50")


def test_parse_amount_with_thousands_separator() -> None:
    assert parse_amount("1,250.40") == Decimal("1250.40")


def test_parse_amount_empty_is_zero() -> None:
    assert parse_amount("   ") == Decimal("0")
FIXTURE

cat > 'README.md' <<'FIXTURE'
# invoicer

Invoice totals and PDF export helper.

Development checks (same as CI):

    pip install -e .[dev]
    ruff check .
    mypy
    pytest -q
    bandit -c pyproject.toml -r src
FIXTURE
