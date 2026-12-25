"""Per-Write matcher root-resolution against the matched hook scope.

The anchor-scoped matchers must resolve write targets against the matched hook
scope, not only against the Apothem repo root (``ECOSYSTEM_ROOT``). A matcher
that resolved only against the repo root would SILENTLY pass anything outside
it — a defective write to a hook scope (``~/.claude/rules/x.md``) would never
be checked, and the sibling matchers would return a clean synthetic pass with
no indication the check did not run. These tests pin the scope-aware
resolution so that regression cannot recur.
"""

from __future__ import annotations

from pathlib import Path

from apothem.conformity import (
    copilot_instructions_presence_grep as copilot,
)
from apothem.conformity import (
    license_author_consistency_grep as lic,
)
from apothem.conformity import (
    multi_surface_coherence_grep as msc,
)

# --- the three sibling matchers: visible skip, not silent pass (30.2) -------


def test_multi_surface_emits_visible_skip_out_of_anchor() -> None:
    result = msc.check("", Path("/nonexistent-anchor-xyz/whatever.md"))
    assert result.passed is True
    assert result.note == "check skipped (scope not resolvable)"


def test_license_author_emits_visible_skip_out_of_anchor() -> None:
    result = lic.check("", Path("/nonexistent-anchor-xyz/LICENSE"))
    assert result.passed is True
    assert result.note == "check skipped (scope not resolvable)"


def test_copilot_emits_visible_skip_out_of_anchor() -> None:
    result = copilot.check("", Path("/nonexistent-anchor-xyz/whatever.md"))
    assert result.passed is True
    assert result.note == "check skipped (scope not resolvable)"


def test_copilot_in_anchor_non_target_is_silent_pass_no_note() -> None:
    # An in-repo file that is simply not the Copilot surface is legitimately
    # not-applicable — a clean pass with no skip note (not a scope failure).
    repo_file = Path(__file__).resolve().parents[2] / "pyproject.toml"
    result = copilot.check("", repo_file)
    assert result.passed is True
    assert result.note is None


def test_skip_note_surfaces_in_json() -> None:
    result = msc.check("", Path("/nonexistent-anchor-xyz/whatever.md"))
    assert '"note": "check skipped (scope not resolvable)"' in result.to_json()
