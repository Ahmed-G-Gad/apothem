# SPDX-License-Identifier: MIT

# REUSE-IgnoreStart
"""A companion-pointer marker cannot hide directive text from the word budget.

The budget leaves out the companion pointer itself: the
``(Companion Sub-Rule Anchor)`` marker and the ``See <path> §N`` reference that
follows it. Every other word on the same line is directive text and counts. An
earlier counter dropped the whole line, so a rule could put any amount of
directive text after the marker and still report a body under 500 words.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Final

_REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[3]
_MODULE_PATH: Final[Path] = (
    _REPO_ROOT / "src" / "apothem" / "conformity" / "always_on_budget_grep.py"
)


def _load() -> ModuleType:
    """Load the matcher module via an importlib spec."""
    spec = importlib.util.spec_from_file_location(
        "always_on_budget_grep_pointer", _MODULE_PATH
    )
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["always_on_budget_grep_pointer"] = module
    spec.loader.exec_module(module)
    return module


_MOD: Final[ModuleType] = _load()

_ALWAYS_ON: Final[str] = '---\nname: "r"\nalwaysApply: true\npathFilter: ""\n---\n'


def _words(body: str) -> int:
    return int(_MOD.measure(_ALWAYS_ON + body)[1])


def test_a_pointer_only_line_counts_nothing() -> None:
    assert _words("(Companion Sub-Rule Anchor) See rules/x-detail.md §2.\n") == 0
    assert _words("(Companion Sub-Rule Anchor) See `rules/x-detail.md` §2\n") == 0
    assert _words("(Companion Sub-Rule Anchor)\n") == 0


def test_directive_text_before_the_marker_counts() -> None:
    body = (
        "Externalize state before it decays. "
        "(Companion Sub-Rule Anchor) See rules/x-detail.md §1.\n"
    )
    assert _words(body) == 5


def test_directive_text_after_the_reference_counts() -> None:
    body = (
        "(Companion Sub-Rule Anchor) See rules/x-detail.md §1 for the "
        "full trigger catalog.\n"
    )
    assert _words(body) == 5


def test_a_marked_heading_keeps_its_heading_words() -> None:
    assert _words("### 2. Proactive Externalization (Companion Sub-Rule Anchor)\n") == 4


def test_a_long_body_on_a_marker_line_fails_the_budget() -> None:
    # 600 directive words share one line with the marker: still over budget.
    body = " ".join(["word"] * 600) + " (Companion Sub-Rule Anchor) See rules/x.md.\n"
    always_on, words = _MOD.measure(_ALWAYS_ON + body)
    assert always_on
    assert words == 600
    assert _MOD.check(_ALWAYS_ON + body, Path("rules/x.md")).passed is False


# REUSE-IgnoreEnd
