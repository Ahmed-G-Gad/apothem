# SPDX-License-Identifier: MIT

"""Sibling skills that compete for one request name each other.

A model picks a skill from its description alone. When two model-invocable
skills both match a request, each description names the sibling that owns
the neighbouring case, so the choice does not depend on which one the model
reads first. A wildcard such as ``research-*`` names no skill the model can
match, so a routing target is always a whole catalog name.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

_PKG = Path(__file__).resolve().parents[2] / "src" / "apothem"


def _source(name: str) -> Path:
    skill = _PKG / "skills" / name / "SKILL.md"
    return skill if skill.is_file() else _PKG / "commands" / f"{name}.md"


def _description(name: str) -> str:
    text = _source(name).read_text(encoding="utf-8")
    fields = yaml.safe_load(text[4 : text.index("\n---\n", 4)])
    assert isinstance(fields, dict)
    return str(fields["description"])


def _names(description: str) -> set[str]:
    return set(
        re.findall(r"(?<![\w*-])[a-z0-9]+(?:-[a-z0-9]+)+(?![\w*-])", description)
    )


#: (skill, sibling it must route to): every pair the routing review found
#: claiming the same request without naming the other. A sibling the model
#: cannot invoke (issue-lifecycle, release-readiness) is named in the body.
_ROUTES: tuple[tuple[str, str], ...] = (
    ("issue-lifecycle", "dev-toolkit"),
    ("paper-toolkit", "research-review"),
    ("research-review", "paper-toolkit"),
    ("research-proposal", "research-disseminate"),
    ("research-disseminate", "research-proposal"),
    ("threat-model-audit", "security-audit"),
    ("security-audit", "threat-model-audit"),
    ("diagram-authoring", "research-theory"),
    ("diagram-authoring", "ui-design"),
    ("research-theory", "diagram-authoring"),
    ("research-analysis", "research-design"),
    ("docs-review", "document-authoring"),
    ("supply-chain-audit", "dependency-audit"),
)


@pytest.mark.parametrize(("name", "sibling"), _ROUTES, ids=lambda v: str(v))
def test_description_routes_to_its_sibling(name: str, sibling: str) -> None:
    assert _source(sibling).is_file()
    assert sibling in _names(_description(name))


def test_no_description_routes_to_a_wildcard() -> None:
    sources = sorted(_PKG.glob("skills/*/SKILL.md")) + sorted(
        p
        for p in _PKG.glob("commands/*.md")
        if p.name not in {"README.md", "AGENTS.md"}
    )
    wild = [
        p.relative_to(_PKG).as_posix()
        for p in sources
        if re.search(
            r"\b[a-z]+-\*",
            _description(p.parent.name if p.name == "SKILL.md" else p.stem),
        )
    ]
    assert not wild


def test_reviewer_rebuttals_name_the_kind_of_reviewer() -> None:
    # 'answer the reviewers' alone matches both; the trigger says which kind.
    assert "grant reviewers" in _description("research-proposal")
    assert "journal reviewers" in _description("research-disseminate")


def test_apothem_only_perf_audit_turns_away_application_profiling() -> None:
    assert "profiling an application" in _description("perf-audit")


def test_code_review_turns_away_a_diff_or_pull_request_review() -> None:
    assert "diff or pull request" in _description("code-review")
