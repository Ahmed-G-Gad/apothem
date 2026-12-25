#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p '.'
cat > 'orders.py' <<'FIXTURE'
def place(order):
    if order["qty"] <= 0:
        raise ValueError("qty")
    if not order["sku"]:
        raise ValueError("sku")
    return {"status": "placed", **order}
FIXTURE

mkdir -p '.'
cat > 'test_orders.py' <<'FIXTURE'
import pytest
from orders import place


def test_place():
    assert place({"qty": 1, "sku": "A"})["status"] == "placed"


def test_bad_qty():
    with pytest.raises(ValueError):
        place({"qty": 0, "sku": "A"})
FIXTURE
