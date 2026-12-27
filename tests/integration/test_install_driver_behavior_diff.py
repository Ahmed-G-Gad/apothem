"""Behavior-diff regression wall for the install_driver decomposition.

Re-runs the canonical behavior oracle and asserts the output is byte-identical
to the committed golden corpus at ``tests/fixtures/behavior-diff/install_driver/``.
Any future change that alters rendered native files, dispatch/dry-run results,
ledger records, or the run envelope is caught here. The corpus was captured
from the pre-decomposition god-module; this test is what proves the
decomposition (and every later edit) preserves behavior.

Coverage: plan + dry-run for ALL adapters (fast, no real I/O); full real-install
rendered tree + ledger + envelope for a representative subset spanning the
adapter shapes (user-scope settings + interpreter; project-scope rules-dir;
TOML agent conversion; project-scope TOML commands). The subset is an explicit,
budget-driven scope choice, not a silent cap — the full-matrix real-install
replay is available via ``_install_driver_oracle.capture_full``.
"""

from __future__ import annotations

import difflib
from collections.abc import Mapping
from pathlib import Path

import pytest

from tests._shared.golden_bundle import read_bundle, write_bundle

from . import _behavior_canon as canon
from . import _install_driver_oracle as oracle

GOLDEN = (
    Path(__file__).resolve().parents[1]
    / "fixtures"
    / "behavior-diff"
    / "install_driver"
)

REAL_SUBSET = oracle.REAL_SUBSET

#: How much of the first differing file a failure prints.
_DIFF_LINES = 60


def _tree(folder: Path) -> dict[str, bytes]:
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in folder.rglob("*")
        if path.is_file()
    }


def _diff(golden: bytes, actual: bytes, name: str) -> str:
    """The first lines of a unified diff between two versions of *name*."""
    lines = difflib.unified_diff(
        golden.decode("utf-8", errors="replace").splitlines(),
        actual.decode("utf-8", errors="replace").splitlines(),
        fromfile=f"golden/{name}",
        tofile=f"actual/{name}",
        lineterm="",
    )
    return "\n".join(list(lines)[:_DIFF_LINES])


def _assert_files_match(
    actual: Mapping[str, bytes], golden: Mapping[str, bytes], label: str
) -> None:
    """Fail with a diff when the two sets of files differ in names or content."""
    assert actual.keys() == golden.keys(), (
        f"{label}: file-set drift — "
        f"only-actual={sorted(actual.keys() - golden.keys())[:10]} "
        f"only-golden={sorted(golden.keys() - actual.keys())[:10]}"
    )
    mismatches = [
        name
        for name in sorted(actual)
        if canon.canon_file(actual[name]) != canon.canon_file(golden[name])
    ]
    assert not mismatches, f"{label}: drift in {mismatches[:10]}\n" + _diff(
        golden[mismatches[0]], actual[mismatches[0]], mismatches[0]
    )


def test_behavior_diff_plan_and_dryrun_all_adapters(tmp_path: Path) -> None:
    """plan/ + dryrun/ for every adapter must byte-match the committed golden."""
    out = tmp_path / "corpus"
    oracle.capture(out, fast_adapters=oracle.ALL_ADAPTERS, real_adapters=[])
    for sub in ("plan", "dryrun"):
        _assert_files_match(_tree(out / sub), _tree(GOLDEN / sub), sub)


def test_behavior_diff_real_install_representative(tmp_path: Path) -> None:
    """Real-install rendered tree + ledger + envelope for the representative subset."""
    out = tmp_path / "corpus"
    oracle.capture(out, fast_adapters=[], real_adapters=REAL_SUBSET)
    for name in REAL_SUBSET:
        _assert_files_match(
            read_bundle(out / "rendered" / f"{name}.txt"),
            read_bundle(GOLDEN / "rendered" / f"{name}.txt"),
            f"rendered/{name}",
        )
        assert canon.canon_ledger(
            (out / "ledger" / f"{name}.jsonl").read_bytes()
        ) == canon.canon_ledger((GOLDEN / "ledger" / f"{name}.jsonl").read_bytes()), (
            f"ledger/{name} drift"
        )
        assert canon.canon_render(
            (out / "envelope" / f"{name}.json").read_bytes()
        ) == canon.canon_render((GOLDEN / "envelope" / f"{name}.json").read_bytes()), (
            f"envelope/{name} drift"
        )
        # The files the install wrote in the (scratch) user home: a harness
        # with a ``${USER_HOME}`` target writes its skills and corpus there.
        assert canon.canon_render(
            (out / "home" / f"{name}.json").read_bytes()
        ) == canon.canon_render((GOLDEN / "home" / f"{name}.json").read_bytes()), (
            f"home/{name} drift"
        )


@pytest.mark.parametrize("name", oracle.ALL_ADAPTERS)
def test_golden_corpus_has_every_adapter(name: str) -> None:
    """The committed corpus must carry every registered adapter (no silent gap)."""
    assert (GOLDEN / "plan" / f"{name}.json").is_file()
    assert (GOLDEN / "dryrun" / f"{name}.json").is_file()
    assert read_bundle(GOLDEN / "rendered" / f"{name}.txt")


def test_a_bundle_gives_back_every_file(tmp_path: Path) -> None:
    files = {
        "b/empty.jsonl": b"",
        "b/one-blank-line.txt": b"\n",
        "a.md": b"# Title\n\n==== not a heading ====\n",
        "no-newline.txt": "last line é".encode(),
        "icon.bin": bytes(range(256)),
    }
    bundle = tmp_path / "x.txt"
    write_bundle(bundle, files)
    assert read_bundle(bundle) == files
    text = bundle.read_text(encoding="utf-8")
    assert text.startswith("==== file: a.md ====\n# Title\n")


def test_a_bundle_stores_lf_line_endings(tmp_path: Path) -> None:
    bundle = tmp_path / "x.txt"
    write_bundle(bundle, {"a.ps1": b"one\r\ntwo\r\n"})
    assert read_bundle(bundle) == {"a.ps1": b"one\ntwo\n"}
    bundle.write_bytes(bundle.read_bytes().replace(b"\n", b"\r\n"))
    assert read_bundle(bundle) == {"a.ps1": b"one\ntwo\n"}


def test_a_line_that_reads_as_a_heading_stops_the_write(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match=r"a\.md"):
        write_bundle(tmp_path / "x.txt", {"a.md": b"x\n==== file: b ====\n"})


@pytest.mark.parametrize(
    "text",
    [
        "stray\n==== file: a ====\n",
        "==== file: a\n",
        "==== file: a ====\n==== file: a ====\n",
    ],
)
def test_a_damaged_bundle_is_refused(tmp_path: Path, text: str) -> None:
    bundle = tmp_path / "x.txt"
    bundle.write_text(text, encoding="utf-8", newline="\n")
    with pytest.raises(ValueError, match=r"x\.txt"):
        read_bundle(bundle)


def test_a_mismatch_names_the_file_and_shows_the_changed_lines() -> None:
    with pytest.raises(AssertionError) as failure:
        _assert_files_match(
            {"a.md": b"same\n", "b.md": b"new line\n"},
            {"a.md": b"same\n", "b.md": b"old line\n"},
            "rendered/x",
        )
    message = str(failure.value)
    assert "drift in ['b.md']" in message
    assert "-old line" in message
    assert "+new line" in message
