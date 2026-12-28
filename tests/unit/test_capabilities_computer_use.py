"""Every adapter declares browser and desktop control, backed by its pin.

``capabilities.yml`` carries a ``computer_use`` map with a ``browser`` and a
``desktop`` value. A ``built-in`` or ``vendor-mcp`` claim names a vendor
feature, so the pin's "Browser and Computer Use" section must hold the
evidence; ``via-mcp`` needs an MCP surface the adapter recognizes. The English
harness page says the same in one line.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

from apothem.lib.harness_registry import SUPPORTED_HARNESS_IDS, get_harness_entry

_REPO = Path(__file__).resolve().parents[2]
_HARNESSES = _REPO / "src" / "apothem" / "harnesses"
_PAGES = _REPO / "site" / "content" / "docs" / "harnesses"

_VALUES = frozenset(
    {"built-in", "vendor-mcp", "via-mcp", "not-applicable-model-backend"}
)
_SECTION = "## Browser and Computer Use"

#: The phrases each value may take on an English harness page.
_PAGE_WORDS = {
    "built-in": ("built in",),
    "vendor-mcp": ("the vendor's MCP server", "the vendor's plugins"),
    "via-mcp": ("an MCP server you add",),
}


def _package(harness_id: str) -> Path:
    return _HARNESSES / get_harness_entry(harness_id).package_key


def _capabilities(harness_id: str) -> dict[str, object]:
    raw = (_package(harness_id) / "capabilities.yml").read_text(encoding="utf-8")
    loaded = yaml.safe_load(raw)
    assert isinstance(loaded, dict)
    return loaded


def _computer_use(harness_id: str) -> dict[str, str]:
    value = _capabilities(harness_id).get("computer_use")
    assert isinstance(value, dict), f"{harness_id}: computer_use must be a map"
    return {str(k): str(v) for k, v in value.items()}


def _pin_section(harness_id: str) -> str:
    """Return the computer-use section of a harness's pin file."""
    pin = (_package(harness_id) / "STANDARD-CONVENTION-PIN.md").read_text(
        encoding="utf-8"
    )
    assert _SECTION in pin, f"{harness_id}: pin lacks {_SECTION!r}"
    body = pin.split(_SECTION, 1)[1]
    return body.split("\n## ", 1)[0]


@pytest.mark.parametrize("harness_id", SUPPORTED_HARNESS_IDS)
def test_every_adapter_declares_browser_and_desktop(harness_id: str) -> None:
    declared = _computer_use(harness_id)
    assert set(declared) == {"browser", "desktop"}, harness_id
    for surface, value in declared.items():
        assert value in _VALUES, f"{harness_id}: {surface}={value}"


@pytest.mark.parametrize("harness_id", SUPPORTED_HARNESS_IDS)
def test_pin_states_the_same_values(harness_id: str) -> None:
    declared = _computer_use(harness_id)
    section = _pin_section(harness_id)
    expected = (
        f"`computer_use` = browser **{declared['browser']}**, "
        f"desktop **{declared['desktop']}**"
    )
    assert expected in section, harness_id


@pytest.mark.parametrize("harness_id", SUPPORTED_HARNESS_IDS)
def test_vendor_claims_cite_a_vendor_page(harness_id: str) -> None:
    declared = _computer_use(harness_id)
    if not {"built-in", "vendor-mcp"} & set(declared.values()):
        return
    section = _pin_section(harness_id)
    assert re.search(r"Evidence: <https://", section), harness_id
    assert re.search(r"read \d{4}-\d{2}-\d{2}", section), harness_id


@pytest.mark.parametrize("harness_id", SUPPORTED_HARNESS_IDS)
def test_via_mcp_needs_a_recognized_mcp_surface(harness_id: str) -> None:
    declared = _computer_use(harness_id)
    if "via-mcp" not in declared.values():
        return
    caps = _capabilities(harness_id)
    section = _pin_section(harness_id)
    # The surface is either listed in mcp_servers or named in the pin line.
    assert caps.get("mcp_servers") or "MCP server" in section, harness_id


@pytest.mark.parametrize("harness_id", SUPPORTED_HARNESS_IDS)
def test_english_page_has_the_line(harness_id: str) -> None:
    page = (_PAGES / f"{harness_id}.mdx").read_text(encoding="utf-8")
    lines = [
        line
        for line in page.splitlines()
        if line.startswith("**Browser and desktop:**")
    ]
    assert len(lines) == 1, f"{harness_id}: one 'Browser and desktop' line expected"
    declared = _computer_use(harness_id)
    if declared["browser"] == "not-applicable-model-backend":
        assert "not apply" in lines[0], harness_id
        return
    for surface in ("browser", "desktop"):
        words = _PAGE_WORDS[declared[surface]]
        assert any(word in lines[0] for word in words), f"{harness_id}: {surface}"
