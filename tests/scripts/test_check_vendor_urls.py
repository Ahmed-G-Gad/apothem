"""Tests for the vendor URL checker over harness pins and templates."""

from __future__ import annotations

import json
import socket
import ssl
import sys
import urllib.error
from email.message import Message
from pathlib import Path

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS_DEV = _REPO_ROOT / "scripts" / "dev"
if str(_SCRIPTS_DEV) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DEV))

import check_vendor_urls as cvu  # noqa: E402


def _answers(*addresses: str) -> list[tuple[object, ...]]:
    """Return what socket.getaddrinfo() returns for *addresses*."""
    return [
        (socket.AF_INET6, socket.SOCK_STREAM, 6, "", (address, 0, 0, 0))
        if ":" in address
        else (socket.AF_INET, socket.SOCK_STREAM, 6, "", (address, 0))
        for address in addresses
    ]


@pytest.fixture(autouse=True)
def _resolve_offline(monkeypatch: pytest.MonkeyPatch) -> None:
    """Resolve every name to a documentation address, so no test looks one up."""
    monkeypatch.setattr(
        cvu.socket, "getaddrinfo", lambda *_args, **_kwargs: _answers("192.0.2.1")
    )


def _send_no_request(*_args: object, **_kwargs: object) -> object:
    raise AssertionError("fetch() sent a request")


def _harness(root: Path, name: str, pin: str, template: str | None = None) -> None:
    """Write a harness folder with the text *pin* and, if given, one template."""
    folder = root / name
    folder.mkdir()
    (folder / "STANDARD-CONVENTION-PIN.md").write_text(pin, encoding="utf-8")
    if template is not None:
        (folder / "templates").mkdir()
        (folder / "templates" / "rules.md").write_text(template, encoding="utf-8")


def test_collects_urls_from_pins_and_templates(tmp_path: Path) -> None:
    _harness(
        tmp_path,
        "alpha",
        "- vendor-doc-url: <https://docs.example.org/rules>.\n"
        "- base: `https://api.z.ai/api/anthropic`\n"
        "- placeholder: https://<your-server-url>/mcp\n",
        "See https://docs.example.org/rules, and (https://docs.example.org/mcp).\n",
    )
    _harness(tmp_path, "_shared", "https://docs.example.org/ignored\n")

    cited = cvu.collect_urls(cvu.cited_files(tmp_path), tmp_path)

    assert cited == {
        "https://docs.example.org/mcp": ["alpha/templates/rules.md"],
        "https://docs.example.org/rules": [
            "alpha/STANDARD-CONVENTION-PIN.md",
            "alpha/templates/rules.md",
        ],
    }


@pytest.mark.parametrize(
    ("url", "result", "outcome"),
    [
        ("https://a.dev/x", cvu.FetchResult(200, "https://a.dev/x/"), "ok"),
        ("https://a.dev/x", cvu.FetchResult(200, "https://a.dev/y"), "moved"),
        ("https://a.dev/", cvu.FetchResult(200, "https://a.dev/start"), "ok"),
        ("https://a.dev/x", cvu.FetchResult(404, "https://a.dev/x"), "dead"),
        ("https://a.dev/x", cvu.FetchResult(410, "https://a.dev/x"), "dead"),
        ("https://a.dev/x", cvu.FetchResult(None, None, "reset"), "unreachable"),
        ("https://a.dev/x", cvu.FetchResult(503, "https://a.dev/x"), "unreachable"),
        ("https://a.dev/x", cvu.FetchResult(501, "https://a.dev/x"), "unreachable"),
        ("https://a.dev/x", cvu.FetchResult(522, "https://a.dev/x"), "unreachable"),
        ("https://a.dev/x", cvu.FetchResult(524, "https://a.dev/x"), "unreachable"),
        (
            "https://a.dev/x",
            cvu.FetchResult(None, None, "name not known", lasting=True),
            "dead",
        ),
        ("https://a.dev/x", cvu.FetchResult(403, "https://a.dev/x"), "blocked"),
        ("https://a.dev/x", cvu.FetchResult(429, "https://a.dev/x"), "blocked"),
        (
            "https://a.dev/x",
            cvu.FetchResult(
                None, None, "a.dev resolves only to 0.0.0.1", unroutable=("0.0.0.1",)
            ),
            "unroutable",
        ),
        (
            "https://json.schemastore.org/claude-code-settings.json",
            cvu.FetchResult(
                200, "https://www.schemastore.org/claude-code-settings.json"
            ),
            "ok",
        ),
        (
            "https://json.schemastore.org/a.json",
            cvu.FetchResult(200, "https://www.schemastore.org/b.json"),
            "moved",
        ),
    ],
)
def test_classify(url: str, result: cvu.FetchResult, outcome: str) -> None:
    assert cvu.classify(url, result) == outcome


def test_fetch_refuses_non_http_schemes() -> None:
    result = cvu.fetch("file:///etc/passwd", attempts=1)
    assert result.status is None
    assert result.error == "not an http(s) URL"


def test_main_fails_on_moved_and_dead_but_not_blocked_or_unreachable(
    tmp_path: Path,
) -> None:
    root = tmp_path / "harnesses"
    root.mkdir()
    _harness(
        root,
        "alpha",
        "https://a.dev/ok https://a.dev/old https://a.dev/gone https://a.dev/bot"
        " https://a.dev/down\n",
    )
    answers = {
        "https://a.dev/ok": cvu.FetchResult(200, "https://a.dev/ok"),
        "https://a.dev/old": cvu.FetchResult(200, "https://a.dev/new"),
        "https://a.dev/gone": cvu.FetchResult(404, "https://a.dev/gone"),
        "https://a.dev/bot": cvu.FetchResult(403, "https://a.dev/bot"),
        "https://a.dev/down": cvu.FetchResult(None, None, "timed out"),
    }
    output = tmp_path / "report.json"

    rc = cvu.main(
        ["--harnesses-root", str(root), "--output", str(output)],
        fetcher=answers.__getitem__,
    )

    payload = json.loads(output.read_text(encoding="utf-8"))
    assert rc == 2
    assert payload["passed"] is False
    assert payload["counts"] == {
        "ok": 1,
        "moved": 1,
        "dead": 1,
        "blocked": 1,
        "unreachable": 1,
        "unroutable": 0,
    }
    moved = next(u for u in payload["urls"] if u["outcome"] == "moved")
    assert moved["final_url"] == "https://a.dev/new"
    assert moved["cited_in"] == ["alpha/STANDARD-CONVENTION-PIN.md"]


def test_main_passes_when_every_url_resolves(tmp_path: Path) -> None:
    _harness(tmp_path, "alpha", "https://a.dev/ok\n")
    rc = cvu.main(
        ["--harnesses-root", str(tmp_path), "--output", str(tmp_path / "r.json")],
        fetcher=lambda url: cvu.FetchResult(200, url),
    )
    assert rc == 0


def test_an_unreachable_url_alone_does_not_fail(tmp_path: Path) -> None:
    _harness(tmp_path, "alpha", "https://a.dev/down\n")
    output = tmp_path / "r.json"
    rc = cvu.main(
        ["--harnesses-root", str(tmp_path), "--output", str(output)],
        fetcher=lambda url: cvu.FetchResult(None, None, "timed out"),
    )
    payload = json.loads(output.read_text(encoding="utf-8"))
    assert rc == 0
    assert payload["passed"] is True
    assert payload["counts"]["unreachable"] == 1


def test_an_unroutable_host_is_reported_without_a_request_or_a_failure(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _harness(tmp_path, "alpha", "https://a.dev/one https://a.dev/two\n")
    monkeypatch.setattr(
        cvu.socket, "getaddrinfo", lambda *_args, **_kwargs: _answers("0.0.0.1")
    )
    monkeypatch.setattr(cvu.urllib.request, "urlopen", _send_no_request)
    output = tmp_path / "r.json"

    rc = cvu.main(["--harnesses-root", str(tmp_path), "--output", str(output)])

    payload = json.loads(output.read_text(encoding="utf-8"))
    assert rc == 0
    assert payload["passed"] is True
    assert payload["counts"]["unroutable"] == 2
    assert [(u["outcome"], u["error"]) for u in payload["urls"]] == [
        ("unroutable", "a.dev resolves only to 0.0.0.1"),
        ("unroutable", "a.dev resolves only to 0.0.0.1"),
    ]


def test_missing_root_returns_error(tmp_path: Path) -> None:
    assert cvu.main(["--harnesses-root", str(tmp_path / "absent")]) == 1


@pytest.mark.parametrize(
    ("reason", "lasting"),
    [
        pytest.param(
            socket.gaierror(socket.EAI_NONAME, "not known"), True, id="nxdomain"
        ),
        pytest.param(
            socket.gaierror(socket.EAI_AGAIN, "try again"), False, id="dns-again"
        ),
        pytest.param(ssl.SSLCertVerificationError("expired"), True, id="certificate"),
        pytest.param(TimeoutError("timed out"), False, id="timeout"),
        pytest.param(ConnectionRefusedError("refused"), False, id="refused"),
    ],
)
def test_fetch_tells_a_lasting_failure_from_a_passing_one(
    monkeypatch: pytest.MonkeyPatch, reason: BaseException, lasting: bool
) -> None:
    def fail(*_args: object, **_kwargs: object) -> object:
        raise urllib.error.URLError(reason)

    monkeypatch.setattr(cvu.urllib.request, "urlopen", fail)
    monkeypatch.setattr(cvu.time, "sleep", lambda _seconds: None)

    result = cvu.fetch("https://a.dev/x", attempts=2)

    assert result.status is None
    assert result.lasting is lasting
    assert cvu.classify("https://a.dev/x", result) == (
        "dead" if lasting else "unreachable"
    )


@pytest.mark.parametrize(("code", "calls"), [(522, 3), (524, 3), (501, 1)])
def test_fetch_retries_the_server_errors_an_outage_produces(
    monkeypatch: pytest.MonkeyPatch, code: int, calls: int
) -> None:
    seen: list[int] = []

    def fail(*_args: object, **_kwargs: object) -> object:
        seen.append(code)
        raise urllib.error.HTTPError("https://a.dev/x", code, "error", Message(), None)

    monkeypatch.setattr(cvu.urllib.request, "urlopen", fail)
    monkeypatch.setattr(cvu.time, "sleep", lambda _seconds: None)

    result = cvu.fetch("https://a.dev/x", attempts=3)

    assert len(seen) == calls
    assert result.status == code
    assert cvu.classify("https://a.dev/x", result) == "unreachable"


@pytest.mark.parametrize(
    "addresses",
    [
        pytest.param(("0.0.0.1",), id="this-network"),
        pytest.param(("0.0.0.0",), id="unspecified-v4"),  # noqa: S104  # a DNS answer
        pytest.param(("0.255.255.255",), id="top-of-range"),
        pytest.param(("::",), id="unspecified-v6"),
        pytest.param(("::", "0.0.0.1"), id="both-families"),
    ],
)
def test_fetch_sends_no_request_when_no_server_can_hold_the_address(
    monkeypatch: pytest.MonkeyPatch, addresses: tuple[str, ...]
) -> None:
    monkeypatch.setattr(
        cvu.socket, "getaddrinfo", lambda *_args, **_kwargs: _answers(*addresses)
    )
    monkeypatch.setattr(cvu.urllib.request, "urlopen", _send_no_request)

    result = cvu.fetch("https://a.dev/x")

    expected = tuple(sorted(addresses))
    assert result.unroutable == expected
    assert result.error == f"a.dev resolves only to {', '.join(expected)}"
    assert cvu.classify("https://a.dev/x", result) == "unroutable"


@pytest.mark.parametrize(
    "answers",
    [
        pytest.param(_answers("0.0.0.1", "192.0.2.1"), id="one-usable-address"),
        pytest.param(_answers("1.0.0.0"), id="next-to-the-range"),
        pytest.param(_answers("::1"), id="loopback-v6"),
        pytest.param(socket.gaierror(socket.EAI_NONAME, "not known"), id="no-name"),
    ],
)
def test_fetch_requests_a_host_unless_every_address_is_unroutable(
    monkeypatch: pytest.MonkeyPatch,
    answers: list[tuple[object, ...]] | socket.gaierror,
) -> None:
    def resolve(*_args: object, **_kwargs: object) -> list[tuple[object, ...]]:
        if isinstance(answers, socket.gaierror):
            raise answers
        return answers

    sent: list[str] = []

    def refuse(request: urllib.request.Request, **_kwargs: object) -> object:
        sent.append(request.full_url)
        raise urllib.error.URLError(ConnectionRefusedError("refused"))

    monkeypatch.setattr(cvu.socket, "getaddrinfo", resolve)
    monkeypatch.setattr(cvu.urllib.request, "urlopen", refuse)
    monkeypatch.setattr(cvu.time, "sleep", lambda _seconds: None)

    result = cvu.fetch("https://a.dev/x", attempts=1)

    assert sent == ["https://a.dev/x"]
    assert result.unroutable == ()
    assert cvu.classify("https://a.dev/x", result) == "unreachable"
