#!/usr/bin/env python

"""Regenerate Apothem raster assets from SVG masters.

Tooling:

    resvg  (single Rust binary, no install) — SVG -> PNG
    Pillow (pip-installable)                — PNG composition / ICO

The output set is byte-equivalent for SVG rendering (resvg follows the
same SVG 1.1 + 2 spec ImageMagick honours via librsvg/MagickWand) and
identical for the multi-resolution favicon.ico container.

Usage:
    python scripts/dev/rebuild-assets-resvg.py [--resvg /path/to/resvg.exe]
    python scripts/dev/rebuild-assets-resvg.py --check-only
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
ASSETS = REPO_ROOT / "assets"
SRC = ASSETS / "src"
SITE_PUBLIC = REPO_ROOT / "site" / "public"
VSCODE_ICON = REPO_ROOT / "vscode-extension" / "icon.png"
CODEX_PLUGIN_LOGO = REPO_ROOT / "plugins" / "apothem" / "assets" / "logo.png"
#: The dark-tile master. Every icon a host composites over a background
#: Apothem does not choose is rendered from it: the transparent light-surface
#: mark loses its slate hexagon on a dark surface (about 1.6:1 contrast).
TILE_MASTER = SRC / "apple-touch.svg"
#: Each social card: its SVG source, its PNG, and the PNG's width and height.
SOCIAL_CARDS = (
    ("og-banner.svg", "og-banner-1200x630.png", 1200, 630),
    ("twitter-card.svg", "twitter-card.png", 1200, 628),
)
#: The PNG text key that holds the SHA-256 of the SVG a card was rendered from.
SOURCE_HASH_KEY = "Source-SHA256"


def find_resvg(operator_override: str | None) -> Path:
    """Resolve the ``resvg`` binary, preferring the operator's explicit choice.

    Pre-conditions: ``operator_override`` is the ``--resvg`` value, or ``None``
    to auto-detect.

    Post-conditions: an explicit override that does not resolve to a file
    raises ``SystemExit`` rather than silently falling back — an operator who
    named a binary meant that one. Auto-detection searches ``PATH`` first, then
    the conventional per-user install locations, covering both the POSIX and
    the Windows executable names.

    Returns:
        The path of the binary.

    Raises:
        SystemExit: The given path is not a file, or no binary was found.
    """
    if operator_override:
        path = Path(operator_override)
        if not path.is_file():
            raise SystemExit(f"--resvg target not found: {path}")
        return path
    on_path = shutil.which("resvg") or shutil.which("resvg.exe")
    if on_path:
        return Path(on_path)
    candidates = [
        Path.home() / ".local" / "bin" / "resvg.exe",
        Path.home() / ".local" / "bin" / "resvg",
    ]
    for cand in candidates:
        if cand.is_file():
            return cand
    raise SystemExit(
        "resvg not found. Download from "
        "https://github.com/linebender/resvg/releases (resvg-win64.zip on Windows; "
        "resvg-linux-x86_64.tar.gz on Linux; resvg-macos.zip on macOS), extract, and "
        "place on PATH or pass --resvg <path>."
    )


def render_png(resvg: Path, svg: Path, png: Path, size: int) -> None:
    """Render `svg` to `png` at `size`x`size` pixels via resvg."""
    png.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(  # noqa: S603 -- resvg path resolved from PATH or ~/.local/bin only; argv elements are internally-derived constants (no untrusted input flows through); developer-only script not shipped at runtime
        [str(resvg), "--width", str(size), "--height", str(size), str(svg), str(png)],
        check=True,
        capture_output=True,
    )


def render_banner(resvg: Path, svg: Path, png: Path, width: int, height: int) -> None:
    """Render `svg` to `png` at exact `width`x`height` (rectangular)."""
    png.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(  # noqa: S603 -- resvg path resolved from PATH or ~/.local/bin only; argv elements are internally-derived constants (no untrusted input flows through); developer-only script not shipped at runtime
        [
            str(resvg),
            "--width",
            str(width),
            "--height",
            str(height),
            str(svg),
            str(png),
        ],
        check=True,
        capture_output=True,
    )


def source_hash(svg: Path) -> str:
    """Return the SHA-256 of *svg*, read with LF line endings."""
    return hashlib.sha256(svg.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def stamp_source_hash(png: Path, svg: Path) -> None:
    """Record in *png* which version of *svg* it shows.

    ``tests/unit/test_brand_surfaces.py`` compares the recorded hash with the
    committed SVG, so an edited source with an old PNG fails there.

    Args:
        png: The rendered file, changed in place.
        svg: The source it was rendered from.
    """
    data = png.read_bytes()
    # The text chunk goes right after IHDR: 8 signature bytes, then 4 length,
    # 4 type, 13 data and 4 checksum bytes.
    header_end = 8 + 4 + 4 + 13 + 4
    body = b"tEXt" + f"{SOURCE_HASH_KEY}\0{source_hash(svg)}".encode("latin-1")
    chunk = struct.pack(">I", len(body) - 4) + body
    chunk += struct.pack(">I", zlib.crc32(body))
    png.write_bytes(data[:header_end] + chunk + data[header_end:])


def render_social_cards(resvg: Path) -> None:
    """Render the social cards and record the source of each in its PNG.

    Args:
        resvg: The ``resvg`` binary.
    """
    for source, target, width, height in SOCIAL_CARDS:
        render_banner(resvg, SRC / source, ASSETS / target, width, height)
        stamp_source_hash(ASSETS / target, SRC / source)
        print(f"[OK] {target} ({width}x{height})")


def build_favicon_ico(resvg: Path, out: Path) -> None:
    """Build multi-resolution favicon.ico from the favicon SVG master.

    Container holds 16x16, 32x32, 48x48 layers, each rendered from the SVG at
    its own size. Pillow embeds an ``append_images`` frame only when its size is
    listed in ``sizes`` and no larger than the base image, so the largest layer
    (48x48) is the base and the smaller layers are appended.

    Args:
        resvg: The ``resvg`` binary.
        out: The ``.ico`` file to write.
    """
    with tempfile.TemporaryDirectory(prefix="apothem-favicon-") as tmp:
        tmp_path = Path(tmp)
        layers = []
        for size in (16, 32, 48):
            layer = tmp_path / f"favicon-{size}.png"
            render_png(resvg, ASSETS / "favicon.svg", layer, size)
            with Image.open(layer) as image:
                layers.append(image.copy())
        layers[2].save(
            out,
            format="ICO",
            sizes=[(16, 16), (32, 32), (48, 48)],
            append_images=[layers[0], layers[1]],
        )


def sync_runtime_svgs() -> None:
    """Copy editable SVG masters into their runtime asset locations."""
    for name in (
        "logo.svg",
        "logo-dark.svg",
        "logo-animated.svg",
        "logo-animated-light.svg",
    ):
        shutil.copy2(SRC / name, ASSETS / name)


def mirror_site_public() -> None:
    """Mirror the web-served asset subset into the Next.js public directory."""
    SITE_PUBLIC.mkdir(parents=True, exist_ok=True)
    # The light logo rasters (logo.png, logo-192/256/512.png) stay mirrored on
    # purpose even though no page or manifest names them any more: they are
    # published URLs on the live site, and an app installed from an earlier
    # manifest still points at logo-192.png and logo-512.png until the browser
    # refetches it.
    for name in (
        "logo.svg",
        "logo-dark.svg",
        "logo-animated.svg",
        "logo-animated-light.svg",
        "logo-wordmark.svg",
        "logo-wordmark-dark.svg",
        "logo.png",
        "logo-192.png",
        "logo-256.png",
        "logo-512.png",
        "logo-maskable-192.png",
        "logo-maskable-512.png",
        "logo-tile-192.png",
        "logo-tile-512.png",
        "favicon.svg",
        "favicon.ico",
        "favicon-16x16.png",
        "favicon-32x32.png",
        "apple-touch-icon-180.png",
        "og-banner-1200x630.png",
        "twitter-card.png",
        "social-preview.svg",
    ):
        shutil.copy2(ASSETS / name, SITE_PUBLIC / name)


def main() -> int:
    """Re-render the raster asset set from the SVG masters.

    Post-conditions: ``--check-only`` verifies the toolchain is resolvable and
    returns without writing any file, so CI can assert the renderer is
    available without regenerating committed assets. Otherwise every raster is
    re-rendered from its SVG master, keeping the binary assets derivable rather
    than hand-maintained.

    Returns:
        0; a failure raises or exits instead.
    """
    parser = argparse.ArgumentParser(
        description="Regenerate Apothem raster set from SVG masters via resvg."
    )
    parser.add_argument(
        "--resvg", help="Path to resvg binary; auto-detected when absent."
    )
    parser.add_argument(
        "--check-only", action="store_true", help="Verify toolchain only."
    )
    args = parser.parse_args()

    resvg = find_resvg(args.resvg)
    print(f"[OK] resvg: {resvg}")

    if args.check_only:
        return 0

    # 1) Runtime SVG set
    sync_runtime_svgs()
    print("[OK] runtime SVG set")

    # 2) Favicon set
    render_png(resvg, ASSETS / "favicon.svg", ASSETS / "favicon-16x16.png", 16)
    render_png(resvg, ASSETS / "favicon.svg", ASSETS / "favicon-32x32.png", 32)
    print("[OK] favicon-16x16.png + favicon-32x32.png")

    # 3) Apple touch icons. Rendered from the dark-tile master so the mark
    # stays legible on the opaque background iOS composites home-screen and
    # pinned-tab icons over (the transparent logo master would vanish on a
    # dark wallpaper).
    for size in (120, 144, 152, 180):
        render_png(
            resvg,
            TILE_MASTER,
            ASSETS / f"apple-touch-icon-{size}.png",
            size,
        )
    print("[OK] apple-touch-icon set (120/144/152/180)")

    # 3b) Web-app manifest `purpose: "any"` icons. Android shows them on the
    # #0f172a background_color during the install splash and on the user's
    # wallpaper on the home screen, so they come from the dark-tile master. The
    # maskable pair at 5b is a different pair of files: an "any" icon has no
    # safe zone and is cropped by a maskable mask.
    for size in (192, 512):
        render_png(resvg, TILE_MASTER, ASSETS / f"logo-tile-{size}.png", size)
    print("[OK] manifest any-purpose icon set (192/512)")

    # 4) Logo raster set (light).
    for size in (16, 32, 64, 128, 192, 256, 512, 1024):
        render_png(resvg, SRC / "logo.svg", ASSETS / f"logo-{size}.png", size)
    print("[OK] logo raster set (light; 16..1024)")

    # 5) Logo raster set (dark)
    for size in (16, 32, 64, 128, 256, 512, 1024):
        render_png(resvg, SRC / "logo-dark.svg", ASSETS / f"logo-dark-{size}.png", size)
    print("[OK] logo raster set (dark; 16..1024)")

    # 5b) Maskable PWA icons. Rendered from the dark full-bleed tile master with
    # the glyph held inside the maskable safe zone, so adaptive launchers can
    # crop the tile to any shape without clipping the mark. The transparent
    # logo masters serve the `purpose: "any"` slots; these serve `"maskable"`.
    for size in (192, 512):
        render_png(
            resvg, SRC / "icon-maskable.svg", ASSETS / f"logo-maskable-{size}.png", size
        )
    print("[OK] maskable PWA icon set (192/512)")

    # 6) Single primary raster
    render_png(resvg, SRC / "logo.svg", ASSETS / "logo.png", 256)
    print("[OK] logo.png (256)")

    # 7) Favicon ICO (multi-resolution container)
    build_favicon_ico(resvg, ASSETS / "favicon.ico")
    print("[OK] favicon.ico (16+32+48)")

    # 8) Social cards
    render_social_cards(resvg)

    # 9) Site asset mirror: copy the rendered assets into site/public/.
    mirror_site_public()
    print("[OK] site asset mirror")

    # 10) VS Code extension icon. The Marketplace listing needs a PNG of at
    # least 128 px. It sits on the dark gallery banner and on light and dark
    # editor themes, so it is the 256 px dark tile, not the transparent mark.
    render_png(resvg, TILE_MASTER, VSCODE_ICON, 256)
    print("[OK] vscode-extension/icon.png (256)")

    # 11) Codex plugin logo, named by interface.logo and interface.composerIcon
    # in plugins/apothem/.codex-plugin/plugin.json. Same dark tile, 512 px.
    render_png(resvg, TILE_MASTER, CODEX_PLUGIN_LOGO, 512)
    print("[OK] plugins/apothem/assets/logo.png (512)")

    print("\nRebuild complete. Run 'git diff --stat assets/' to review.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
