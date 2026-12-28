"""Strip maintainer-only text from a hook message before it reaches the model.

Why this module exists. Every hook message file under ``hooks/messages/`` closes
with a ``## Bindings`` section that records the message's place in the rule
graph. It serves maintainers and the gate, which read the source file. It
does not help the model, and every byte a hook injects is paid on the turn it fires. The
emitters (``emit_hook_context``, ``session_end_gate``,
``session_start_bootstrap``) pass message bodies through this one function, so
the rule cannot drift between them. Stdlib-only: the hook runtime ships without
the ``apothem`` package on plugin-alone installs.
"""

from __future__ import annotations

import re
from typing import Final

__all__ = ["advisory_section", "fill_placeholders", "strip_maintainer_text"]

_COMMENT_OPEN: Final[str] = "<!--"
_COMMENT_CLOSE: Final[str] = "-->"
_BINDINGS_HEADING_RE: Final[re.Pattern[str]] = re.compile(r"^##\s+Bindings\b")
_ADVISORY_HEADING_RE: Final[re.Pattern[str]] = re.compile(r"^##\s+Advisory\s*$")
_SECTION_HEADING_RE: Final[re.Pattern[str]] = re.compile(r"^##\s")
_PLACEHOLDER_RE: Final[re.Pattern[str]] = re.compile(r"\{([a-z_]+)\}")


def _is_maintainer_comment(line: str) -> bool:
    """Return whether *line* is one whole HTML comment and nothing else.

    The length floor keeps the opener and the closer from sharing characters:
    ``<!-->`` starts with one and ends with the other, yet it is not a comment.
    """
    stripped = line.strip()
    return (
        len(stripped) >= len(_COMMENT_OPEN) + len(_COMMENT_CLOSE)
        and stripped.startswith(_COMMENT_OPEN)
        and stripped.endswith(_COMMENT_CLOSE)
    )


def strip_maintainer_text(text: str) -> str:
    """Return the part of a message file that is meant for the model.

    Comments that fill one line are left out, and so is everything from a ``##
    Bindings`` heading on, which is the last block of a message file.

    Args:
        text: The message file's content.

    Returns:
        The text without blank lines around it, or ``""`` when nothing is left.

    Example:
        >>> strip_maintainer_text("<!-- note -->\\nBe brief.\\n\\n## Bindings\\n- x\\n")
        'Be brief.'
    """
    kept: list[str] = []
    for line in text.splitlines():
        if _BINDINGS_HEADING_RE.match(line):
            break
        if _is_maintainer_comment(line):
            continue
        kept.append(line)
    return "\n".join(kept).strip()


def advisory_section(text: str) -> str | None:
    """Return the text of a message's ``## Advisory`` section.

    A guard's message holds the full procedure, and this short template, which
    is all the guard shows when it speaks up. The section ends at the next
    ``##`` heading. Without one the caller falls back to the whole message.

    Args:
        text: The message file's content.

    Returns:
        The text without comments, or None when the section is missing or empty.

    Example:
        >>> advisory_section("Long.\\n\\n## Advisory\\nShort.\\n\\n## More\\n")
        'Short.'
    """
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if _ADVISORY_HEADING_RE.match(line):
            body: list[str] = []
            for rest in lines[index + 1 :]:
                if _SECTION_HEADING_RE.match(rest):
                    break
                if not _is_maintainer_comment(rest):
                    body.append(rest)
            section = "\n".join(body).strip()
            return section or None
    return None


def fill_placeholders(template: str, values: dict[str, str]) -> str:
    """Replace each ``{name}`` in *template* with ``values[name]``.

    Plain token replacement, not ``str.format``: message prose may contain
    literal braces, and a placeholder with no value is left as written rather
    than raising.
    """
    return _PLACEHOLDER_RE.sub(lambda m: values.get(m.group(1), m.group(0)), template)
