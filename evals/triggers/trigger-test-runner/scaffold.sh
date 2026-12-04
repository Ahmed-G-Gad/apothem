#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'pyproject.toml' <<'FIXTURE'
[project]
name = "invoicer"
version = "0.3.0"
requires-python = ">=3.10"

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
FIXTURE

mkdir -p 'src/invoicer'
cat > 'src/invoicer/__init__.py' <<'FIXTURE'
"""Small invoicing helpers."""
FIXTURE

cat > 'src/invoicer/totals.py' <<'FIXTURE'
from decimal import Decimal


def line_total(quantity: int, unit_price: Decimal) -> Decimal:
    return quantity * unit_price


def apply_discount(amount: Decimal, percent: int) -> Decimal:
    # Bug: divides by 10 instead of 100.
    return amount - amount * percent / 10


def invoice_total(lines: list[tuple[int, Decimal]], tax_rate: Decimal) -> Decimal:
    subtotal = sum(line_total(q, p) for q, p in lines)
    return (subtotal * (1 + tax_rate)).quantize(Decimal("0.01"))
FIXTURE

cat > 'src/invoicer/storage.py' <<'FIXTURE'
import json
import os
from pathlib import Path


def data_dir() -> Path:
    return Path(os.environ["INVOICER_DATA_DIR"])


def save_invoice(invoice_id: str, payload: dict) -> Path:
    target = data_dir() / f"{invoice_id}.json"
    target.write_text(json.dumps(payload))
    return target
FIXTURE

mkdir -p 'tests'
cat > 'tests/conftest.py' <<'FIXTURE'
import json
from pathlib import Path

import pytest


@pytest.fixture
def sample_lines():
    raw = json.loads((Path(__file__).parent / "data" / "lines.json").read_text())
    return [(item["qty"], item["price"]) for item in raw]
FIXTURE

cat > 'tests/test_totals.py' <<'FIXTURE'
from decimal import Decimal

from invoicer.totals import apply_discount, invoice_total, line_total


def test_line_total():
    assert line_total(3, Decimal("2.50")) == Decimal("7.50")


def test_apply_discount_ten_percent():
    assert apply_discount(Decimal("200"), 10) == Decimal("180")


def test_invoice_total_with_tax(sample_lines):
    assert invoice_total(sample_lines, Decimal("0.2")) == Decimal("36.00")
FIXTURE

cat > 'tests/test_storage.py' <<'FIXTURE'
from invoicer.storage import save_invoice


def test_save_invoice_writes_json():
    path = save_invoice("INV-001", {"total": "12.00"})
    assert path.read_text() == '{"total": "12.00"}'
FIXTURE

cat > 'tests/test_export.py' <<'FIXTURE'
from invoicer.export import to_csv


def test_to_csv_header():
    assert to_csv([]).splitlines()[0] == "id,total"
FIXTURE
