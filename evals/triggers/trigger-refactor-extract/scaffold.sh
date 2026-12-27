#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'src/net' 'tests'

: > 'src/net/__init__.py'

cat > 'src/net/http.py' <<'FIXTURE'
"""A small HTTP reader."""


def parse_header(line):
    """Split one header line into a lower-case name and its value."""
    if isinstance(line, bytes):
        line = line.decode("latin-1")
    name, sep, value = line.rstrip("\r\n").partition(":")
    if not sep:
        raise ValueError(f"not a header line: {line!r}")
    return name.strip().lower(), value.strip()


def read_headers(stream):
    headers = {}
    for line in stream:
        if line in (b"\r\n", b"\n", "\r\n", "\n"):
            break
        name, value = parse_header(line)
        headers[name] = f"{headers[name]}, {value}" if name in headers else value
    return headers
FIXTURE

cat > 'src/net/client.py' <<'FIXTURE'
from net.http import parse_header, read_headers


def content_length(lines):
    for line in lines:
        name, value = parse_header(line)
        if name == "content-length":
            return int(value)
    return None


def headers_of(stream):
    return read_headers(stream)
FIXTURE

cat > 'tests/test_http.py' <<'FIXTURE'
import pytest

from net.http import parse_header, read_headers


def test_name_is_lower_cased():
    assert parse_header("Content-Type: text/html\r\n") == ("content-type", "text/html")


def test_line_without_a_colon_is_refused():
    with pytest.raises(ValueError):
        parse_header("nonsense")


def test_repeated_headers_are_joined():
    assert read_headers(["Via: a\r\n", "Via: b\r\n", "\r\n"]) == {"via": "a, b"}
FIXTURE
