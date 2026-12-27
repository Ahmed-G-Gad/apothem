"""Fail when an anchored docs link does not land on a heading id of the page it opens.

Why this check exists. A link such as ``/docs/install#choose-a-channel`` only
scrolls when the page it opens has a heading whose id is ``choose-a-channel``.
When no heading has that id the browser opens the page at the top, with no
error. Translated pages make this likely: Fumadocs makes each page's ids from
that page's own text, so a translated page's ids are translated, and such an id
matches nothing on a page the site serves in English. ``link_check`` does not
see it, because it drops the fragment before it resolves a link.

The site sends a body link on a translated page to the translated copy of its
target and maps the fragment by heading position
(``site/components/localized-link.tsx``). So a cross-page fragment in a
translated page's source is the ENGLISH id, and its same-page fragments are the
translated page's own ids.

Checks, over every page under ``site/content/docs``:

- ``#id`` on its own: an id on the page itself;
- ``/docs/<page>#id`` on an English page: an id on the English ``<page>``;
- ``/docs/<page>#id`` on a translated page: an id on the English ``<page>``
  (the site maps it to the heading at the same position on the language's own
  copy when both pages have the same headings);
- ``/<locale>/docs/<page>#id``: an id on the page that route serves;
- a translated page that records the current English text (its ``sourceHash``
  matches) has the English page's heading structure, because the mapping
  compares the two;
- no explicit JSX or HTML element, ``<a>`` or ``<Card>`` alike, carries an
  in-site docs href, because MDX passes only markdown links to the
  localization;
- ``/<locale>/docs/<page>`` is written by hand only for a page that language
  translated, because the route of a page it has not translated is an English
  duplicate that the sitemap and hreflang leave out;
- every heading is one the check can place: a setext heading or an empty one
  would shift the positions the mapping relies on.

An id is a markdown heading's github-slugger id (``github_slugger.py``), a
heading's ``[#id]`` marker, or an ``id`` attribute in the page's HTML or JSX.
ATX headings (``## Title``, also inside list items and block quotes) are read.
The check reads page sources and not the built site, so a heading whose text it
cannot flatten exactly as the site does should set its id with ``[#id]``.

Reported but not failed: a translated page that records older English text and
whose heading structure differs. Its inbound anchored links open the English
page until the translation is refreshed.

``check_built_docs_links.py`` repeats the link checks on the built site, where
the localization has actually happened.

Exit codes: ``0`` when clean, ``1`` on any finding, ``2`` when the docs tree or
the routed-locale list cannot be read.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import re
import sys
from collections import Counter
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import NamedTuple
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))

from github_slugger import Slugger

REPO_ROOT = Path(__file__).resolve().parents[2]
DOCS_ROOT = REPO_ROOT / "site" / "content" / "docs"
I18N_TS = REPO_ROOT / "site" / "lib" / "i18n.ts"
DEFAULT_LOCALE = "en"

_ROUTED_LOCALES = re.compile(
    r"export const ROUTED_LOCALES\b[^=]*=\s*\[(?P<list>[^\]]*)\]"
)
_FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
_SOURCE_HASH = re.compile(r"^sourceHash: \"?(?P<hash>[0-9a-f]+)\"?\s*$", re.MULTILINE)
_COMMENT = re.compile(r"\{/\*.*?\*/\}", re.DOTALL)
_FENCE = re.compile(r"^[ \t]*(`{3,}(?=[^`]*$)|~{3,})")
_ATX = re.compile(
    r"^[ \t]*(?:(?:>|[-*+]|\d{1,9}[.)])[ \t]+)*(#{1,6})(?:[ \t]+(.*?))?(?:[ \t]+#+)?[ \t]*$"
)
_SETEXT_UNDERLINE = re.compile(r"^[ \t]{0,3}(?:=+|-+)[ \t]*$")
# A line that can only be paragraph text: a setext underline under anything else
# (a heading, a list item, a table row, markup) is a thematic break.
_PARAGRAPH_LINE = re.compile(r"^[ \t]*(?![#>|<{*+\-]|\d{1,9}[.)][ \t])\S")
_CUSTOM_ID = re.compile(r"\s*\[#(?P<id>[\s\S]+?)]\s*$")
_CODE_SPAN = re.compile(r"(`+)(?!`).+?(?<!`)\1(?!`)", re.DOTALL)
_TABLE_ROW = re.compile(r"^[ \t]*\|")
_CELL_SEPARATOR = re.compile(r"(?<!\\)\|")
_INLINE_LINK = re.compile(
    r"(?<![!\\])\[(?:[^\[\]\\]|\\.|\[(?:[^\[\]\\]|\\.)*\])*\]"
    r"\(\s*(?P<dest><[^<>\n]*>|(?:[^()\s\\]|\\.|\((?:[^()\s\\]|\\.)*\))*)"
    r"(?:\s+(?:\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'|\((?:[^()\\]|\\.)*\)))?\s*\)"
)
_DEFINITION = re.compile(
    r"^[ \t]{0,3}\[(?!\^)[^\]\n]+\]:[ \t]*(?P<dest><[^<>\n]*>|\S+)", re.MULTILINE
)
# An href attribute of explicit JSX or HTML, as a string or a string expression.
_HREF = re.compile(
    r"""<(?P<tag>[A-Za-z][\w.]*)\b[^<>]*?(?<![\w:-])href\s*=\s*"""
    r"""(?:"(?P<dq>[^"]*)"|'(?P<sq>[^']*)'|\{\s*(?:"(?P<edq>[^"]*)"|'(?P<esq>[^']*)'|`(?P<ebt>[^`$]*)`)\s*\})"""
)
_TAG_ID = re.compile(
    r"""<[A-Za-z][^<>]*?\sid\s*=\s*(?:"(?P<dq>[^"]+)"|'(?P<sq>[^']+)')"""
)
_ANCHOR_NAME = re.compile(
    r"""<a\s[^<>]*?\bname\s*=\s*(?:"(?P<dq>[^"]+)"|'(?P<sq>[^']+)')"""
)

# Inline markdown inside a heading, flattened the way Fumadocs' ``flattenNode``
# does: text and code spans keep their characters, everything else keeps only
# its children.
_HEADING_CODE_SPAN = re.compile(r"(`+)(.+?)(?<!`)\1(?!`)")
_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_LINK = re.compile(r"\[((?:[^\[\]]|\[[^\]]*\])*)\]\((?:[^()]|\([^)]*\))*\)")
_JSX_TAG = re.compile(r"</?[A-Za-z][\w.:-]*(?:\s+[^<>]*?)?/?>")
_ESCAPE = re.compile(r"\\([!-/:-@\[-`{-~])")
_STAR_EMPHASIS = re.compile(r"(\*{1,3})(?=\S)(.+?)(?<=\S)\1")
_UNDERSCORE_EMPHASIS = re.compile(r"(?<![\w])(_{1,3})(?=\S)(.+?)(?<=\S)\1(?![\w])")
_STRIKETHROUGH = re.compile(r"(~~)(?=\S)(.+?)(?<=\S)\1")
_PLACEHOLDER = re.compile("\x00(\\d+)\x00")

# ``site/lib/translation-source.mjs``: the text a ``sourceHash`` covers leaves
# these generated blocks out.
_GENERATED_REGIONS = (
    (
        "{/* apothem:generated-reference:start */}",
        "{/* apothem:generated-reference:end */}",
    ),
    ("{/* apothem:changelog:start */}", "{/* apothem:changelog:end */}"),
)
# What JavaScript's ``trim`` strips, which Python's ``strip`` does not match.
_JS_WHITESPACE = "".join(
    map(
        chr,
        (
            *range(0x09, 0x0E),
            0x20,
            0xA0,
            0x1680,
            *range(0x2000, 0x200B),
            0x2028,
            0x2029,
            0x202F,
            0x205F,
            0x3000,
            0xFEFF,
        ),
    )
)

PageKey = tuple[str, tuple[str, ...]]


class Heading(NamedTuple):
    """One heading of a page.

    Attributes:
        line: Its line, counted from 1.
        depth: Its number of ``#`` signs.
        id: The id the site gives it, which a link's fragment names.
    """

    line: int
    depth: int
    id: str


class Link(NamedTuple):
    """One link of a page.

    Attributes:
        line: The line it starts on, counted from 1.
        url: Where it leads, as written.
    """

    line: int
    url: str


class Scanned(NamedTuple):
    """What the check reads from a page's source.

    Attributes:
        headings: The markdown headings, in order.
        extra_ids: The ids that HTML elements on the page set themselves.
        links: The markdown links and definitions.
        component_links: The ``href`` values of HTML elements and components, which the
            site leaves as written.
        unsupported: The headings the check cannot place, each with its line and what it
            is.
    """

    headings: tuple[Heading, ...]
    extra_ids: frozenset[str]
    links: tuple[Link, ...]
    component_links: tuple[Link, ...]
    unsupported: tuple[tuple[int, str], ...] = ()


@dataclass(frozen=True)
class Page:
    """One page of the docs in one language.

    Attributes:
        locale: The page's language, such as ``fr``.
        slug: Its path below ``/docs``, one entry per folder or file.
        path: Its source file.
        scanned: What :func:`scan` read from it.
        text_hash: The hash of its text, as :func:`translatable_hash` takes it.
        recorded_hash: The hash of the English text a translation was made from, or
            None.
    """

    locale: str
    slug: tuple[str, ...]
    path: Path
    scanned: Scanned
    text_hash: str
    recorded_hash: str | None

    @property
    def headings(self) -> tuple[Heading, ...]:
        """The page's markdown headings, in order."""
        return self.scanned.headings

    @property
    def links(self) -> tuple[Link, ...]:
        """The page's link destinations."""
        return self.scanned.links

    @property
    def ids(self) -> frozenset[str]:
        """Every fragment that lands on this page."""
        return frozenset(h.id for h in self.headings) | self.scanned.extra_ids

    @property
    def route(self) -> str:
        """The URL the site serves this page at."""
        prefix = "/docs" if self.locale == DEFAULT_LOCALE else f"/{self.locale}/docs"
        return "/".join([prefix, *self.slug])

    @property
    def shape(self) -> tuple[int, ...]:
        """The heading depths in order, which the fragment mapping compares."""
        return tuple(heading.depth for heading in self.headings)


@dataclass(frozen=True)
class Finding:
    """One link that does not land, or one page the site cannot map.

    Attributes:
        page: The page's source file, relative to the repository.
        line: The line, or 0 for the whole page.
        url: The link, or ``""`` when the finding is about the page.
        rule: The name of the rule it breaks.
        message: What is wrong and, where there is one, the fix.
    """

    page: str
    line: int
    url: str
    rule: str
    message: str

    def render(self) -> str:
        """The finding as one ``path:line: rule: url: message`` line.

        Returns:
            The line, without a newline.
        """
        subject = f" {self.url}:" if self.url else ""
        place = f"{self.page}:{self.line}" if self.line else self.page
        return f"{place}: {self.rule}:{subject} {self.message}"


@dataclass
class Report:
    """What a run found and counted.

    Attributes:
        findings: The problems, page by page.
        counts: How many pages and links of each kind there were.
        structure_drift: Older translations whose headings differ from the English page.
            The site opens the English page for a link into them, so they are listed and
            not reported as problems.
    """

    findings: list[Finding] = field(default_factory=list)
    counts: Counter[str] = field(default_factory=Counter)
    structure_drift: list[str] = field(default_factory=list)


def routed_locales(i18n_ts: Path = I18N_TS) -> tuple[str, ...]:
    """The routed non-default locales, read from the site's own locale table.

    Args:
        i18n_ts: The site's locale module.

    Returns:
        The locales, in the order the module lists them.

    Raises:
        ValueError: The module has no ``ROUTED_LOCALES`` list.
    """
    match = _ROUTED_LOCALES.search(i18n_ts.read_text(encoding="utf-8"))
    if match is None:
        raise ValueError(f"{i18n_ts}: no ROUTED_LOCALES list")
    names = re.findall(r"""['"]([^'"]+)['"]""", match.group("list"))
    return tuple(name for name in names if name != DEFAULT_LOCALE)


def translatable_hash(source: str) -> str:
    """Compute the ``sourceHash`` a translation of *source* records.

    It is the port of ``site/lib/translation-source.mjs``: the generated blocks,
    the kind of line ending and the blanks at the end of a line do not count.

    Args:
        source: The English page's text.

    Returns:
        The first 16 hexadecimal digits of the hash.
    """
    text = re.sub(r"\r\n?", "\n", source)
    for start, end in _GENERATED_REGIONS:
        position = 0
        while True:
            opened = text.find(start, position)
            if opened == -1:
                break
            closed = text.find(end, opened + len(start))
            if closed == -1:
                break
            text = text[: opened + len(start)] + text[closed:]
            position = opened + len(start) + len(end)
    lines = (line.rstrip(_JS_WHITESPACE) for line in text.split("\n"))
    text = "\n".join(lines).strip(_JS_WHITESPACE)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _blank(text: str, pattern: re.Pattern[str]) -> str:
    """Replace every match with spaces, keeping newlines so line numbers hold."""
    return pattern.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)


def _blank_code_spans(block: str) -> str:
    """Blank a block's inline code spans.

    A table row is split into cells before its inline markdown is read, so a
    code span never crosses a cell: an unclosed backtick in one cell does not
    pair with a backtick in the next.
    """
    out: list[str] = []
    paragraph: list[str] = []

    def flush() -> None:
        if paragraph:
            out.extend(_blank("\n".join(paragraph), _CODE_SPAN).split("\n"))
            paragraph.clear()

    for line in block.split("\n"):
        if _TABLE_ROW.match(line):
            flush()
            cells = _CELL_SEPARATOR.split(line)
            out.append("|".join(_blank(cell, _CODE_SPAN) for cell in cells))
        else:
            paragraph.append(line)
    flush()
    return "\n".join(out)


def _flatten(heading_text: str) -> str:
    """The text Fumadocs slugs for a heading: its inline markdown, flattened."""
    spans: list[str] = []

    def keep(match: re.Match[str]) -> str:
        content = match.group(2)
        if len(content) >= 2 and content[0] == content[-1] == " " and content.strip():
            content = content[1:-1]
        spans.append(content)
        return f"\x00{len(spans) - 1}\x00"

    text = _HEADING_CODE_SPAN.sub(keep, heading_text)
    text = _IMAGE.sub("", text)
    for _ in range(3):
        text = _LINK.sub(lambda m: m.group(1), text)
    text = _JSX_TAG.sub("", text)
    text = _STRIKETHROUGH.sub(lambda m: m.group(2), text)
    for _ in range(2):
        text = _STAR_EMPHASIS.sub(lambda m: m.group(2), text)
        text = _UNDERSCORE_EMPHASIS.sub(lambda m: m.group(2), text)
    text = _ESCAPE.sub(lambda m: m.group(1), text)
    text = html.unescape(text)
    return _PLACEHOLDER.sub(lambda m: spans[int(m.group(1))], text)


def _destination(raw: str) -> str:
    """A link destination without its ``<>``, escapes or character references."""
    if raw.startswith("<") and raw.endswith(">"):
        raw = raw[1:-1]
    return html.unescape(_ESCAPE.sub(lambda m: m.group(1), raw))


def _closes_fence(fence: str, line: str) -> bool:
    """True when *line* closes a fence opened with *fence*."""
    closing = _FENCE.match(line)
    return (
        closing is not None
        and closing.group(1)[0] == fence[0]
        and len(closing.group(1)) >= len(fence)
        and not line.strip()[len(closing.group(1)) :].strip()
    )


def _blank_comments(text: str) -> str:
    """Blank ``{/* ... */}`` comments, but not inside fenced code or a code span.

    A ``{/*`` written as code (the site documents the comment syntax) is text,
    so it must not pair with a ``*/}`` further down the page.
    """
    out: list[str] = []
    fence: str | None = None
    in_comment = False
    for line in text.split("\n"):
        if not in_comment:
            if fence is not None:
                fence = None if _closes_fence(fence, line) else fence
                out.append(line)
                continue
            opening = _FENCE.match(line)
            if opening is not None:
                fence = opening.group(1)
                out.append(line)
                continue
        chars = list(line)
        code = [(m.start(), m.end()) for m in _CODE_SPAN.finditer(line)]
        position = 0
        while position <= len(line):
            if in_comment:
                end = line.find("*/}", position)
                stop = len(line) if end == -1 else end + 3
                chars[position:stop] = [" "] * (stop - position)
                if end == -1:
                    break
                in_comment = False
                position = stop
                continue
            start = line.find("{/*", position)
            while start != -1 and any(a <= start < b for a, b in code):
                start = line.find("{/*", start + 1)
            if start == -1:
                break
            in_comment = True
            position = start
        out.append("".join(chars))
    return "\n".join(out)


def _prose_and_headings(
    text: str,
) -> tuple[list[str], list[Heading], list[tuple[int, str]]]:
    """Split a page into its prose lines (fences emptied), headings and oddities.

    The oddities are the heading forms the scanner does not model, which would
    shift every later heading's position: a setext heading and an empty one.
    """
    slugger = Slugger()
    prose: list[str] = []
    headings: list[Heading] = []
    unsupported: list[tuple[int, str]] = []
    fence: str | None = None
    for number, line in enumerate(text.split("\n"), 1):
        opening = _FENCE.match(line)
        if fence is not None:
            if _closes_fence(fence, line):
                fence = None
            prose.append("")
            continue
        if opening is not None:
            fence = opening.group(1)
            prose.append("")
            continue
        previous = prose[-1] if prose else ""
        prose.append(line)
        atx = _ATX.match(line)
        if atx is None:
            if _SETEXT_UNDERLINE.match(line) and _PARAGRAPH_LINE.match(previous):
                unsupported.append((number, "a setext heading (use `## Title`)"))
            continue
        if atx.group(2) is None or not atx.group(2).strip(" \t#"):
            unsupported.append((number, "an empty heading"))
            continue
        custom = _CUSTOM_ID.search(atx.group(2))
        heading_id = (
            custom.group("id") if custom else slugger.slug(_flatten(atx.group(2)))
        )
        headings.append(Heading(number, len(atx.group(1)), heading_id))
    return prose, headings, unsupported


def _blocks(prose: list[str]) -> Iterator[tuple[int, str]]:
    """Yield ``(first line number, text)`` for each run of non-blank lines."""
    start = 0
    for index, line in enumerate([*prose, ""]):
        if line.strip():
            continue
        if index > start:
            yield start + 1, "\n".join(prose[start:index])
        start = index + 1


def scan(text: str) -> Scanned:
    """Return a page's headings, extra ids and links from its MDX source.

    Args:
        text: The page's MDX source, with any kind of line ending.

    Returns:
        What the page offers as link targets and what it links to.
    """
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if text.startswith("---\n"):
        text = _blank(text, _FRONTMATTER)
    text = _blank_comments(text)
    prose, headings, unsupported = _prose_and_headings(text)

    extra_ids: set[str] = set()
    links: list[Link] = []
    component_links: list[Link] = []
    for first_line, block in _blocks(prose):
        block = _blank_code_spans(block)

        def line_of(
            offset: int, first_line: int = first_line, block: str = block
        ) -> int:
            return first_line + block.count("\n", 0, offset)

        for found in _INLINE_LINK.finditer(block):
            links.append(
                Link(line_of(found.start()), _destination(found.group("dest")))
            )
        for found in _DEFINITION.finditer(block):
            links.append(
                Link(line_of(found.start()), _destination(found.group("dest")))
            )
        for found in _HREF.finditer(block):
            value = next(
                (v for v in found.group("dq", "sq", "edq", "esq", "ebt") if v), ""
            )
            # MDX passes only markdown links to the `a` override: explicit JSX,
            # `<a>` included, keeps its href as written.
            component_links.append(Link(line_of(found.start()), html.unescape(value)))
        for pattern in (_TAG_ID, _ANCHOR_NAME):
            for found in pattern.finditer(block):
                extra_ids.add(found.group("dq") or found.group("sq"))
    return Scanned(
        tuple(headings),
        frozenset(extra_ids),
        tuple(links),
        tuple(component_links),
        tuple(unsupported),
    )


def load_pages(docs_root: Path, locales: Sequence[str]) -> dict[PageKey, Page]:
    """Read every docs page, keyed by ``(locale, slug)``; English is ``en``.

    Args:
        docs_root: The docs content folder.
        locales: The translated locales; a first folder with another name is an English
            section.

    Returns:
        The pages by key.
    """
    pages: dict[PageKey, Page] = {}
    for path in sorted(docs_root.rglob("*")):
        if path.suffix not in (".md", ".mdx") or not path.is_file():
            continue
        parts = list(path.relative_to(docs_root).with_suffix("").parts)
        locale = (
            parts.pop(0) if len(parts) > 1 and parts[0] in locales else DEFAULT_LOCALE
        )
        if parts[-1] == "index":
            parts.pop()
        text = path.read_text(encoding="utf-8")
        recorded = _SOURCE_HASH.search(text.split("\n---\n", 1)[0])
        pages[(locale, tuple(parts))] = Page(
            locale,
            tuple(parts),
            path,
            scan(text),
            translatable_hash(text),
            recorded.group("hash") if recorded else None,
        )
    return pages


def map_fragment(
    fragment: str, english: Sequence[Heading], local: Sequence[Heading]
) -> str | None:
    """Find the translated heading that a site link to ``#fragment`` lands on.

    It mirrors ``localizeDocsHref`` in ``site/lib/locale-links.ts``. The
    fragment is an English id, and the translated page has the same headings, so
    the heading at the same place is the target. Where that does not hold, the
    site keeps the English page.

    Args:
        fragment: The part of the link after ``#``.
        english: The English page's headings.
        local: The translated page's headings.

    Returns:
        The translated heading's id, or None when the link stays on the English page.
    """
    wanted = unquote(fragment)
    position = next((i for i, h in enumerate(english) if h.id == wanted), None)
    if position is None or len(english) != len(local):
        return None
    if any(a.depth != b.depth for a, b in zip(english, local, strict=True)):
        return None
    return local[position].id


def _split(url: str) -> tuple[str, str] | None:
    """``(path, fragment)`` for a link that carries a fragment, else ``None``."""
    path, hash_, fragment = url.partition("#")
    fragment = fragment.strip()
    if not hash_ or not fragment:
        return None
    return path.split("?", 1)[0], fragment


def _is_external(path: str) -> bool:
    return (
        path.startswith("//")
        or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", path) is not None
    )


def docs_target(path: str, locales: Sequence[str]) -> PageKey | None:
    """Read the language and the page from a link's path.

    Args:
        path: The path, such as ``/fr/docs/guide/install``.
        locales: The translated locales.

    Returns:
        ``(locale, slug)``, whether or not the page exists, or None for a path outside
        the docs.

    Example:
        >>> docs_target("/fr/docs/guide/install", ("fr", "de"))
        ('fr', ('guide', 'install'))
    """
    if not path.startswith("/"):
        return None
    segments = [segment for segment in path.split("/") if segment]
    locale = DEFAULT_LOCALE
    if segments and segments[0] in locales:
        locale = segments.pop(0)
    if not segments or segments[0] != "docs":
        return None
    return locale, tuple(unquote(segment) for segment in segments[1:])


def _translated_id_hint(fragment: str, english: Page, local: Page | None) -> str:
    """Name the English id when the fragment is the translated heading's id."""
    if local is None:
        return ""
    wanted = unquote(fragment)
    for position, heading in enumerate(local.headings):
        if heading.id == wanted and position < len(english.headings):
            english_id = english.headings[position].id
            return f" (that is the translated id; the English id is #{english_id})"
    return ""


def relative(path: Path) -> str:
    """Return *path* from the repository root for a report.

    Args:
        path: An absolute path.

    Returns:
        The POSIX path; the full one when *path* is outside the repository.
    """
    try:
        return path.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def _first_difference(english: Page, local: Page) -> str:
    """Say where two pages' heading structures first differ."""
    for position, (a, b) in enumerate(zip(english.shape, local.shape, strict=False), 1):
        if a != b:
            return f"heading {position} is level {b} here and level {a} in English"
    return f"it has {len(local.shape)} headings and the English page has {len(english.shape)}"


class _Checker:
    """Check each anchored link of each page against the pages it opens."""

    def __init__(self, pages: dict[PageKey, Page], locales: Sequence[str]) -> None:
        self.pages = pages
        self.locales = locales
        self.report = Report()

    def run(self) -> Report:
        """Check every page and return the report."""
        for page in self.pages.values():
            self._check_structure(page)
            for line, what in page.scanned.unsupported:
                self._fail(
                    page,
                    line,
                    "",
                    "unsupported-heading",
                    f"{what}: the check cannot place it among the page's headings, "
                    "so it cannot tell which heading a link lands on",
                )
            for link in page.scanned.component_links:
                self._check_component_link(page, link)
            for link in page.links:
                self._check_route(page, link)
                parts = _split(link.url)
                if parts is not None and not _is_external(parts[0]):
                    self._check(page, link, *parts)
        return self.report

    def _fail(self, page: Page, line: int, url: str, rule: str, message: str) -> None:
        self.report.findings.append(
            Finding(relative(page.path), line, url, rule, message)
        )

    def _check_structure(self, page: Page) -> None:
        """Check that a translation has the headings of its English page.

        A translation of the current English text must. One of an older text is
        only listed, because the page changed after it was made.
        """
        english = self.pages.get((DEFAULT_LOCALE, page.slug))
        if page.locale == DEFAULT_LOCALE or english is None:
            return
        self.report.counts["translations"] += 1
        current = page.recorded_hash == english.text_hash
        if current:
            self.report.counts["current-translations"] += 1
        if page.shape == english.shape:
            return
        if current:
            self._fail(
                page,
                1,
                "",
                "structure",
                "this translation records the current English text but "
                f"{_first_difference(english, page)}; the site opens a translated "
                "section only when both pages have the same headings",
            )
        else:
            self.report.structure_drift.append(relative(page.path))

    def _check_route(self, page: Page, link: Link) -> None:
        """A hand-written ``/<locale>/docs/...`` link opens a page that language has."""
        path = link.url.partition("#")[0].split("?", 1)[0]
        target = docs_target(path, self.locales)
        if (
            target is not None
            and target[0] != DEFAULT_LOCALE
            and target not in self.pages
        ):
            self._fail(
                page,
                link.line,
                link.url,
                "fallback-route",
                f"{target[0]} has not translated this page, so that route is an "
                "English duplicate; link /docs/... instead",
            )

    def _check_component_link(self, page: Page, link: Link) -> None:
        """Refuse a component's link to a docs page: the site cannot localize it."""
        if link.url == "/docs" or link.url.startswith(("/docs/", "/docs#", "/docs?")):
            self._fail(
                page,
                link.line,
                link.url,
                "component-link",
                "a component's href is not localized on translated pages; "
                "write a markdown link instead",
            )

    def _check(self, page: Page, link: Link, path: str, fragment: str) -> None:
        """Check that one link with a fragment lands on a heading of the page it opens.

        A link that leaves the docs is not looked at. A translated page's link
        to an English address goes to :meth:`_check_translated`, because the
        site may open the translation instead.
        """
        counts = self.report.counts
        if path == "":
            counts["same-page"] += 1
            if unquote(fragment) not in page.ids:
                self._fail(
                    page,
                    link.line,
                    link.url,
                    "same-page",
                    "no heading on this page has that id",
                )
            return
        target = docs_target(path, self.locales)
        if target is None:
            if not path.startswith("/"):
                self._fail(
                    page,
                    link.line,
                    link.url,
                    "relative",
                    "a relative link with a fragment cannot be checked; "
                    "use an absolute /docs/ path",
                )
            return
        locale, slug = target
        english = self.pages.get((DEFAULT_LOCALE, slug))
        opened = self.pages.get((locale, slug)) or english
        if opened is None or english is None:
            self._fail(
                page,
                link.line,
                link.url,
                "missing-page",
                f"/docs/{'/'.join(slug)} is not a docs page",
            )
            return
        if locale != DEFAULT_LOCALE or page.locale == DEFAULT_LOCALE:
            counts["cross-page"] += 1
            if unquote(fragment) not in opened.ids:
                self._fail(
                    page,
                    link.line,
                    link.url,
                    "fragment",
                    f"no heading on {opened.route} has that id",
                )
            return
        self._check_translated(page, link, fragment, english)

    def _check_translated(
        self, page: Page, link: Link, fragment: str, english: Page
    ) -> None:
        """A translated page's link to ``english`` by its English route."""
        counts = self.report.counts
        counts["translated-cross-page"] += 1
        own = self.pages.get((page.locale, english.slug))
        if unquote(fragment) not in english.ids:
            hint = _translated_id_hint(fragment, english, own)
            self._fail(
                page,
                link.line,
                link.url,
                "english-fragment",
                f"no heading on {english.route} has that id; a cross-page fragment "
                f"on a translated page is the English id{hint}",
            )
            return
        mapped = (
            None
            if own is None
            else map_fragment(fragment, english.headings, own.headings)
        )
        counts["stays-english" if mapped is None else "localized"] += 1


def check_pages(pages: dict[PageKey, Page], locales: Sequence[str]) -> Report:
    """Check every anchored link on every page.

    Args:
        pages: The pages :func:`load_pages` returned.
        locales: The translated locales.

    Returns:
        The findings and the counts.
    """
    report = _Checker(pages, locales).run()
    report.counts["pages"] = len(pages)
    report.counts["locales"] = len(locales)
    return report


def run(docs_root: Path = DOCS_ROOT, i18n_ts: Path = I18N_TS) -> Report:
    """Load the docs and check them.

    Args:
        docs_root: The folder that holds the pages.
        i18n_ts: The site's locale module, which lists the translated locales.

    Returns:
        The findings and the counts.
    """
    locales = routed_locales(i18n_ts)
    return check_pages(load_pages(docs_root, locales), locales)


def _summary(report: Report) -> list[str]:
    """Return the lines that say how many pages and links the run looked at."""
    counts = report.counts
    lines = [
        f"{counts['pages']} pages in {counts['locales'] + 1} languages; anchored links: "
        f"{counts['same-page']} to their own page, {counts['cross-page']} across pages, "
        f"{counts['translated-cross-page']} across pages on translated pages "
        f"({counts['localized']} open the translation, {counts['stays-english']} stay on English)"
    ]
    if report.structure_drift:
        lines.append(
            f"{len(report.structure_drift)} older translations differ from English in "
            "heading structure, so anchored links to them open the English page"
        )
    return lines


def main(argv: list[str] | None = None) -> int:
    """CLI entry point. Returns the process exit code.

    Args:
        argv: The arguments without the program name; None reads the command line.

    Returns:
        0 without findings, 1 with them, 2 when the pages or the locale list cannot be
        read.
    """
    # A heading id can be in any script; a console that cannot print it must not crash.
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(
        description=((__doc__ or "").splitlines() or [""])[0]
    )
    parser.add_argument("--docs-root", type=Path, default=DOCS_ROOT)
    parser.add_argument("--i18n", type=Path, default=I18N_TS)
    parser.add_argument(
        "--structure",
        action="store_true",
        help="also list the older translations whose heading structure differs",
    )
    args = parser.parse_args(argv)
    try:
        report = run(args.docs_root, args.i18n)
    except (OSError, ValueError) as error:
        print(f"check_site_anchor_links: {error}", file=sys.stderr)
        return 2
    for line in _summary(report):
        print(line)
    if args.structure:
        for page in sorted(report.structure_drift):
            print(f"structure: {page}")
    for finding in report.findings:
        print(finding.render())
    if report.findings:
        print(
            f"{len(report.findings)} findings: anchored links or pages the site cannot use"
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
