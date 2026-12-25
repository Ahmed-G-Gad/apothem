"""The documented ``.apothem/`` layout matches what the shipped files use.

The workspace and plan-suite layout is written down in the plans-discipline
page, the scratch rule and the plan-suite template protocol, and checked by two
validators. These tests hold the lists together, and hold every path a shipped
rule, command, skill, agent or hook cites to a place the layout names.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

from apothem.conformity import plan_suite_structure_grep as suite_grep
from apothem.conformity.workspace_tree_grep import TOP_LEVEL

_REPO = Path(__file__).resolve().parents[2]
_SRC = _REPO / "src" / "apothem"
_DOCS = _REPO / "site" / "content" / "docs" / "reference"
_PLANS_PAGE = (_DOCS / "plans-discipline.mdx").read_text(encoding="utf-8")
_TREE_PAGE = (_DOCS / "directory-tree.mdx").read_text(encoding="utf-8")
_SCRATCH = (_SRC / "rules" / "context-management-scratch.md").read_text(
    encoding="utf-8"
)
_TEMPLATE = (_SRC / "skills" / "plan-suite" / "template-protocol.md").read_text(
    encoding="utf-8"
)

_SHIPPED = sorted(
    path
    for folder in ("agents", "commands", "hooks", "rules", "skills", "templates")
    for path in (_SRC / folder).rglob("*")
    if path.suffix in {".md", ".py", ".json", ".sh"}
)

_APPENDIX_FILES = (
    "consideration-log.md",
    "potency-map.md",
    "preservation-audit.md",
    "expertise-gap-log.md",
    "question-resolution-audit.md",
)


def _block(text: str) -> str:
    """Return the fenced tree that starts at the workspace root."""
    start = text.index("```text\n<project-root>/.apothem/")
    return text[start : text.index("```", start + 3)]


def test_every_cited_workspace_path_has_a_place() -> None:
    # The per-user folder in the home directory is not a project workspace.
    cited = re.compile(r"(?<!~/)(?<!HOME/)\.apothem/([A-Za-z0-9_-][A-Za-z0-9_.-]*)")
    unknown = {
        f"{path.relative_to(_SRC).as_posix()}: .apothem/{name}"
        for path in _SHIPPED
        for name in cited.findall(path.read_text(encoding="utf-8"))
        if name.rstrip(".") not in TOP_LEVEL
    }
    assert not unknown


@pytest.mark.parametrize("page", [_PLANS_PAGE, _TREE_PAGE], ids=["plans", "tree"])
def test_both_pages_draw_every_workspace_entry(page: str) -> None:
    tree = _block(page)
    missing = [
        name for name in TOP_LEVEL if not name.startswith(".") and name not in tree
    ]
    assert not missing


def test_the_page_lists_every_suite_root_file() -> None:
    tree = _block(_PLANS_PAGE)
    missing = [name for name in suite_grep._SUITE_ROOT_SINGLETONS if name not in tree]
    assert not missing


def test_every_suite_path_a_command_uses_is_on_the_page() -> None:
    tree = _block(_PLANS_PAGE)
    entries = {
        name
        for path in _SHIPPED
        if path.relative_to(_SRC).parts[0] in {"commands", "skills"}
        for name in re.findall(
            r"\{suite\}/([A-Za-z_][A-Za-z0-9_-]*(?:/|\.md))",
            path.read_text(encoding="utf-8"),
        )
    }
    assert {"_spec/", "_inputs/", "_outputs/", "sources/"} <= entries
    assert not [name for name in sorted(entries) if name not in tree]


@pytest.mark.parametrize(
    "text",
    [_SCRATCH, _TEMPLATE, _PLANS_PAGE],
    ids=["scratch-rule", "template-protocol", "plans-page"],
)
def test_the_spec_folder_is_described_the_same_way(text: str) -> None:
    for name in ("spec.md", "mission.md", "handoff-manifest.yml", *_APPENDIX_FILES):
        assert f"`{name}`" in text or name in text, name
    for folder in suite_grep._SPEC_ALLOWED_SUBDIRS:
        assert f"`{folder}/`" in text, folder
    for verdict in ("findings", "readiness", "conformance", "closing"):
        assert f"{verdict}.md" in text, verdict
    assert re.search(r"any file\s+type", text)


def test_the_scratch_rule_names_the_validator_vocabularies() -> None:
    for name in suite_grep._INPUTS_CANONICAL_NAMES:
        assert f"`{name.removesuffix('.md')}`" in _SCRATCH
    purposes = re.search(r"purpose from `\{([^}]*)\}`", _SCRATCH)
    assert purposes is not None
    assert set(purposes.group(1).split(", ")) == suite_grep._OUTPUTS_PURPOSES


def _ignore_block(text: str) -> list[str]:
    """Return the pattern lines of the canonical ``.gitignore`` block in *text*."""
    lines = text[text.index(".apothem/*\n") :].splitlines()
    end = next(i for i, line in enumerate(lines) if line == ".apothem/**/*.log") + 1
    return [line for line in lines[:end] if not line.startswith("#")]


def test_the_ignore_block_is_the_same_everywhere() -> None:
    rule = (_SRC / "rules" / "canonical-layout.md").read_text(encoding="utf-8")
    own = (_REPO / ".gitignore").read_text(encoding="utf-8")
    page = _PLANS_PAGE[_PLANS_PAGE.index("## 6. ") :]
    block = _ignore_block(rule[rule.index("**What git keeps.**") :])
    assert _ignore_block(page) == block
    assert _ignore_block(own[own.index("# Apothem workspace") :]) == block


def test_git_keeps_state_to_resume_from_and_ignores_the_rest(tmp_path: Path) -> None:
    page = _PLANS_PAGE[_PLANS_PAGE.index("## 6. ") :]
    (tmp_path / ".gitignore").write_text(
        "\n".join(_ignore_block(page)) + "\n", encoding="utf-8"
    )
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    suite = ".apothem/plans/2026-12-25-a"
    kept = {
        ".apothem/.keep",
        ".apothem/open-items.md",
        ".apothem/signals.md",
        ".apothem/goals/g/state.md",
        ".apothem/handoffs/h.md",
        ".apothem/docs/coverage.md",
        ".apothem/memory/MEMORY.md",
        f"{suite}/PROGRESS.md",
        f"{suite}/_inputs/handoff-manifest.yml",
        f"{suite}/_outputs/verify/readiness.md",
    }
    ignored = {
        ".apothem/private/request.md",
        ".apothem/memory/records.json",
        ".apothem/adopted/2026-12-25/REPORT.md",
        ".apothem/a-later-folder/x.md",
        f"{suite}/_inputs/private/contract.pdf",
        f"{suite}/_inputs/security-audit-findings.md",
        f"{suite}/_outputs/audit-report-2026-12-25.md",
        f"{suite}/_inputs/server.pem",
        *(
            f".apothem/{name}/x.md"
            for name in ("backups", "contexts", "learning", "providers")
        ),
        *(f".apothem/{name}/x.md" for name in ("routing", "support", "traces")),
        ".apothem/ui-design/x.md",
    }
    for name in kept | ignored:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x\n", encoding="utf-8")
    listed = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard", ".apothem"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.splitlines()
    assert set(listed) == kept
