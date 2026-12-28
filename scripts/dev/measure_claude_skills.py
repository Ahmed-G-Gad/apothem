"""Measure the Claude Code emission of every command against the skill cap.

Claude Code re-attaches only the first 5,000 tokens of an invoked skill after a
context compaction, so the Claude Code emission splits each command into a slim
``SKILL.md`` plus ``references/`` files (``apothem.lib.claude_skill_split``).
This script reports, per command, the source size, the emitted ``SKILL.md`` in
the published plugin tree and in the plugin copy ``apothem install`` writes
(the same file plus the ``## Installed Reference Paths`` note naming the
install's folders; the ``engine_bytes`` field), the reference files, the
headroom to the split budget and whether the installed file fits the cap. Both
paths write every command under its ``/apothem:<name>`` form, so no row is left
out for a Claude Code name. The default install root is the fixed path
``/home/user/.claude``, so the numbers are the same on every machine.

Usage::

    python scripts/dev/measure_claude_skills.py                 # table
    python scripts/dev/measure_claude_skills.py --json          # machine-readable
    python scripts/dev/measure_claude_skills.py --check         # exit 1 when over budget
    python scripts/dev/measure_claude_skills.py --cap 18000     # what-if cap

``--check`` exits 1 when a command-derived skill exceeds the cap even under a
120-character install root, a split exceeds its budget, a ``SKILL.md`` runs
past 500 lines, a split does not restore to its source, a plugin header
loses a field other than the Apothem-only ones, or a native skill breaks its cap
or its pinned ceiling.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]

# Vendored dependencies first, then the engine: the order bin/apothem.mjs and
# assemble_plugin_tree.py use, so the script runs from a bare checkout.
for _path in (_REPO_ROOT / "src" / "apothem" / "_vendor", _REPO_ROOT / "src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import yaml  # noqa: E402

from apothem.harnesses._shared.install_driver_skill_emission import (  # noqa: E402
    _installed_reference_note,
    claude_code_skill_text,
)
from apothem.lib.claude_skill_frontmatter import METADATA_KEYS  # noqa: E402
from apothem.lib.claude_skill_split import (  # noqa: E402
    BYTES_PER_TOKEN,
    NATIVE_SKILL_CEILINGS,
    NOTE_RESERVE_BYTES,
    SKILL_MD_CAP_BYTES,
    SKILL_MD_MAX_LINES,
    WINDOW_TOKENS,
    restore_command_skill,
    split_command_skill,
    without_bindings,
)
from apothem.lib.frontmatter import split_frontmatter  # noqa: E402

#: Source package the commands and skills are read from.
SRC_ROOT = _REPO_ROOT / "src" / "apothem"
#: Fixed install root: the note's size depends on it, so the report must not.
DEFAULT_ROOT = Path("/home/user/.claude")
#: Install-root length the cap must hold at (the note reserve covers up to 140).
CHECK_ROOT_LENGTH = 120
#: Headroom under this many bytes is reported as a warning.
HEADROOM_WARN_BYTES = 300

_DOC_FILES = frozenset({"README.md", "AGENTS.md"})


@dataclass(frozen=True)
class Row:
    """What was measured of one command.

    Attributes:
        name: The command.
        shadowed: Whether a native skill of the same name ships in its place.
        source_bytes: The size of the command's source file.
        plugin_bytes: The size of its ``SKILL.md`` in the plugin tree, which has no note
            about the install's folders.
        engine_bytes: The size of its ``SKILL.md`` in the plugin copy ``apothem
            install`` writes, with that note.
        reference_bytes: The size of its reference files together.
        reference_count: How many reference files it has.
        step_files: How many steps were moved into such files.
        moved_sections: The sections that were moved.
        budget_bytes: The size the split may use for ``SKILL.md``.
        headroom_bytes: The budget less *plugin_bytes*; negative when it is over.
        headroom_warning: Whether fewer than :data:`HEADROOM_WARN_BYTES` are left.
        fits_cap: Whether *engine_bytes* is within the cap.
        fits_cap_long_root: The same for an install folder whose path is
            :data:`CHECK_ROOT_LENGTH` characters long.
        est_tokens: The estimated number of tokens of the installed file.
        fits_window: Whether that is within what stays after a context compaction.
        lines: The number of lines of ``SKILL.md``.
        restore_ok: Whether the split files give back the source.
        unfold_ok: Whether the header lost only Apothem's own fields.
    """

    name: str
    shadowed: bool
    source_bytes: int
    plugin_bytes: int
    engine_bytes: int
    reference_bytes: int
    reference_count: int
    step_files: int
    moved_sections: tuple[str, ...]
    budget_bytes: int
    headroom_bytes: int
    headroom_warning: bool
    fits_cap: bool
    fits_cap_long_root: bool
    est_tokens: int
    fits_window: bool
    lines: int
    restore_ok: bool
    unfold_ok: bool


@dataclass(frozen=True)
class NativeRow:
    """What was measured of one native skill.

    Attributes:
        name: The skill.
        bytes: The size of its ``SKILL.md``.
        lines: Its number of lines.
        ceiling: The size it is allowed above the cap, or None without an exception.
        over_cap: Whether it is over the cap.
        ok: Whether it is within the cap, or over it and within its ceiling.
    """

    name: str
    bytes: int
    lines: int
    ceiling: int | None
    over_cap: bool
    ok: bool


def _size(text: str) -> int:
    return len(text.encode("utf-8"))


def _fields(text: str) -> dict[str, object]:
    parts = split_frontmatter(text)
    if parts is None:
        return {}
    loaded = yaml.safe_load(parts[0].split("\n", 1)[1].rsplit("---", 1)[0])
    return loaded if isinstance(loaded, dict) else {}


def _unfolds(source: str, emitted: str) -> bool:
    """Return True when only the Apothem keys are gone and the rename undoes."""
    fields = _fields(emitted)
    if "user-invocable" in fields:
        fields["userInvocable"] = fields.pop("user-invocable")
    expected = {k: v for k, v in _fields(source).items() if k not in METADATA_KEYS}
    return fields == expected


def _budget(cap: int) -> int:
    return cap - NOTE_RESERVE_BYTES


def measure(*, install_root: Path = DEFAULT_ROOT, cap: int | None = None) -> list[Row]:
    """Measure each command's skill file against the size limit.

    Args:
        install_root: Root whose ``## Installed Reference Paths`` note is
            appended for the CLI install figures.
        cap: Re-split at a budget of ``cap`` minus the note reserve and judge
            against ``cap``. ``None`` uses the production budget and cap.

    Returns:
        One :class:`Row` per command, sorted by name.
    """
    limit = SKILL_MD_CAP_BYTES if cap is None else cap
    note = _installed_reference_note("claude_code", install_root)
    long_note = _installed_reference_note(
        "claude_code", Path("/" + "r" * (CHECK_ROOT_LENGTH - 1))
    )
    native = {p.parent.name for p in (SRC_ROOT / "skills").glob("*/SKILL.md")}
    rows: list[Row] = []
    for command in sorted((SRC_ROOT / "commands").glob("*.md")):
        if command.name in _DOC_FILES:
            continue
        source = command.read_text(encoding="utf-8")
        folded = claude_code_skill_text(source)
        split = (
            split_command_skill(folded)
            if cap is None
            else split_command_skill(folded, budget=_budget(cap))
        )
        plugin = split.skill.rstrip() + "\n"
        engine_bytes = _size(plugin + note)
        budget = _budget(limit)
        headroom = budget - _size(plugin)
        tokens = round(engine_bytes / BYTES_PER_TOKEN)
        rows.append(
            Row(
                name=command.stem,
                shadowed=command.stem in native,
                source_bytes=_size(source),
                plugin_bytes=_size(plugin),
                engine_bytes=engine_bytes,
                reference_bytes=sum(_size(t) for t in split.references.values()),
                reference_count=len(split.references),
                step_files=len(split.moved_steps),
                moved_sections=split.moved_sections,
                budget_bytes=budget,
                headroom_bytes=headroom,
                headroom_warning=headroom < HEADROOM_WARN_BYTES,
                fits_cap=engine_bytes <= limit,
                fits_cap_long_root=_size(plugin + long_note) <= limit,
                est_tokens=tokens,
                fits_window=tokens <= WINDOW_TOKENS,
                lines=len(plugin.split("\n")) - 1,
                restore_ok=restore_command_skill(split.skill, split.references)
                == without_bindings(folded),
                unfold_ok=_unfolds(source, folded),
            )
        )
    return sorted(rows, key=lambda row: row.name)


def native_skills(*, cap: int | None = None) -> list[NativeRow]:
    """Measure each native skill's ``SKILL.md`` against the size limit.

    Args:
        cap: The size limit in bytes; None uses the production cap.

    Returns:
        One :class:`NativeRow` per native skill, sorted by name.
    """
    limit = SKILL_MD_CAP_BYTES if cap is None else cap
    rows: list[NativeRow] = []
    for skill in sorted((SRC_ROOT / "skills").glob("*/SKILL.md")):
        text = claude_code_skill_text(skill.read_text(encoding="utf-8"))
        size = _size(text)
        ceiling = NATIVE_SKILL_CEILINGS.get(skill.parent.name)
        over = size > limit
        ok = (not over) if ceiling is None else (over and size <= ceiling)
        rows.append(
            NativeRow(skill.parent.name, size, text.count("\n"), ceiling, over, ok)
        )
    return rows


def problems(
    rows: Sequence[Row], natives: Sequence[NativeRow], *, cap: int | None = None
) -> list[str]:
    """Return the ``--check`` failures, one line each.

    Args:
        rows: The rows :func:`measure` returned.
        natives: The rows :func:`native_skills` returned.
        cap: The size limit in bytes; None uses the production cap and also checks the
            compaction window.

    Returns:
        The messages; empty when everything fits.
    """
    limit = SKILL_MD_CAP_BYTES if cap is None else cap
    found: list[str] = []
    for row in rows:
        if not row.restore_ok:
            found.append(f"{row.name}: split does not restore to the source")
        if not row.unfold_ok:
            found.append(
                f"{row.name}: plugin header lost a field beyond the Apothem keys"
            )
        if row.shadowed:
            continue
        if not row.fits_cap_long_root:
            found.append(f"{row.name}: over {limit} B under a 120-character root")
        if row.headroom_bytes < 0:
            found.append(f"{row.name}: {-row.headroom_bytes} B over the split budget")
        if row.lines > SKILL_MD_MAX_LINES:
            found.append(f"{row.name}: {row.lines} lines, over {SKILL_MD_MAX_LINES}")
        if cap is None and not row.fits_window:
            found.append(
                f"{row.name}: about {row.est_tokens} tokens, over the "
                f"{WINDOW_TOKENS}-token post-compaction window"
            )
    for native in natives:
        if not native.ok:
            found.append(f"native skill {native.name}: {native.bytes} B breaks its cap")
    return found


def _table(rows: Sequence[Row], natives: Sequence[NativeRow], limit: int) -> str:
    """Render the rows as a text table, largest command first, with the totals below."""
    out = [
        f"{'command':22s} {'source':>7s} {'plugin':>7s} {'cli':>7s} "
        f"{'refs B':>7s} {'refs':>4s} {'steps':>5s} {'room':>6s} {'tok':>5s} "
        f"{'lines':>5s}  notes"
    ]
    for row in sorted(rows, key=lambda r: (-r.engine_bytes, r.name)):
        notes: list[str] = []
        if row.shadowed:
            notes.append("shadowed by native skill")
        if row.headroom_warning:
            notes.append("LOW HEADROOM")
        if not row.fits_cap:
            notes.append("OVER CAP")
        if not row.fits_window:
            notes.append("OVER WINDOW")
        if row.moved_sections:
            notes.append("moved: " + ", ".join(row.moved_sections))
        out.append(
            f"{row.name:22s} {row.source_bytes:7d} {row.plugin_bytes:7d} "
            f"{row.engine_bytes:7d} {row.reference_bytes:7d} {row.reference_count:4d} "
            f"{row.step_files:5d} {row.headroom_bytes:6d} {row.est_tokens:5d} "
            f"{row.lines:5d}  " + "; ".join(notes)
        )
    emitted = [r for r in rows if not r.shadowed]
    out.append("")
    out.append(
        f"{len(rows)} commands, {len(emitted)} emitted; cap {limit} B "
        f"({BYTES_PER_TOKEN} B/token estimate, {WINDOW_TOKENS}-token window)."
    )
    out.append(
        f"max CLI install SKILL.md {max(r.engine_bytes for r in emitted)} B, "
        f"max plugin SKILL.md {max(r.plugin_bytes for r in emitted)} B, "
        f"{sum(r.reference_count for r in emitted)} reference files "
        f"({sum(r.step_files for r in emitted)} step files)."
    )
    out.append("")
    out.append("Native skills (informational):")
    for native in sorted(natives, key=lambda n: (-n.bytes, n.name)):
        flag = ""
        if native.ceiling is not None:
            flag = f"  PINNED over cap, ceiling {native.ceiling} B"
        elif native.over_cap:
            flag = "  OVER CAP"
        out.append(
            f"  {native.name:22s} {native.bytes:7d} B {native.lines:4d} lines{flag}"
        )
    return "\n".join(out)


def main(argv: Sequence[str] | None = None) -> int:
    """Print the size report, as a table or as JSON.

    Args:
        argv: The arguments without the program name; None reads the command line.

    Returns:
        1 when ``--check`` is given and the report has a problem, otherwise 0.
    """
    parser = argparse.ArgumentParser(
        description="Measure the Claude Code skill emission against its cap."
    )
    parser.add_argument(
        "--json", action="store_true", help="print JSON instead of a table"
    )
    parser.add_argument("--check", action="store_true", help="exit 1 on any problem")
    parser.add_argument(
        "--cap", type=int, help="re-split and judge at this cap in bytes"
    )
    parser.add_argument(
        "--install-root",
        type=Path,
        default=DEFAULT_ROOT,
        help=f"install root for the note (default {DEFAULT_ROOT.as_posix()})",
    )
    args = parser.parse_args(argv)
    rows = measure(install_root=args.install_root, cap=args.cap)
    natives = native_skills(cap=args.cap)
    found = problems(rows, natives, cap=args.cap)
    limit = SKILL_MD_CAP_BYTES if args.cap is None else args.cap
    if args.json:
        payload = {
            "cap_bytes": limit,
            "budget_bytes": _budget(limit),
            "note_reserve_bytes": NOTE_RESERVE_BYTES,
            "install_root": args.install_root.as_posix(),
            "bytes_per_token": BYTES_PER_TOKEN,
            "commands": [asdict(row) for row in rows],
            "native_skills": [asdict(native) for native in natives],
            "problems": found,
        }
        print(json.dumps(payload, indent=2))
    else:
        print(_table(rows, natives, limit))
        for line in found:
            print(f"PROBLEM: {line}")
    return 1 if args.check and found else 0


if __name__ == "__main__":
    raise SystemExit(main())
