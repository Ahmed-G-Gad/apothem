"""One text file that holds a whole rendered install, path by path.

The behavior-diff corpus records every file an install writes for each
harness. One tracked file per rendered file would take thousands of entries,
and the plugin directory reads no repository with 10,000 or more
(``tests/packaging/test_plugin_directory_limits.py``). A bundle is therefore
one file per harness: a heading line that names each path, in code-point path
order, then that file's lines as they are. ``git diff`` and a reviewer read it
as plain text.

A file with no final newline, and a file that is not UTF-8, say so in their
heading. Line endings are stored as LF, which is how git stores the corpus and
how the tests compare it.
"""

from __future__ import annotations

import base64
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Final

_MARKER: Final[str] = "==== file: "
_NO_FINAL_NEWLINE: Final[str] = " (no final newline)"
_BASE64: Final[str] = " (base64)"
_HEADING: Final[re.Pattern[str]] = re.compile(
    rf"{re.escape(_MARKER)}(?P<path>.+) ===="
    rf"(?P<note>{re.escape(_NO_FINAL_NEWLINE)}|{re.escape(_BASE64)})?"
)


def _entry(path: str, content: bytes) -> str:
    """Return a file's part of the bundle: a heading, then its text or its base64.

    Text gets LF line endings. The heading says so when the text has no final
    newline, because the bundle adds one.
    """
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        body = base64.encodebytes(content).decode("ascii")
        return f"{_MARKER}{path} ===={_BASE64}\n{body}"
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if text.startswith(_MARKER) or f"\n{_MARKER}" in text:
        raise ValueError(f"{path} has a line that reads as a bundle heading")
    if text and not text.endswith("\n"):
        return f"{_MARKER}{path} ===={_NO_FINAL_NEWLINE}\n{text}\n"
    return f"{_MARKER}{path} ====\n{text}"


def write_bundle(dest: Path, files: Mapping[str, bytes]) -> None:
    """Write *files* (POSIX path to bytes) to *dest* in code-point path order.

    Raises:
        ValueError: When a file holds a line that starts like a heading, since
            reading the bundle back would split that file in two.
    """
    text = "".join(_entry(path, files[path]) for path in sorted(files))
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding="utf-8", newline="\n")


def read_bundle(path: Path) -> dict[str, bytes]:
    """Return the files a bundle holds, by POSIX path, with LF line endings.

    Raises:
        ValueError: When the text does not start with a heading, a line starts
            like a heading without being one, or a path appears twice.
    """
    text = path.read_bytes().decode("utf-8").replace("\r\n", "\n")
    chunks = re.split(rf"^(?={re.escape(_MARKER)})", text, flags=re.MULTILINE)
    if chunks[0]:
        raise ValueError(f"{path} does not start with a heading")
    files: dict[str, bytes] = {}
    for chunk in chunks[1:]:
        first, _, body = chunk.partition("\n")
        heading = _HEADING.fullmatch(first)
        if heading is None:
            raise ValueError(f"{path} has a malformed heading: {first}")
        name, note = heading["path"], heading["note"]
        if name in files:
            raise ValueError(f"{path} names {name} twice")
        if note == _BASE64:
            files[name] = base64.b64decode(body)
        elif note == _NO_FINAL_NEWLINE:
            files[name] = body.removesuffix("\n").encode("utf-8")
        else:
            files[name] = body.encode("utf-8")
    return files
