"""Copy the shared disciplines section into every single-file instruction anchor.

Each anchor below loads into every session of its harness as the only Apothem
rule text that harness reads at start, so each carries the same
``## Engineering disciplines in force`` section, copied byte for byte from
``src/apothem/harnesses/_shared/disciplines.md``. Antigravity is left out: it
loads the always-on rules themselves. Hermes reads no anchor from its home, so
its copy is a skill it loads at the start of every session. OpenClaw's rules
file takes the text at install time (``harnesses/open_claw/rules_file.py``), so
it is not listed. The root ``GEMINI.md`` and ``QWEN.md``,
which the Gemini CLI and Qwen Code extensions load, carry it too.

An anchor that already has the section gets it replaced in place; one without
it gets the section inserted before the heading named for it below, or
appended at the end.

Usage:
    python scripts/dev/sync_anchor_disciplines.py           # rewrite anchors
    python scripts/dev/sync_anchor_disciplines.py --check   # report drift

Exit codes: 0 in sync (or rewritten); 1 drift found with ``--check``.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Final

REPO: Final[Path] = Path(__file__).resolve().parents[2]
HARNESSES: Final[Path] = REPO / "src" / "apothem" / "harnesses"
FRAGMENT: Final[Path] = HARNESSES / "_shared" / "disciplines.md"
HEADING: Final[str] = "## Engineering disciplines in force"

#: Anchor template (relative to the harnesses folder) -> heading to insert the
#: section before when the anchor does not carry it yet (None appends it).
ANCHORS: Final[dict[str, str | None]] = {
    "cline/templates/apothem-rules.md": "## Refreshing the file",
    "codebuddy/templates/apothem-rules.md": None,
    "codex/templates/AGENTS.md": "## Runtime Configuration",
    "deepseek_harness/templates/AGENTS.md": "## Runtime Configuration",
    "gemini_cli/templates/GEMINI.md": None,
    "github_copilot/templates/copilot-instructions.md": None,
    "grok_build/templates/apothem-rules.mdc": None,
    "hermes/templates/skills/apothem-disciplines/SKILL.md": None,
    "kimi_code/templates/AGENTS.md": "## Maintaining this block",
    "kiro/templates/apothem-rules.md": None,
    "muse_code/templates/AGENTS.md": "## Maintaining this block",
    "qwen_code/templates/QWEN.md": None,
    "trae/templates/apothem-rules.md": None,
    "windsurf/templates/apothem-rules.md": None,
    "zed/templates/apothem-rules.md": None,
}

#: Context files of the tool-native extensions, relative to the repository
#: root, in the same shape as :data:`ANCHORS`.
EXTENSION_FILES: Final[dict[str, str | None]] = {
    "GEMINI.md": "## Beyond this extension",
    "QWEN.md": "## Beyond this extension",
}


def targets() -> dict[str, tuple[Path, str | None]]:
    """Return every synced file: its label, path and insertion heading."""
    return {
        **{name: (HARNESSES / name, before) for name, before in ANCHORS.items()},
        **{name: (REPO / name, before) for name, before in EXTENSION_FILES.items()},
    }


def section_text() -> str:
    """Return the shared section: the fragment from its heading on.

    Returns:
        The section, ending in one newline.
    """
    text = FRAGMENT.read_bytes().decode("utf-8")
    return text[text.index(HEADING) :].rstrip("\n") + "\n"


def synced(anchor: str, insert_before: str | None, section: str) -> str:
    """Put the shared section into the text of one anchor.

    A section that is there is replaced in place.

    Args:
        anchor: The anchor's text.
        insert_before: The heading to put a new section before; None, or a heading the
            anchor does not have, puts it at the end.
        section: The section, from :func:`section_text`.

    Returns:
        The whole new text; *anchor* unchanged when the section is already current.
    """
    match = re.search(rf"^{re.escape(HEADING)}\n", anchor, re.MULTILINE)
    if match:
        rest = anchor[match.start() :]
        nxt = re.search(r"^## ", rest[len(HEADING) :], re.MULTILINE)
        end = match.start() + len(HEADING) + nxt.start() if nxt else len(anchor)
        tail = anchor[end:]
        return anchor[: match.start()] + section + ("\n" + tail if tail else "")
    if insert_before is not None and insert_before in anchor:
        at = anchor.index(insert_before)
        return anchor[:at] + section + "\n" + anchor[at:]
    return anchor.rstrip("\n") + "\n\n" + section


def main(argv: list[str] | None = None) -> int:
    """Write the shared section into every anchor file, or report the ones that lack it.

    Args:
        argv: The arguments without the program name; None reads the command line.

    Returns:
        1 with ``--check`` when a file is out of step, else 0.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="report drift only")
    args = parser.parse_args(argv)
    section = section_text()
    drift = []
    for relative, (path, insert_before) in targets().items():
        current = path.read_bytes().decode("utf-8")
        wanted = synced(current, insert_before, section)
        if wanted == current:
            continue
        drift.append(relative)
        if not args.check:
            path.write_bytes(wanted.encode("utf-8"))
    for relative in drift:
        verb = "out of step" if args.check else "rewrote"
        print(f"{relative}: {verb}")
    if args.check and drift:
        print(
            "sync-anchor-disciplines: run python scripts/dev/sync_anchor_disciplines.py"
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
