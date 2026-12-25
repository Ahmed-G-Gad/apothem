#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'stock.py' <<'FIXTURE'
def remove(stock: dict[str, int], item: str, count: int) -> int:
    """Take count items out of stock; the stock never goes below zero."""
    stock[item] = stock[item] - count
    return stock[item]
FIXTURE
