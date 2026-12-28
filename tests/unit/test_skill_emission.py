"""What a harness's ``SKILL.md`` holds beyond the source: its own keys and wording."""

from __future__ import annotations

from pathlib import Path

import yaml

from apothem.harnesses._shared.install_driver_skill_emission import (
    HERMES_MANUAL_LEAD,
    _native_skill_emission,
)
from apothem.lib.frontmatter import split_frontmatter

_SKILLS = sorted(
    (Path(__file__).resolve().parents[2] / "src/apothem/skills").glob("*/SKILL.md")
)


def _emitted(harness: str, path: Path) -> tuple[dict[str, object], str]:
    """Return the fields and the body a harness gets for the skill at *path*."""
    text, _ = _native_skill_emission(harness, path.read_text(encoding="utf-8"))
    parts = split_frontmatter(text)
    assert parts is not None
    return yaml.safe_load(parts[0].strip().strip("-")), parts[1]


def _source(path: Path) -> tuple[dict[str, object], str]:
    parts = split_frontmatter(path.read_text(encoding="utf-8"))
    assert parts is not None
    return yaml.safe_load(parts[0].strip().strip("-")), parts[1]


def test_qwen_code_gets_no_tool_list() -> None:
    """A tool list there is a grant for the session and blocks a one-shot run."""
    listed = 0
    for path in _SKILLS:
        source, source_body = _source(path)
        fields, body = _emitted("qwen_code", path)
        listed += "allowed-tools" in source
        assert not {"allowed-tools", "allowedTools"} & fields.keys(), path
        assert fields["description"] == source["description"]
        assert body == source_body
    assert listed


def test_hermes_reads_first_that_a_manual_skill_is_manual() -> None:
    """Hermes shows the model the first 60 characters of each description."""
    manual = 0
    for path in _SKILLS:
        source, _ = _source(path)
        fields, _ = _emitted("hermes", path)
        description = str(fields["description"])
        if source["disable-model-invocation"]:
            manual += 1
            assert description == HERMES_MANUAL_LEAD + str(source["description"])
        else:
            assert description == source["description"]
    assert manual
    assert len(HERMES_MANUAL_LEAD) < 60
