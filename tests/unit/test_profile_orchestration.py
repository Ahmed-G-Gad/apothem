"""Tests for the profile's ``orchestration`` block.

Defaults (orchestrator and blender on), schema validation of each key, the
order check between the two context points, per-harness overrides, the managed
block's Orchestration section, and ``profile set`` reading numbers and null
under ``orchestration.*``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml
from click.testing import CliRunner

from apothem.cli import main
from apothem.cli._helpers import _parse_set_value
from apothem.lib.profile import (
    OrchestrationConfig,
    ProfileValidationError,
    validate_profile,
)
from apothem.lib.profile_projection import project


def _profile(**orchestration: object) -> dict[str, Any]:
    data: dict[str, Any] = {"identity": {"name": "Test"}}
    if orchestration:
        data["orchestration"] = orchestration
    return data


def test_defaults() -> None:
    config = validate_profile(_profile()).orchestration
    assert config == OrchestrationConfig()
    assert config.orchestrator is True
    assert config.blender is True
    assert config.max_parallel_agents is None
    assert config.max_agent_depth is None
    assert config.routing.failure_streak == 3
    assert config.auto_skill_building is False
    assert config.routing.strategy == "composite"
    assert config.routing.escalation == "effort-first"
    assert dict(config.routing.tiers) == {
        "fast": None,
        "balanced": None,
        "deep": None,
        "peak": None,
    }
    assert dict(config.routing.relative_cost) == {
        "fast": 1,
        "balanced": 5,
        "deep": 25,
        "peak": 50,
    }
    assert config.limits.to_dict() == {
        "save_state_at_percent": 50,
        "compact_at_percent": 75,
        "pause_at_usage_percent": 90,
        "pause_at_five_hour_percent": None,
        "pause_at_seven_day_percent": None,
        "pause_at_spend_percent": None,
    }
    assert config.notify_setup is True
    assert config.trace_exporter == "none"


def test_trace_exporter_round_trips_and_shows_only_when_exporting() -> None:
    local = validate_profile(_profile())
    body = project(local.for_harness("claude-code"), "claude-code").managed_block_body
    assert "**Traces:**" not in body
    exporting = validate_profile(_profile(trace_exporter="otlp"))
    assert exporting.orchestration.trace_exporter == "otlp"
    assert exporting.to_dict()["orchestration"]["trace_exporter"] == "otlp"
    body = project(
        exporting.for_harness("claude-code"), "claude-code"
    ).managed_block_body
    assert "**Traces:** kept local and also exported over OpenTelemetry" in body


def test_agent_depth_and_failure_streak_round_trip() -> None:
    plain = validate_profile(_profile())
    body = project(plain.for_harness("codex"), "codex").managed_block_body
    assert "Agent depth" not in body
    profile = validate_profile(
        _profile(max_agent_depth=2, routing={"failure_streak": None})
    )
    assert profile.orchestration.routing.failure_streak is None
    assert validate_profile(profile.to_dict()).orchestration == profile.orchestration
    body = project(profile.for_harness("codex"), "codex").managed_block_body
    assert "- **Agent depth:** at most 2" in body


def test_usage_window_points_round_trip_and_show_when_set() -> None:
    plain = validate_profile(_profile())
    body = project(plain.for_harness("codex"), "codex").managed_block_body
    assert "weekly usage" not in body
    limits = {
        "pause_at_five_hour_percent": 85,
        "pause_at_seven_day_percent": False,
        "pause_at_spend_percent": None,
    }
    profile = validate_profile(_profile(limits=limits))
    assert validate_profile(profile.to_dict()).orchestration == profile.orchestration
    assert profile.orchestration.limits.pause_at_seven_day_percent is False
    body = project(profile.for_harness("codex"), "codex").managed_block_body
    assert "pause on five-hour usage at 85%; pause on weekly usage off" in body
    assert "spend usage" not in body


@pytest.mark.parametrize("value", [0, 101, True, "80", 12.5])
def test_a_usage_window_point_out_of_range_is_refused(value: object) -> None:
    with pytest.raises(ProfileValidationError) as error:
        validate_profile(_profile(limits={"pause_at_spend_percent": value}))
    assert "pause_at_spend_percent" in str(error.value)


@pytest.mark.parametrize(
    ("raw", "value"), [("85", 85), ("false", False), ("null", None)]
)
def test_profile_set_reads_a_usage_window_point(raw: str, value: object) -> None:
    key = "orchestration.limits.pause_at_five_hour_percent"
    parsed = _parse_set_value(raw, key)
    assert parsed == value
    assert type(parsed) is type(value)


def test_values_round_trip() -> None:
    config = validate_profile(
        _profile(
            blender=False,
            max_parallel_agents=3,
            routing={"strategy": "execution", "tiers": {"deep": "model-x"}},
            limits={"pause_at_usage_percent": None, "compact_at_percent": 80},
        )
    ).orchestration
    assert config.blender is False
    assert config.max_parallel_agents == 3
    assert config.routing.strategy == "execution"
    assert config.routing.tiers["deep"] == "model-x"
    assert config.limits.pause_at_usage_percent is None
    assert config.limits.compact_at_percent == 80
    assert config.limits.save_state_at_percent == 50


@pytest.mark.parametrize(
    ("orchestration", "field"),
    [
        ({"orchestrator": "yes"}, "orchestration.orchestrator"),
        ({"max_parallel_agents": 0}, "orchestration.max_parallel_agents"),
        ({"max_agent_depth": 0}, "orchestration.max_agent_depth"),
        (
            {"routing": {"failure_streak": 0}},
            "orchestration.routing.failure_streak",
        ),
        ({"routing": {"strategy": "random"}}, "orchestration.routing.strategy"),
        ({"routing": {"escalation": "never"}}, "orchestration.routing.escalation"),
        ({"routing": {"tiers": {"huge": "x"}}}, "orchestration.routing.tiers"),
        (
            {"routing": {"relative_cost": {"fast": 0}}},
            "orchestration.routing.relative_cost.fast",
        ),
        (
            {"limits": {"compact_at_percent": 101}},
            "orchestration.limits.compact_at_percent",
        ),
        ({"unknown": True}, "orchestration"),
        ({"trace_exporter": "jaeger"}, "orchestration.trace_exporter"),
    ],
)
def test_schema_rejects(orchestration: dict[str, Any], field: str) -> None:
    with pytest.raises(ProfileValidationError) as info:
        validate_profile(_profile(**orchestration))
    assert info.value.diagnostic.field == field


def test_save_point_must_be_below_compact_point() -> None:
    with pytest.raises(ProfileValidationError) as info:
        validate_profile(_profile(limits={"save_state_at_percent": 80}))
    assert info.value.diagnostic.code == "profile.limits_order"


def test_harness_override_is_checked_on_top_of_the_shared_block() -> None:
    data = _profile(limits={"compact_at_percent": 90})
    data["harnesses"] = {
        "codex": {"orchestration": {"limits": {"save_state_at_percent": 95}}}
    }
    with pytest.raises(ProfileValidationError) as info:
        validate_profile(data)
    assert info.value.diagnostic.field == "harnesses.codex.orchestration.limits"


def test_harness_override_merges_into_the_projection() -> None:
    data = _profile()
    data["harnesses"] = {
        "codex": {"orchestration": {"routing": {"tiers": {"fast": "model-small"}}}}
    }
    profile = validate_profile(data)
    merged = profile.for_harness("codex")["orchestration"]
    assert merged["routing"]["tiers"]["fast"] == "model-small"
    assert merged["blender"] is True
    assert (
        profile.for_harness("grok-build")["orchestration"]["routing"]["tiers"]["fast"]
        is None
    )


def test_managed_block_shows_the_settings() -> None:
    profile = validate_profile(_profile(max_parallel_agents=2))
    body = project(profile.for_harness("claude-code"), "claude-code").managed_block_body
    section = body.split("## Orchestration", 1)[1]
    assert "**Orchestrator:** on" in section
    assert "**Parallel agents:** at most 2" in section
    assert (
        "save state at 50%; suggest compacting at 75%; pause on usage at 90%" in section
    )
    assert "apothem profile set orchestration.<key> <value>" in section


@pytest.mark.parametrize(
    ("key", "raw", "expected"),
    [
        ("orchestration.limits.compact_at_percent", "80", 80),
        ("orchestration.max_parallel_agents", "null", None),
        ("orchestration.routing.relative_cost.deep", "12.5", 12.5),
        ("harnesses.codex.orchestration.limits.pause_at_usage_percent", "~", None),
        ("orchestration.routing.tiers.fast", "model-1", "model-1"),
        ("orchestration.routing.tiers.deep", "4", "4"),
        ("orchestration.routing.tiers.balanced", "1.5", "1.5"),
        ("harnesses.codex.orchestration.routing.tiers.fast", "5", "5"),
        ("orchestration.routing.tiers.fast", "null", None),
        ("preferences.style", "80", "80"),
        ("identity.name", "null", "null"),
    ],
)
def test_set_value_reads_numbers_and_null_under_orchestration(
    key: str, raw: str, expected: object
) -> None:
    assert _parse_set_value(raw, key) == expected


def test_profile_set_writes_an_orchestration_value(tmp_path: Path) -> None:
    path = tmp_path / "profile.yaml"
    path.write_text("identity:\n  name: Test\n", encoding="utf-8")
    runner = CliRunner()
    result = runner.invoke(
        main,
        [
            "profile",
            "set",
            "orchestration.limits.pause_at_usage_percent",
            "null",
            "--profile",
            str(path),
        ],
    )
    assert result.exit_code == 0, result.output
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert data["orchestration"]["limits"]["pause_at_usage_percent"] is None

    refused = runner.invoke(
        main,
        [
            "profile",
            "set",
            "orchestration.limits.save_state_at_percent",
            "90",
            "--profile",
            str(path),
        ],
    )
    assert refused.exit_code == 1
    assert "save_state_at_percent" in refused.output


def test_profile_set_keeps_a_numeric_model_id_a_string(tmp_path: Path) -> None:
    path = tmp_path / "profile.yaml"
    path.write_text("identity:\n  name: Test\n", encoding="utf-8")
    result = CliRunner().invoke(
        main,
        [
            "profile",
            "set",
            "orchestration.routing.tiers.deep",
            "4",
            "--profile",
            str(path),
        ],
    )
    assert result.exit_code == 0, result.output
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert data["orchestration"]["routing"]["tiers"]["deep"] == "4"
