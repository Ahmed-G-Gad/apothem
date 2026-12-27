#!/usr/bin/env python3

"""Check the vendor URLs cited by harness pins and templates.

Every ``STANDARD-CONVENTION-PIN.md`` and every file under a harness
``templates/`` directory cites vendor documentation by absolute URL. Vendors
move and retire pages, so this script fetches each unique URL and classifies
it:

- ``ok``: the URL answers 2xx at the same address.
- ``moved``: the URL answers 2xx only after redirecting to a different page.
  Pins and templates should cite the final address. A site root that
  redirects to a landing page on the same host is not a move, and neither is
  a documented alias listed in ``_ACCEPTED_REDIRECTS``.
- ``dead``: the URL answers 404, 410, or another 4xx status that is not a
  blocking one; or its host name no longer resolves, or its certificate fails
  verification. These do not clear up on their own.
- ``blocked``: the URL answers 401, 403, or 429. Bot protection returns these
  for live pages, so they are reported but do not fail the check.
- ``unreachable``: the request timed out, was refused or reset, or met a
  temporary DNS failure, after retries; or the URL answers a 5xx status.
  500, 502, 503, 504 and Cloudflare's origin errors 520 to 524 are retried
  first. A server fault or an outage says nothing about whether the page
  moved, so these are reported but do not fail the check.
- ``unroutable``: the host name resolves only to addresses that no server
  can hold (0.0.0.0/8, or the IPv6 unspecified address), so no request is
  sent. A vendor's DNS can answer this way for the region the check runs
  from: www.codebuddy.ai answers 0.0.0.1 to networks in the United States,
  where GitHub's hosted runners are. The page goes unchecked, which says
  nothing about whether it moved, so these are reported but do not fail the
  check.

The report is JSON. The exit code is 2 when any URL is ``moved`` or ``dead``,
0 otherwise. The harness-convention monitor runs this before each
release.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Final
from urllib.parse import urlsplit, urlunsplit

_URL: Final[re.Pattern[str]] = re.compile(r"https?://[^\s<>()\[\]`\"'|]+")
_TRAILING_PUNCTUATION: Final[str] = ".,;:!?*"

# Addresses that are configuration values, not documents: API base URLs the
# templates write into a native config. Fetching them is meaningless.
_NOT_DOCUMENTS: Final[tuple[str, ...]] = ("https://api.z.ai/",)

# Redirects a vendor documents as the address to use. Claude Code's settings
# docs publish json.schemastore.org for the ``$schema`` line, which the
# SchemaStore host redirects to www.schemastore.org.
_ACCEPTED_REDIRECTS: Final[frozenset[tuple[str, str]]] = frozenset(
    {("json.schemastore.org", "www.schemastore.org")}
)

_BLOCKED_STATUSES: Final[frozenset[int]] = frozenset({401, 403, 429})
# Server errors an outage produces, including the origin errors Cloudflare
# returns for a down or slow origin (520 to 524). fetch() retries these; every
# 5xx answer is ``unreachable``.
_RETRIED_STATUSES: Final[frozenset[int]] = frozenset(
    {500, 502, 503, 504, 520, 521, 522, 523, 524}
)
# getaddrinfo errors that mean "try again later", unlike a name that is gone.
_TEMPORARY_DNS_ERRORS: Final[frozenset[int]] = frozenset(
    code for code in (getattr(socket, "EAI_AGAIN", None),) if code is not None
)
# Addresses no server can hold. RFC 6890 marks 0.0.0.0/8 as never valid as a
# destination, and RFC 4291 the IPv6 unspecified address. On Linux a request
# to 0.0.0.1 through 0.255.255.255 waits out its timeout, while one to 0.0.0.0
# or :: goes to this machine itself, where it is refused or answered by a
# local service. Either way no vendor server answers.
_NO_SERVER_NETWORKS: Final[tuple[ipaddress.IPv4Network, ipaddress.IPv6Network]] = (
    ipaddress.IPv4Network("0.0.0.0/8"),
    ipaddress.IPv6Network("::/128"),
)
_USER_AGENT: Final[str] = (
    "Mozilla/5.0 (compatible; apothem-vendor-url-check/1.0; "
    "+https://github.com/ahmed-g-gad/apothem)"
)


@dataclass(frozen=True)
class FetchResult:
    """What one request for a URL returned."""

    #: The HTTP status, or None when there was no answer.
    status: int | None
    #: The address after redirects, or None.
    final_url: str | None
    #: Why there was no answer, or None.
    error: str | None = None
    #: True when the page cannot be reached and waiting does not help: the host
    #: name does not resolve, or its certificate fails verification.
    lasting: bool = False
    #: The addresses the host name resolved to, set when no server can hold
    #: any of them, in which case no request was sent.
    unroutable: tuple[str, ...] = ()


@dataclass(frozen=True)
class UrlReport:
    """One cited address, how it was classified and which files cite it.

    Attributes:
        url: The address.
        outcome: What :func:`classify` returned.
        status: The HTTP status, or None without an answer.
        final_url: The address after redirects, or None.
        cited_in: The files that cite it.
        error: Why there was no answer, or None.
    """

    url: str
    outcome: str
    status: int | None
    final_url: str | None
    cited_in: list[str] = field(default_factory=list)
    error: str | None = None


Fetcher = Callable[[str], FetchResult]


def _clean(url: str) -> str:
    return url.rstrip(_TRAILING_PUNCTUATION)


def _is_placeholder(url: str) -> bool:
    """Tell whether *url* is an example or a setting, and not a page to visit."""
    host = urlsplit(url).hostname or ""
    return (
        any(token in url for token in ("${", "{", "<", "..."))
        or host in {"localhost", "127.0.0.1", "example.com"}
        or host.endswith(".example.com")
        or url.startswith(_NOT_DOCUMENTS)
    )


def cited_files(harnesses_root: Path) -> list[Path]:
    """List every harness's pin and the files in its ``templates`` folder.

    Args:
        harnesses_root: The folder that holds one folder per harness.

    Returns:
        The files, harness by harness in name order.
    """
    files: list[Path] = []
    for harness in sorted(harnesses_root.iterdir()):
        if not harness.is_dir() or harness.name.startswith(("_", ".")):
            continue
        pin = harness / "STANDARD-CONVENTION-PIN.md"
        if pin.is_file():
            files.append(pin)
        templates = harness / "templates"
        if templates.is_dir():
            files.extend(
                path
                for path in sorted(templates.rglob("*"))
                if path.is_file() and "__pycache__" not in path.parts
            )
    return files


def collect_urls(files: Iterable[Path], root: Path) -> dict[str, list[str]]:
    """Collect the addresses a set of files cites.

    Args:
        files: The files to read. One that cannot be read is skipped.
        root: The folder the names of the citing files start from.

    Returns:
        Address -> the files that cite it, sorted by address.
    """
    cited: dict[str, list[str]] = {}
    for path in files:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        try:
            label = path.relative_to(root).as_posix()
        except ValueError:
            label = path.as_posix()
        for match in _URL.finditer(text):
            url = _clean(match.group(0))
            if _is_placeholder(url):
                continue
            sources = cited.setdefault(url, [])
            if label not in sources:
                sources.append(label)
    return dict(sorted(cited.items()))


def _normalized(url: str) -> str:
    parts = urlsplit(url)
    path = parts.path.rstrip("/") or "/"
    return urlunsplit(("https", (parts.hostname or "").lower(), path, "", ""))


def _benign_redirect(url: str, final_url: str) -> bool:
    """Tell whether a redirect leaves the citation correct.

    It does from a site's root to a page of the same site, and between two hosts
    of :data:`_ACCEPTED_REDIRECTS` with the same path.
    """
    start, end = urlsplit(url), urlsplit(final_url)
    start_host, end_host = start.hostname or "", end.hostname or ""
    if start_host == end_host and start.path.strip("/") == "":
        return True
    same_path = start.path.rstrip("/") == end.path.rstrip("/")
    return same_path and (start_host, end_host) in _ACCEPTED_REDIRECTS


def classify(url: str, result: FetchResult) -> str:
    """Name the outcome of one request.

    One of ``ok``, ``moved``, ``dead``, ``blocked``, ``unreachable`` or
    ``unroutable``; the module docstring defines each.

    Args:
        url: The address as cited.
        result: What the request returned.

    Returns:
        ``ok``, ``moved``, ``dead``, ``blocked``, ``unreachable`` or ``unroutable``; the
        module docstring defines each.
    """
    if result.unroutable:
        return "unroutable"
    if result.status is None:
        return "dead" if result.lasting else "unreachable"
    if result.status >= 500:
        return "unreachable"
    if result.status in _BLOCKED_STATUSES:
        return "blocked"
    if result.status >= 400:
        return "dead"
    final = result.final_url
    if final and _normalized(final) != _normalized(url):
        return "ok" if _benign_redirect(url, final) else "moved"
    return "ok"


def _is_lasting(reason: object) -> bool:
    """Return True for a request failure that does not clear up on its own."""
    if isinstance(reason, ssl.SSLCertVerificationError):
        return True
    if isinstance(reason, socket.gaierror):
        return reason.errno not in _TEMPORARY_DNS_ERRORS
    return False


def _holds_no_server(address: str) -> bool:
    try:
        parsed = ipaddress.ip_address(address)
    except ValueError:
        return False
    return any(parsed in network for network in _NO_SERVER_NETWORKS)


def _unroutable_addresses(host: str) -> list[str]:
    """Return the addresses *host* resolves to when no server can hold any.

    An empty list means the name has a usable address or does not resolve;
    the request then meets any failure itself, and fetch() classifies it.
    """
    if not host:
        return []
    try:
        answers = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
    except (OSError, UnicodeError):
        return []
    addresses = sorted({str(answer[4][0]) for answer in answers})
    if addresses and all(_holds_no_server(address) for address in addresses):
        return addresses
    return []


def fetch(url: str, *, attempts: int = 3, timeout: float = 30.0) -> FetchResult:
    """Visit one address, follow its redirects, and try again after a network error.

    Args:
        url: The address, ``http`` or ``https``.
        attempts: How many times to try.
        timeout: The seconds each attempt has.

    Returns:
        The final status and address, or the error of the last attempt.
    """
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"}:
        return FetchResult(None, None, "not an http(s) URL")
    host = parts.hostname or ""
    unroutable = _unroutable_addresses(host)
    if unroutable:
        # No attempt could reach the vendor's server, so send no request.
        return FetchResult(
            None,
            None,
            f"{host} resolves only to {', '.join(unroutable)}",
            unroutable=tuple(unroutable),
        )
    error = "no attempt made"
    for attempt in range(attempts):
        # The scheme is checked above, so only http(s) URLs are opened.
        request = urllib.request.Request(  # noqa: S310
            url, headers={"User-Agent": _USER_AGENT}
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310  # nosec B310
                response.read(1024)
                return FetchResult(response.status, response.geturl())
        except urllib.error.HTTPError as exc:
            if exc.code not in _RETRIED_STATUSES or attempt == attempts - 1:
                return FetchResult(exc.code, exc.geturl() or url)
            error = f"HTTP {exc.code}"
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            reason = getattr(exc, "reason", exc)
            error = str(reason)
            if _is_lasting(reason):
                return FetchResult(None, None, error, lasting=True)
        time.sleep(2**attempt)
    return FetchResult(None, None, error)


def check(cited: dict[str, list[str]], fetcher: Fetcher) -> list[UrlReport]:
    """Visit and classify every cited address.

    Args:
        cited: Address -> citing files, from :func:`collect_urls`.
        fetcher: What visits an address; a test passes its own.

    Returns:
        One report per address, in the order of *cited*.
    """
    reports: list[UrlReport] = []
    for url, sources in cited.items():
        result = fetcher(url)
        reports.append(
            UrlReport(
                url=url,
                outcome=classify(url, result),
                status=result.status,
                final_url=result.final_url,
                cited_in=sources,
                error=result.error,
            )
        )
    return reports


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Read the harness folder, the report's path and ``--list``."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--harnesses-root",
        type=Path,
        default=Path("src/apothem/harnesses"),
        help="Root directory containing harness adapter packages.",
    )
    parser.add_argument(
        "--output", type=Path, default=None, help="Optional JSON report path."
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="Print the cited URLs without fetching them.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None, *, fetcher: Fetcher = fetch) -> int:
    """CLI entry point.

    Args:
        argv: The arguments without the program name; None reads the command line.
        fetcher: What sends the requests; a test passes its own.

    Returns:
        0 when no address moved or died, 2 when one did, 1 when the harness folder is
        missing.
    """
    args = _parse_args(argv)
    root: Path = args.harnesses_root
    if not root.is_dir():
        sys.stderr.write(f"harnesses root not found: {root}\n")
        return 1
    cited = collect_urls(cited_files(root), root)
    if args.list:
        for url, sources in cited.items():
            sys.stdout.write(f"{url}\t{', '.join(sources)}\n")
        return 0
    reports = check(cited, fetcher)
    failing = [r for r in reports if r.outcome in {"moved", "dead"}]
    payload = {
        "validator": "check_vendor_urls",
        "passed": not failing,
        "url_count": len(reports),
        "counts": {
            outcome: sum(1 for r in reports if r.outcome == outcome)
            for outcome in (
                "ok",
                "moved",
                "dead",
                "blocked",
                "unreachable",
                "unroutable",
            )
        },
        "urls": [asdict(report) for report in reports],
    }
    rendered = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        sys.stdout.write(rendered)
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    return 2 if failing else 0


if __name__ == "__main__":
    raise SystemExit(main())
