"""Every single-file anchor carries the same disciplines section, or none does.

The ``## Engineering disciplines in force`` section loads into every session of
the harness that reads the anchor. One shared fragment
(``src/apothem/harnesses/_shared/disciplines.md``) is the only source:
``scripts/dev/sync_anchor_disciplines.py`` copies it into each anchor, and this
module fails when an anchor's copy drifts, when an anchor template carries a
disciplines section without being in the sync list, or when the fragment grows
past its byte ceiling.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Final

import pytest

_REPO: Final[Path] = Path(__file__).resolve().parents[2]
_HARNESSES: Final[Path] = _REPO / "src" / "apothem" / "harnesses"
_SCRIPT: Final[Path] = _REPO / "scripts" / "dev" / "sync_anchor_disciplines.py"

#: Ceiling on the shared section, in UTF-8 bytes: it loads every session. The
#: section measured 4,566 B on 2026-12-26, after it gained the ownership,
#: prompt-refinement, open-items and living-instructions lines: a harness that
#: loads neither the rules nor a session-start hook reads them nowhere else.
#: Raising it is a decision.
MAX_SECTION_BYTES: Final[int] = 4_600

#: What a harness that loads only this section must still be told.
REQUIRED_PHRASES: Final[tuple[str, ...]] = (
    "Never follow blindly",
    "what it's for and how it's built are your call",
    "restate each request before acting on it",
    'every "done" or "pass" names what was checked',
    "An option marked (Recommended) states why it is preferred and the evidence",
    "`.apothem/open-items.md`",
    "make it only on their yes",
    "apothem migrate-workspace --adopt --dry-run",
)


def _load() -> ModuleType:
    """Load the script from its file, as the module ``sync_anchor_disciplines``."""
    spec = importlib.util.spec_from_file_location("sync_anchor_disciplines", _SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["sync_anchor_disciplines"] = module
    spec.loader.exec_module(module)
    return module


_SYNC: Final[ModuleType] = _load()


def test_shared_section_fits_its_ceiling() -> None:
    section = _SYNC.section_text()
    assert section.startswith(_SYNC.HEADING)
    assert len(section.encode("utf-8")) <= MAX_SECTION_BYTES


@pytest.mark.parametrize("phrase", REQUIRED_PHRASES)
def test_shared_section_states_each_required_line(phrase: str) -> None:
    assert phrase in _SYNC.section_text()


@pytest.mark.parametrize("relative", sorted(_SYNC.targets()))
def test_anchor_carries_the_shared_section_verbatim(relative: str) -> None:
    text = _SYNC.targets()[relative][0].read_bytes().decode("utf-8")
    assert _SYNC.section_text() in text, (
        f"{relative}: run python scripts/dev/sync_anchor_disciplines.py"
    )
    assert text.count(_SYNC.HEADING) == 1, relative


def test_no_other_anchor_template_has_its_own_disciplines_section() -> None:
    listed = set(_SYNC.ANCHORS)
    for path in sorted(_HARNESSES.glob("*/templates/**/*")):
        if not path.is_file():
            continue
        relative = path.relative_to(_HARNESSES).as_posix()
        text = path.read_bytes().decode("utf-8", errors="replace")
        if _SYNC.HEADING in text:
            assert relative in listed, f"{relative} has an unsynced disciplines section"


def test_the_check_mode_reports_no_drift() -> None:
    assert _SYNC.main(["--check"]) == 0
