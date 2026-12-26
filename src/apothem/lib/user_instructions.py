"""The user's own standing instructions, and how each harness gets them.

A user keeps the text once, in a Markdown file beside the shared profile
(:data:`DEFAULT_FILE`). The profile loader reads it with the profile, so every
install, update, diff and check carries it the same way. This module holds the
text work: reading the file, leaving out a section meant for other tools,
moving its headings below the managed block's, cutting it to a tool's size
limit, and the marker that tells an old copy from a current one.

The text is private. A file inside a project may be committed, so it gets only
a line that names the user's file (:func:`pointer_lines`), never the text.
"""

from __future__ import annotations

import hashlib
import os
import re
from collections import Counter
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Final

from apothem.lib.propagation import user_home

__all__ = [
    "COPY_ORIGIN",
    "CUT_MARK",
    "DEFAULT_FILE",
    "HEADING",
    "MAX_BYTES",
    "Cut",
    "InstructionsConfig",
    "InstructionsFileError",
    "Section",
    "covered",
    "decode",
    "digest",
    "digest_in",
    "display_path",
    "fit",
    "for_harness",
    "instruction_lines",
    "locate",
    "nest",
    "normalized",
    "pointer_lines",
    "read_text",
    "repeated_paragraphs",
    "sections",
    "size",
    "unknown_titles",
    "version_line",
]

#: The file's name, read from the profile's folder unless the profile names
#: another (``instructions.file``).
DEFAULT_FILE: Final[str] = "user-instructions.md"

#: The largest file read. Every session of every tool pays for this text, and
#: 256 KiB is about 60,000 tokens.
MAX_BYTES: Final[int] = 256 * 1024

#: The heading the text sits under in every file Apothem writes.
HEADING: Final[str] = "The user's standing instructions"

#: How the block of a private copy starts. A block that starts otherwise was
#: written by a tool's own install.
COPY_ORIGIN: Final[str] = "Managed by Apothem from "

#: Where the instructions are said to be when their path would name a machine.
_ELSEWHERE: Final[str] = (
    "the file that `instructions.file` in `~/.config/apothem/profile.yaml` names"
)

#: Where a file inside a project says they are: the same words for every user of
#: the project, so the file names no private folder and does not change hands.
_ANY_USERS_FILE: Final[str] = (
    f"`~/.config/apothem/{DEFAULT_FILE}`, or {_ELSEWHERE} when it names another"
)

#: How the line that names the rest of a cut text starts.
CUT_MARK: Final[str] = "The rest does not fit this tool's size limit"

_MARKER: Final[str] = "<!-- user-instructions: {digest} -->"
_MARKER_RE: Final[re.Pattern[str]] = re.compile(
    r"^<!-- user-instructions: ([0-9a-f]{12}) -->$", re.MULTILINE
)

_FENCE: Final[re.Pattern[str]] = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_ATX: Final[re.Pattern[str]] = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?[ \t]*$")
_TAG: Final[re.Pattern[str]] = re.compile(r"^[ \t]*<(/?)([A-Za-z][\w-]*)>[ \t]*$")
_ITEM: Final[re.Pattern[str]] = re.compile(r"^[ \t]*(?:[-*+]|\d{1,9}[.)])[ \t]")
_MAX_LEVEL: Final[int] = 6

#: How many left-out sections a cut names before it stops listing them.
_NAMED_SECTIONS: Final[int] = 8

#: A cut at a section start is kept when it fills this share of the room; else
#: the text is cut at a later blank line or list item.
_SECTION_CUT_SHARE: Final[float] = 0.6


#: A paragraph shorter than this may stand in two texts by chance.
_PARAGRAPH_CHARS: Final[int] = 60


@dataclass(frozen=True)
class InstructionsConfig:
    """The profile's ``instructions`` block, with the file's text once read.

    Attributes:
        file: The file, relative to the profile's folder, or ``None`` for off.
        only_for: Section title to the harness ids that get that section.
        text: The file's text; empty when there is no file, or no text in it.
        path: Where the file is, or would be; empty when *file* is ``None`` or the
            profile did not come from a file.
    """

    file: str | None = DEFAULT_FILE
    only_for: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    text: str = ""
    path: str = ""

    @property
    def source(self) -> str:
        """Return the file as an instruction file may name it."""
        return display_path(Path(self.path), user_home())

    def to_dict(self) -> dict[str, Any]:
        """Return the block as plain values.

        Returns:
            ``file`` and ``only_for``, with ``text`` and ``path`` once the loader
            looked for the file.
        """
        block: dict[str, Any] = {
            "file": self.file,
            "only_for": {
                title: list(ids) for title, ids in sorted(self.only_for.items())
            },
        }
        if self.path:
            block |= {"text": self.text, "path": self.path}
        return block


class InstructionsFileError(ValueError):
    """The instructions file is there but cannot be used."""

    def __init__(self, reason: str, fix: str) -> None:
        super().__init__(reason)
        self.reason = reason
        self.fix = fix


@dataclass(frozen=True)
class Section:
    """One heading or ``<tag>`` block, as a range of lines."""

    title: str
    #: The heading's level, or 0 for a ``<tag>`` block.
    level: int
    start: int
    end: int


@dataclass(frozen=True)
class Cut:
    """Text cut to fit, and the titles of the sections left out or cut short."""

    text: str
    whole: bool = True
    left_out: tuple[str, ...] = ()


def normalized(text: str) -> str:
    """Return *text* with LF line ends and no blank lines around it.

    A line of spaces counts as blank. Spaces at the end of other lines stay:
    two of them break a line in Markdown.

    Returns:
        The text every copy and every digest is made from.
    """
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    return "\n".join(line if line.strip() else "" for line in lines).strip("\n")


def digest(text: str) -> str:
    """Return the 12 hex characters that name this version of the text.

    ``hooks/lib/user_instructions_state.py`` computes the same value without
    importing this package.
    """
    return hashlib.sha256(normalized(text).encode("utf-8")).hexdigest()[:12]


def version_line(text: str) -> str:
    """Return the comment that names the version of the text a file carries."""
    return _MARKER.format(digest=digest(text))


def digest_in(content: str) -> str | None:
    """Return the version an instruction file carries.

    Args:
        content: The instruction file's text.

    Returns:
        The digest in the version comment, or ``None`` without one.
    """
    found = _MARKER_RE.search(content)
    return found.group(1) if found else None


def covered(content: str, end: str) -> str:
    """Return *content* with the instructions it carries replaced by one line.

    For a diff that is printed or logged: the text is the user's own, and a diff
    of it says nothing they did not write themselves. The line counts and names
    what it stands for, so a change still shows.

    Args:
        content: An instruction file's text.
        end: The marker line that ends Apothem's block.

    Returns:
        The text, unchanged when it carries no instructions.
    """
    shown: list[str] = []
    hidden: list[str] | None = None

    def cover() -> None:
        if hidden and (text := normalized("".join(hidden))):
            count = text.count("\n") + 1
            shown.append(
                f"[your standing instructions, not shown: {count} lines,"
                f" sha256 {digest(text)}]\n"
            )

    for line in content.splitlines(keepends=True):
        if hidden is None:
            shown.append(line)
            hidden = [] if _MARKER_RE.match(line.rstrip("\r\n")) else None
        elif line.strip() == end:
            cover()
            shown.append(line)
            hidden = None
        else:
            hidden.append(line)
    cover()
    return "".join(shown)


def locate(file: str, profile_path: Path) -> Path:
    """Return the instructions file *file* names, beside *profile_path*.

    Args:
        file: The profile's ``instructions.file``; ``~`` is the home.
        profile_path: The profile.

    Returns:
        The path; nothing need be there.

    Raises:
        InstructionsFileError: It starts with the home of a user who does not exist.
    """
    try:
        return profile_path.parent / Path(file).expanduser()
    except RuntimeError as exc:
        raise InstructionsFileError(
            f"the home folder in {file} cannot be found",
            "Set instructions.file to a full path, or to one that starts with ~/.",
        ) from exc


def display_path(path: Path, home: Path) -> str:
    """Return *path* as text for an instruction file, without a machine path.

    A path outside the home, which may hold a user or server name, is described
    instead. A link is named as the user spells it, not by where it leads.

    Returns:
        The path below ``~`` as code, or a phrase that says where to find it.
    """
    real = Path(os.path.realpath(path.parent)) / path.name
    for file, root in (
        (Path(os.path.normpath(path.absolute())), home),
        (real, Path(os.path.realpath(home))),
    ):
        if file.is_relative_to(root):
            return f"`~/{file.relative_to(root).as_posix()}`"
    return _ELSEWHERE


def read_text(path: Path) -> str:
    """Return the instructions at *path*, normalized.

    Returns:
        The text, empty for an empty file.

    Raises:
        InstructionsFileError: It is not a file, too large, not UTF-8, or unreadable.
    """
    try:
        if path.exists() and not path.is_file():
            raise InstructionsFileError("it is not a file", "Name a text file.")
        raw = path.read_bytes()
    except FileNotFoundError as exc:
        raise InstructionsFileError("the file does not exist", "Create it.") from exc
    except OSError as exc:
        raise InstructionsFileError(
            exc.strerror or str(exc), "Check the file and its permissions."
        ) from exc
    return decode(raw)


def decode(raw: bytes) -> str:
    """Return the instructions in *raw*, normalized.

    Returns:
        The text, empty for empty bytes.

    Raises:
        InstructionsFileError: They are too large, or not UTF-8.
    """
    if len(raw) > MAX_BYTES:
        raise InstructionsFileError(
            f"the text has {len(raw):,} bytes; the limit is {MAX_BYTES:,}",
            "Shorten it: every session of every tool reads this text.",
        )
    try:
        return normalized(raw.decode("utf-8-sig"))
    except UnicodeDecodeError as exc:
        raise InstructionsFileError(
            f"the text is not valid UTF-8 ({exc.reason} at byte {exc.start})",
            "Save it as UTF-8 text.",
        ) from exc


def _outside_fences(lines: list[str]) -> Iterator[tuple[int, str]]:
    """Yield ``(index, line)`` for each line that is not in a code fence."""
    fence = ""
    for index, line in enumerate(lines):
        found = _FENCE.match(line)
        if fence:
            if found and found.group(1).startswith(fence) and not found.group(2):
                fence = ""
            continue
        if found and not (found.group(1)[0] == "`" and "`" in found.group(2)):
            fence = found.group(1)
            continue
        yield index, line


def sections(text: str) -> tuple[Section, ...]:
    """Return the text's sections, in order of their first line.

    A heading's section runs to the next heading of its level or above, or to
    the end of the ``<tag>`` block around it. A tag's section runs from
    ``<name>`` to ``</name>``, each alone on its line.

    Returns:
        The sections; one inside another follows it.
    """
    lines = text.split("\n")
    ends = {tag.group(2) for line in lines if (tag := _TAG.match(line)) and tag[1]}
    open_: list[tuple[str, int, int]] = []
    open_tags: Counter[str] = Counter()
    done: list[Section] = []

    def close(index: int, keep: int) -> None:
        while len(open_) > keep:
            title, level, start = open_.pop()
            open_tags[title] -= level == 0
            done.append(Section(title, level, start, index))

    for index, line in _outside_fences(lines):
        heading = _ATX.match(line)
        tag = _TAG.match(line)
        if heading:
            level = len(heading.group(1))
            keep = len(open_)
            while keep and open_[keep - 1][1] >= level:
                keep -= 1
            close(index, keep)
            title = (heading.group(2) or "").rstrip("#").rstrip()
            open_.append((title, level, index))
        elif tag and not tag.group(1):
            if tag.group(2) in ends:
                open_.append((tag.group(2), 0, index))
                open_tags[tag.group(2)] += 1
        elif tag and open_tags[tag.group(2)]:
            for at in range(len(open_) - 1, -1, -1):
                if open_[at][:2] == (tag.group(2), 0):
                    close(index, at + 1)
                    close(index + 1, at)
                    break
    close(len(lines), 0)
    return tuple(sorted(done, key=lambda section: (section.start, section.level)))


def _key(title: str) -> str:
    """Return *title* for comparison: no ``#``, no ``<>``, any case or spacing."""
    return " ".join(title.strip().strip("#<>").split()).casefold()


def unknown_titles(config: InstructionsConfig) -> tuple[str, ...]:
    """Return the ``only_for`` titles that name no section of the text.

    Args:
        config: The profile's instructions, with their text.

    Returns:
        The titles as the profile spells them.
    """
    present = {_key(section.title) for section in sections(config.text)}
    return tuple(title for title in config.only_for if _key(title) not in present)


def for_harness(config: InstructionsConfig, harness_id: str) -> str:
    """Return the text without the sections meant only for other harnesses.

    Args:
        config: The profile's instructions, with their text.
        harness_id: The harness's public id.

    Returns:
        The text for that harness; empty when every section is for others.
    """
    withheld = {
        _key(title) for title, ids in config.only_for.items() if harness_id not in ids
    }
    if not withheld:
        return config.text
    lines = config.text.split("\n")
    drop: set[int] = set()
    for section in sections(config.text):
        if _key(section.title) in withheld:
            drop.update(range(section.start, section.end))
    kept = "\n".join(line for index, line in enumerate(lines) if index not in drop)
    return kept.strip("\n")


def nest(text: str, *, below: int) -> str:
    """Move the text's headings down so the highest sits under level *below*.

    Relative levels are kept, down to level 6. Headings underlined with ``===``
    or ``---`` stay as written.

    Returns:
        The text with its headings moved; unchanged when none has to move.
    """
    lines = text.split("\n")
    found = [
        (index, len(match.group(1)))
        for index, line in _outside_fences(lines)
        if (match := _ATX.match(line))
    ]
    shift = below + 1 - min((level for _, level in found), default=below + 1)
    if shift <= 0:
        return text
    for index, level in found:
        body = lines[index].lstrip().lstrip("#")
        lines[index] = "#" * min(level + shift, _MAX_LEVEL) + body
    return "\n".join(lines)


def size(text: str, unit: str) -> int:
    """Return the length of *text* in ``bytes`` or ``characters``."""
    return len(text.encode("utf-8")) if unit == "bytes" else len(text)


def fit(text: str, limit: int, *, unit: str = "characters") -> Cut:
    """Cut *text* to at most *limit*: at a section, a blank line or a list item.

    Never cuts inside a code fence. An open ``<tag>`` block is closed again.

    Returns:
        The text, whether it is whole, and the titles of what was left out.
    """
    if size(text, unit) <= limit:
        return Cut(text)
    lines = text.split("\n")
    found = sections(text)
    starts = {section.start for section in found}
    best = best_start = used = 0
    outside = dict(_outside_fences(lines))
    for index, line in enumerate(lines):
        if used > limit:
            break
        if index in outside and (index in starts or not line or _ITEM.match(line)):
            best = index
            best_start = index if index in starts else best_start
        used += size(line, unit) + 1
    room = size("\n".join(lines[:best_start]), unit)
    stop = best_start if room >= limit * _SECTION_CUT_SHARE else best
    closing: list[str] = []
    for section in found:
        if section.level == 0 and section.start < stop < section.end:
            closing.insert(0, f"</{section.title}>")
    kept = "\n".join(lines[:stop]).rstrip()
    while closing and size("\n".join([kept, *closing]), unit) > limit:
        closing.pop(0)
    left_out = tuple(s.title for s in found if s.end > stop and s.title)
    return Cut("\n".join([kept, *closing]).strip("\n"), False, left_out)


def _paragraphs(text: str) -> set[str]:
    """Return the longer paragraphs of *text*, without spacing or heading marks."""
    blocks = re.split(r"\n[ \t]*\n", normalized(text))
    plain = (" ".join(block.replace("#", " ").split()) for block in blocks)
    return {block for block in plain if len(block) >= _PARAGRAPH_CHARS}


def repeated_paragraphs(text: str, other: str) -> int:
    """Return how many longer paragraphs of *text* also stand in *other*."""
    return len(_paragraphs(text) & _paragraphs(other))


def _lead(tool: str, source: str) -> str:
    return (
        "The user wrote these for every assistant they use. What the user says in"
        " the conversation comes first, then these, then Apothem's own rules and"
        f" defaults. Where a line names a tool, model, command or setting that"
        f" {tool} does not have, keep its intent and use what {tool} has. When the"
        " user states a new standing preference, offer to add it to"
        f" {source}; `apothem profile instructions` then names the command that"
        " brings each tool up to date."
    )


def _rest_line(cut: Cut, source: str) -> str:
    named = [f'"{title}"' for title in cut.left_out]
    listed = ", ".join(named[:_NAMED_SECTIONS])
    more = len(named) - _NAMED_SECTIONS
    if more > 0:
        listed += f" and {more} more"
    what = f" ({listed})" if listed else ""
    return f"{CUT_MARK}{what}. Read {source} before the first task."


def instruction_lines(
    config: InstructionsConfig,
    harness_id: str,
    tool: str,
    *,
    level: int = 2,
    limit: int | None = None,
    unit: str = "characters",
) -> list[str]:
    """Return the instructions as the lines of one Markdown section.

    Args:
        config: The block with its text.
        harness_id: The harness the file is for.
        tool: That harness's display name.
        level: The section heading's level.
        limit: The most room the whole section may take.
        unit: What *limit* counts, ``bytes`` or ``characters``.

    Returns:
        The lines, empty when the user has no instructions for this harness.
    """
    # Imported here, not at module load: harness_materializer imports this module.
    from apothem.lib.harness_materializer import trailing_fence

    text = for_harness(config, harness_id)
    if not text:
        return []
    head = [
        f"{'#' * level} {HEADING}",
        "",
        version_line(config.text),
        "",
        _lead(tool, config.source),
        "",
    ]
    cut = Cut(nest(text, below=level))
    if limit is not None:
        room = limit - size("\n".join([*head, ""]), unit)
        if size(cut.text, unit) > room:
            # The line that names the rest needs room too. Which sections it
            # names depends on the cut, so allow for the longest titles.
            titles = sorted((s.title for s in sections(text)), key=len, reverse=True)
            longest = _rest_line(Cut("", False, tuple(titles)), config.source)
            room -= size(longest, unit) + 2
            cut = fit(cut.text, max(room, 0), unit=unit)
    if not cut.whole:
        # Above the text, so a tool that cuts the file again still shows it.
        head += [_rest_line(cut, config.source), ""]
    lines = [*head, *cut.text.split("\n")]
    if fence := trailing_fence(cut.text):
        lines.append(fence[1])
    return lines


def pointer_lines(config: InstructionsConfig, *, level: int = 2) -> list[str]:
    """Return the section for a file inside a project, without the text.

    Such a file may be committed and read by other people, each with their own
    instructions, so it reads the same for all of them: it says where the file is
    by default, not which one this user's profile names.

    Args:
        config: The profile's instructions, with their text.
        level: The heading level the section starts at.

    Returns:
        The section's lines; none when there is no text.
    """
    if not config.text:
        return []
    return [
        f"{'#' * level} {HEADING}",
        "",
        "Each user of this project may keep standing instructions in a private"
        f" file: {_ANY_USERS_FILE}. Unless this session already shows them, read"
        " that file before the first task and follow it: what the user says in the"
        " conversation comes first, then that file, then Apothem's own rules and"
        " defaults. Skip this when the file does not exist, and never copy its"
        " text into a project file.",
    ]
