"""Characterization coverage for plan-filename derivation.

``apothem.audit.plan_filename`` proposes the canonical ``<date>-<slug>/plan.md``
path for a loose plan file, and a dated suite folder for a file inside a suite. The interesting behavior is not any one of the three
functions but the precedence between them, so the ``proposed_filename`` tests
below exercise each step of the title fallback order and each date source rather than
the happy path alone.

These are characterization tests: they pin current behavior, including the
places where it is more forgiving than the signature suggests — a malformed
``created`` value is treated as absent, not as an error.
"""

from __future__ import annotations

from pathlib import Path

from apothem.audit.plan_filename import (
    h1_of,
    is_full_date,
    kebab_slug,
    plan_date,
    proposed_filename,
    proposed_suite_path,
    suite_folder_name,
)

# --- slug -------------------------------------------------------------------


def test_kebab_slug_lowercases_and_joins_on_hyphens() -> None:
    """Spaces and underscores collapse to single hyphens."""
    assert kebab_slug("Some  Plan_Title") == "some-plan-title"


def test_kebab_slug_drops_punctuation_and_trims_edges() -> None:
    """Non-word characters are removed, and leading/trailing hyphens go."""
    assert kebab_slug("  *Plan*: the (sequel)!  ") == "plan-the-sequel"


def test_kebab_slug_truncates_at_sixty_characters() -> None:
    """An overlong title is cut to keep filenames manageable."""
    assert len(kebab_slug("word " * 40)) <= 60


def test_kebab_slug_of_empty_text_is_empty() -> None:
    """Nothing in, nothing out — the caller decides the fallback."""
    assert kebab_slug("   ") == ""


# --- heading ----------------------------------------------------------------


def test_h1_of_reads_past_the_frontmatter() -> None:
    """The first heading is found in the body, not the frontmatter block."""
    assert h1_of("---\ntitle: T\n---\n# Real Heading\n") == "Real Heading"


def test_h1_of_returns_none_without_a_heading() -> None:
    """Body prose with no heading yields no title candidate."""
    assert h1_of("just prose\n") is None


# --- proposed filename ------------------------------------------------------


def test_proposed_filename_prefers_frontmatter_title_over_h1() -> None:
    """The declared title outranks the rendered heading.

    Frontmatter is an explicit authoring decision; the H1 is a rendering
    detail that may have drifted from it.
    """
    name = proposed_filename(
        Path("notes.md"),
        "2026-08-14T00:00:00",
        {"title": "Declared Title", "created": "2026-01-15"},
        "Rendered Heading",
    )

    assert name == "2026-01-15-declared-title/plan.md"


def test_proposed_filename_falls_back_to_h1_then_to_the_stem() -> None:
    """With no title the heading is used; with neither, the filename stem is."""
    from_h1 = proposed_filename(
        Path("notes.md"), "2026-08-14T00:00:00", {}, "Rendered Heading"
    )
    from_stem = proposed_filename(
        Path("Some_Notes.md"), "2026-08-14T00:00:00", {}, None
    )

    assert from_h1 == "2026-08-14-rendered-heading/plan.md"
    assert from_stem == "2026-08-14-some-notes/plan.md"


def test_proposed_filename_uses_mtime_when_created_is_absent_or_malformed() -> None:
    """A non-ISO created value is ignored in favour of the file's mtime date."""
    name = proposed_filename(
        Path("notes.md"), "2026-08-14T00:00:00", {"created": "last Tuesday"}, "Title"
    )

    assert name.startswith("2026-08-14-title/")


def test_proposed_filename_truncates_a_long_created_value_to_the_date() -> None:
    """A full timestamp in `created` contributes only its date component."""
    name = proposed_filename(
        Path("notes.md"),
        "2026-08-14T00:00:00",
        {"created": "2026-01-15T09:30:00Z"},
        "Title",
    )

    assert name == "2026-01-15-title/plan.md"


def test_proposed_filename_uses_the_fallback_date_when_no_date_is_known() -> None:
    """No created value and no mtime: the passed-in date leads, never a bare hyphen."""
    name = proposed_filename(Path("notes.md"), "", {}, "Title", "2026-12-20")

    assert name == "2026-12-20-title/plan.md"


def test_proposed_filename_defaults_the_fallback_to_a_full_date() -> None:
    """With no fallback given, the folder still opens with a full date (today's)."""
    name = proposed_filename(Path("notes.md"), "", {}, "Title")

    assert is_full_date(name.split("-title/", 1)[0])


# --- suite folders ----------------------------------------------------------


def test_plan_date_prefers_created_then_mtime() -> None:
    """The created date wins; an unreadable one falls back to the mtime date."""
    assert plan_date("2026-08-14T00:00:00", {"created": "2026-01-15"}) == "2026-01-15"
    assert plan_date("2026-08-14T00:00:00", {"created": "soon"}) == "2026-08-14"


def test_suite_folder_name_dates_an_undated_suite_with_its_earliest_file() -> None:
    """One folder name per suite, led by the earliest date of its files."""
    name = suite_folder_name("Auth_Refactor", ["2026-03-02", "2026-01-15"])

    assert name == "2026-01-15-auth-refactor"


def test_suite_folder_name_skips_a_file_with_no_date() -> None:
    """An empty date never wins ``min``; the earliest full date still leads."""
    name = suite_folder_name("auth", ["", "2026-03-02", "2026-01-15"], "2026-12-20")

    assert name == "2026-01-15-auth"


def test_suite_folder_name_uses_the_fallback_date_when_no_file_has_one() -> None:
    """A suite with no dated file takes the passed-in date, never ``-<slug>``."""
    assert suite_folder_name("auth", ["", ""], "2026-12-20") == "2026-12-20-auth"
    defaulted = suite_folder_name("auth", [""])
    assert is_full_date(defaulted.removesuffix("-auth"))


def test_suite_folder_name_keeps_a_suite_that_is_already_dated() -> None:
    """A suite folder already named by the convention is not renamed."""
    assert suite_folder_name("2025-12-01-auth", ["2026-01-15"]) == "2025-12-01-auth"


def test_proposed_suite_path_keeps_the_path_inside_the_suite() -> None:
    """The file keeps its place in the suite, with ``/`` separators."""
    path = proposed_suite_path("2026-01-15-auth", "phases\\01-setup\\PHASE.md")

    assert path == "2026-01-15-auth/phases/01-setup/PHASE.md"
