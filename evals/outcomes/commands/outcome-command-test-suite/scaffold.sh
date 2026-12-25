#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'src'
cat > 'src/pricing.py' <<'FIXTURE'
def discounted(price: float, percent: float) -> float:
    """Return the price after the discount.

    A discount above 50 percent is treated as 50 percent.
    """
    return round(price * (1 - percent / 100), 2)
FIXTURE

mkdir -p 'tests'
cat > 'tests/test_pricing.py' <<'FIXTURE'
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pricing import discounted


class DiscountedTest(unittest.TestCase):
    def test_ten_percent(self) -> None:
        self.assertEqual(discounted(200, 10), 180)


if __name__ == "__main__":
    unittest.main()
FIXTURE

cat > 'README.md' <<'FIXTURE'
# Pricing

Run the tests with `python3 -m unittest discover -s tests`.
FIXTURE
