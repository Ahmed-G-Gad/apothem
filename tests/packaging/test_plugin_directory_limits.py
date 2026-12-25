"""The repository stays within the limits of Claude's plugin directory.

The directory's validation stops, before it reports anything, on a repository
with 10,000 or more files and folders, on one over 50 MiB as an archive or
256 MiB unpacked, on a plugin file of 5 MiB or more, and on a refused
attribute in any ``.gitattributes`` file
(https://claude.com/docs/plugins/pre-submission-checklist, read 2026-12-25).
"""

from __future__ import annotations

import shutil
import subprocess
import zlib
from pathlib import Path, PurePosixPath
from typing import Final

import pytest

from apothem.conformity.gitattributes_presence_grep import REFUSED_ATTRIBUTES

_REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
_MIB: Final[int] = 1024 * 1024

#: The directory's limits.
_MAX_ENTRIES: Final[int] = 10_000
_MAX_ARCHIVE_BYTES: Final[int] = 50 * _MIB
_MAX_UNPACKED_BYTES: Final[int] = 256 * _MIB
_MAX_PLUGIN_FILE_BYTES: Final[int] = 5 * _MIB

#: Entries kept free, so this test fails while there is still room to act.
_ENTRY_HEADROOM: Final[int] = 500


@pytest.fixture(scope="module")
def files() -> list[str]:
    """Every file a commit of this work tree would hold."""
    git = shutil.which("git")
    if git is None or not (_REPO_ROOT / ".git").exists():
        pytest.skip("needs a git checkout of the repository")
    listed = subprocess.run(
        [
            git,
            "-C",
            str(_REPO_ROOT),
            "ls-files",
            "-z",
            "--cached",
            "--others",
            "--exclude-standard",
        ],
        check=True,
        capture_output=True,
    ).stdout.decode("utf-8", errors="surrogateescape")
    return sorted(
        {path for path in listed.split("\0") if path and (_REPO_ROOT / path).is_file()}
    )


def test_the_tree_has_room_under_the_entry_limit(files: list[str]) -> None:
    folders = {
        parent
        for path in files
        for parent in PurePosixPath(path).parents
        if parent != PurePosixPath(".")
    }
    entries = len(files) + len(folders)
    assert entries < _MAX_ENTRIES - _ENTRY_HEADROOM, (
        f"{len(files)} files and {len(folders)} folders: store generated files "
        "in fewer, larger ones, as tests/_shared/golden_bundle.py does"
    )


def test_the_tree_is_under_the_size_limits(files: list[str]) -> None:
    unpacked = 0
    packed = 0
    for path in files:
        content = (_REPO_ROOT / path).read_bytes()
        unpacked += len(content)
        packed += len(zlib.compress(content, level=1))
    assert unpacked < _MAX_UNPACKED_BYTES
    assert packed < _MAX_ARCHIVE_BYTES


def test_every_plugin_file_is_under_the_file_limit(files: list[str]) -> None:
    plugin = [path for path in files if path.startswith("plugins/claude-code/")]
    assert plugin
    assert [
        path
        for path in plugin
        if (_REPO_ROOT / path).stat().st_size >= _MAX_PLUGIN_FILE_BYTES
    ] == []


def test_no_gitattributes_file_names_a_refused_attribute(files: list[str]) -> None:
    # The name stays out of comments too: the directory's page does not say
    # whether its check reads whole lines or attributes.
    found = [path for path in files if PurePosixPath(path).name == ".gitattributes"]
    assert ".gitattributes" in found
    named = {
        (path, name)
        for path in found
        for name in REFUSED_ATTRIBUTES
        if name in (_REPO_ROOT / path).read_text(encoding="utf-8")
    }
    assert named == set()
