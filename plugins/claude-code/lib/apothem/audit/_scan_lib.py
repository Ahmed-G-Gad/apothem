"""Shared helpers for the drift / classification scan family.

Why this module exists. The eight drift scans plus the classification
pass and the synthesis pass all share the same scaffolding: load the
inventory once, filter to the narrative-surface subset, walk those files
with a per-file callable, and emit a JSON document with a stable schema
(``generated`` ISO timestamp, ``inventory-source`` SHA256, ``hits`` array
of finding records). Centralizing the scaffolding here removes the
copy-paste pressure that would otherwise produce subtle drift between
scanner outputs.

What this module exports.

- ``CONTENT_ROOT`` — the ``src/apothem/`` content root the inventory is
  built against; the default ``--root`` for inventory-record-resolving
  scanners.
- ``load_inventory(path)`` — parse ``inventory.json`` and return its
  records as a list of dictionaries. Raises ``FileNotFoundError`` if the
  inventory is absent (the dispatcher reports prerequisite-missing).
- ``narrative_surface_filter(record)`` — predicate selecting the file
  classes whose contents carry prose / directives / configuration that
  drift scans should walk. Excludes ``memory`` (per-project state),
  ``plan-artifact`` (this suite's artifacts; auto-classified at the
  matrix step), and the audit-output tree.
- ``read_text_safely(path)`` — open a file as UTF-8 with replacement
  fallback, returning ``""`` for binary or unreadable files. Scanners
  that fail-soft on decode errors keep running across mixed-encoding
  corpora.
- ``emit_json(out_path, scanner, hits, inventory_sha)`` — write a scan
  output with the canonical envelope ``{generated, scanner,
  inventory-source-sha256, hit-count, hits}``.
- ``Hit`` — small dataclass standardizing a finding record's shape
  across scanners (``file``, ``line``, ``signal``, ``severity``,
  ``remediation``).
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Final, TypeAlias

# Per-scan callback signature: receives the resolved file path, the
# inventory record, and the file's text content; returns the hits the
# scanner found in that file.
WalkCallback: TypeAlias = Callable[[Path, dict[str, Any], str], list["Hit"]]

# The content root the drift / classification inventory is built against —
# the ``src/apothem/`` package directory, one level up from this ``audit/``
# package. It is the default ``--root`` for every inventory-record-resolving
# scanner: inventory record paths are content-root-relative (``rules/…``,
# ``hooks/…``), so a scanner resolves a file as ``CONTENT_ROOT / record["path"]``.
# Repo-root tools (instruction-surface presence, plans-provenance, header
# coverage) anchor on the repository root and keep their own ``--root`` default.
CONTENT_ROOT: Final[Path] = Path(__file__).resolve().parents[1]

NARRATIVE_CLASSES: Final[frozenset[str]] = frozenset(
    {
        "agent",
        "command",
        "skill",
        "hook",
        "output-style",
        "statusline",
        "settings",
        "scaffolding",
        "docs",
        "mcp",
    }
)

SEVERITY_HIGH: Final[str] = "HIGH"
SEVERITY_MEDIUM: Final[str] = "MEDIUM"
SEVERITY_LOW: Final[str] = "LOW"


@dataclass(frozen=True)
class Hit:
    """One problem a scanner reports.

    Every scanner fills the same fields, so :mod:`synthesize_drift` can rank,
    sort and group the problems of all scanners together.

    Attributes:
        file: The file, relative to the scanned root.
        line: The line, counted from 1; 0 for the whole file.
        signal: What was found, as text.
        severity: :data:`SEVERITY_HIGH`, :data:`SEVERITY_MEDIUM` or
            :data:`SEVERITY_LOW`.
        remediation: What to do about it.
        extra: Facts only this scanner has.
    """

    file: str
    line: int
    signal: str
    severity: str
    remediation: str
    extra: dict[str, Any] = field(default_factory=dict)


def load_inventory(path: Path) -> tuple[list[dict[str, Any]], str]:
    """Read the inventory and take its hash.

    Every scan report carries the hash, so a reader can tell when a report
    belongs to an older inventory.

    Args:
        path: The ``inventory.json`` file to read.

    Returns:
        The per-file records and the SHA-256 of the file's bytes.
    """
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    payload = json.loads(raw.decode("utf-8"))
    records = payload.get("files", [])
    return records, sha


def narrative_surface_filter(record: dict[str, Any]) -> bool:
    """Tell whether a file holds instructions or prose that a scanner reads.

    Memory and plan files stay out: they hold the state of one project. A file
    of class ``unknown`` stays out too, because the inventory already reports
    it.

    Args:
        record: The file's inventory record.

    Returns:
        True for the classes in :data:`NARRATIVE_CLASSES`.
    """
    cls = record.get("class", "")
    return cls in NARRATIVE_CLASSES


def read_text_safely(path: Path, max_bytes: int = 5_000_000) -> str:
    """Read a file as UTF-8, or return ``""`` when it cannot be read.

    Bytes that are not UTF-8 become replacement characters. The size limit keeps
    a scanner off a binary file that the inventory took for text.

    Args:
        path: The file to read.
        max_bytes: The largest size that is read.

    Returns:
        The text; ``""`` for a file that is too large, missing or unreadable.
    """
    try:
        if path.stat().st_size > max_bytes:
            return ""
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def walk_narrative_surfaces(
    records: Iterable[dict[str, Any]],
    root: Path,
    callback: Callable[[Path, dict[str, Any], str], list[Hit]],
) -> list[Hit]:
    """Run one check over every file that holds instructions or prose.

    Args:
        records: The inventory's records.
        root: The folder their paths start from.
        callback: The check. It gets the file's path, its record and its text, and
            returns what it found.

    Returns:
        All problems, in the order of *records*. Empty and unreadable files are skipped.
    """
    hits: list[Hit] = []
    for record in records:
        if not narrative_surface_filter(record):
            continue
        rel = record.get("path", "")
        path = root / rel
        content = read_text_safely(path)
        if not content:
            continue
        hits.extend(callback(path, record, content))
    return hits


def emit_json(
    out_path: Path,
    scanner: str,
    hits: list[Hit],
    inventory_sha: str,
) -> None:
    """Write a scanner's report as JSON.

    Args:
        out_path: The file to write. Its folder is created when missing.
        scanner: The scanner's name.
        hits: What it found.
        inventory_sha: The hash :func:`load_inventory` returned.
    """
    payload = {
        "generated": datetime.now(timezone.utc).isoformat(),
        "scanner": scanner,
        "inventory-source-sha256": inventory_sha,
        "hit-count": len(hits),
        "hits": [asdict(h) for h in hits],
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(payload, indent=2, sort_keys=False) + "\n",
        encoding="utf-8",
    )
