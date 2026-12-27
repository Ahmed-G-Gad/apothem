"""Brand surfaces read on every background and use the product name.

The VS Code extension icon and the web-app manifest's ``purpose: any`` icons
were the light-surface mark on a transparent background: a dark slate hexagon
that all but vanished on the dark Marketplace banner, the dark editor sidebar
and the dark install splash. Every icon a host composites over a background
Apothem does not choose is now an opaque dark tile.

The installed-app label, the favicon title and the Claude Code marketplace
prose spelled the product ``apothem``; the package and command identifiers keep
the lowercase form, but prose uses the name. The two social cards carried
different copy under the same tagline, and later their PNGs kept an old tool
count after the SVG sources had changed.

PNGs are decoded with the standard library so the suite needs no imaging
package.
"""

from __future__ import annotations

import hashlib
import json
import re
import struct
import zlib
from pathlib import Path

import pytest

from apothem.lib import plugin_tree
from apothem.lib.harness_registry import SUPPORTED_HARNESS_COUNT

_REPO_ROOT = Path(__file__).resolve().parents[2]
_ASSETS = _REPO_ROOT / "assets"
_SITE_PUBLIC = _REPO_ROOT / "site" / "public"
_MANIFEST = _SITE_PUBLIC / "manifest.json"
_VSCODE_ICON = _REPO_ROOT / "vscode-extension" / "icon.png"
_CODEX_LOGO = _REPO_ROOT / "plugins" / "apothem" / "assets" / "logo.png"
_MARKETPLACE = _REPO_ROOT / ".claude-plugin" / "marketplace.json"
_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# Each social card's PNG and the SVG it is rendered from.
_SOCIAL_CARDS = {
    "og-banner-1200x630.png": "og-banner.svg",
    "twitter-card.png": "twitter-card.svg",
}
# Every SVG that shows the tool count.
_COUNTED_SVGS = ("src/og-banner.svg", "src/twitter-card.svg", "social-preview.svg")
# The key the generator records the source's hash under.
_SOURCE_HASH_KEY = b"Source-SHA256"
_ONES = (
    "zero",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
    "thirteen",
    "fourteen",
    "fifteen",
    "sixteen",
    "seventeen",
    "eighteen",
    "nineteen",
)
_TENS = {2: "twenty", 3: "thirty", 4: "forty", 5: "fifty"}
# Matches the product name written in lowercase inside prose, while leaving
# identifiers alone: a path segment, a package scope or a code span.
_LOWERCASE_NAME_IN_PROSE = re.compile(r"(?<![/@`\w-])apothem(?![/`\w.-])")


def _paeth(left: int, up: int, up_left: int) -> int:
    """Return the byte that PNG's Paeth filter predicts from three neighbours."""
    estimate = left + up - up_left
    to_left, to_up, to_up_left = (
        abs(estimate - left),
        abs(estimate - up),
        abs(estimate - up_left),
    )
    if to_left <= to_up and to_left <= to_up_left:
        return left
    return up if to_up <= to_up_left else up_left


def _decode_rgba(path: Path) -> tuple[int, int, list[bytes]]:
    """Return width, height and the unfiltered scanlines of an RGBA8 PNG."""
    data = path.read_bytes()
    assert data.startswith(_PNG_SIGNATURE), f"{path.name} is not a PNG"
    offset = len(_PNG_SIGNATURE)
    header = b""
    compressed = bytearray()
    while offset < len(data):
        (length,) = struct.unpack(">I", data[offset : offset + 4])
        kind = data[offset + 4 : offset + 8]
        body = data[offset + 8 : offset + 8 + length]
        if kind == b"IHDR":
            header = body
        elif kind == b"IDAT":
            compressed += body
        offset += 12 + length
    width, height, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", header)
    assert (depth, color, interlace) == (8, 6, 0), (
        f"{path.name}: expected non-interlaced 8-bit RGBA"
    )
    raw = zlib.decompress(bytes(compressed))
    stride = width * 4
    rows: list[bytes] = []
    previous = bytearray(stride)
    for y in range(height):
        start = y * (stride + 1)
        kind = raw[start]
        line = bytearray(raw[start + 1 : start + 1 + stride])
        for x in range(stride):
            left = line[x - 4] if x >= 4 else 0
            up = previous[x]
            up_left = previous[x - 4] if x >= 4 else 0
            if kind == 1:
                line[x] = (line[x] + left) & 0xFF
            elif kind == 2:
                line[x] = (line[x] + up) & 0xFF
            elif kind == 3:
                line[x] = (line[x] + (left + up) // 2) & 0xFF
            elif kind == 4:
                line[x] = (line[x] + _paeth(left, up, up_left)) & 0xFF
        rows.append(bytes(line))
        previous = line
    return width, height, rows


def _assert_opaque_dark_tile(path: Path, min_size: int) -> None:
    """Check that the icon is square, large enough, opaque and on the dark tile."""
    width, height, rows = _decode_rgba(path)
    assert width == height, f"{path.name} is {width}x{height}, not square"
    assert width >= min_size, f"{path.name} is {width}px, below {min_size}px"
    transparent = sum(1 for row in rows for alpha in row[3::4] if alpha < 255)
    assert transparent == 0, (
        f"{path.name} has {transparent} see-through pixels; a host composites it "
        "over its own background, where the light-surface mark disappears"
    )
    # The tile is the slate-900 brand surface, so the light strokes of the
    # dark-surface mark carry the contrast whatever sits behind the icon.
    assert rows[0][0:3] == bytes.fromhex("0f172a"), (
        f"{path.name} corner is #{rows[0][0:3].hex()}, not the #0f172a tile"
    )


def test_vscode_extension_icon_is_an_opaque_dark_tile() -> None:
    package = json.loads(
        (_VSCODE_ICON.parent / "package.json").read_text(encoding="utf-8")
    )
    assert package["icon"] == "icon.png"
    # The Marketplace documents 128 px as the minimum icon size.
    _assert_opaque_dark_tile(_VSCODE_ICON, 128)


def _manifest() -> dict[str, object]:
    data = json.loads(_MANIFEST.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _any_purpose_icons() -> list[tuple[str, int]]:
    """Return the file name and size of each manifest icon for any purpose."""
    icons = _manifest()["icons"]
    assert isinstance(icons, list)
    found = []
    for icon in icons:
        if icon.get("purpose") == "any":
            size = int(str(icon["sizes"]).split("x", 1)[0])
            found.append((str(icon["src"]).rsplit("/", 1)[-1], size))
    return found


def test_manifest_lists_any_purpose_icons() -> None:
    assert {size for _, size in _any_purpose_icons()} >= {192, 512}


@pytest.mark.parametrize(
    ("name", "size"), _any_purpose_icons(), ids=lambda value: str(value)
)
def test_manifest_any_purpose_icon_is_an_opaque_dark_tile(name: str, size: int) -> None:
    # Android puts the "any" icon on the #0f172a background_color for the
    # install splash, and on the user's wallpaper on the home screen.
    for root in (_ASSETS, _SITE_PUBLIC):
        path = root / name
        width, height, _ = _decode_rgba(path)
        assert (width, height) == (size, size), f"{path} is not {size}px"
        _assert_opaque_dark_tile(path, size)


def test_codex_plugin_logo_is_an_opaque_dark_tile() -> None:
    _assert_opaque_dark_tile(_CODEX_LOGO, 256)


def test_codex_plugin_logo_matches_the_tile_icon() -> None:
    # The generator renders both from the same master at 512 px. Neither is
    # edited by hand, so a difference means one of them was.
    assert _CODEX_LOGO.read_bytes() == (_ASSETS / "logo-tile-512.png").read_bytes()


def test_installed_app_label_uses_the_product_name() -> None:
    manifest = _manifest()
    assert manifest["short_name"] == "Apothem"
    assert manifest["name"] == "Apothem"


def test_favicon_title_uses_the_product_name() -> None:
    svg = (_ASSETS / "favicon.svg").read_text(encoding="utf-8")
    title = re.search(r"<title[^>]*>([^<]*)</title>", svg)
    assert title is not None
    assert not _LOWERCASE_NAME_IN_PROSE.search(title.group(1)), title.group(1)
    assert (_SITE_PUBLIC / "favicon.svg").read_bytes() == (
        _ASSETS / "favicon.svg"
    ).read_bytes()


def _marketplace_prose() -> list[str]:
    data = json.loads(_MARKETPLACE.read_text(encoding="utf-8"))
    texts = [data["description"], data["metadata"]["description"]]
    texts += [entry["description"] for entry in data["plugins"]]
    return texts


@pytest.mark.parametrize(
    "text",
    [*_marketplace_prose(), plugin_tree.PLUGIN_DESCRIPTION],
    ids=["marketplace", "marketplace-metadata", "marketplace-entry", "plugin"],
)
def test_marketplace_prose_uses_the_product_name(text: str) -> None:
    assert not _LOWERCASE_NAME_IN_PROSE.search(text), text


def _card_body(name: str) -> list[str]:
    svg = (_ASSETS / "src" / name).read_text(encoding="utf-8")
    return re.findall(r'<text[^>]*font-size="2[0-9]"[^>]*>([^<]+)</text>', svg)


def test_social_cards_carry_the_same_copy() -> None:
    og = _card_body("og-banner.svg")
    twitter = _card_body("twitter-card.svg")
    assert og, "no body copy found in og-banner.svg"
    assert og == twitter


def _png_text(path: Path, key: bytes) -> str | None:
    """Return the value of *key* in the PNG's text chunks, or None."""
    data = path.read_bytes()
    assert data.startswith(_PNG_SIGNATURE), f"{path.name} is not a PNG"
    offset = len(_PNG_SIGNATURE)
    while offset < len(data):
        (length,) = struct.unpack(">I", data[offset : offset + 4])
        body = data[offset + 8 : offset + 8 + length]
        if data[offset + 4 : offset + 8] == b"tEXt" and body.startswith(key + b"\0"):
            return body[len(key) + 1 :].decode("latin-1")
        offset += 12 + length
    return None


@pytest.mark.parametrize(("png", "svg"), _SOCIAL_CARDS.items())
def test_social_card_png_is_rendered_from_the_committed_svg(png: str, svg: str) -> None:
    source = (_ASSETS / "src" / svg).read_bytes().replace(b"\r\n", b"\n")
    assert _png_text(_ASSETS / png, _SOURCE_HASH_KEY) == (
        hashlib.sha256(source).hexdigest()
    ), f"assets/{png} is older than its SVG; run scripts/dev/rebuild-assets-resvg.py"


@pytest.mark.parametrize("png", _SOCIAL_CARDS)
def test_site_serves_the_same_social_card(png: str) -> None:
    assert (_SITE_PUBLIC / png).read_bytes() == (_ASSETS / png).read_bytes()


def _number_word(value: int) -> str:
    if value < len(_ONES):
        return _ONES[value]
    tens, ones = divmod(value, 10)
    return _TENS[tens] + (f"-{_ONES[ones]}" if ones else "")


@pytest.mark.parametrize("name", _COUNTED_SVGS)
def test_card_counts_every_registered_tool(name: str) -> None:
    svg = (_ASSETS / name).read_text(encoding="utf-8")
    assert re.findall(r">(\d+) harnesses<", svg) == [str(SUPPORTED_HARNESS_COUNT)]
    assert re.findall(r"into ([a-z-]+) native tool", svg) == [
        _number_word(SUPPORTED_HARNESS_COUNT)
    ]


def test_antigravity_logo_draws_the_tile_master() -> None:
    """The plugin logo is square, keeps a margin and holds the master's mark."""

    def mark(svg: str) -> str:
        return svg[svg.index('<g transform="') :]

    logo = _REPO_ROOT / "src/apothem/harnesses/antigravity/templates/logo.svg"
    text = logo.read_text(encoding="utf-8")
    assert 'viewBox="-27.5 -27.5 275 275"' in text
    master = (_ASSETS / "src" / "apple-touch.svg").read_text(encoding="utf-8")
    assert mark(text) == mark(master)
