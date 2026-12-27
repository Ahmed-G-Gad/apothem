"""Fail when the built docs site sends a reader to the wrong language or to a dead fragment.

Why this check exists. ``check_site_anchor_links.py`` reads page sources, but
two things it relies on happen only when the site is built: a body link on a
translated page is pointed at the translated copy of its target while the page
renders (``site/components/localized-link.tsx``, from the content loader's table
of contents), and a heading's id is whatever the build gives it. A Fumadocs
upgrade that changes the table of contents would leave every translated link on
the English page, and nothing in the sources would show it. This check reads the
built HTML.

Checks, over the body (the first ``div.prose`` inside ``main``) of every built
page:

- a translated page has no link to ``/docs/<page>`` when its language has its
  own copy of ``<page>`` and the site can point the link at it (always without a
  fragment; with one, when it is an English id and both pages have the same
  headings);
- a link to ``/<locale>/docs/<page>`` opens a page that language translated;
- a link with a ``#fragment``, and each link to the page itself, lands on an
  element id of the built page it opens, by the browser's rule: the id as
  written or percent-decoded.

Run it after ``npm run build`` in ``site/``: ``python
scripts/dev/check_built_docs_links.py site/dist``. ``docs-build`` in CI does.

Exit codes: ``0`` when clean, ``1`` on any finding, ``2`` when the built tree,
the docs tree or the routed-locale list cannot be read.
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from collections.abc import Sequence
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_site_anchor_links import (
    DEFAULT_LOCALE,
    DOCS_ROOT,
    I18N_TS,
    REPO_ROOT,
    Finding,
    Page,
    PageKey,
    docs_target,
    load_pages,
    map_fragment,
    relative,
    routed_locales,
)

DEFAULT_DIST = REPO_ROOT / "site" / "dist"
_HEADINGS = frozenset({"h1", "h2", "h3", "h4", "h5", "h6"})
_CHUNK = 1 << 16  # a page's body ends well inside its first few of these


class Body(HTMLParser):
    """The links and element ids in a built page's body: its first ``div.prose``."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.seen = False
        self.in_heading = False
        self.links: list[str] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Track the depth of ``div.prose``, and inside it record ids and link targets.

        Args:
            tag: The element's name.
            attrs: The element's attributes.
        """
        attributes = {name: value or "" for name, value in attrs}
        if tag == "div":
            if self.depth:
                self.depth += 1
            elif not self.seen and "prose" in attributes.get("class", "").split():
                self.depth = 1
                self.seen = True
        if not self.depth:
            return
        if tag in _HEADINGS:
            self.in_heading = True
        if attributes.get("id"):
            self.ids.add(attributes["id"])
        if tag == "a":
            if attributes.get("name"):
                self.ids.add(attributes["name"])
            # The self-link the heading component puts in a heading is not a body link.
            if attributes.get("href") and not self.in_heading:
                self.links.append(attributes["href"])

    def handle_endtag(self, tag: str) -> None:
        """Leave a heading, or one level of ``div`` nesting.

        Args:
            tag: The element's name.
        """
        if tag in _HEADINGS:
            self.in_heading = False
        if tag == "div" and self.depth:
            self.depth -= 1


def read_body(path: Path) -> Body | None:
    """Parse the body of a built page, reading no further than ``</main>``.

    Args:
        path: The built HTML file.

    Returns:
        The parsed body, or None when the file or its ``<main>`` is missing.
    """
    if not path.is_file():
        return None
    chunks: list[bytes] = []
    with path.open("rb") as handle:
        while chunk := handle.read(_CHUNK):
            chunks.append(chunk)
            if b"</main>" in b"".join(chunks[-2:]):
                break
    text = b"".join(chunks).decode("utf-8", "replace")
    start = text.find("<main")
    if start == -1:
        return None
    end = text.find("</main>", start)
    body = Body()
    body.feed(text[start : end if end != -1 else len(text)])
    return body


def built_path(dist: Path, key: PageKey) -> Path:
    """Where the static export writes the page at ``(locale, slug)``.

    Args:
        dist: The folder the site was exported to.
        key: The page's locale and slug.

    Returns:
        The file's path, whether or not it exists.

    Example:
        >>> built_path(Path("dist"), ("fr", ("guide",))).as_posix()
        'dist/fr/docs/guide.html'
    """
    locale, slug = key
    base = dist if locale == DEFAULT_LOCALE else dist / locale
    return base / ("docs.html" if not slug else "/".join(("docs", *slug)) + ".html")


class _Checker:
    """Check the links of every built page against the pages they open."""

    def __init__(
        self, pages: dict[PageKey, Page], locales: Sequence[str], dist: Path
    ) -> None:
        self.pages = pages
        self.locales = locales
        self.dist = dist
        self.findings: list[Finding] = []
        self.counts: Counter[str] = Counter()
        self._bodies: dict[PageKey, Body | None] = {}

    def body(self, key: PageKey) -> Body | None:
        if key not in self._bodies:
            self._bodies[key] = read_body(built_path(self.dist, key))
        return self._bodies[key]

    def run(self) -> None:
        """Check every page; the results are in :attr:`findings` and :attr:`counts`."""
        for key, page in self.pages.items():
            built = self.body(key)
            if built is None:
                self._fail(page, "", "built-missing", "the build wrote no page for it")
                continue
            if not built.seen:
                self._fail(
                    page,
                    "",
                    "built-no-body",
                    "the built page has no div.prose inside main, so its links cannot be checked",
                )
                continue
            self.counts["pages"] += 1
            for href in built.links:
                self._check(page, built, href)

    def _fail(self, page: Page, href: str, rule: str, message: str) -> None:
        self.findings.append(
            Finding(relative(page.path), 0, unquote(href), rule, message)
        )

    def _site_localizes(self, fragment: str, own: Page) -> bool:
        """Whether the site points a link to ``own``'s English route at ``own``.

        It always does without a fragment. With one, it does when the fragment is
        an English id and both pages have the same headings; otherwise the link
        stays on the English page on purpose, and the fragment is checked there.
        """
        if not fragment:
            return True
        english = self.pages.get((DEFAULT_LOCALE, own.slug))
        return (
            english is not None
            and map_fragment(fragment, english.headings, own.headings) is not None
        )

    def _check(self, page: Page, built: Body, href: str) -> None:
        """Check where one link of a built page leads.

        A link to the page itself needs an element with that id. A link to
        another docs page must open the reader's own language where the site has
        it, a page that exists, and an element with that id when it names one.
        Links that leave the docs are not looked at.
        """
        path, _, fragment = href.partition("#")
        wanted = unquote(fragment)
        if not path and fragment:
            self.counts["anchored"] += 1
            if wanted not in built.ids and fragment not in built.ids:
                self._fail(
                    page, href, "built-fragment", "no element on the page has that id"
                )
            return
        target = docs_target(path.split("?", 1)[0], self.locales)
        if target is None:
            return
        locale, slug = target
        self.counts["docs-links"] += 1
        own = self.pages.get((page.locale, slug))
        if (
            page.locale != DEFAULT_LOCALE
            and locale == DEFAULT_LOCALE
            and own is not None
        ):
            if self._site_localizes(fragment, own):
                self._fail(
                    page,
                    href,
                    "built-unlocalized",
                    f"{page.locale} has its own copy of this page, so the link should open /{page.locale}/docs/...",
                )
                return
            self.counts["kept-english"] += 1
        if locale != DEFAULT_LOCALE:
            self.counts["localized"] += 1
            if (locale, slug) not in self.pages:
                self._fail(
                    page,
                    href,
                    "built-fallback",
                    f"{locale} has not translated this page",
                )
                return
        if fragment:
            self.counts["anchored"] += 1
            served = self.body(target)
            if served is None:
                self._fail(
                    page, href, "built-missing", "the page it opens is not in the build"
                )
            elif wanted not in served.ids and fragment not in served.ids:
                self._fail(
                    page,
                    href,
                    "built-fragment",
                    "no element on the page it opens has that id",
                )


def check_dist(
    dist: Path, pages: dict[PageKey, Page], locales: Sequence[str]
) -> tuple[list[Finding], Counter[str]]:
    """Check the built site against the pages it was built from.

    Args:
        dist: The folder the site was exported to.
        pages: The pages :func:`check_site_anchor_links.load_pages` returned.
        locales: The translated locales.

    Returns:
        The findings, and how many pages and links of each kind were looked at.
    """
    checker = _Checker(pages, locales, dist)
    checker.run()
    return checker.findings, checker.counts


def main(argv: list[str] | None = None) -> int:
    """CLI entry point. Returns the process exit code.

    Args:
        argv: The arguments without the program name; None reads the command line.

    Returns:
        0 when every link resolves, 1 when one does not, 2 when there is no built site
        to check.
    """
    # A heading id can be in any script; a console that cannot print it must not crash.
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(
        description=((__doc__ or "").splitlines() or [""])[0]
    )
    parser.add_argument("dist", type=Path, nargs="?", default=DEFAULT_DIST)
    parser.add_argument("--docs-root", type=Path, default=DOCS_ROOT)
    parser.add_argument("--i18n", type=Path, default=I18N_TS)
    args = parser.parse_args(argv)
    try:
        if not args.dist.is_dir():
            raise ValueError(
                f"{args.dist}: no built site; run `npm run build` in site/ first"
            )
        locales = routed_locales(args.i18n)
        pages = load_pages(args.docs_root, locales)
        findings, counts = check_dist(args.dist, pages, locales)
    except (OSError, ValueError) as error:
        print(f"check_built_docs_links: {error}", file=sys.stderr)
        return 2
    print(
        f"{counts['pages']} built pages; {counts['docs-links']} docs links, "
        f"{counts['localized']} of them to a translated page; {counts['anchored']} anchored links"
    )
    for finding in findings:
        print(finding.render())
    if findings:
        print(f"{len(findings)} findings in the built site")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
