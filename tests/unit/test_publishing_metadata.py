"""What the registries and listing pages show about Apothem reads correctly.

The npm registry cuts a package description at 255 characters, so the 1.6.0
page stopped mid-sentence. The Marketplace builds the listing's Source and
Get Started links from the extension's ``repository.url`` as written, so a
``.git`` suffix showed on the page. The npm page does not draw Mermaid
diagrams, so the README's diagrams appeared there as code with no pointer to
a page that draws them. The Security Insights file described its release
channels and their signatures only in a comment.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[2]
# registry.npmjs.org stores at most this many characters of "description".
_NPM_DESCRIPTION_LIMIT = 255
_SITE = "https://apothem.ahmedgad.com/"


def _json(rel: str) -> dict[str, object]:
    data = json.loads((_REPO_ROOT / rel).read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _pyproject_description() -> str:
    tomllib = pytest.importorskip("tomllib")
    data = tomllib.loads((_REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return str(data["project"]["description"])


def test_npm_description_fits_the_registry_limit() -> None:
    description = str(_json("package.json")["description"])
    assert len(description) <= _NPM_DESCRIPTION_LIMIT, (
        f"package.json description is {len(description)} characters; the npm "
        f"registry keeps {_NPM_DESCRIPTION_LIMIT} and cuts the rest"
    )
    assert description.endswith("."), "the description should end on a sentence"


def test_python_summary_matches_the_npm_description() -> None:
    assert _pyproject_description() == _json("package.json")["description"]


def test_vscode_repository_url_has_no_git_suffix() -> None:
    repository = _json("vscode-extension/package.json")["repository"]
    assert isinstance(repository, dict)
    url = str(repository["url"])
    assert url.startswith("https://github.com/")
    assert not url.endswith(".git"), (
        "vsce copies repository.url into the listing's Source and Get Started "
        "links, so the suffix shows on the Marketplace page"
    )
    assert repository.get("directory") == "vscode-extension"


def _readme_diagram_tails() -> list[str]:
    text = (_REPO_ROOT / "README.md").read_text(encoding="utf-8")
    blocks = list(re.finditer(r"^```mermaid\n.*?^```\n", text, re.M | re.S))
    assert blocks, "README.md has no Mermaid diagram"
    # The paragraph right after each diagram.
    return [text[block.end() :].lstrip("\n").split("\n\n", 1)[0] for block in blocks]


@pytest.mark.parametrize(
    "tail",
    _readme_diagram_tails(),
    ids=[f"diagram-{n}" for n in range(1, len(_readme_diagram_tails()) + 1)],
)
def test_readme_diagram_points_to_a_page_with_it(tail: str) -> None:
    links = re.findall(r"\]\((https://[^)]+)\)", tail)
    assert any(link.startswith(_SITE) for link in links), (
        "the npm package page shows a Mermaid block as code; the paragraph "
        f"after it should link to the site page that covers it:\n{tail}"
    )


def _security_insights() -> dict[str, object]:
    """Return the content of ``SECURITY-INSIGHTS.yml``."""
    yaml = pytest.importorskip("yaml")
    data = yaml.safe_load(
        (_REPO_ROOT / "SECURITY-INSIGHTS.yml").read_text(encoding="utf-8")
    )
    assert isinstance(data, dict)
    return data


def test_security_insights_describes_the_release_channels() -> None:
    repository = _security_insights()["repository"]
    assert isinstance(repository, dict)
    release = repository.get("release")
    assert isinstance(release, dict), "SECURITY-INSIGHTS.yml has no repository.release"
    # Schema 2.2.0 #ReleaseDetails: automated-pipeline and at least one
    # distribution point are required; each #Link needs uri and comment.
    assert isinstance(release.get("automated-pipeline"), bool)
    points = release.get("distribution-points")
    assert isinstance(points, list)
    assert points
    uris = set()
    for point in points:
        assert set(point) == {"uri", "comment"}
        assert isinstance(point["comment"], str)
        assert point["comment"].strip()
        uris.add(point["uri"])
    for channel in (
        "https://www.npmjs.com/package/@ahmed-g-gad/apothem",
        "https://marketplace.visualstudio.com/items?itemName=ahmed-g-gad.apothem-vscode",
        "https://github.com/ahmed-g-gad/apothem/releases",
    ):
        assert channel in uris, f"distribution-points omits {channel}"
    assert str(release.get("changelog", "")).startswith("https://")
    license_block = release.get("license")
    assert isinstance(license_block, dict)
    tomllib = pytest.importorskip("tomllib")
    project = tomllib.loads(
        (_REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    )["project"]
    assert license_block["expression"] == project["license"]
    attestations = release.get("attestations")
    assert isinstance(attestations, list)
    assert attestations
    for attestation in attestations:
        assert {"name", "location", "predicate-uri"} <= set(attestation)
        assert re.match(r"^https?://\S+$", str(attestation["location"]))
