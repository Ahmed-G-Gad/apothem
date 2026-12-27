"""Tests for the profile's work settings.

The work-setting blocks (``review``, ``research``, ``files``, ...) and the
whole-number orchestration limits hold the counts and limits that rules,
commands, skills and agents cite by name, as in "the `review.round_cap`
setting (default 3)". These tests pin the defaults to the schema, check
validation and the cross-field order checks, the managed block's Settings
section, ``profile set`` reading numbers and null under these keys, and that
every citation names a key the schema has with the default the schema states.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest
import yaml
from click.testing import CliRunner

from apothem.cli import main
from apothem.cli._helpers import _parse_set_value
from apothem.lib.profile import (
    ORCHESTRATION_COUNTS,
    SETTING_BLOCKS,
    OrchestrationConfig,
    ProfileValidationError,
    coerce_profile,
    setting_changes,
    setting_defaults,
    validate_profile,
)
from apothem.lib.profile_projection import project

_REPO = Path(__file__).resolve().parents[2]
_SRC = _REPO / "src" / "apothem"
_SCHEMA = json.loads(
    (_SRC / "schemas" / "profile.schema.json").read_text(encoding="utf-8")
)
#: Source folders whose files cite settings by name.
_CITING_DIRS = ("agents", "commands", "rules", "skills", "schemas")


def _profile(**blocks: object) -> dict[str, Any]:
    return {"identity": {"name": "Test"}, **blocks}


def _schema_node(dotted: str) -> dict[str, Any] | None:
    """Return the schema node at *dotted*, or None when the schema has no such key."""
    node: dict[str, Any] = _SCHEMA
    for part in dotted.split("."):
        while "$ref" in node:
            node = _SCHEMA["$defs"][node["$ref"].rsplit("/", 1)[-1]]
        properties = node.get("properties", {})
        if part in properties:
            node = properties[part]
        elif isinstance(node.get("additionalProperties"), dict):
            node = node["additionalProperties"]
        else:
            return None
    while "$ref" in node:
        node = _SCHEMA["$defs"][node["$ref"].rsplit("/", 1)[-1]]
    return node


def test_every_block_is_a_top_level_schema_key() -> None:
    for block in SETTING_BLOCKS:
        assert _SCHEMA["properties"][block] == {
            "$ref": f"#/$defs/{block}",
            "default": {},
        }


def test_defaults() -> None:
    profile = validate_profile(_profile())
    assert profile.settings == setting_defaults()
    settings = profile.settings
    assert settings["review"] == {
        "round_cap": 3,
        "verify_panel": 3,
        "trivial_max_lines": 5,
        "conditional_max_important": 3,
    }
    assert settings["plan"] == {
        "phase_max_tasks": 10,
        "phase_max_files": 5,
        "phase_max_tokens": 2000,
        "progress_every_tasks": 3,
        "receipt_max_lines": 15,
        "phase_tiers": {"medium": 50, "large": 500},
        "spec_tiers": {"medium": 100, "large": 1000},
        "group_phases": {"min": 5, "max": 20},
    }
    assert settings["agents"]["max_turns"] == {}
    assert settings["audit"]["freshness_days"] == 90
    assert settings["memory"]["hub_report"] == {
        "top": 10,
        "large_base_pages": 150,
        "large_base_top": 20,
        "samples": 3,
    }
    assert settings["research"]["compare_max_papers"] == 5
    assert settings["ui"]["direction_rounds"] == 2
    assert settings["ui"]["review_findings"] == {"hero": 5, "finish": 8}
    assert settings["context"]["unknown_window_tokens"] == {
        "save_state": 120_000,
        "compact": 250_000,
    }
    assert settings["context"]["advisory_tool_calls"] == 18
    assert settings["context"]["advisory_output_bytes"] == 20_000
    assert settings["memory"]["review_notice_days"] == 7
    assert settings["files"]["size_tiers"] == {
        "small": 200,
        "medium": 500,
        "large": 1500,
    }
    assert settings["memory"]["topic_file_lines"] == {"min": 50, "max": 150}
    assert sum(settings["research"]["readiness_weights"].values()) == 100
    assert settings["research"]["readiness_bands"] == {
        "ready": 90,
        "fix_top_risks": 75,
        "revise": 60,
    }
    assert settings["i18n"]["locales"][0] == "en"
    assert len(settings["i18n"]["locales"]) == 12
    assert settings["document"]["default_format"] is None
    assert settings["release"]["first_version"] == "0.1.0"
    assert settings["visuals"]["notation"] == "mermaid"
    assert settings["decision"]["viewpoints"] == 4
    assert settings["decision"]["viewpoint_claims"] == 3
    assert settings["decision"]["viewpoint_words"] == 250
    assert settings["document"]["slide_max_points"] == 4
    assert settings["issue"] == {"reply_max_lines": 12}
    assert settings["research"]["critique_changes"] == 3
    assert settings["research"]["source_tiers"] == {"medium": 50, "large": 500}
    assert settings["document"]["projectify_budget_ratio"] == 0.02
    assert settings["eval"]["discovery_budget"] == 5
    assert settings["memory"]["consolidate_after_sessions"] is None
    assert settings["memory"]["lesson_full_support"] == 5
    assert settings["memory"]["lesson_promote_confidence"] == 1
    tokens = settings["agents"]["return_contract_tokens"]
    assert (
        tokens["audit"],
        tokens["generation"],
        tokens["quality-gate"],
        tokens["citation-auditor"],
        tokens["ecosystem-audit"],
        tokens["dependency-upgrade"],
    ) == (200, 1000, 300, 600, 2000, 1500)


def test_orchestration_counts_match_the_schema() -> None:
    properties = _SCHEMA["$defs"]["orchestration"]["properties"]
    for key, (default, floor) in ORCHESTRATION_COUNTS.items():
        assert properties[key]["default"] == default
        assert properties[key]["minimum"] == floor
        assert getattr(OrchestrationConfig(), key) == default


def test_values_round_trip_and_maps_keep_their_other_entries() -> None:
    profile = validate_profile(
        _profile(
            review={"round_cap": 5},
            files={"size_tiers": {"small": 100}},
            agents={"return_contract_tokens": {"audit": 300, "my-agent": 800}},
            i18n={"locales": ["en", "fr"]},
            document={"default_format": "typst"},
            orchestration={"retry_cap": 0, "parallel_threshold": 4},
        )
    )
    assert profile.settings["review"] == {
        "round_cap": 5,
        "verify_panel": 3,
        "trivial_max_lines": 5,
        "conditional_max_important": 3,
    }
    assert profile.settings["files"]["size_tiers"] == {
        "small": 100,
        "medium": 500,
        "large": 1500,
    }
    tokens = profile.settings["agents"]["return_contract_tokens"]
    assert tokens["audit"] == 300
    assert tokens["my-agent"] == 800
    assert tokens["research"] == 500
    assert profile.settings["i18n"]["locales"] == ["en", "fr"]
    assert profile.orchestration.retry_cap == 0
    assert profile.orchestration.parallel_threshold == 4
    data = profile.to_dict()
    for block in SETTING_BLOCKS:
        assert data[block] == profile.settings[block]
    assert profile.for_harness("codex")["review"]["round_cap"] == 5
    assert validate_profile(data).settings == profile.settings


@pytest.mark.parametrize(
    ("blocks", "field"),
    [
        ({"review": {"round_cap": 0}}, "review.round_cap"),
        ({"review": {"unknown": 1}}, "review"),
        ({"review": {"trivial_max_lines": -1}}, "review.trivial_max_lines"),
        ({"plan": {"phase_max_tasks": 0}}, "plan.phase_max_tasks"),
        ({"plan": {"receipt_max_lines": 0}}, "plan.receipt_max_lines"),
        ({"issue": {"reply_max_lines": 0}}, "issue.reply_max_lines"),
        ({"context": {"advisory_limit": 0}}, "context.advisory_limit"),
        ({"orchestration": {"fix_attempts": 0}}, "orchestration.fix_attempts"),
        ({"research": {"max_rounds": "3"}}, "research.max_rounds"),
        ({"release": {"first_version": "v1.0"}}, "release.first_version"),
        ({"optimize": {"device": "tpu"}}, "optimize.device"),
        ({"optimize": {"time_limit": 0}}, "optimize.time_limit"),
        ({"eval": {"confidence_level": 1}}, "eval.confidence_level"),
        ({"decision": {"sensitivity_step": 101}}, "decision.sensitivity_step"),
        ({"decision": {"viewpoints": 1}}, "decision.viewpoints"),
        (
            {"document": {"projectify_budget_ratio": 0}},
            "document.projectify_budget_ratio",
        ),
        (
            {"document": {"projectify_budget_ratio": 1.5}},
            "document.projectify_budget_ratio",
        ),
        ({"eval": {"discovery_budget": 0}}, "eval.discovery_budget"),
        (
            {"memory": {"consolidate_after_sessions": 0}},
            "memory.consolidate_after_sessions",
        ),
        ({"memory": {"lesson_full_support": 0}}, "memory.lesson_full_support"),
        (
            {"memory": {"lesson_promote_confidence": 0}},
            "memory.lesson_promote_confidence",
        ),
        ({"i18n": {"locales": []}}, "i18n.locales"),
        ({"i18n": {"locales": ["en us"]}}, "i18n.locales.0"),
        ({"visuals": {"notation": "Mermaid"}}, "visuals.notation"),
        (
            {"agents": {"return_contract_tokens": {"Audit": 300}}},
            "agents.return_contract_tokens",
        ),
        (
            {"agents": {"return_contract_tokens": {"audit": 0}}},
            "agents.return_contract_tokens.audit",
        ),
        ({"files": {"size_tiers": {"huge": 9}}}, "files.size_tiers"),
        (
            {"orchestration": {"parallel_threshold": 1}},
            "orchestration.parallel_threshold",
        ),
        ({"orchestration": {"retry_cap": -1}}, "orchestration.retry_cap"),
        ({"settings": {}}, "profile"),
    ],
)
def test_schema_rejects(blocks: dict[str, Any], field: str) -> None:
    with pytest.raises(ProfileValidationError) as info:
        validate_profile(_profile(**blocks))
    assert info.value.diagnostic.field == field


@pytest.mark.parametrize(
    ("blocks", "code", "field"),
    [
        (
            {"files": {"size_tiers": {"small": 600}}},
            "profile.size_tiers_order",
            "files.size_tiers",
        ),
        (
            {"files": {"prose_tokens": {"chunk": 60_000}}},
            "profile.prose_tokens_order",
            "files.prose_tokens",
        ),
        (
            {"context": {"unknown_window_tokens": {"save_state": 250_000}}},
            "profile.unknown_window_tokens_order",
            "context.unknown_window_tokens",
        ),
        (
            {"memory": {"topic_file_lines": {"min": 200}}},
            "profile.topic_file_lines_order",
            "memory.topic_file_lines",
        ),
        (
            {"research": {"readiness_bands": {"revise": 80}}},
            "profile.readiness_bands_order",
            "research.readiness_bands",
        ),
        (
            {"research": {"source_tiers": {"medium": 500}}},
            "profile.source_tiers_order",
            "research.source_tiers",
        ),
        (
            {"plan": {"phase_tiers": {"large": 50}}},
            "profile.phase_tiers_order",
            "plan.phase_tiers",
        ),
        (
            {"plan": {"spec_tiers": {"medium": 1000}}},
            "profile.spec_tiers_order",
            "plan.spec_tiers",
        ),
        (
            {"plan": {"group_phases": {"min": 21}}},
            "profile.group_phases_order",
            "plan.group_phases",
        ),
        (
            {"research": {"readiness_weights": {"fit": 30}}},
            "profile.readiness_weights_total",
            "research.readiness_weights",
        ),
    ],
)
def test_parts_of_one_setting_keep_their_order(
    blocks: dict[str, Any], code: str, field: str
) -> None:
    with pytest.raises(ProfileValidationError) as info:
        validate_profile(_profile(**blocks))
    assert info.value.diagnostic.code == code
    assert info.value.diagnostic.field == field


def test_equal_topic_file_bounds_and_rebalanced_weights_pass() -> None:
    validate_profile(
        _profile(
            memory={"topic_file_lines": {"min": 100, "max": 100}},
            research={"readiness_weights": {"fit": 30, "methods": 5}},
        )
    )


def test_an_unvalidated_bad_value_falls_back_to_its_default() -> None:
    profile = coerce_profile(
        _profile(
            review={"round_cap": "many", "verify_panel": True},
            files={"size_tiers": {"small": -1}},
            agents={"return_contract_tokens": "lots"},
            orchestration={"retry_cap": "x", "team_failure_threshold": 0},
        )
    )
    assert profile.settings == setting_defaults()
    assert profile.orchestration == OrchestrationConfig()


def test_managed_block_lists_only_changed_settings() -> None:
    plain = validate_profile(_profile())
    body = project(plain.for_harness("codex"), "codex").managed_block_body
    assert "## Settings" not in body
    assert setting_changes(plain.settings, plain.orchestration.to_dict()) == []

    changed = validate_profile(
        _profile(
            review={"round_cap": 5},
            agents={"return_contract_tokens": {"audit": 300}},
            i18n={"locales": ["en", "fr"]},
            orchestration={"team_failure_threshold": 3},
        )
    )
    body = project(changed.for_harness("codex"), "codex").managed_block_body
    section = body.split("## Settings", 1)[1]
    assert "- `orchestration.team_failure_threshold`: 3" in section
    assert "- `agents.return_contract_tokens.audit`: 300" in section
    assert "- `review.round_cap`: 5" in section
    assert "- `i18n.locales`: en, fr" in section
    assert "agents.return_contract_tokens.research" not in section
    assert "apothem profile set <key> <value>" in section


@pytest.mark.parametrize(
    ("key", "raw", "expected"),
    [
        ("review.round_cap", "4", 4),
        ("optimize.time_limit", "12.5", 12.5),
        ("agents.return_contract_tokens.my-agent", "800", 800),
        ("document.default_format", "null", None),
        ("document.default_format", "typst", "typst"),
        ("release.first_version", "1.0", "1.0"),
        ("visuals.notation", "null", "null"),
        ("orchestration.retry_cap", "2", 2),
        ("harnesses.codex.orchestration.parallel_threshold", "5", 5),
        ("research.unknown_key", "5", "5"),
    ],
)
def test_set_value_reads_numbers_and_null_by_schema_type(
    key: str, raw: str, expected: object
) -> None:
    assert _parse_set_value(raw, key) == expected


def test_profile_set_writes_a_work_setting(tmp_path: Path) -> None:
    path = tmp_path / "profile.yaml"
    path.write_text("identity:\n  name: Test\n", encoding="utf-8")
    runner = CliRunner()
    result = runner.invoke(
        main, ["profile", "set", "review.round_cap", "4", "--profile", str(path)]
    )
    assert result.exit_code == 0, result.output
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert data["review"]["round_cap"] == 4

    refused = runner.invoke(
        main,
        [
            "profile",
            "set",
            "files.size_tiers.small",
            "900",
            "--profile",
            str(path),
        ],
    )
    assert refused.exit_code == 1
    assert "size_tiers" in refused.output


# A setting citation: a backticked dotted key under a settings block, then
# " setting". The default, when stated, follows as "(default N" or ", default N".
_BLOCK_NAMES = "|".join(("orchestration", *SETTING_BLOCKS))
_CITATION = re.compile(rf"`((?:{_BLOCK_NAMES})\.[a-z_]+(?:\.[a-z_]+)*)` setting")
_STATED_DEFAULT = re.compile(
    rf"`((?:{_BLOCK_NAMES})\.[a-z_]+(?:\.[a-z_]+)*)` setting,? \(?default `?([0-9][0-9,.]*|[a-z][a-z0-9.]*)"
)
_ENTRY_DEFAULT = re.compile(
    r"`([a-z0-9-]+)` entry (?:of|in) the `agents\.return_contract_tokens` setting"
    r" \(default (\d+)"
    r"|`agents\.return_contract_tokens` setting for (?:the )?`([a-z0-9-]+)`"
    r"(?: pattern)? \(default (\d+)"
)


def _citing_files() -> list[Path]:
    files: list[Path] = []
    for folder in _CITING_DIRS:
        files += sorted((_SRC / folder).rglob("*.md"))
        files += sorted((_SRC / folder).rglob("*.yaml"))
    return files


#: Words a citation uses for a default that is not a number.
_WORD_DEFAULTS: dict[str, object] = {"unset": None, "true": True, "false": False}


def _number(text: str) -> object:
    """Return the value a page writes as *text*, as a number when it is one."""
    if text in _WORD_DEFAULTS:
        return _WORD_DEFAULTS[text]
    cleaned = text.replace(",", "").rstrip(".")
    try:
        return int(cleaned)
    except ValueError:
        try:
            return float(cleaned)
        except ValueError:
            return cleaned


def test_every_cited_setting_is_in_the_schema() -> None:
    missing = sorted(
        f"{path.relative_to(_SRC).as_posix()}: {key}"
        for path in _citing_files()
        for key in _CITATION.findall(path.read_text(encoding="utf-8"))
        if _schema_node(key) is None
    )
    assert missing == []


def test_every_stated_default_matches_the_schema() -> None:
    wrong: list[str] = []
    for path in _citing_files():
        text = path.read_text(encoding="utf-8")
        where = path.relative_to(_SRC).as_posix()
        for key, stated in _STATED_DEFAULT.findall(text):
            node = _schema_node(key)
            assert node is not None, f"{where}: {key}"
            default = node.get("default")
            if isinstance(default, dict | list):
                continue
            if _number(stated) != default:
                wrong.append(f"{where}: {key} says {stated}, schema {default}")
        tokens = _SCHEMA["$defs"]["agents"]["properties"]["return_contract_tokens"]
        for entry_a, value_a, entry_b, value_b in _ENTRY_DEFAULT.findall(text):
            entry, value = entry_a or entry_b, int(value_a or value_b)
            if tokens["default"].get(entry) != value:
                wrong.append(f"{where}: return_contract_tokens.{entry} says {value}")
    assert wrong == []


#: Each limit that must be read from its setting, with the file that applies it.
_LIMIT_HOMES: tuple[tuple[str, str], ...] = (
    ("skills/perspectives/references/viewpoint-roster.md", "decision.viewpoint_claims"),
    ("skills/perspectives/references/viewpoint-roster.md", "decision.viewpoint_words"),
    ("skills/paper-toolkit/SKILL.md", "research.author_question_cap"),
    ("skills/paper-toolkit/SKILL.md", "research.critique_changes"),
    (
        "skills/paper-toolkit/references/critique-template.md",
        "research.author_question_cap",
    ),
    (
        "skills/paper-toolkit/references/critique-template.md",
        "research.critique_changes",
    ),
    ("skills/teaching-pack/references/slide-outline.md", "document.slide_max_points"),
    ("skills/issue-lifecycle/references/stage-details.md", "issue.reply_max_lines"),
    ("skills/research-suite/research-template.md", "research.source_tiers.medium"),
    ("skills/research-suite/research-template.md", "research.source_tiers.large"),
    ("commands/plan-execute.md", "plan.receipt_max_lines"),
    (
        "skills/plan-suite/plan-review-workflow.md",
        "review.conditional_max_important",
    ),
    *(
        (where, key)
        for where in (
            "rules/canonical-layout-reporting-tiers.md",
            "skills/plan-suite/template-brief.md",
        )
        for key in (
            "plan.phase_tiers.medium",
            "plan.phase_tiers.large",
            "plan.spec_tiers.medium",
            "plan.spec_tiers.large",
            "plan.group_phases.min",
            "plan.group_phases.max",
        )
    ),
)

#: A fixed upper limit on how much an instruction may produce or use.
_FIXED_LIMIT = re.compile(
    r"\b(?:at most|within|under|no more than|up to|about)(?: about)? "
    r"(?:\d[\d,]*|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty) "
    r"(?:[a-z-]+ )?"
    r"(?:agents|changes|claims|findings|lines|papers|points|questions|rounds|slides"
    r"|sources|words)\b",
    re.IGNORECASE,
)
#: Files that repeat a limit owned elsewhere. The first repeats the quotation length
#: that keeps an excerpt short, and names the rule that owns it.
_LIMITS_OWNED_ELSEWHERE = {"skills/teaching-pack/references/pre-delivery-checks.md"}


@pytest.mark.parametrize(("where", "key"), _LIMIT_HOMES)
def test_each_limit_cites_its_setting(where: str, key: str) -> None:
    text = (_SRC / where).read_text(encoding="utf-8")
    assert key in _CITATION.findall(text)


#: A size written as a bound or a range, as in "<50 phases" or "groups of 5-20".
_FIXED_BAND = re.compile(
    r"[<>\u2264\u2265] ?\d[\d,]* (?:Important|phases|specs)\b"
    r"|\b\d[\d,]*[\u2013-]\d[\d,]* (?:phases|specs)\b"
    r"|\b\d[\d,]*-(?:phase|spec)\b"
    r"|\bgroups of \d",
    re.IGNORECASE,
)


def test_no_fixed_size_band_without_a_setting_or_a_stated_default() -> None:
    assert _FIXED_BAND.search("small (<50 phases / <100 specs)")
    assert _FIXED_BAND.search("groups of 5\u201320")
    assert _FIXED_BAND.search("grows past the 50-phase boundary")
    unnamed = [
        f"{path.relative_to(_SRC).as_posix()}:{number}: {match.group()}"
        for folder in ("agents", "commands", "rules", "skills", "templates")
        for path in sorted((_SRC / folder).rglob("*.md"))
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if "setting" not in line and "default" not in line
        for match in _FIXED_BAND.finditer(line)
    ]
    assert unnamed == []


def test_no_fixed_limit_without_a_setting_or_a_stated_default() -> None:
    """A limit written as a number names its setting or says it is a default.

    The ui-design files are left out: their rule catalog states once that house
    numbers are defaults, which the next test checks.
    """
    unnamed = [
        f"{path.relative_to(_SRC).as_posix()}:{number}: {match.group()}"
        for folder in ("agents", "commands", "rules", "skills")
        for path in sorted((_SRC / folder).rglob("*.md"))
        if "ui-design" not in path.parts
        and path.relative_to(_SRC).as_posix() not in _LIMITS_OWNED_ELSEWHERE
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if "setting" not in line and "default" not in line
        for match in _FIXED_LIMIT.finditer(line)
    ]
    assert unnamed == []


def test_ui_house_numbers_are_defaults_and_accessibility_limits_stay() -> None:
    catalog = _SRC / "skills" / "ui-design" / "references" / "rule-catalog.md"
    text = catalog.read_text(encoding="utf-8")
    assert text.count("**House numbers are defaults.**") == 1
    paragraph = text.split("**House numbers are defaults.**", 1)[1].split("\n\n", 1)[0]
    for source in ("`DESIGN.md`", "style guide", "setting"):
        assert source in paragraph
    assert "Every `acc-` and `tgt-` row stays" in paragraph
    assert "never looser" in paragraph
    assert "Safe fetching" in paragraph
    assert "`typ-00.8` MAY be raised, never lowered" in paragraph
