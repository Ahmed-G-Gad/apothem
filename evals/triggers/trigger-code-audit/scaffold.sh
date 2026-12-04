#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'src/inventory' 'tests'
cat > 'pyproject.toml' <<'FIXTURE'
[project]
name = "inventory"
version = "0.3.0"
requires-python = ">=3.10"

[tool.pytest.ini_options]
testpaths = ["tests"]
FIXTURE

cat > 'src/inventory/__init__.py' <<'FIXTURE'
"""Small stock-tracking service."""
FIXTURE

cat > 'src/inventory/config.py' <<'FIXTURE'
import json
from pathlib import Path

# Module-level mutable state that other modules reach into directly.
SETTINGS = {"currency": "USD", "tax_rate": 0.08, "low_stock": 5}


def load(path):
    data = json.loads(Path(path).read_text())
    SETTINGS.update(data)
    return SETTINGS
FIXTURE

cat > 'src/inventory/models.py' <<'FIXTURE'
from dataclasses import dataclass


@dataclass
class Item:
    sku: str
    name: str
    price: float
    quantity: int


def format_price(amount, currency):
    return f"{currency} {amount:,.2f}"
FIXTURE

cat > 'src/inventory/store.py' <<'FIXTURE'
from inventory import config
from inventory.models import Item


class Store:
    def __init__(self):
        self.items = {}

    def add(self, item: Item) -> None:
        self.items[item.sku] = item

    def remove(self, sku):
        del self.items[sku]

    def low_stock(self):
        # Reads the global settings dict instead of taking a threshold.
        return [i for i in self.items.values() if i.quantity < config.SETTINGS["low_stock"]]

    def total_value(self):
        total = 0.0
        for item in self.items.values():
            total += item.price * item.quantity
        return total * (1 + config.SETTINGS["tax_rate"])
FIXTURE

cat > 'src/inventory/reports.py' <<'FIXTURE'
from inventory import config
from inventory.store import Store


def _money(amount, currency):
    # Same logic as models.format_price, copied here.
    return f"{currency} {amount:,.2f}"


def summary(store: Store):
    # Reaches into Store internals instead of using its methods.
    lines = []
    for sku, item in store.items.items():
        lines.append(f"{sku}: {item.name} x{item.quantity}")
    total = 0.0
    for item in store.items.values():
        total += item.price * item.quantity
    total = total * (1 + config.SETTINGS["tax_rate"])
    lines.append("Total: " + _money(total, config.SETTINGS["currency"]))
    return "\n".join(lines)


def legacy_csv_export(store):
    # No callers anywhere since the JSON export replaced it.
    rows = ["sku,name,price,quantity"]
    for item in store.items.values():
        rows.append(f"{item.sku},{item.name},{item.price},{item.quantity}")
    return "\n".join(rows)
FIXTURE

cat > 'src/inventory/cli.py' <<'FIXTURE'
import sys

from inventory import config
from inventory.models import Item
from inventory.reports import summary
from inventory.store import Store


def main(argv=None):
    argv = argv or sys.argv[1:]
    if argv:
        config.load(argv[0])
    store = Store()
    store.add(Item("A1", "Bolt", 0.25, 400))
    store.add(Item("B2", "Bracket", 3.10, 2))
    # Mutates global config at runtime; affects every later caller.
    config.SETTINGS["low_stock"] = 3
    print(summary(store))
    return 0


def _unused_helper(x):
    return x * 2
FIXTURE

cat > 'tests/test_store.py' <<'FIXTURE'
from inventory.models import Item
from inventory.store import Store


def test_total_value_includes_tax():
    store = Store()
    store.add(Item("A1", "Bolt", 1.0, 10))
    assert round(store.total_value(), 2) == 10.8
FIXTURE
