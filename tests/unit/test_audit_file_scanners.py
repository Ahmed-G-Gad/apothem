"""The audit scanners that read each inventoried file: what each one reports.

Every test builds a small tree and an inventory of it, runs the scanner's own
``main`` and reads the JSON it writes.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path

import pytest

from apothem.audit import (
    check_links,
    scan_drift_features,
    scan_frontmatter,
    scan_secrets_pii,
)

_Scan = Callable[..., list[tuple[str, int, str]]]


@pytest.fixture
def scan(tmp_path: Path) -> _Scan:
    """Return a function that scans *files* as one class and returns the hits."""

    def run(
        main: Callable[[list[str]], int],
        files: dict[str, str],
        *extra: str,
        cls: str = "docs",
    ) -> list[tuple[str, int, str]]:
        for name, text in files.items():
            target = tmp_path / "tree" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        inventory = tmp_path / "inventory.json"
        records = [{"path": name, "class": cls} for name in files]
        inventory.write_text(json.dumps({"files": records}), encoding="utf-8")
        output = tmp_path / "out" / "hits.json"
        code = main(
            [
                *("--inventory", str(inventory)),
                *("--root", str(tmp_path / "tree")),
                *("--output", str(output)),
                *extra,
            ]
        )
        assert code == 0
        hits = json.loads(output.read_text(encoding="utf-8"))["hits"]
        return [(hit["file"], hit["line"], hit["signal"]) for hit in hits]

    return run


@pytest.mark.parametrize(
    "main",
    [
        check_links.main,
        scan_drift_features.main,
        scan_frontmatter.main,
        scan_secrets_pii.main,
    ],
)
def test_a_missing_inventory_is_an_error(
    main: Callable[[list[str]], int],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["--inventory", str(tmp_path / "none.json")]) == 1
    assert "inventory not found" in capsys.readouterr().err


def _agent(name: str, *, order: str = "name description") -> str:
    values = {"name": name, "description": f"{name} text"}
    keys = "".join(f"{key}: {values[key]}\n" for key in order.split())
    return f"---\n{keys}---\nBody\n"


_SIBLINGS = {f"agents/a{number}.md": _agent(f"a{number}") for number in range(8)}


@pytest.mark.parametrize(
    ("text", "signals"),
    [
        ("Body only\n", ["frontmatter-absent"]),
        (_agent("x", order="description name"), ["frontmatter-key-order-drift"]),
        ("---\nname: x\n---\n", ["frontmatter-missing-required: description"]),
        (
            "---\nname: x\ndescription: ''\n---\n",
            ["frontmatter-empty-required-value: description"],
        ),
        (
            "---\nname: x\ndescription: y\n  nested: z\n---\n",
            [],
        ),
        (
            "---\nname: x\ndescription: y\n",
            ["frontmatter-non-yaml-or-malformed: malformed"],
        ),
        (
            "+++\ntitle = 'x'\n+++\n",
            [
                "frontmatter-non-yaml-or-malformed: +++",
                "frontmatter-missing-required: description",
                "frontmatter-missing-required: name",
            ],
        ),
    ],
)
def test_frontmatter_is_compared_with_its_siblings(
    scan: _Scan, text: str, signals: list[str]
) -> None:
    hits = scan(
        scan_frontmatter.main, {**_SIBLINGS, "agents/odd.md": text}, cls="agent"
    )
    assert [signal for _, _, signal in hits] == signals
    assert {name for name, _, _ in hits} <= {"agents/odd.md"}


def test_frontmatter_of_a_class_that_carries_none_is_not_checked(scan: _Scan) -> None:
    files = {**_SIBLINGS, "rules/x.md": "no block\n"}
    assert scan(scan_frontmatter.main, files, cls="docs") == []


# Built from parts, so no secret scanner takes this file for a leak.
_AWS_KEY = "AKIA" + "ABCDEFGHIJKLMNOP"
_PRIVATE_KEY = "-----BEGIN " + "RSA KEY-----"


def test_secrets_addresses_and_home_paths_are_reported_with_their_line(
    scan: _Scan,
) -> None:
    text = "\n".join(
        [
            "nothing here",
            f"key {_AWS_KEY}",
            _PRIVATE_KEY,
            "write to someone@example.com or " + scan_secrets_pii.BANNER_EMAIL,
            "see /home/alice/notes and C:\\Users\\Gad\\notes",
        ]
    )
    assert scan(scan_secrets_pii.main, {"rules/x.md": text}) == [
        ("rules/x.md", 2, "secret-candidate: aws-access-key-id"),
        ("rules/x.md", 3, "secret-candidate: private-key-block"),
        ("rules/x.md", 4, "non-banner-email: someone@example.com"),
        ("rules/x.md", 5, "non-operator-home-path: /home/alice/"),
        ("rules/x.md", 5, "operator-home-path: C:\\Users\\Gad\\"),
    ]


def test_secrets_in_a_class_that_is_not_shared_are_not_reported(scan: _Scan) -> None:
    files = {"memory/x.md": f"key {_AWS_KEY}\n"}
    assert scan(scan_secrets_pii.main, files, cls="memory") == []


def test_a_listed_token_is_reported_on_each_line_that_has_it(
    scan: _Scan, tmp_path: Path
) -> None:
    tokens = tmp_path / "tokens.txt"
    tokens.write_text("# old names\n\nold-model\n", encoding="utf-8")
    files = {"rules/x.md": "old-model\nnew\nuse old-model\n"}
    signal = "deprecated-feature-reference: old-model"
    args = ("--tokens", str(tokens))
    assert scan(scan_drift_features.main, files, *args) == [
        ("rules/x.md", 1, signal),
        ("rules/x.md", 3, signal),
    ]
    tokens.unlink()
    assert scan(scan_drift_features.main, files, *args) == []


def test_only_links_that_lead_nowhere_are_reported(scan: _Scan) -> None:
    text = "\n".join(
        [
            "# First part",
            "[ok](#first-part) [ok](other.md) [ok](/rules/other.md#its-title)",
            "[gone](#second-part)",
            "[gone](missing.md)",
            "[gone](other.md#no-title)",
            "```",
            "[in code](missing.md)",
            "```",
            "[mail](mailto:x@example.com) [web](https://example.com/x)",
        ]
    )
    files = {"rules/x.md": text, "rules/other.md": "```\n# code\n```\n## Its title\n"}
    assert scan(check_links.main, files) == [
        ("rules/x.md", 3, "broken-internal-anchor: #second-part"),
        ("rules/x.md", 4, "broken-internal-path: missing.md"),
        ("rules/x.md", 5, "broken-internal-anchor: other.md#no-title"),
    ]


def test_web_links_are_probed_only_on_request(
    scan: _Scan, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    replies = {"https://a.test/ok": 200, "https://a.test/gone": 404}
    probed: list[str] = []

    def probe(url: str, _timeout: float) -> int | None:
        probed.append(url)
        return replies.get(url)

    monkeypatch.setattr(check_links, "_check_external", probe)
    allowed = tmp_path / "allow.md"
    allowed.write_text("# skip\nskip.test\n", encoding="utf-8")
    files = {
        "rules/x.md": "[a](https://a.test/ok) [b](https://a.test/gone)\n"
        "<https://down.test> [c](https://skip.test/x) [d](mailto:x@example.com)\n"
    }
    args = ("--allowlist", str(allowed))
    assert scan(check_links.main, files, *args) == []
    assert probed == []
    assert scan(check_links.main, files, *args, "--check-external") == [
        ("rules/x.md", 1, "broken-external: https://a.test/gone (status=404)"),
        ("rules/x.md", 2, "broken-external: https://down.test (status=no-response)"),
    ]
    assert probed == [*replies, "https://down.test"]
