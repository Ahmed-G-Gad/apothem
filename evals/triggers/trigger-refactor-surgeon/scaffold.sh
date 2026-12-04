#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'pyproject.toml' <<'FIXTURE'
[project]
name = "shopbill"
version = "0.4.2"
requires-python = ">=3.10"

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
FIXTURE

mkdir -p 'src/billing'
cat > 'src/billing/__init__.py' <<'FIXTURE'
"""Billing package: invoices and line items."""
FIXTURE

cat > 'src/billing/invoice.py' <<'FIXTURE'
"""Invoice totals for the shop."""

from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal

TAX_RATES = {"standard": Decimal("0.20"), "reduced": Decimal("0.05"), "zero": Decimal("0")}
CENT = Decimal("0.01")


@dataclass
class LineItem:
    sku: str
    unit_price: Decimal
    quantity: int
    tax_class: str = "standard"


@dataclass
class Invoice:
    number: str
    items: list[LineItem] = field(default_factory=list)
    discount: Decimal = Decimal("0")

    def subtotal(self) -> Decimal:
        return sum((i.unit_price * i.quantity for i in self.items), Decimal("0"))

    def line_tax(self, item: LineItem) -> Decimal:
        rate = TAX_RATES.get(item.tax_class)
        if rate is None:
            raise ValueError(f"unknown tax class: {item.tax_class}")
        amount = item.unit_price * item.quantity * rate
        return amount.quantize(CENT, rounding=ROUND_HALF_UP)

    def total_tax(self) -> Decimal:
        tax = Decimal("0")
        for item in self.items:
            rate = TAX_RATES.get(item.tax_class)
            if rate is None:
                raise ValueError(f"unknown tax class: {item.tax_class}")
            amount = item.unit_price * item.quantity * rate
            tax += amount.quantize(CENT, rounding=ROUND_HALF_UP)
        return tax

    def total(self) -> Decimal:
        net = self.subtotal() - self.discount
        tax = Decimal("0")
        for item in self.items:
            rate = TAX_RATES.get(item.tax_class)
            if rate is None:
                raise ValueError(f"unknown tax class: {item.tax_class}")
            amount = item.unit_price * item.quantity * rate
            tax += amount.quantize(CENT, rounding=ROUND_HALF_UP)
        return (net + tax).quantize(CENT, rounding=ROUND_HALF_UP)


def credit_note_tax(items: list[LineItem]) -> Decimal:
    """Tax refunded on a credit note (negative amount)."""
    refund = Decimal("0")
    for item in items:
        rate = TAX_RATES.get(item.tax_class)
        if rate is None:
            raise ValueError(f"unknown tax class: {item.tax_class}")
        amount = item.unit_price * item.quantity * rate
        refund -= amount.quantize(CENT, rounding=ROUND_HALF_UP)
    return refund
FIXTURE

mkdir -p 'tests'
cat > 'tests/test_invoice.py' <<'FIXTURE'
from decimal import Decimal

import pytest

from billing.invoice import Invoice, LineItem, credit_note_tax


def make_invoice() -> Invoice:
    return Invoice(
        number="INV-1001",
        items=[
            LineItem("BOOK-1", Decimal("12.345"), 2, "reduced"),
            LineItem("LAMP-7", Decimal("39.99"), 1),
            LineItem("FOOD-3", Decimal("4.50"), 3, "zero"),
        ],
        discount=Decimal("5.00"),
    )


def test_line_tax_rounds_half_up():
    inv = make_invoice()
    assert inv.line_tax(inv.items[0]) == Decimal("1.23")


def test_total_tax():
    assert make_invoice().total_tax() == Decimal("9.23")


def test_total():
    assert make_invoice().total() == Decimal("82.41")


def test_credit_note_tax_is_negative():
    assert credit_note_tax(make_invoice().items) == Decimal("-9.23")


def test_unknown_tax_class_raises():
    inv = Invoice("INV-1002", [LineItem("X", Decimal("1"), 1, "luxury")])
    with pytest.raises(ValueError):
        inv.total()
FIXTURE
