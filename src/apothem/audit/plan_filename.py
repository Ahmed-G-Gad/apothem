"""Why this module exists — how a plan file earns its filename.

A plan file arrives with whatever name its author typed. The provenance
pipeline proposes a canonical place for it instead, following the folder
convention every plan under ``.apothem/plans/`` uses: one dated folder,
``<date>-<slug>/``, per plan.

- A loose plan file (one file that is a whole plan) becomes that folder
  holding the file as ``plan.md``. The slug comes from the strongest title
  the file offers.
- A file inside a suite folder keeps its place in the suite. The suite
  folder takes the dated name: the earliest date among its files, then the
  suite name as a slug. A suite folder already named with a leading date
  keeps its name, so every file of one suite lands in the same folder.
- A folder name always opens with a full date. When no file yields one
  (no ``created`` field and no modification time), the caller's fallback
  date leads instead: the suite's earliest known date, or today's date.

A few small decisions make that up, and the pipeline needs the answer
without needing the reasoning behind it.

The order in which titles are tried matters most. A declared frontmatter title
outranks the rendered H1, because frontmatter is an explicit authoring
decision while a heading is a rendering detail that may have drifted from
it. The filename stem is the last resort, because it is the very thing
being replaced.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Final

from apothem.audit.plan_frontmatter import strip_frontmatter

_H1_RE: Final[re.Pattern[str]] = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)
_ISO_DATE_RE: Final[re.Pattern[str]] = re.compile(r"\d{4}-\d{2}-\d{2}")
_DATED_FOLDER_RE: Final[re.Pattern[str]] = re.compile(r"^\d{4}-\d{2}-\d{2}-")


def kebab_slug(text: str) -> str:
    """Turn a title into a short name with hyphens, fit for a file name.

    Punctuation is dropped, and blanks and underscores become one hyphen. The
    caller decides what to do with an empty result.

    Args:
        text: The title.

    Returns:
        At most 60 characters, or ``""`` when nothing is left.

    Example:
        >>> kebab_slug("Ship v2: the_new CLI!")
        'ship-v2-the-new-cli'
    """
    text = text.lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text.strip("-")[:60]


def h1_of(content: str) -> str | None:
    """Return the first level-one heading in the body, if there is one.

    The frontmatter block is stripped first, so a ``title:`` field cannot
    be mistaken for a heading and a ``---`` fence cannot end up in the
    match.

    Args:
        content: The plan file's text.

    Returns:
        The heading's text, or None.

    Example:
        >>> h1_of("---\\ntitle: x\\n---\\n# Ship it\\n")
        'Ship it'
    """
    body = strip_frontmatter(content)
    match = _H1_RE.search(body)
    return match.group(1).strip() if match else None


def plan_date(mtime_iso: str, fm_fields: dict[str, str]) -> str:
    """Return the ``YYYY-MM-DD`` date a plan file was started.

    The date comes from the frontmatter ``created`` field when that field
    opens with an ISO calendar date, and from the file's modification time
    otherwise — a value the pattern cannot read is treated as absent rather
    than as an error. Only the date component survives, so a full timestamp
    contributes its first ten characters. With neither source the result is
    empty; :func:`is_full_date` tells the caller to use its fallback date.

    Args:
        mtime_iso: The file's modification time in ISO 8601 form, or ``""``.
        fm_fields: The fields :func:`parse_frontmatter` returned.

    Returns:
        The date, or ``""``. A malformed *mtime_iso* gives its first ten characters as
        they are.
    """
    iso10 = _ISO_DATE_RE.match(fm_fields.get("created", ""))
    return iso10.group(0) if iso10 else mtime_iso[:10]


def is_full_date(value: str) -> bool:
    """Return whether *value* is exactly a ``YYYY-MM-DD`` date."""
    return _ISO_DATE_RE.fullmatch(value) is not None


def _fallback(fallback_date: str | None) -> str:
    """Return *fallback_date*, or today's UTC date when none is given."""
    if fallback_date is not None:
        return fallback_date
    return datetime.now(timezone.utc).date().isoformat()


def suite_folder_name(
    suite: str, dates: list[str], fallback_date: str | None = None
) -> str:
    """Return the dated ``<date>-<slug>`` name for a suite folder.

    A name that already starts with a ``YYYY-MM-DD-`` date is kept. Otherwise
    the earliest full date leads, then the suite's name as a slug, or the name
    itself when it gives no slug.

    Args:
        suite: The suite folder's present name.
        dates: The start date of each file of the suite, from :func:`plan_date`.
        fallback_date: The date to use when *dates* holds no full one; None means today
            in UTC.

    Returns:
        The folder's name.

    Example:
        >>> suite_folder_name("New CLI", ["2026-03-02", "2026-01-09"])
        '2026-01-09-new-cli'
    """
    if _DATED_FOLDER_RE.match(suite):
        return suite
    slug = kebab_slug(suite) or suite
    known = [date for date in dates if is_full_date(date)]
    return f"{min(known) if known else _fallback(fallback_date)}-{slug}"


def proposed_suite_path(suite_folder: str, rel_in_suite: str) -> str:
    """Return the new path of a file that lives inside a suite.

    The file keeps its place within the suite.

    Args:
        suite_folder: The name :func:`suite_folder_name` gave the suite.
        rel_in_suite: The file's path within the suite; backslashes are accepted.

    Returns:
        The path under the plans root, with ``/`` as the separator.
    """
    inner = rel_in_suite.replace("\\", "/")
    return f"{suite_folder}/{inner}"


def proposed_filename(
    path: Path,
    mtime_iso: str,
    fm_fields: dict[str, str],
    h1: str | None,
    fallback_date: str | None = None,
) -> str:
    """Return the new ``<date>-<slug>/plan.md`` path of a plan that is one file.

    A file inside a suite folder takes :func:`proposed_suite_path` instead. The
    slug comes from the frontmatter title, then the first heading, then the
    file's name.

    Args:
        path: The plan file; only its name is used.
        mtime_iso: Its modification time in ISO 8601 form, or ``""``.
        fm_fields: The fields :func:`parse_frontmatter` returned.
        h1: What :func:`h1_of` returned.
        fallback_date: The date to use when the file gives no full one; None means today
            in UTC.

    Returns:
        The path under the plans root, with ``/`` as the separator on every system.
    """
    date = plan_date(mtime_iso, fm_fields)
    if not is_full_date(date):
        date = _fallback(fallback_date)
    if "title" in fm_fields:
        slug = kebab_slug(fm_fields["title"])
    elif h1:
        slug = kebab_slug(h1)
    else:
        slug = kebab_slug(path.stem)
    return f"{date}-{slug}/plan.md"
