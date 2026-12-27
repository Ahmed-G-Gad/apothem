"""Fail the build when the site's version drifts from the engine's.

Why this check exists. The footer of the site shows visitors the ``version`` in
``site/package.json``, which is kept by hand beside the one in
``pyproject.toml``. When the two differ, nothing breaks and no test fails: the
site names a release that is not the current one. ``pyproject.toml`` decides,
and the site follows it.

Exit codes: ``0`` when the two agree, ``1`` on drift or an unreadable file.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PYPROJECT = REPO_ROOT / "pyproject.toml"
SITE_PACKAGE_JSON = REPO_ROOT / "site" / "package.json"

# Match the project's own version, not a dependency's. The [project] table's
# version is the first top-level `version = "..."` in the file.
_VERSION_RE = re.compile(r'^version\s*=\s*"([^"]+)"', re.MULTILINE)


def engine_version() -> str:
    """Return the version declared in the packaging manifest.

    Returns:
        The version in ``pyproject.toml``.

    Raises:
        SystemExit: The file declares no version.
    """
    match = _VERSION_RE.search(PYPROJECT.read_text(encoding="utf-8"))
    if match is None:
        raise SystemExit(f"check-site-version-parity: no version in {PYPROJECT}")
    return match.group(1)


def site_version() -> str:
    """Return the version the documentation site advertises.

    Returns:
        The version in ``site/package.json``.

    Raises:
        SystemExit: The file has no version, or it is not text.
    """
    payload = json.loads(SITE_PACKAGE_JSON.read_text(encoding="utf-8"))
    version = payload.get("version")
    if not isinstance(version, str):
        raise SystemExit(
            f"check-site-version-parity: no string version in {SITE_PACKAGE_JSON}"
        )
    return version


def main() -> int:
    """Compare the two versions and print the result.

    It prints the version they share, or both of them and the file to edit.

    Returns:
        0 when they agree, 1 when they differ.
    """
    engine = engine_version()
    site = site_version()

    if engine != site:
        print(
            "check-site-version-parity: DRIFT\n"
            f"  pyproject.toml      {engine}\n"
            f"  site/package.json   {site}\n"
            "  pyproject.toml is canonical; update site/package.json to match.",
            file=sys.stderr,
        )
        return 1

    print(f"check-site-version-parity: OK ({engine})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
