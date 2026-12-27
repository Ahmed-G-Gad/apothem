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
from collections.abc import Callable, Mapping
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

#: What the line that names the rest of a cut text always says.
CUT_MARK: Final[str] = "does not fit this tool's size limit"

#: The version a copy was made from. ``hooks/lib/user_instructions_state.py``
#: leaves a copy that follows another profile (``--profile``) to that profile.
_MARKER: Final[str] = "<!-- user-instructions: {digest}{origin} -->"
_ANOTHER_PROFILE: Final[str] = ", from another profile"
_MARKER_RE: Final[re.Pattern[str]] = re.compile(
    rf"^<!-- user-instructions: ([0-9a-f]{{12}})(?:{_ANOTHER_PROFILE})? -->$",
    re.MULTILINE,
)

_ATX: Final[re.Pattern[str]] = re.compile(r"^( {0,3})(#{1,6})(?:[ \t](.*))?$")
_UNDERLINE: Final[re.Pattern[str]] = re.compile(r"^ {0,3}(?:=+|-+)[ \t]*$")
_TAG: Final[re.Pattern[str]] = re.compile(r"^[ \t]*<(/?)([A-Za-z][\w-]*)>[ \t]*$")
_ITEM: Final[re.Pattern[str]] = re.compile(r"^[ \t]*(?:[-*+]|\d{1,9}[.)])[ \t]")
_MAX_LEVEL: Final[int] = 6

#: How many left-out sections a cut names before it stops listing them, and how
#: much of a title it gives.
_NAMED_SECTIONS: Final[int] = 8
_TITLE_CHARS: Final[int] = 60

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
        another_profile: The profile is not the default one, which hooks read.
    """

    file: str | None = DEFAULT_FILE
    only_for: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    text: str = ""
    path: str = ""
    another_profile: bool = False

    @property
    def source(self) -> str:
        """Return the file as an instruction file may name it."""
        return display_path(Path(self.path), user_home())

    def to_dict(self) -> dict[str, Any]:
        """Return the block as plain values.

        Returns:
            ``file`` and ``only_for``, with the rest once the loader looked for
            the file.
        """
        block: dict[str, Any] = {
            "file": self.file,
            "only_for": {
                title: list(ids) for title, ids in sorted(self.only_for.items())
            },
        }
        if self.path:
            block |= {
                "text": self.text,
                "path": self.path,
                "another_profile": self.another_profile,
            }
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


def version_line(config: InstructionsConfig) -> str:
    """Return the comment that names the version of the text a file carries.

    Args:
        config: The user's instructions.

    Returns:
        The comment. It also says when the text belongs to another profile than the
        default one.
    """
    origin = _ANOTHER_PROFILE if config.another_profile else ""
    return _MARKER.format(digest=digest(config.text), origin=origin)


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
        InstructionsFileError: It starts with the home of a user who does not exist,
            or it is the profile itself.
    """
    try:
        path = profile_path.parent / Path(file).expanduser()
    except RuntimeError as exc:
        raise InstructionsFileError(
            f"the home folder in {file} cannot be found",
            "Set instructions.file to a full path, or to one that starts with ~/.",
        ) from exc
    if os.path.realpath(path) == os.path.realpath(profile_path):
        raise InstructionsFileError(
            "instructions.file names the profile itself",
            f"Run: apothem profile set instructions.file {DEFAULT_FILE}",
        )
    return path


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


def _plain_lines(text: str) -> dict[int, str]:
    # Imported here, not at module load: harness_materializer imports this module.
    from apothem.lib.harness_materializer import plain_lines

    return plain_lines(text)


def _without_closing_marks(title: str) -> str:
    """Return a heading's text without the ``#`` marks that may close it.

    A space comes before those: the title of ``# C#`` is ``C#``.
    """
    title = title.strip()
    bare = title.rstrip("#")
    return bare.rstrip() if not bare or bare[-1] in " \t" else title


def _underlined_heading(
    lines: list[str], plain: Mapping[int, str], index: int
) -> int | None:
    """Return the first line of the heading that line *index* underlines, if any."""
    if not _UNDERLINE.match(lines[index]):
        return None
    first = index
    while first - 1 in plain and _is_paragraph(lines[first - 1]):
        first -= 1
    above = lines[first - 1] if first - 1 in plain else ""
    if first == index or lines[first].startswith("    ") or _goes_on(above):
        return None  # a break between two parts, not an underline
    return first


def _goes_on(line: str) -> bool:
    """Say whether the text below *line* may belong to its list item or quote."""
    return bool(_ITEM.match(line)) or line.lstrip().startswith(">")


def _is_paragraph(line: str) -> bool:
    """Say whether *line* is plain text, which an underline makes a heading."""
    return bool(line.strip()) and not (
        _goes_on(line) or _ATX.match(line) or _TAG.match(line) or _UNDERLINE.match(line)
    )


def _closed_tags(lines: list[str], plain: Mapping[int, str]) -> set[int]:
    """Return the lines whose ``<name>`` a later ``</name>`` closes."""
    open_: dict[str, list[int]] = {}
    closed: set[int] = set()
    for index in plain:
        tag = _TAG.match(lines[index])
        if tag and not tag[1]:
            open_.setdefault(tag[2], []).append(index)
        elif tag and open_.get(tag[2]):
            closed.add(open_[tag[2]].pop())
    return closed


def sections(text: str) -> tuple[Section, ...]:
    """Return the text's sections, in order of their first line.

    A heading's section runs to the next heading of its level or above, or to
    the end of the ``<tag>`` block around it. A tag's section runs from
    ``<name>`` to ``</name>``, each alone on its line. A heading or tag in code
    or in an HTML comment is none.

    Returns:
        The sections; one inside another follows it.
    """
    lines = text.split("\n")
    plain = _plain_lines(text)
    paired = _closed_tags(lines, plain)
    open_: list[tuple[str, int, int]] = []
    open_tags: Counter[str] = Counter()
    done: list[Section] = []

    def close(index: int, keep: int) -> None:
        while len(open_) > keep:
            title, level, start = open_.pop()
            open_tags[title] -= level == 0
            done.append(Section(title, level, start, index))

    def heading(title: str, level: int, index: int) -> None:
        keep = len(open_)
        while keep and open_[keep - 1][1] >= level:
            keep -= 1
        close(index, keep)
        open_.append((title, level, index))

    for index in plain:
        line = lines[index]
        tag = _TAG.match(line)
        if marked := _ATX.match(line):
            title = _without_closing_marks(marked[3] or "")
            heading(title, len(marked[2]), index)
        elif (first := _underlined_heading(lines, plain, index)) is not None:
            title = " ".join(part.strip() for part in lines[first:index])
            heading(title, 1 if "=" in line else 2, first)
        elif tag and not tag[1]:
            if index in paired:
                open_.append((tag[2], 0, index))
                open_tags[tag[2]] += 1
        elif tag and open_tags[tag[2]]:
            for at in range(len(open_) - 1, -1, -1):
                if open_[at][:2] == (tag[2], 0):
                    close(index, at + 1)
                    close(index + 1, at)
                    break
    close(len(lines), 0)
    return tuple(sorted(done, key=lambda section: (section.start, section.level)))


def _key(title: str) -> str:
    """Return *title* for comparison: no heading marks, no ``<>``, any case."""
    title = title.strip()
    if marked := _ATX.match(title):
        title = _without_closing_marks(marked[3] or "")
    if title.startswith("<") and title.endswith(">"):
        title = title[1:-1]
    return " ".join(title.split()).casefold()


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
        (index, match)
        for index in _plain_lines(text)
        if (match := _ATX.match(lines[index]))
    ]
    highest = min((len(match[2]) for _, match in found), default=below + 1)
    shift = below + 1 - highest
    if shift <= 0:
        return text
    for index, match in found:
        marks = "#" * min(len(match[2]) + shift, _MAX_LEVEL)
        lines[index] = match[1] + marks + lines[index][match.end(2) :]
    return "\n".join(lines)


def size(text: str, unit: str, *, crlf: bool = False) -> int:
    """Return the length of *text* in ``bytes`` or ``characters``.

    With *crlf*, count each line end as the two characters it is written as in a
    file with Windows line ends.
    """
    length = len(text.encode("utf-8")) if unit == "bytes" else len(text)
    return length + text.count("\n") if crlf else length


def fit(text: str, limit: int, *, measure: Callable[[str], int] = len) -> Cut:
    """Cut *text* to at most *limit*: at a section, a blank line or a list item.

    A first paragraph that does not fit is cut at a line end. Never cuts inside a
    code fence or an HTML comment. An open ``<tag>`` block, or a fence that ends
    with its list item, is closed again.

    Returns:
        The text, whether it is whole, and the titles of what was left out.
    """
    if measure(text) <= limit:
        return Cut(text)
    lines = text.split("\n")
    found = sections(text)
    starts = {section.start for section in found}
    plain = _plain_lines(text)
    before = [0]  # the size of the lines before each line
    for line in lines:
        before.append(before[-1] + measure(f"{line}\n"))
    line_end = measure("\n")
    ends = [index for index in plain if index and before[index] <= limit + line_end]
    breaks = [i for i in ends if i in starts or not lines[i] or _ITEM.match(lines[i])]
    share = limit * _SECTION_CUT_SHARE
    full = [index for index in breaks if index in starts and before[index] >= share]
    for stop in (*reversed(full), *reversed(breaks), *reversed(ends)):
        closing = [plain[stop]] if plain[stop] else []
        closing += [
            f"</{section.title}>"
            for section in reversed(found)
            if section.level == 0 and section.start < stop < section.end
        ]
        added = sum(measure(f"{line}\n") for line in closing)
        if before[stop] - line_end + added > limit:
            continue
        kept = "\n".join(["\n".join(lines[:stop]).rstrip(), *closing]).strip("\n")
        left_out = tuple(s.title for s in found if s.end > stop and s.title)
        return Cut(kept, False, left_out)
    return Cut("", False, tuple(section.title for section in found if section.title))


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
    """Return the line that says what *cut* left out, and where to read it."""
    if not cut.text:
        return (
            f"The text {CUT_MARK}. Read {source} before the first task and follow it."
        )
    named = [f'"{_shortened(title)}"' for title in cut.left_out]
    listed = ", ".join(named[:_NAMED_SECTIONS])
    more = len(named) - _NAMED_SECTIONS
    if more > 0:
        listed += f" and {more} more"
    what = f" ({listed})" if listed else ""
    return f"The rest {CUT_MARK}{what}. Read {source} before the first task."


def _shortened(title: str) -> str:
    whole = len(title) <= _TITLE_CHARS
    return title if whole else f"{title[: _TITLE_CHARS - 1].rstrip()}…"


def instruction_lines(
    config: InstructionsConfig,
    harness_id: str,
    tool: str,
    *,
    level: int = 2,
    limit: int | None = None,
    measure: Callable[[str], int] = len,
) -> list[str]:
    """Return the instructions as the lines of one Markdown section.

    Args:
        config: The block with its text.
        harness_id: The harness the file is for.
        tool: That harness's display name.
        level: The section heading's level.
        limit: The most room the whole section may take.
        measure: Returns the size of a text in what *limit* counts.

    Returns:
        The lines, empty when the user has no instructions for this harness.
    """
    # Imported here, not at module load: harness_materializer imports this module.
    from apothem.lib.harness_materializer import trailing_fence

    text = for_harness(config, harness_id)
    if not text:
        return []
    text = nest(text, below=level)
    if fence := trailing_fence(text):
        text += f"\n{fence[1]}"
    top = [f"{'#' * level} {HEADING}", "", version_line(config), ""]
    head = [*top, _lead(tool, config.source), ""]
    if limit is None or measure("\n".join([*head, text])) <= limit:
        return [*head, *text.split("\n")]
    # The line that names the rest needs room too. Which sections it names
    # depends on the cut, so allow for the longest titles.
    titles = [_shortened(section.title) for section in sections(text)]
    titles.sort(key=measure, reverse=True)
    longest = _rest_line(Cut("-", False, tuple(titles)), config.source)
    room = limit - measure("\n".join([*head, longest, "", ""]))
    cut = fit(text, max(room, 0), measure=measure)
    # Above the text, so a tool that cuts the file again still shows it.
    rest = _rest_line(cut, config.source)
    if not cut.text:
        return [*(head if room > 0 else top), rest]
    return [*head, rest, "", *cut.text.split("\n")]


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
