# SPDX-License-Identifier: MIT

# REUSE-IgnoreStart
"""The matcher counts the path-filtered rules a routine file read loads.

A path-filtered rule is out of the always-on budget, but a harness that matches
``paths`` globs loads it whenever a matching file is read. A rule whose globs
match ``**/*.md`` or ``**/*.py`` therefore loads in nearly every session. The
matcher reads a fixed set of generic host-project paths (``PROBE_PATHS``), sums
the loaded bytes of the scoped rules each one matches, reports the sums under
``path-loaded``, and in directory mode fails when any probe is over its
ceiling: ``MAX_PATH_LOADED_BYTES`` for ordinary files, and separate ceilings
for instruction-anchor and documentation reads.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType
from typing import Final

import pytest

_REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[3]
_MODULE_PATH: Final[Path] = (
    _REPO_ROOT / "src" / "apothem" / "conformity" / "always_on_budget_grep.py"
)
_RULES_DIR: Final[Path] = _REPO_ROOT / "src" / "apothem" / "rules"


def _load() -> ModuleType:
    """Load the matcher module via an importlib spec."""
    spec = importlib.util.spec_from_file_location(
        "always_on_budget_grep_probes", _MODULE_PATH
    )
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["always_on_budget_grep_probes"] = module
    spec.loader.exec_module(module)
    return module


_MOD: Final[ModuleType] = _load()


def _scoped(globs: str, words: int, word_len: int = 80) -> str:
    body = " ".join("w" * word_len for _ in range(words)) + "\n"
    return f'---\nname: "s"\nalwaysApply: false\npathFilter: "{globs}"\n---\n{body}'


def _run(target: Path, capsys: pytest.CaptureFixture[str]) -> tuple[int, dict]:
    code = _MOD._main(["always_on_budget_grep", str(target)])
    return code, json.loads(capsys.readouterr().out)


def test_probes_are_generic_host_files() -> None:
    probes = set(_MOD.PROBE_PATHS)
    assert {"README.md", "src/app/main.py", "package.json"} <= probes
    assert isinstance(_MOD.MAX_PATH_LOADED_BYTES, int)


def test_anchor_docs_and_nested_reads_are_probed() -> None:
    ceilings = _MOD.PROBE_CEILINGS
    assert set(ceilings) == set(_MOD.PROBE_PATHS)
    assert ceilings["packages/core/README.md"] == _MOD.MAX_PATH_LOADED_BYTES
    assert ceilings["CLAUDE.md"] == _MOD.MAX_ANCHOR_PATH_LOADED_BYTES
    assert ceilings["AGENTS.md"] == _MOD.MAX_ANCHOR_PATH_LOADED_BYTES
    assert (
        ceilings[".github/copilot-instructions.md"] == _MOD.MAX_ANCHOR_PATH_LOADED_BYTES
    )
    assert ceilings["docs/guide.md"] == _MOD.MAX_DOCS_PATH_LOADED_BYTES


def test_report_names_each_probe_and_the_ceiling(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "md.md").write_text(_scoped("**/*.md", 10), encoding="utf-8")
    _, payload = _run(tmp_path, capsys)
    assert payload["path-loaded-ceiling-bytes"] == _MOD.MAX_PATH_LOADED_BYTES
    loaded = payload["path-loaded"]
    assert set(loaded) == set(_MOD.PROBE_PATHS)
    assert loaded["README.md"]["rules"] == 1
    assert loaded["README.md"]["bytes"] > 0
    assert loaded["src/app/main.py"] == {
        "rules": 0,
        "bytes": 0,
        "ceiling": _MOD.MAX_PATH_LOADED_BYTES,
    }


def test_a_catch_all_scoped_rule_over_the_ceiling_fails(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Each rule is under the 500-word body budget and out of the always-on
    # set; together they load on every Python read.
    for name in ("a.md", "b.md", "c.md", "d.md"):
        (tmp_path / name).write_text(_scoped("**/*.py", 400), encoding="utf-8")
    code, payload = _run(tmp_path, capsys)
    assert payload["always-on-loaded"]["bytes"] == 0
    assert payload["path-loaded"]["src/app/main.py"]["bytes"] > (
        _MOD.MAX_PATH_LOADED_BYTES
    )
    assert code == _MOD.EXIT_FAIL
    assert payload["passed"] is False


def test_a_rule_scoped_to_its_own_surface_does_not_count(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    for name in ("a.md", "b.md", "c.md", "d.md"):
        (tmp_path / name).write_text(
            _scoped("**/.apothem/plans/**, **/migrations/**", 400), encoding="utf-8"
        )
    code, payload = _run(tmp_path, capsys)
    assert all(v["bytes"] == 0 for v in payload["path-loaded"].values())
    assert code == _MOD.EXIT_PASS


def test_a_single_file_never_trips_the_probe_ceiling(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rule = tmp_path / "big.md"
    rule.write_text(_scoped("**/*.py", 490, 200), encoding="utf-8")
    code, payload = _run(rule, capsys)
    assert code == _MOD.EXIT_PASS
    assert payload["path-loaded"] == {}


def test_an_anchor_read_is_held_to_its_own_ceiling(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # About 20 KB: under the anchor ceiling with one rule. Two are over the
    # anchor ceiling while still under the ordinary-file ceiling, so an anchor
    # read is held to its own, lower ceiling.
    (tmp_path / "a.md").write_text(_scoped("**/AGENTS.md", 100, 200), "utf-8")
    code, payload = _run(tmp_path, capsys)
    entry = payload["path-loaded"]["AGENTS.md"]
    assert 0 < entry["bytes"] < entry["ceiling"]
    assert code == _MOD.EXIT_PASS
    (tmp_path / "b.md").write_text(_scoped("**/AGENTS.md", 100, 200), "utf-8")
    code, payload = _run(tmp_path, capsys)
    loaded = payload["path-loaded"]["AGENTS.md"]["bytes"]
    assert _MOD.MAX_ANCHOR_PATH_LOADED_BYTES < loaded < _MOD.MAX_PATH_LOADED_BYTES
    assert code == _MOD.EXIT_FAIL


def test_anchor_reads_load_only_instruction_file_rules() -> None:
    # The general authoring rules reach CLAUDE.md, AGENTS.md and the Copilot
    # instruction file through the rule index; only the rules that govern an
    # instruction file match them.
    allowed = {
        "CLAUDE.md": {
            "host-discovery",
            "host-discovery-manifests",
            "propagation",
            "surgical-manipulation",
        },
        "AGENTS.md": {"agents-md-convention", "propagation", "surgical-manipulation"},
        ".github/copilot-instructions.md": {"propagation", "surgical-manipulation"},
    }
    for probe, names in allowed.items():
        matched = set()
        for rule in sorted(_RULES_DIR.glob("*.md")):
            frontmatter, _ = _MOD.parse_frontmatter(rule.read_text(encoding="utf-8"))
            if _MOD.is_always_on(frontmatter):
                continue
            globs = _MOD.path_globs(frontmatter)
            if globs and _MOD.glob_matches(globs, probe):
                matched.add(rule.stem)
        assert matched == names, probe


def test_glob_matching_follows_gitignore_semantics() -> None:
    match = _MOD.glob_matches
    assert match(["**/*.md"], "README.md")
    assert match(["**/docs/**"], "docs/a/b.md")
    assert not match(["**/docs/**"], "src/documents/b.md")
    assert match(["*.md"], "docs/b.md")
    assert match(["/update.*"], "update.sh")
    assert not match(["/update.*"], "src/services/update.py")
    assert match(["**/rules/**/*.md"], "rules/x.md")


def test_the_shipped_corpus_is_under_the_probe_ceiling(
    capsys: pytest.CaptureFixture[str],
) -> None:
    code, payload = _run(_RULES_DIR, capsys)
    over = {
        probe: v["bytes"]
        for probe, v in payload["path-loaded"].items()
        if v["bytes"] > v["ceiling"]
    }
    assert not over, over
    assert code == _MOD.EXIT_PASS


# REUSE-IgnoreEnd
