"""`ci.yml`'s `home-isolation` job reads what the coverage shards' tests wrote.

A test that writes in the user's home before the fixtures of `tests/conftest.py`
move it is found by running the suite with the home and the four XDG base
directories on empty folders. The two `coverage-shard` cells run every test
between them, so they run that way and upload a list of what appeared, and
`home-isolation` fails on it. These tests pin that every part's list is made,
kept and read, and run the job's own check on lists that are empty, filled and
missing.
"""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

from tests._shared.bash_resolver import SKIP_REASON, find_test_bash

_CI = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "ci.yml"
_BASH = find_test_bash()
_HOME_VARIABLES = (
    "HOME",
    "USERPROFILE",
    "XDG_CONFIG_HOME",
    "XDG_STATE_HOME",
    "XDG_DATA_HOME",
    "XDG_CACHE_HOME",
)
#: A path a test could leave in the empty home.
_WRITTEN = "empty-home/home/.apothem/ledger.jsonl"


def _jobs() -> dict:
    return yaml.safe_load(_CI.read_text(encoding="utf-8"))["jobs"]


def _step(job: dict, name: str) -> dict:
    [step] = [step for step in job["steps"] if step.get("name") == name]
    return step


def _check() -> dict:
    return _step(
        _jobs()["home-isolation"],
        "Require that the tests wrote nothing in the empty home",
    )


def test_the_shards_run_with_every_home_folder_empty() -> None:
    step = _step(_jobs()["coverage-shard"], "Pytest with coverage")
    root = "${{ runner.temp }}/empty-home/"
    assert set(step["env"]) == set(_HOME_VARIABLES)
    for name in _HOME_VARIABLES:
        assert step["env"][name].startswith(root), name
        # USERPROFILE and HOME name one folder; every other one is its own.
        if name != "USERPROFILE":
            assert f'"${{{name}}}"' in step["run"].splitlines()[0], name
    assert step["env"]["USERPROFILE"] == step["env"]["HOME"]
    assert step["run"].startswith("mkdir -p ")


def test_a_failed_shard_still_lists_and_uploads_its_writes() -> None:
    shard = _jobs()["coverage-shard"]
    names = [step.get("name") for step in shard["steps"]]
    listing = _step(shard, "List what the tests wrote in the empty home")
    upload = _step(shard, "Upload the list of home writes")
    assert names.index("Pytest with coverage") < names.index(listing["name"])
    assert names.index(listing["name"]) < names.index(upload["name"])
    for step in (listing, upload):
        assert step["if"] == "${{ !cancelled() }}"
    assert 'find "${RUNNER_TEMP}/empty-home" -mindepth 2' in listing["run"]
    assert listing["run"].rstrip().endswith(f"> {upload['with']['path']}")
    assert upload["with"]["if-no-files-found"] == "error"


def test_the_job_reads_the_list_of_every_shard() -> None:
    jobs = _jobs()
    job = jobs["home-isolation"]
    assert job["name"] == "home-isolation"
    assert job["needs"] == ["coverage-shard"]
    assert job["if"] == "${{ !cancelled() }}"
    assert "continue-on-error" not in job
    upload = _step(jobs["coverage-shard"], "Upload the list of home writes")["with"]
    download = _step(job, "Download the shards' lists of home writes")["with"]
    assert download["merge-multiple"] is True
    assert upload["name"] == download["pattern"].replace("*", "${{ matrix.shard }}")
    [listed] = re.findall(r"^for list in (.*); do$", _check()["run"], re.MULTILINE)
    assert listed.split() == [
        f"{download['path']}/{upload['path']}".replace("${{ matrix.shard }}", str(part))
        for part in jobs["coverage-shard"]["strategy"]["matrix"]["shard"]
    ]
    assert _check()["env"] == {"SHARD_RESULT": "${{ needs.coverage-shard.result }}"}


@pytest.mark.skipif(_BASH is None, reason=SKIP_REASON)
@pytest.mark.parametrize(
    ("lists", "result", "passes", "says"),
    [
        (("", ""), "success", True, "Nothing appeared"),
        (("", f"{_WRITTEN}\n"), "success", False, _WRITTEN),
        ((f"{_WRITTEN}\n", ""), "failure", False, _WRITTEN),
        (("",), "success", False, "home-writes.shard-2 is missing"),
        ((), "failure", False, "home-writes.shard-1 is missing"),
        (("", ""), "failure", False, "did not both pass (result: failure)"),
        (("", ""), "cancelled", False, "did not both pass (result: cancelled)"),
    ],
    ids=[
        "clean",
        "write-in-shard-2",
        "write-and-failed-test",
        "one-list-missing",
        "no-lists",
        "failed-test",
        "cancelled",
    ],
)
def test_the_check_passes_only_on_two_empty_lists_from_passing_shards(
    tmp_path: Path, lists: tuple[str, ...], result: str, passes: bool, says: str
) -> None:
    folder = tmp_path / "home-writes"
    folder.mkdir()
    for part, text in enumerate(lists, start=1):
        (folder / f"home-writes.shard-{part}").write_bytes(text.encode())
    assert _BASH is not None
    # GitHub runs a step without a shell of its own as `bash -e`.
    done = subprocess.run(
        [_BASH, "-e", "-c", _check()["run"]],
        cwd=tmp_path,
        env={**os.environ, "SHARD_RESULT": result},
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    assert (done.returncode == 0) is passes, done.stdout + done.stderr
    assert says in done.stdout
