"""The install ledger reads the records an earlier release kept under another name.

``lib/retired-names.yaml`` maps a harness to the names an earlier release
recorded its installs under. ``read_records`` reads those ledgers first, each
record as a record of the current name, so update, uninstall and rollback find
an install whatever name recorded it; ``compact_records`` moves the records
into the harness's own ledger and removes the old file.
"""

from __future__ import annotations

from pathlib import Path

import pytest

import apothem.lib
from apothem.lib import install_ledger
from apothem.lib.install_ledger import (
    LedgerRecord,
    LedgerTarget,
    append_record,
    compact_records,
    earlier_names,
    ledger_path,
    parse_earlier_names,
    read_records,
)


def _record(harness: str, root: Path, path: str) -> LedgerRecord:
    """Return an install record of *harness* with one file."""
    return LedgerRecord.create(
        harness=harness,
        root=root,
        kind="install",
        targets=(
            LedgerTarget(path=path, mode="write_text", ownership_class="apothem-owned"),
        ),
    )


def test_grok_build_reads_the_installs_recorded_as_cursor() -> None:
    assert earlier_names("grok_build") == ("cursor",)


def test_a_harness_with_no_earlier_name_has_none() -> None:
    assert earlier_names("codex") == ()


def test_the_packaged_table_parses() -> None:
    data = Path(apothem.lib.__file__).with_name(install_ledger.EARLIER_NAMES_FILENAME)
    table = parse_earlier_names(data.read_text(encoding="utf-8"))
    assert table["grok_build"] == ("cursor",)


def test_an_absent_table_is_empty() -> None:
    assert dict(parse_earlier_names("sources: {}\n")) == {}


@pytest.mark.parametrize(
    "text",
    [
        "harnesses: []\n",
        "harnesses:\n  grok_build: cursor\n",
        "harnesses:\n  grok_build:\n    - ../cursor\n",
        "harnesses:\n  grok_build:\n    - ''\n",
        "harnesses:\n  grok_build:\n    - cursor\n    - cursor\n",
        "harnesses:\n  grok_build:\n    - cursor\n  other:\n    - cursor\n",
        "harnesses:\n  grok_build:\n    - codex\n  codex:\n    - old\n",
    ],
)
def test_a_malformed_table_is_refused(text: str) -> None:
    with pytest.raises(ValueError, match=r"retired-names\.yaml"):
        parse_earlier_names(text)


def test_read_records_reads_the_earlier_ledger_first_as_this_harness(
    tmp_path: Path,
) -> None:
    state = tmp_path / "state"
    earlier = _record("cursor", tmp_path / "a", "/a/old")
    current = _record("grok_build", tmp_path / "b", "/b/new")
    append_record(earlier, state_root=state)
    append_record(current, state_root=state)

    records = read_records("grok_build", state_root=state)

    assert [r.install_id for r in records] == [earlier.install_id, current.install_id]
    assert {r.harness for r in records} == {"grok_build"}
    assert records[0].targets == earlier.targets
    # The earlier ledger is left as it is by a read.
    assert ledger_path("cursor", state_root=state).is_file()


def test_compaction_moves_the_earlier_records_in_and_removes_the_old_ledger(
    tmp_path: Path,
) -> None:
    state = tmp_path / "state"
    earlier = _record("cursor", tmp_path / "a", "/a/old")
    append_record(earlier, state_root=state)

    kept = compact_records("grok_build", keep_installs=5, state_root=state)

    assert [r.install_id for r in kept] == [earlier.install_id]
    assert not ledger_path("cursor", state_root=state).exists()
    again = read_records("grok_build", state_root=state)
    assert [r.install_id for r in again] == [earlier.install_id]
    assert again[0].harness == "grok_build"


def test_a_dry_run_compaction_leaves_the_earlier_ledger(tmp_path: Path) -> None:
    state = tmp_path / "state"
    append_record(_record("cursor", tmp_path / "a", "/a/old"), state_root=state)

    compact_records("grok_build", keep_installs=5, state_root=state, dry_run=True)

    assert ledger_path("cursor", state_root=state).is_file()
    assert not ledger_path("grok_build", state_root=state).exists()


def test_a_harness_without_earlier_names_reads_only_its_own_ledger(
    tmp_path: Path,
) -> None:
    state = tmp_path / "state"
    append_record(_record("cursor", tmp_path / "a", "/a/old"), state_root=state)
    assert read_records("codex", state_root=state) == []
    assert install_ledger.earlier_names("codex") == ()
