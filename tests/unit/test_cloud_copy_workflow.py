"""The cloud copy job this repository runs matches the template users install."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml

_ROOT = Path(__file__).resolve().parents[2]
_TEMPLATE = _ROOT / "src" / "apothem" / "templates" / "cloud-copy-workflow.yml"
_WORKFLOW = _ROOT / ".github" / "workflows" / "cloud-copy.yml"

# Stands in for rclone: one file here, thirteen in the copy, checksums reported.
_RCLONE = r"""#!/usr/bin/env bash
shift 2  # --config <file>
case "$1" in
  lsf)
    echo kept
    if [[ "${*: -1}" == dest:* ]]; then printf 'gone-%s\n' {1..12}; fi ;;
  backend) echo '{"Hashes": ["md5"]}' ;;
  sync) echo "sync was reached" ;;
esac
"""


def _load(path: Path) -> dict[Any, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _drop_action_pins(workflow: dict[Any, Any]) -> None:
    """Check that each action is pinned by commit, then keep only its name."""
    for step in workflow["jobs"]["copy"]["steps"]:
        if "uses" in step:
            step["uses"], commit = step["uses"].split("@")
            assert re.fullmatch(r"[0-9a-f]{40}", commit), step["uses"]


def test_only_the_egress_settings_and_action_pins_differ() -> None:
    """Every other key and script line is the same in both files. Dependabot
    updates the pins of the workflow only, so the template's may be older."""
    template, workflow = _load(_TEMPLATE), _load(_WORKFLOW)
    egress = workflow["jobs"]["copy"]["steps"][0].pop("with")
    assert egress["egress-policy"] == "block"
    assert template["jobs"]["copy"]["steps"][0].pop("with") == {
        "egress-policy": "audit"
    }
    for data in (template, workflow):
        _drop_action_pins(data)
    assert workflow == template


def test_the_job_is_off_by_default_and_never_runs_on_a_fork() -> None:
    """The guards that keep the job quiet until the owner sets it up."""
    job = _load(_TEMPLATE)["jobs"]["copy"]
    condition = job["if"]
    assert "vars.CLOUD_COPY_READY == 'true'" in condition
    assert "github.event.repository.fork == false" in condition
    assert "github.event.repository.default_branch" in condition
    assert job["environment"] == {"name": "cloud-copy", "deployment": False}


def test_no_pull_request_can_start_it_and_the_token_only_reads() -> None:
    """The triggers and the token stay at the least the job needs."""
    workflow = _load(_TEMPLATE)
    # YAML 1.1 reads the bare key `on` as the boolean true.
    triggers = workflow.get("on", workflow.get(True))
    assert set(triggers) == {"push", "workflow_dispatch"}
    assert triggers["workflow_dispatch"]["inputs"]["dry_run"]["default"] is True
    assert workflow["permissions"] == {"contents": "read"}
    assert "permissions" not in workflow["jobs"]["copy"]


def test_removals_are_counted_before_anything_changes() -> None:
    """The limit check comes before the sync, and the sync keeps old files."""
    script = _load(_TEMPLATE)["jobs"]["copy"]["steps"][-1]["run"]
    assert script.index("gone > DELETE_LIMIT") < script.index("rc sync")
    real_run = script[script.rindex("rc sync") :]
    assert '--backup-dir "${removed}"' in real_run
    assert "rc delete" not in script
    assert "rc purge" not in script


def test_a_dry_run_never_cancels_a_copy() -> None:
    """A dry run has its own concurrency group; copies share one."""
    concurrency = _load(_TEMPLATE)["concurrency"]
    copies = "cloud-copy-${{ github.ref }}"
    assert concurrency["group"] == (
        copies + "${{ inputs.dry_run && '-dry-run' || '' }}"
    )
    assert concurrency["cancel-in-progress"] is True


@pytest.mark.skipif(
    sys.platform == "win32" or not shutil.which("bash") or not shutil.which("jq"),
    reason="the job's script needs bash and jq",
)
@pytest.mark.parametrize("source", [_TEMPLATE, _WORKFLOW], ids=["template", "own"])
@pytest.mark.parametrize(
    ("limit", "said"),
    [
        ("9", "would remove 12 files; the limit is 9."),
        ("09", "would remove 12 files; the limit is 9."),
        ("010", "would remove 12 files; the limit is 10."),
        ("0", "would remove 12 files; the limit is 0."),
        ("", "The delete limit must be a whole number."),
        ("abc", "The delete limit must be a whole number."),
        ("012", None),
        ("12", None),
    ],
)
def test_the_delete_limit_stops_the_run(
    tmp_path: Path, source: Path, limit: str, said: str | None
) -> None:
    """The script itself, run with twelve files to remove, obeys each limit."""
    rclone = tmp_path / "bin" / "rclone"
    rclone.parent.mkdir()
    rclone.write_text(_RCLONE, encoding="utf-8")
    rclone.chmod(0o755)
    script = tmp_path / "copy.sh"
    script.write_text(
        _load(source)["jobs"]["copy"]["steps"][-1]["run"], encoding="utf-8"
    )
    ran = subprocess.run(
        ["bash", str(script)],
        env={
            "PATH": os.environ["PATH"],
            "RUNNER_TEMP": str(tmp_path),
            "GITHUB_WORKSPACE": str(tmp_path),
            "GITHUB_STEP_SUMMARY": str(tmp_path / "summary.md"),
            "DEST_CONF": "[dest]\ntype = local",
            "DEST_PATH": "copy",
            "DELETE_LIMIT": limit,
            "DRY_RUN": "true",
        },
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    if said is None:
        assert ran.returncode == 0, ran.stdout + ran.stderr
        assert "sync was reached" in ran.stdout
    else:
        assert ran.returncode == 1
        assert said in ran.stdout
        assert "sync was reached" not in ran.stdout
