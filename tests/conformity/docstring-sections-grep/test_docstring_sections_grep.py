"""Tests for the docstring-section report (docstring-sections-grep)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from apothem.conformity import docstring_sections_grep as grep

_GOOD = '''"""A module."""


def add(a: int, b: int) -> int:
    """Add two numbers.

    Args:
        a: First.
        b: Second.

    Returns:
        The sum.

    Raises:
        ValueError: Never, in fact.
    """
    if a is None:
        raise ValueError("a")
    return a + b


class Box:
    """A box."""

    @property
    def size(self) -> int:
        """The size."""
        return 1

    def put(self, item: str) -> None:
        """Put *item* in the box."""
        self.item = item
'''


def _kinds(source: str) -> list[str]:
    return [finding.kind for finding in grep.check_source(source, "m.py")[1]]


def test_a_complete_block_passes() -> None:
    units, findings = grep.check_source(_GOOD, "m.py")

    assert findings == []
    assert units == 5


@pytest.mark.parametrize(
    ("source", "kind"),
    [
        ("def f():\n    pass\n", "missing-docstring"),
        ('"""M."""\ndef f(x):\n    pass\n', "missing-docstring"),
        (
            '"""M."""\ndef f(value):\n    """Do it."""\n    print(1)\n    print(2)\n',
            "missing-args",
        ),
        (
            '"""M."""\ndef f() -> int:\n    """Do it."""\n    x = 1\n    return x\n',
            "missing-returns",
        ),
        (
            '"""M."""\ndef f():\n    """Do it."""\n    x = 1\n    raise ValueError(x)\n',
            "missing-raises",
        ),
        ('"""M."""\nclass C:\n    pass\n', "missing-docstring"),
    ],
)
def test_each_missing_part_is_reported(source: str, kind: str) -> None:
    assert kind in _kinds(source)


def test_private_units_and_nested_raises_are_ignored() -> None:
    source = (
        '"""M."""\n'
        "def _hidden(x):\n    raise ValueError(x)\n\n"
        "def outer() -> None:\n"
        '    """Outer."""\n'
        "    def inner():\n        raise ValueError\n"
        "    inner()\n    inner()\n"
    )

    assert _kinds(source) == []


def test_a_one_line_return_needs_only_a_summary() -> None:
    source = (
        '"""M."""\ndef name(x: int) -> str:\n    """Name of x."""\n    return str(x)\n'
    )

    assert _kinds(source) == []


@pytest.mark.parametrize(
    "unit",
    [
        # An overload stub: the implementation carries the block.
        "@typing.overload\ndef f(x: int) -> int: ...\n",
        "@overload\ndef f(x: int) -> int: ...\n",
        # An error raised and caught in the same function never leaves it.
        "def f():\n    'Do it.'\n    try:\n        raise ValueError\n"
        "    except (KeyError, ValueError):\n        pass\n",
        "def f():\n    'Do it.'\n    try:\n        raise UnicodeError('x')\n"
        "    except ValueError:\n        pass\n",
        "def f():\n    'Do it.'\n    try:\n        raise lib.Error('x')\n"
        "    except Exception:\n        pass\n",
        # No value comes back.
        "def f() -> typing.NoReturn:\n    'Do it.'\n    g()\n    h()\n",
        # The docstring is the help text, and the options carry their own.
        "@main.command(name='x')\ndef f(quiet):\n    'Do it.'\n    g()\n    h()\n",
        # The text may follow the heading on its line.
        "def f(n) -> int:\n    '''Do it.\n\n    Args: n: a number.\n"
        "    Returns: the number.\n    Raises: ValueError: when odd.\n    '''\n"
        "    if n % 2:\n        raise ValueError\n    return n\n",
    ],
)
def test_a_unit_that_needs_no_section_is_not_reported(unit: str) -> None:
    assert _kinds(f'"""M."""\n{unit}') == []


@pytest.mark.parametrize(
    "body",
    [
        # Caught by nothing here, raised again, or raised outside the try body.
        "    try:\n        raise ValueError\n    except KeyError:\n        pass\n",
        "    try:\n        g()\n    except ValueError:\n        raise\n",
        "    try:\n        g()\n    except ValueError:\n        pass\n"
        "    else:\n        raise ValueError\n",
        "    try:\n        raise SystemExit\n    except Exception:\n        pass\n",
    ],
)
def test_an_error_that_leaves_the_function_is_reported(body: str) -> None:
    source = f'"""M."""\ndef f():\n    """Do it."""\n{body}'
    assert _kinds(source) == ["missing-raises"]


def test_a_sentence_that_starts_with_returns_is_not_a_section() -> None:
    source = (
        '"""M."""\ndef f() -> int:\n    """Do it.\n\n    Returns the number.\n'
        '    """\n    x = 1\n    return x\n'
    )
    assert _kinds(source) == ["missing-returns"]


def test_unparseable_source_is_skipped() -> None:
    assert grep.check_source("def (:\n", "m.py") == (0, [])


def test_sweep_skips_private_modules_and_reports_advisory(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    package = tmp_path / "src" / "pkg"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text('"""Pkg."""\n', encoding="utf-8")
    (package / "_private.py").write_text("def f(x):\n    pass\n", encoding="utf-8")
    (package / "public.py").write_text("def f(x):\n    pass\n", encoding="utf-8")

    result = grep.check(tmp_path)
    code = grep._main(["docstring-sections-grep", str(tmp_path)])

    assert result.files_inspected == 2
    assert {f.path for f in result.findings} == {"src/pkg/public.py"}
    payload = json.loads(capsys.readouterr().out)
    assert code == 0
    assert payload["advisory"] is True
    assert payload["finding_count"] == 2
