"""``gate --all`` judges another project by what applies to it.

Apothem's own choices (its documentation folder, commit grammar, editor file,
test matrix) are not another project's, so their findings are reported there
and never decide the verdict. Apothem's own repository is judged in full.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from apothem.conformity import gate


def _report(passed: bool, **extra: object) -> tuple[bool, str]:
    return passed, json.dumps({"passed": passed, "inspected": 1, **extra})


def _fail_only(monkeypatch: pytest.MonkeyPatch, name: str, **extra: object) -> None:
    monkeypatch.setattr(
        gate,
        "_run_standalone",
        lambda ran, root: _report(False, **extra) if ran == name else _report(True),
    )


def test_the_two_sets_name_registered_validators() -> None:
    registered = set(gate.STANDALONE_MODULES)
    assert registered >= gate._REPOSITORY_VALIDATORS
    assert registered >= gate._ARTIFACT_VALIDATORS
    assert not gate._REPOSITORY_VALIDATORS & gate._ARTIFACT_VALIDATORS


@pytest.mark.parametrize(
    "name",
    [
        "harden-runner-grep",
        "no-global-plans-grep",
        "oidc-trusted-publishing-grep",
        "permissions-minimum-scope-grep",
    ],
)
def test_a_security_validator_counts_for_every_project(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    _fail_only(monkeypatch, name)
    assert gate._run_all(tmp_path)[0] is False


@pytest.mark.parametrize(
    "name", sorted(gate._REPOSITORY_VALIDATORS | gate._ARTIFACT_VALIDATORS)
)
def test_a_repository_validator_counts_only_for_apothem(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    _fail_only(monkeypatch, name)

    passed, output = gate._run_all(tmp_path)
    assert passed is True
    (entry,) = [e for e in json.loads(output)["results"] if e["validator"] == name]
    assert entry["passed"] is False
    assert entry["applies"] is False

    part = tmp_path / "src" / "apothem" / "rules"
    part.mkdir(parents=True)
    for root in (tmp_path, part):
        passed, output = gate._run_all(root)
        assert passed is False
        assert all("applies" not in e for e in json.loads(output)["results"])


def test_an_artifact_validator_counts_where_apothem_is_installed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / ".apothem" / "support").mkdir(parents=True)
    _fail_only(monkeypatch, "frontmatter-value-grep")
    assert gate._run_all(tmp_path)[0] is False
    _fail_only(monkeypatch, "naming-grep")
    assert gate._run_all(tmp_path)[0] is True


def test_an_unfinished_check_never_passes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _fail_only(monkeypatch, "naming-grep", check_error="stopped")
    assert gate._run_all(tmp_path)[0] is False
    monkeypatch.setattr(gate, "_run_standalone", lambda name, root: (False, "crash"))
    assert gate._run_all(tmp_path)[0] is False
