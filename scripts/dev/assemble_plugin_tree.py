"""Assemble the two committed Claude Code plugin folders.

``plugins/claude-code/`` is the full plugin, which this repository's own
marketplace serves. ``plugins/claude-directory/`` is the smaller, text-only
edition Claude's plugin directory lists; :mod:`directory_edition` derives it from
the full plugin and :mod:`check_directory_rules` holds it to the directory's
rules.

The repository is not itself a shippable plugin package. Claude Cowork caps a
plugin package at 5,000 files; this repository carries over 9,000 tracked
files, and ``site/`` (the documentation site) and ``tests/`` together account
for more than 60% of them.
Neither is plugin content. Claude Code clones a marketplace locally and applies
no file cap, so a marketplace whose plugin ``source`` is the repository root
installs there and fails in Cowork.

A plugin package has no way to leave files out: there is no ``.pluginignore``
and no ``exclude`` field in the manifest. So the plugin needs a root that holds
plugin content and nothing else. This script writes that root with
:mod:`apothem.lib.plugin_tree`: the catalog at the top, and an exact copy of the
engine under ``lib/apothem``.

The output is committed so a git-source marketplace can resolve
``"source": "./plugins/claude-code"`` directly from a clone, and so the directory
can read its edition. ``--check`` re-runs the assembly into a scratch directory
and diffs it against the committed folders, so the commit can never drift from
the generator.

Usage::

    python scripts/dev/assemble_plugin_tree.py            # write both folders
    python scripts/dev/assemble_plugin_tree.py --check    # fail on drift
"""

from __future__ import annotations

import argparse
import filecmp
import shutil
import sys
import tempfile
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]

# Vendored dependencies first, then the engine — the same order bin/apothem.mjs
# puts on PYTHONPATH. plugin_tree imports jsonschema, and the CI job that runs
# this check does so before installing the release toolchain, so resolving the
# import through site-packages would make the gate depend on whatever the runner
# happens to have. The engine ships its dependencies precisely so it can run from
# a bare checkout; use them.
for _path in (_REPO_ROOT / "src" / "apothem" / "_vendor", _REPO_ROOT / "src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_directory_rules  # noqa: E402
import directory_edition  # noqa: E402

from apothem.lib.plugin_tree import assemble_plugin_tree  # noqa: E402

#: Source package the plugin tree is assembled from.
SRC_ROOT = _REPO_ROOT / "src" / "apothem"

#: Committed plugin root. Named for the harness whose plugin surface it is —
#: the sibling ``plugins/apothem/`` is Codex's surface (a root ``plugin.json``
#: plus a ``.codex-plugin`` fallback), a different manifest format for a
#: different host.
PLUGIN_ROOT = _REPO_ROOT / "plugins" / "claude-code"

#: Committed text-only edition for Claude's plugin directory. The directory ties
#: a listing to this path for good, so the folder is not renamed.
DIRECTORY_ROOT = _REPO_ROOT / "plugins" / "claude-directory"

#: The 1024 px logo shipped as the plugin's directory-listing icon. Named here
#: rather than left to the assembler's checkout lookup, so a moved or renamed
#: logo fails the assembly instead of silently dropping the icon.
ICON_SOURCE = _REPO_ROOT / "assets" / "logo-1024.png"


def _relative_paths(root: Path) -> set[str]:
    """Return every file under ``root`` as a POSIX path relative to it."""
    return {
        path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()
    }


def _diff(expected: Path, actual: Path) -> list[str]:
    """Return human-readable drift lines between two assembled trees.

    Args:
        expected: Freshly assembled reference tree.
        actual: The committed tree under test.

    Returns:
        One line per drifted path, empty when the trees match byte for byte.
    """
    expected_files = _relative_paths(expected)
    actual_files = _relative_paths(actual)

    lines = [
        f"missing from commit: {rel}" for rel in sorted(expected_files - actual_files)
    ]
    lines += [
        f"not in generator:   {rel}" for rel in sorted(actual_files - expected_files)
    ]
    lines += [
        f"content differs:    {rel}"
        for rel in sorted(expected_files & actual_files)
        if not filecmp.cmp(expected / rel, actual / rel, shallow=False)
    ]
    return lines


def _report_drift(expected: Path, committed: Path) -> bool:
    """Print how *committed* differs from *expected*; return whether it does."""
    rel_root = committed.relative_to(_REPO_ROOT).as_posix()
    if not committed.is_dir():
        print(f"error: {rel_root} is missing", file=sys.stderr)
        return True
    drift = _diff(expected, committed)
    if not drift:
        print(f"plugin folder in sync: {rel_root}")
        return False
    print(
        f"error: {rel_root} has drifted from the generator ({len(drift)} path(s)):",
        file=sys.stderr,
    )
    for line in drift:
        print(f"  {line}", file=sys.stderr)
    return True


def _check() -> int:
    """Assemble into a scratch dir and report drift against the commit."""
    with tempfile.TemporaryDirectory() as tmp:
        full = assemble_plugin_tree(
            SRC_ROOT, Path(tmp) / "claude-code", icon_source=ICON_SOURCE
        )
        edition = directory_edition.build(
            SRC_ROOT, full, Path(tmp) / "claude-directory"
        )
        drifted = [
            _report_drift(full, PLUGIN_ROOT),
            _report_drift(edition, DIRECTORY_ROOT),
        ]
    if any(drifted):
        print(
            "\nregenerate and commit:\n  python scripts/dev/assemble_plugin_tree.py",
            file=sys.stderr,
        )
        return 1
    return _directory_findings()


def _directory_findings() -> int:
    """Print each directory rule the committed edition breaks; ``1`` when any."""
    findings = check_directory_rules.check(DIRECTORY_ROOT)
    for finding in findings:
        print(f"error: {finding}", file=sys.stderr)
    return 1 if findings else 0


def _write() -> int:
    """Write both plugin folders and check the directory edition's rules."""
    # Remove first so a catalog member deleted upstream cannot survive as a
    # stale file: assemble_plugin_tree replaces the directories it owns, but a
    # path it no longer emits would otherwise persist from an earlier run.
    if PLUGIN_ROOT.exists():
        shutil.rmtree(PLUGIN_ROOT)
    assemble_plugin_tree(SRC_ROOT, PLUGIN_ROOT, icon_source=ICON_SOURCE)
    directory_edition.build(SRC_ROOT, PLUGIN_ROOT, DIRECTORY_ROOT)

    for root in (PLUGIN_ROOT, DIRECTORY_ROOT):
        files = _relative_paths(root)
        total = sum((root / rel).stat().st_size for rel in files)
        print(
            f"assembled {root.relative_to(_REPO_ROOT).as_posix()}: "
            f"{len(files)} files, {total / 1024 / 1024:.1f} MB"
        )
    return _directory_findings()


def main(argv: list[str] | None = None) -> int:
    """Entry point.

    Args:
        argv: Argument vector, or ``None`` to read ``sys.argv``.

    Returns:
        ``0`` on success, ``1`` when ``--check`` finds drift or the directory
        edition breaks one of the directory's rules.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify the committed folders match the generator; do not write.",
    )
    args = parser.parse_args(argv)
    return _check() if args.check else _write()


if __name__ == "__main__":
    raise SystemExit(main())
