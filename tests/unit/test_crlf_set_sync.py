"""Drift guard: three repo-root files name the same set of CRLF files.

Batch files are committed with CRLF. ``.gitattributes`` turns Git's conversion
off for them (``-text``), ``.editorconfig`` tells editors to save them with
CRLF, and the two ``mixed-line-ending`` hooks in ``.pre-commit-config.yaml``
keep them in CRLF and every other file in LF. The three sets drifted once, so
an editor saved a file as CRLF and a hook reverted it. This guard fails when
any one of the three changes alone, or when a batch file is staged with LF.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Final

import pytest
import yaml

_REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]

# ``*.ext  -text`` in .gitattributes.
_GITATTRIBUTES_CRLF_RE: Final[re.Pattern[str]] = re.compile(
    r"^\*\.(\w+)\s+-text$", re.MULTILINE
)
# ``*.ext`` patterns anywhere in .gitattributes, used to probe the exclude regex.
_GITATTRIBUTES_EXT_RE: Final[re.Pattern[str]] = re.compile(
    r"^\*\.(\w+)\s", re.MULTILINE
)
# ``[*.ext]`` or ``[*.{a,b}]`` editorconfig section headers.
_EDITORCONFIG_SECTION_RE: Final[re.Pattern[str]] = re.compile(
    r"^\[\*\.(?:\{([\w,]+)\}|(\w+))\]$"
)


def _gitattributes_crlf() -> set[str]:
    text = (_REPO_ROOT / ".gitattributes").read_text(encoding="utf-8")
    return set(_GITATTRIBUTES_CRLF_RE.findall(text))


def _editorconfig_crlf() -> set[str]:
    crlf: set[str] = set()
    section: list[str] = []
    for raw in (_REPO_ROOT / ".editorconfig").read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("["):
            match = _EDITORCONFIG_SECTION_RE.match(line)
            section = (match.group(1) or match.group(2)).split(",") if match else []
        elif line.replace(" ", "") == "end_of_line=crlf":
            crlf.update(section)
    return crlf


def _mixed_line_ending_hooks() -> dict[str, dict[str, Any]]:
    """The ``mixed-line-ending`` hooks, by the ending each one writes."""
    config = yaml.safe_load(
        (_REPO_ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8")
    )
    hooks: dict[str, dict[str, Any]] = {}
    for repo in config["repos"]:
        for hook in repo["hooks"]:
            if hook["id"] == "mixed-line-ending":
                (fix,) = hook["args"]
                hooks[fix.removeprefix("--fix=")] = hook
    return hooks


def test_editorconfig_crlf_set_matches_gitattributes() -> None:
    """Editors save with CRLF exactly the files committed with CRLF."""
    gitattributes = _gitattributes_crlf()
    editorconfig = _editorconfig_crlf()
    assert gitattributes, ".gitattributes sets -text on no extension"
    assert editorconfig == gitattributes, (
        f"CRLF sets differ: .gitattributes={sorted(gitattributes)}, "
        f".editorconfig={sorted(editorconfig)}"
    )


def test_mixed_line_ending_hooks_split_at_the_crlf_set() -> None:
    """The LF hook skips every CRLF extension, and the CRLF hook takes them."""
    hooks = _mixed_line_ending_hooks()
    assert set(hooks) == {"lf", "crlf"}
    skipped_by_lf = re.compile(hooks["lf"]["exclude"])
    taken_by_crlf = re.compile(hooks["crlf"]["files"])
    crlf = _gitattributes_crlf()
    text = (_REPO_ROOT / ".gitattributes").read_text(encoding="utf-8")
    probes = (
        set(_GITATTRIBUTES_EXT_RE.findall(text))
        | _editorconfig_crlf()
        | {"psd1", "psm1"}
    )
    for pattern in (skipped_by_lf, taken_by_crlf):
        matched = {ext for ext in probes if pattern.search(f"dir/file.{ext}")}
        assert matched == crlf, (
            f"{pattern.pattern!r} matches {sorted(matched)}; "
            f".gitattributes CRLF set is {sorted(crlf)}"
        )


def test_staged_batch_files_hold_only_crlf() -> None:
    """Git converts nothing for these files, so their own bytes must be CRLF."""
    git = shutil.which("git")
    if git is None or not (_REPO_ROOT / ".git").exists():
        pytest.skip("needs a git checkout")
    patterns = [f"*.{ext}" for ext in sorted(_gitattributes_crlf())]
    listing = subprocess.run(
        [git, "ls-files", "--eol", "--", *patterns],
        cwd=_REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout.splitlines()
    assert listing, f"no tracked file matches {patterns}"
    wrong = [line for line in listing if not line.startswith("i/crlf ")]
    assert wrong == []
