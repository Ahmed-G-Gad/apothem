"""Walk an ecosystem root and produce a machine-readable inventory.

Why this tool exists. Subsequent audit work (drift detection,
multi-surface conventions, validator authoring) needs a single
authoritative description of every file in the working tree: its path,
size, content hash, line count, and ecosystem-class. Without that one
source of truth, each consumer would re-walk the tree with subtly
different filters and produce drift between scans.
This tool emits ``inventory.json`` once; every downstream pass reads it.

What the inventory captures. Per file: ``path`` (relative to root),
``size`` (bytes), ``mtime`` (ISO 8601 UTC), ``sha256`` (hex digest),
``line-count`` (text files only — None for binaries), ``class`` (one of
the canonical thirteen classes below).

What the inventory excludes. Version-control internals (``.git``),
Python bytecode caches (``__pycache__``), virtual environments
(``.venv`` / ``venv`` / ``env`` / ``.tox``), node modules, and the
audit-output directory itself (``.audit``). The exclusion list is
deliberate: these are derivative state, not source artifacts, and
including them would inflate aggregate counts without informing any
downstream consumer.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Final

# Thirteen canonical ecosystem classes. ``classify_artifacts`` gives each file
# its verdict from them; this pass assigns one class per
# file via path-prefix lookup with extension-based fallbacks.
CLASS_MEMORY: Final[str] = "memory"
CLASS_AGENT: Final[str] = "agent"
CLASS_COMMAND: Final[str] = "command"
CLASS_SKILL: Final[str] = "skill"
CLASS_HOOK: Final[str] = "hook"
CLASS_OUTPUT_STYLE: Final[str] = "output-style"
CLASS_STATUSLINE: Final[str] = "statusline"
CLASS_SETTINGS: Final[str] = "settings"
CLASS_MCP: Final[str] = "mcp"
CLASS_DOCS: Final[str] = "docs"
CLASS_SCAFFOLDING: Final[str] = "scaffolding"
CLASS_PLAN_ARTIFACT: Final[str] = "plan-artifact"
CLASS_UNKNOWN: Final[str] = "unknown"

ALL_CLASSES: Final[tuple[str, ...]] = (
    CLASS_MEMORY,
    CLASS_AGENT,
    CLASS_COMMAND,
    CLASS_SKILL,
    CLASS_HOOK,
    CLASS_OUTPUT_STYLE,
    CLASS_STATUSLINE,
    CLASS_SETTINGS,
    CLASS_MCP,
    CLASS_DOCS,
    CLASS_SCAFFOLDING,
    CLASS_PLAN_ARTIFACT,
    CLASS_UNKNOWN,
)

# Path-prefix to class mapping. The ordering is irrelevant — every key is
# matched against the file's relative-path top-level segment. Files outside
# any registered prefix fall through to extension-based classification.
PATH_PREFIX_CLASSES: Final[dict[str, str]] = {
    "memory": CLASS_MEMORY,
    "projects": CLASS_MEMORY,
    "agents": CLASS_AGENT,
    "commands": CLASS_COMMAND,
    "skills": CLASS_SKILL,
    "hooks": CLASS_HOOK,
    "output-styles": CLASS_OUTPUT_STYLE,
    "statusline": CLASS_STATUSLINE,
    "statuslines": CLASS_STATUSLINE,
    "settings": CLASS_SETTINGS,
    "mcp": CLASS_MCP,
    "docs": CLASS_DOCS,
    "rules": CLASS_DOCS,
    "examples": CLASS_DOCS,
    "schemas": CLASS_SCAFFOLDING,
    "scripts": CLASS_SCAFFOLDING,
    "tests": CLASS_SCAFFOLDING,
    "templates": CLASS_SCAFFOLDING,
    "assets": CLASS_SCAFFOLDING,
    ".github": CLASS_SCAFFOLDING,
    "packaging": CLASS_SCAFFOLDING,
    ".plans": CLASS_PLAN_ARTIFACT,
}

# The plans home. The other folders of ``.apothem`` hold other state, so its
# top-level segment alone does not make a file a plan-artifact.
PLANS_HOME: Final[tuple[str, str]] = (".apothem", "plans")

# Settings files at the working-tree root carry the settings class regardless
# of the absent ``settings/`` directory. The Claude-Code installable example
# (``settings.json``) lives under
# ``examples/harnesses/claude-code/native-install/`` and is classified via the
# ``examples`` path-prefix entry, not by root-filename.
ROOT_SETTINGS_FILES: Final[frozenset[str]] = frozenset(
    {
        ".mcp.json",
        ".credentials.json",
    }
)

# Files at the working-tree root that contribute to the scaffolding class.
# Covers the build-runner, lint configs, line-ending policy, install/update/
# uninstall scripts, version pin, secret-scan config, license policy,
# and contributor mapping that any modern dotfiles repository carries at root.
ROOT_SCAFFOLDING_FILES: Final[frozenset[str]] = frozenset(
    {
        "Makefile",
        "VERSION",
        "pyproject.toml",
        ".gitignore",
        ".gitattributes",
        ".editorconfig",
        ".gitleaks.toml",
        ".gitmessage",
        ".licenserc.yaml",
        ".mailmap",
        ".markdownlint.json",
        ".markdownlint.jsonc",
        ".markdownlint-cli2.jsonc",
        ".prettierrc",
        ".prettierignore",
        ".shellcheckrc",
        ".pre-commit-config.yaml",
        "scripts/installer/install.sh",
        "scripts/installer/install.ps1",
        "scripts/installer/update.sh",
        "scripts/installer/update.ps1",
        "scripts/installer/uninstall.sh",
        "scripts/installer/uninstall.ps1",
    }
)

# Documentation files at the working-tree root.
ROOT_DOCS_FILES: Final[frozenset[str]] = frozenset(
    {
        "CLAUDE.md",
        "README.md",
        "LICENSE",
        "CHANGELOG.md",
        "CONTRIBUTING.md",
        "CODE_OF_CONDUCT.md",
        "SECURITY.md",
        "AUTHORS",
        ".mcp.json.notes.md",
    }
)

# Directory names skipped during the walk. These are derivative state, not
# source artifacts. The set covers four distinct origins: version-control
# internals (``.git``), language-tooling caches (``__pycache__``,
# ``.pytest_cache``, ``.mypy_cache``, ``.ruff_cache``, ``node_modules``,
# ``.tox``), virtual environments (``.venv``, ``venv``, ``env``,
# ``apothem.egg-info``), and Claude Code harness-managed state
# (``file-history``, ``debug``, ``todos``, ``shell-snapshots``, ``ide``,
# ``sessions``, ``session-env``, ``runtime-data``, ``cache``, ``downloads``,
# ``backups``, ``statsig``, ``telemetry``, ``plugins``). The audit-output
# directory itself (``.audit``) is also skipped to keep self-reference out
# of the inventory.
SKIPPED_DIRS: Final[frozenset[str]] = frozenset(
    {
        # Version-control internals.
        ".git",
        # Language-tooling caches.
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        ".tox",
        "node_modules",
        # Virtual environments and Python build artifacts.
        ".venv",
        "venv",
        "env",
        "apothem.egg-info",
        # Audit output (self-reference).
        ".audit",
        # IDE workspace state.
        ".vscode",
        ".idea",
        # Claude Code harness-managed state.
        "file-history",
        "debug",
        "todos",
        "shell-snapshots",
        "ide",
        "sessions",
        "session-env",
        "runtime-data",
        "cache",
        "downloads",
        "backups",
        "statsig",
        "telemetry",
        "plugins",
    }
)

# File extensions treated as binary. The line-count returns None for these.
BINARY_EXTENSIONS: Final[frozenset[str]] = frozenset(
    {
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".ico",
        ".webp",
        ".pdf",
        ".zip",
        ".tar",
        ".gz",
        ".tgz",
        ".7z",
        ".rar",
        ".exe",
        ".dll",
        ".so",
        ".dylib",
        ".bin",
        ".pyc",
        ".pyo",
        ".woff",
        ".woff2",
        ".ttf",
        ".otf",
        ".eot",
        ".mp3",
        ".mp4",
        ".webm",
        ".mov",
        ".avi",
    }
)

# Buffer size for SHA-256 streaming digest. Sized to balance syscall count
# against memory residency for the small-to-medium file sizes typical in
# this ecosystem.
SHA256_BUFFER_BYTES: Final[int] = 65_536

EXIT_OK: Final[int] = 0
EXIT_ERROR: Final[int] = 1


@dataclass(slots=True)
class FileRecord:
    """One file's row in ``inventory.json``.

    Attributes:
        path: The file, relative to the root.
        size: Its size in bytes.
        mtime: When it was last changed, in ISO 8601 form.
        sha256: The hash of its content.
        line_count: Its number of lines, or None for a file that is not text.
        file_class: What :func:`classify_file` returned.
    """

    path: str
    size: int
    mtime: str
    sha256: str
    line_count: int | None
    file_class: str

    def to_json(self) -> dict[str, object]:
        """Render the record as the JSON-friendly dict the inventory emits."""
        return {
            "path": self.path,
            "size": self.size,
            "mtime": self.mtime,
            "sha256": self.sha256,
            "line-count": self.line_count,
            "class": self.file_class,
        }


@dataclass(slots=True)
class InventoryStats:
    """The totals of one inventory run.

    Attributes:
        total_files: How many files the inventory lists.
        by_class: Class -> number of files.
        skipped_directories: The folders the walk left out.
    """

    total_files: int = 0
    by_class: dict[str, int] = field(default_factory=dict)
    skipped_directories: list[str] = field(default_factory=list)


def classify_file(relative_path: Path) -> str:
    """Resolve the ecosystem-class for a file given its path relative to root.

    Path-prefix lookup is the primary signal; root-level filename matches
    cover the scaffolding / docs / settings cases at the working-tree root
    where no enclosing directory carries a registered prefix.

    Args:
        relative_path: The file's path under the root.

    Returns:
        One of :data:`ALL_CLASSES`; :data:`CLASS_UNKNOWN` when nothing matches.

    Example:
        >>> classify_file(Path("rules/session-closure.md"))
        'docs'
    """
    parts = relative_path.parts
    if not parts:
        return CLASS_UNKNOWN

    if len(parts) == 1:
        name = parts[0]
        if name in ROOT_SETTINGS_FILES:
            return CLASS_SETTINGS
        if name in ROOT_SCAFFOLDING_FILES:
            return CLASS_SCAFFOLDING
        if name in ROOT_DOCS_FILES:
            return CLASS_DOCS
        return CLASS_UNKNOWN

    if parts[:2] == PLANS_HOME and len(parts) > 2:
        return CLASS_PLAN_ARTIFACT

    top = parts[0]
    if top in PATH_PREFIX_CLASSES:
        return PATH_PREFIX_CLASSES[top]

    return CLASS_UNKNOWN


def is_binary_file(relative_path: Path) -> bool:
    """Treat the file as binary based on its extension.

    Conservative — when the suffix is not a known binary extension, the
    file is read as text.
    """
    return relative_path.suffix.lower() in BINARY_EXTENSIONS


def compute_sha256(absolute_path: Path) -> str:
    """Stream the file through SHA-256 and return the lowercase hex digest.

    Args:
        absolute_path: The file to read, in chunks, so its size does not matter.

    Returns:
        64 hexadecimal digits.
    """
    digest = hashlib.sha256()
    with absolute_path.open("rb") as handle:
        while chunk := handle.read(SHA256_BUFFER_BYTES):
            digest.update(chunk)
    return digest.hexdigest()


def count_lines(absolute_path: Path) -> int | None:
    """Count the lines of a file, whatever its encoding.

    Args:
        absolute_path: The file to read.

    Returns:
        The number of lines, a last one without a newline included, or None when the
        file cannot be read.
    """
    try:
        with absolute_path.open("rb") as handle:
            count = 0
            for _ in handle:
                count += 1
            return count
    except OSError:
        return None


def walk_root(root: Path) -> tuple[list[FileRecord], list[str]]:
    """Walk the working tree and emit a record per file plus the skipped dirs.

    Args:
        root: The folder to walk.

    Returns:
        ``(records, skipped)``: one record per readable file, and the relative path of
        each folder of :data:`SKIPPED_DIRS` that was not entered.
    """
    records: list[FileRecord] = []
    skipped: list[str] = []

    for current, dirnames, filenames in _ordered_walk(root):
        original = list(dirnames)
        dirnames[:] = [name for name in dirnames if name not in SKIPPED_DIRS]
        for removed in original:
            if removed in SKIPPED_DIRS:
                rel = (current / removed).relative_to(root).as_posix()
                skipped.append(rel)

        for name in sorted(filenames):
            absolute = current / name
            if not absolute.is_file():
                continue
            try:
                relative = absolute.relative_to(root)
            except ValueError:
                continue

            try:
                stat = absolute.stat()
            except OSError:
                continue

            file_class = classify_file(relative)
            try:
                sha256 = compute_sha256(absolute)
            except OSError:
                continue

            line_count = None if is_binary_file(relative) else count_lines(absolute)
            mtime = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat()

            records.append(
                FileRecord(
                    path=relative.as_posix(),
                    size=stat.st_size,
                    mtime=mtime,
                    sha256=sha256,
                    line_count=line_count,
                    file_class=file_class,
                )
            )

    return records, skipped


def _ordered_walk(
    root: Path,
) -> Iterator[tuple[Path, list[str], list[str]]]:
    """Deterministic os.walk-equivalent — sorts directory names in place."""
    import os

    for current, dirnames, filenames in os.walk(root):
        dirnames.sort()
        yield Path(current), dirnames, filenames


def aggregate_stats(records: list[FileRecord], skipped: list[str]) -> InventoryStats:
    """Build the stats block emitted alongside the per-file array.

    Args:
        records: The file records :func:`walk_root` returned.
        skipped: The skipped folders; repeats are dropped.

    Returns:
        The totals, with a count of 0 for each class that has no file.
    """
    stats = InventoryStats(skipped_directories=sorted(set(skipped)))
    stats.total_files = len(records)
    for cls in ALL_CLASSES:
        stats.by_class[cls] = 0
    for record in records:
        stats.by_class[record.file_class] = stats.by_class.get(record.file_class, 0) + 1
    return stats


def emit_inventory(
    root: Path, records: list[FileRecord], stats: InventoryStats, output: Path
) -> None:
    """Write the inventory as indented JSON.

    Args:
        root: The folder the inventory describes.
        records: One record per file.
        stats: The totals.
        output: The file to write. Its folder is created when missing.
    """
    payload = {
        "root": str(root),
        "generated-at": datetime.now(tz=timezone.utc).isoformat(),
        "total-files": stats.total_files,
        "by-class": stats.by_class,
        "skipped-directories": stats.skipped_directories,
        "files": [record.to_json() for record in records],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=False, ensure_ascii=False)
        handle.write("\n")


def parse_arguments(argv: list[str]) -> argparse.Namespace:
    """Parse the command line; every option is required.

    Args:
        argv: The arguments without the program name.

    Returns:
        The two paths as given.
    """
    parser = argparse.ArgumentParser(
        prog="build_inventory",
        description="Walk an ecosystem root and emit inventory.json.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        required=True,
        help="Root directory to inventory (e.g., the working tree).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Output JSON path (e.g., .audit/inventory.json).",
    )
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    """Run the script: read the inputs, write the output, print one summary line.

    Args:
        argv: The arguments without the program name.

    Returns:
        0 when the inventory was written, 1 when the root is not a folder.
    """
    args = parse_arguments(argv)
    root = args.root.resolve()
    output = args.output.resolve()

    if not root.is_dir():
        print(f"error: root is not a directory: {root}", file=sys.stderr)
        return EXIT_ERROR

    records, skipped = walk_root(root)
    stats = aggregate_stats(records, skipped)
    emit_inventory(root, records, stats, output)

    unknown_count = stats.by_class.get(CLASS_UNKNOWN, 0)
    unknown_pct = (unknown_count / stats.total_files * 100) if stats.total_files else 0
    print(
        f"inventory: {stats.total_files} files; "
        f"unknown={unknown_count} ({unknown_pct:.1f}%); "
        f"output={output}"
    )
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
