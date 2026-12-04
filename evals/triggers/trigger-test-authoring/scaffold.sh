#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'pyproject.toml' <<'FIXTURE'
[project]
name = "contacts"
version = "0.3.0"
requires-python = ">=3.10"

[project.optional-dependencies]
dev = ["pytest>=8"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
FIXTURE

mkdir -p 'src/util'
cat > 'src/util/__init__.py' <<'FIXTURE'
FIXTURE

cat > 'src/util/phone.py' <<'FIXTURE'
"""Phone number helpers."""

from __future__ import annotations

import re

_STRIP = re.compile(r"[\s\-().]")
MIN_DIGITS = 7
MAX_DIGITS = 15


class InvalidPhoneError(ValueError):
    """Raised when a value cannot be normalized to an E.164 number."""


def normalize_phone(raw: str, default_country_code: str = "1") -> str:
    """Return the number in E.164 form, e.g. "+15551234567".

    - Spaces, dashes, dots and parentheses are removed.
    - A leading "00" is treated as an international prefix ("+").
    - A number without "+" gets default_country_code prepended.
    - The result must have MIN_DIGITS..MAX_DIGITS digits after "+".
    """
    if not isinstance(raw, str):
        raise TypeError("raw must be a str")
    value = _STRIP.sub("", raw.strip())
    if not value:
        raise InvalidPhoneError("empty phone number")
    if value.startswith("00"):
        value = "+" + value[2:]
    if value.startswith("+"):
        digits = value[1:]
    else:
        if not default_country_code.isdigit():
            raise InvalidPhoneError("bad default country code")
        digits = default_country_code + value
    if not digits.isdigit():
        raise InvalidPhoneError(f"non-digit characters in {raw!r}")
    if not MIN_DIGITS <= len(digits) <= MAX_DIGITS:
        raise InvalidPhoneError(f"wrong length: {len(digits)} digits")
    return "+" + digits
FIXTURE

mkdir -p 'src/contacts'
cat > 'src/contacts/__init__.py' <<'FIXTURE'
FIXTURE

cat > 'src/contacts/importer.py' <<'FIXTURE'
"""Imports contact rows from CSV-like dicts."""

from util.phone import InvalidPhoneError, normalize_phone


def import_row(row: dict[str, str]) -> dict[str, str | None]:
    try:
        phone = normalize_phone(row.get("phone", ""))
    except InvalidPhoneError:
        phone = None
    return {"name": row.get("name", "").strip(), "phone": phone}
FIXTURE

mkdir -p 'tests'
cat > 'tests/__init__.py' <<'FIXTURE'
FIXTURE

cat > 'tests/test_importer.py' <<'FIXTURE'
from contacts.importer import import_row


def test_import_row_keeps_name():
    # Arrange
    row = {"name": " Ada ", "phone": "555 123 4567"}

    # Act
    result = import_row(row)

    # Assert
    assert result["name"] == "Ada"
FIXTURE
