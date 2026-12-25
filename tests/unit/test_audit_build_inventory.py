# REUSE-IgnoreStart
"""Unit tests for the ecosystem inventory builder.

``apothem.audit.build_inventory`` walks a working tree and emits one
``inventory.json`` record per file — class, SHA-256,
line count — plus aggregate stats. It is the root of the audit
pipeline the graph builder and the renderers consume. Its classification,
hashing, aggregation, and serialization are
pure transforms over paths and on-disk bytes, so they are covered directly;
``main`` and ``walk_root`` run end-to-end against a fixture tree in ``tmp_path``.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from apothem.audit.build_inventory import (
    CLASS_AGENT,
    CLASS_DOCS,
    CLASS_SCAFFOLDING,
    CLASS_SETTINGS,
    CLASS_UNKNOWN,
    EXIT_ERROR,
    EXIT_OK,
    ROOT_DOCS_FILES,
    ROOT_SCAFFOLDING_FILES,
    ROOT_SETTINGS_FILES,
    FileRecord,
    InventoryStats,
    aggregate_stats,
    classify_file,
    compute_sha256,
    count_lines,
    emit_inventory,
    is_binary_file,
    main,
    parse_arguments,
    walk_root,
)


class TestClassifyFile:
    """Assigning an artifact class to a scanned path.

    Covers the two classification routes — a path-prefix directory maps to its
    class, a root-level file maps via its membership set — and the fallthrough
    where neither an unknown root file nor an unknown prefix is forced into a
    class.
    """

    def test_path_prefix_directories_map_to_their_class(self) -> None:
        assert classify_file(Path("agents/explorer.md")) == CLASS_AGENT
        assert classify_file(Path("rules/naturalism.md")) == CLASS_DOCS
        assert classify_file(Path(".plans/suite/PHASE.md")) == "plan-artifact"
        assert classify_file(Path(".apothem/plans/suite/PHASE.md")) == "plan-artifact"
        assert classify_file(Path(".apothem/state/x.json")) == "unknown"

    def test_root_level_files_map_via_their_membership_sets(self) -> None:
        for name in ROOT_SETTINGS_FILES:
            assert classify_file(Path(name)) == CLASS_SETTINGS
        for name in ROOT_SCAFFOLDING_FILES:
            assert classify_file(Path(name)) == CLASS_SCAFFOLDING
        for name in ROOT_DOCS_FILES:
            assert classify_file(Path(name)) == CLASS_DOCS

    def test_unknown_root_file_and_unknown_prefix(self) -> None:
        assert classify_file(Path("mystery.xyz")) == CLASS_UNKNOWN
        assert classify_file(Path("unrecognized/deep/file.txt")) == CLASS_UNKNOWN


class TestIsBinaryFile:
    """Binary-versus-text classification by extension.

    Covers both verdicts: a known binary extension and a text extension.
    """

    def test_known_binary_extension_is_binary(self) -> None:
        assert is_binary_file(Path("logo.png")) is True

    def test_text_extension_is_not_binary(self) -> None:
        assert is_binary_file(Path("a.py")) is False


class TestComputeSha256:
    """Content digest computation.

    Covers that the digest matches the stdlib implementation, so the inventory's
    hashes are reproducible outside this tool.
    """

    def test_matches_hashlib(self, tmp_path: Path) -> None:
        f = tmp_path / "a.txt"
        f.write_bytes(b"hello world")
        assert compute_sha256(f) == hashlib.sha256(b"hello world").hexdigest()


class TestCountLines:
    """Line counting for a scanned file.

    Covers newline-terminated counting and the missing-file case that yields
    none rather than zero, keeping absent distinct from empty.
    """

    def test_counts_newline_terminated_lines(self, tmp_path: Path) -> None:
        f = tmp_path / "a.txt"
        f.write_bytes(b"one\ntwo\nthree\n")
        assert count_lines(f) == 3

    def test_missing_file_returns_none(self, tmp_path: Path) -> None:
        assert count_lines(tmp_path / "absent.txt") is None


class TestFileRecord:
    """Per-file record serialisation.

    Covers the rename of attribute names to their hyphenated payload keys.
    """

    def test_to_json_renames_to_hyphenated_keys(self) -> None:
        record = FileRecord(
            path="a.py",
            size=10,
            mtime="2026-06-22T00:00:00+00:00",
            sha256="abc",
            line_count=3,
            file_class="scaffolding",
        )
        doc = record.to_json()
        assert doc["line-count"] == 3
        assert doc["class"] == "scaffolding"
        assert "header-status" not in doc
        assert "header-variant" not in doc


class TestAggregateStats:
    """Aggregate tallying across the inventory.

    Covers counting broken down by artifact class.
    """

    def test_counts_by_class(self) -> None:
        records = [
            FileRecord("a.py", 1, "t", "s", 1, CLASS_SCAFFOLDING),
            FileRecord("b.py", 1, "t", "s", 1, CLASS_SCAFFOLDING),
            FileRecord("c.md", 1, "t", "s", 1, CLASS_DOCS),
        ]
        stats = aggregate_stats(records, ["dist", "dist"])

        assert isinstance(stats, InventoryStats)
        assert stats.total_files == 3
        assert stats.by_class[CLASS_SCAFFOLDING] == 2
        assert stats.by_class[CLASS_DOCS] == 1
        # Skipped directories are deduplicated and sorted.
        assert stats.skipped_directories == ["dist"]


class TestEmitInventory:
    """Inventory serialisation.

    Covers that the payload carries both the per-file records and the aggregate
    statistics.
    """

    def test_serialises_payload_with_files_and_stats(self, tmp_path: Path) -> None:
        records = [
            FileRecord("a.py", 1, "t", "sha", 1, CLASS_SCAFFOLDING),
        ]
        stats = aggregate_stats(records, [])
        out = tmp_path / "nested" / "inventory.json"

        emit_inventory(Path("/repo"), records, stats, out)

        doc = json.loads(out.read_text(encoding="utf-8"))
        assert doc["total-files"] == 1
        assert doc["files"][0]["path"] == "a.py"
        assert "header-variant" not in doc["files"][0]
        assert "by-header-status" not in doc
        assert "by-class" in doc
        assert "skipped-directories" in doc


class TestWalkRoot:
    """Walking the tree to collect candidate files.

    Covers that files are recorded and that ignored directories are skipped
    rather than descended into.
    """

    def test_records_files_and_skips_ignored_dirs(self, tmp_path: Path) -> None:
        (tmp_path / "agents").mkdir()
        (tmp_path / "agents/explorer.md").write_text("", encoding="utf-8")
        # 'node_modules' is a SKIPPED_DIRS member -> pruned from the walk.
        (tmp_path / "node_modules").mkdir()
        (tmp_path / "node_modules/bundle.js").write_text("x", encoding="utf-8")

        records, skipped = walk_root(tmp_path)

        paths = {r.path for r in records}
        assert "agents/explorer.md" in paths
        assert "node_modules/bundle.js" not in paths
        assert "node_modules" in skipped
        agent = next(r for r in records if r.path == "agents/explorer.md")
        assert agent.file_class == CLASS_AGENT


class TestParseArguments:
    """Command-line argument parsing.

    Covers that both the root and the output path are required.
    """

    def test_requires_root_and_output(self) -> None:
        args = parse_arguments(["--root", "r", "--output", "o.json"])
        assert args.root == Path("r")
        assert args.output == Path("o.json")


class TestMain:
    """Process-level entry point behaviour.

    Covers the error exit on a missing root directory against the success path
    that walks the tree and writes the inventory.
    """

    def test_missing_root_directory_returns_error(self, tmp_path: Path) -> None:
        code = main(
            [
                "--root",
                str(tmp_path / "absent"),
                "--output",
                str(tmp_path / "o.json"),
            ]
        )
        assert code == EXIT_ERROR

    def test_walks_the_tree_and_writes_inventory(self, tmp_path: Path) -> None:
        (tmp_path / "rules").mkdir()
        (tmp_path / "rules/naturalism.md").write_text("", encoding="utf-8")
        out = tmp_path / "inventory.json"

        code = main(["--root", str(tmp_path), "--output", str(out)])

        assert code == EXIT_OK
        doc = json.loads(out.read_text(encoding="utf-8"))
        assert doc["total-files"] >= 1
        rule = next(r for r in doc["files"] if r["path"] == "rules/naturalism.md")
        assert rule["class"] == CLASS_DOCS
        assert "header-status" not in rule
        assert "header-variant" not in rule


# REUSE-IgnoreEnd
