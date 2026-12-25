"""The compaction messages and memory rules say what the code does.

These files are read by the model, so a wrong path in them sends work to the
wrong place. The tests pin three facts: with no plan suite the pre-compaction
step writes into the project, never a harness configuration folder, and the
compaction messages name the harnesses that register them; the memory rule
names the store each harness uses and the engine's shared store; and the
scratch companion's path filter holds every glob its text lists.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

_SRC = Path(__file__).resolve().parents[2] / "src" / "apothem"
_MESSAGES = _SRC / "hooks" / "messages"
_RULES = _SRC / "rules"


def _flat(path: Path) -> str:
    return re.sub(r"\s+", " ", path.read_text(encoding="utf-8"))


def _body(path: Path) -> str:
    """The model-facing text: everything above the ``## Bindings`` section."""
    return _flat(path).split("## Bindings", 1)[0]


def test_precompact_never_sends_notes_to_a_harness_config_folder() -> None:
    body = _body(_MESSAGES / "precompact.md")
    assert "config root" not in body
    assert "<project-root>/.apothem/plans/" in body


def test_compaction_messages_name_the_harnesses_that_register_them() -> None:
    for name in ("precompact.md", "postcompact.md"):
        text = _flat(_MESSAGES / name)
        bindings = text.split("## Bindings", 1)[1]
        assert "Codex" in bindings
        assert "Qwen Code" in bindings
        assert "registers no" in bindings
        assert "source: compact" in bindings


def test_hooks_json_registers_no_compaction_hook() -> None:
    hooks = (_SRC / "hooks" / "hooks.json").read_text(encoding="utf-8")
    assert "PreCompact" not in hooks
    assert "PostCompact" not in hooks


def test_memory_rule_names_each_store() -> None:
    text = _flat(_RULES / "auto-memory.md")
    assert "`<project-root>/.apothem/memory/`" in text
    assert "records.json" in text
    assert "no project memory, or with it off" in text
    assert "its own project memory that is on" in text


def test_memory_topic_rule_names_the_fallback_tier() -> None:
    # The topic-file guidance lives in the memory rule itself.
    text = _flat(_RULES / "auto-memory.md")
    assert "`<project-root>/.apothem/memory/`" in text
    assert "topic file" in text.lower()


def _path_filter(path: Path) -> list[str]:
    match = re.search(r'^pathFilter: "([^"]*)"', path.read_text(encoding="utf-8"), re.M)
    assert match is not None
    return [glob.strip() for glob in match.group(1).split(",")]


def test_scratch_companion_filter_holds_every_glob_it_lists() -> None:
    path = _RULES / "context-management-scratch.md"
    listed = set(re.findall(r"`(\*\*/[^`]+)`", _flat(path)))
    assert listed
    assert listed <= set(_path_filter(path))


_PLANS_PAGE = (
    Path(__file__).resolve().parents[2]
    / "site"
    / "content"
    / "docs"
    / "reference"
    / "plans-discipline.mdx"
)


def test_plans_page_calls_the_plan_check_advisory() -> None:
    text = _flat(_PLANS_PAGE)
    assert "blocks the write" not in text
    assert "never blocks it" in text
    assert "`/plan-spec --quick <slug>`" in text
    assert "the harness maintains it" not in text
    assert "validates against it on every write" not in text


def test_plans_page_frontmatter_lists_the_schema_fields() -> None:
    schema = json.loads(
        (_SRC / "schemas" / "plan.schema.json").read_text(encoding="utf-8")
    )
    text = _PLANS_PAGE.read_text(encoding="utf-8")
    anchor = "Every plan's entry file (for a quick plan, its `plan.md`) carries:"
    block = text.split(anchor, 1)[1].split("```", 2)[1]
    fields = {line.split(":", 1)[0] for line in block.splitlines() if ":" in line}
    assert set(schema["required"]) <= fields
    assert "superseded" in block
    assert "null" not in block
