"""Read-only parser for JSONC and JSON5 operator configs (stdlib only).

Several harnesses read a ``.json`` config file in a superset of JSON: OpenCode
accepts JSONC (comments and trailing commas) and OpenClaw reads JSON5 (also
unquoted keys, single-quoted strings, hexadecimal numbers, ``Infinity`` /
``NaN``, and leading or trailing decimal points). Apothem never *writes* those
dialects, because a strict-JSON re-dump would silently drop the operator's
comments. It only needs to *read* them, so the install can tell whether its
merge would change any value:

* no value would change: the operator's bytes are left exactly as they are;
* a value would change: the write is refused instead of losing the comments.

:func:`loads` returns plain Python values (``dict`` / ``list`` / ``str`` /
``int`` / ``float`` / ``bool`` / ``None``), the same shapes :func:`json.loads`
produces, so a parsed operator file compares directly against a parsed
strict-JSON template. A later duplicate key wins, as in :mod:`json`.

The grammar is JSON5 (https://spec.json5.org/), which contains JSON and JSONC;
the comments below cite its section numbers. The reader does not check that a
file is well formed in every detail, because the program that owns the file has
already accepted it. It takes a number with a leading zero (``010`` is 10) and a
backslash before any digit. It refuses two rare forms JSON5 allows: an escape
inside an unquoted key, and Unicode spaces other than the no-break space.
"""

from __future__ import annotations

from typing import Final

__all__ = ["MAX_DEPTH", "NESTING_TOO_DEEP", "LenientJSONError", "loads"]

#: The deepest nesting of objects and arrays the reader accepts. The parser
#: recurses once per level, so a limit keeps a deeply nested file a
#: :class:`LenientJSONError` instead of a ``RecursionError``; operator configs
#: nest a handful of levels.
MAX_DEPTH: Final[int] = 200
#: The message of the error a document nested deeper than :data:`MAX_DEPTH` raises.
NESTING_TOO_DEEP: Final[str] = "objects and arrays nest too deeply"

# JSON5 line terminators: LF, CR, LINE SEPARATOR, PARAGRAPH SEPARATOR.
# Spelled with chr() so no invisible code point sits in the source.
_LINE_BREAKS: Final[frozenset[str]] = frozenset({"\n", "\r", chr(0x2028), chr(0x2029)})
# The line terminators a string may not hold unescaped. JSON and JSON5 both
# allow LINE SEPARATOR and PARAGRAPH SEPARATOR inside a string (JSON5 5.2).
_STRING_BREAKS: Final[frozenset[str]] = frozenset({"\n", "\r"})
# JSON5 white space: the line terminators plus space, tab, vertical tab,
# form feed, NO-BREAK SPACE and the BYTE ORDER MARK.
_WHITESPACE: Final[frozenset[str]] = _LINE_BREAKS | frozenset(
    {" ", "\t", "\v", "\f", chr(0x00A0), chr(0xFEFF)}
)
# The one-character escapes of JSON and JSON5 (JSON5 5.1). A backslash before
# any other character stands for that character.
_SIMPLE_ESCAPES: Final[dict[str, str]] = {
    '"': '"',
    "'": "'",
    "\\": "\\",
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
    "v": "\v",
    "0": "\0",
}
# The words that are values. ``Infinity`` and ``NaN`` are read as numbers,
# because they can carry a sign.
_LITERALS: Final[dict[str, object]] = {"true": True, "false": False, "null": None}


class LenientJSONError(ValueError):
    """The text is not valid JSON, JSONC, or JSON5.

    Args:
        message: What is wrong, without the position.
        position: Where the reader stopped, as a character offset from 0. The
            error text ends with it.

    Attributes:
        position: The same offset, for a caller that points at the place.
    """

    def __init__(self, message: str, position: int) -> None:
        super().__init__(f"{message} (at character {position})")
        self.position = position


class _Parser:
    """A recursive-descent reader over one document.

    Each reading method starts at the first character of what it reads and
    leaves :attr:`pos` just after it. Only :meth:`document`, :meth:`obj` and
    :meth:`array` skip the white space and comments between tokens. Every
    syntax error is a :class:`LenientJSONError` at the current position.

    Args:
        text: The whole document.

    Attributes:
        text: The whole document.
        pos: The offset of the next character to read.
        depth: How many objects and arrays are open at :attr:`pos`.
    """

    def __init__(self, text: str) -> None:
        self.text = text
        self.pos = 0
        self.depth = 0

    def error(self, message: str) -> LenientJSONError:
        """Return an error with *message* at the current position, to be raised."""
        return LenientJSONError(message, self.pos)

    def enter(self) -> None:
        """Step into an object or array, refusing nesting past :data:`MAX_DEPTH`."""
        if self.depth >= MAX_DEPTH:
            raise self.error(NESTING_TOO_DEEP)
        self.depth += 1

    def peek(self) -> str:
        """Return the next character without reading it, or ``""`` at the end."""
        return self.text[self.pos] if self.pos < len(self.text) else ""

    def skip_space(self) -> None:
        """Move past white space and comments (JSON5 7 and 8).

        A line comment stops before its line break, which is white space itself.
        A block comment that never closes is an error.
        """
        text = self.text
        while self.pos < len(text):
            char = text[self.pos]
            if char in _WHITESPACE:
                self.pos += 1
            elif text.startswith("//", self.pos):
                while self.pos < len(text) and text[self.pos] not in _LINE_BREAKS:
                    self.pos += 1
            elif text.startswith("/*", self.pos):
                end = text.find("*/", self.pos + 2)
                if end == -1:
                    raise self.error("unterminated block comment")
                self.pos = end + 2
            else:
                return

    def document(self) -> object:
        """Read the one value a document holds, with nothing but space around it."""
        self.skip_space()
        value = self.value()
        self.skip_space()
        if self.pos != len(self.text):
            raise self.error("unexpected trailing content")
        return value

    def value(self) -> object:
        """Read the value that starts here, chosen by its first character.

        ``I`` and ``N`` start a number, for ``Infinity`` and ``NaN``. Any other
        letter starts a word, which must be one of :data:`_LITERALS`.
        """
        char = self.peek()
        if char == "{":
            return self.obj()
        if char == "[":
            return self.array()
        if char in {'"', "'"}:
            return self.string()
        if char == "":
            raise self.error("unexpected end of input")
        if char in "+-.0123456789IN":
            return self.number()
        word = self.identifier()
        if word in _LITERALS:
            return _LITERALS[word]
        raise self.error(f"unexpected token {word!r}")

    def obj(self) -> dict[str, object]:
        """Read an object (JSON5 3): quoted or bare keys, trailing comma allowed."""
        self.enter()
        self.pos += 1
        result: dict[str, object] = {}
        while True:
            self.skip_space()
            if self.peek() == "}":
                self.pos += 1
                self.depth -= 1
                return result
            key = self.string() if self.peek() in {'"', "'"} else self.identifier()
            self.skip_space()
            if self.peek() != ":":
                raise self.error("expected ':' after object key")
            self.pos += 1
            self.skip_space()
            result[key] = self.value()
            self.skip_space()
            char = self.peek()
            if char == ",":
                self.pos += 1
            elif char != "}":
                raise self.error("expected ',' or '}' in object")

    def array(self) -> list[object]:
        """Read an array (JSON5 4), with a trailing comma allowed."""
        self.enter()
        self.pos += 1
        result: list[object] = []
        while True:
            self.skip_space()
            if self.peek() == "]":
                self.pos += 1
                self.depth -= 1
                return result
            result.append(self.value())
            self.skip_space()
            char = self.peek()
            if char == ",":
                self.pos += 1
            elif char != "]":
                raise self.error("expected ',' or ']' in array")

    def identifier(self) -> str:
        """Read a bare word: an object key, or a literal such as ``true``.

        The word holds letters, digits, ``_`` and ``$``, and does not start with
        a digit. On an error the position goes back to the start of the word, so
        the message points at it.
        """
        start = self.pos
        text = self.text
        while self.pos < len(text) and (
            text[self.pos].isalnum() or text[self.pos] in "_$"
        ):
            self.pos += 1
        word = text[start : self.pos]
        if not word or word[0].isdigit():
            self.pos = start
            raise self.error("expected a value or an object key")
        return word

    def string(self) -> str:
        """Read a string in single or double quotes and decode its escapes (JSON5 5).

        A backslash before a line break joins the two lines. ``\\x`` takes two
        hexadecimal digits and ``\\u`` four, and two ``\\u`` escapes that form a
        UTF-16 surrogate pair give one character.
        """
        quote = self.text[self.pos]
        self.pos += 1
        parts: list[str] = []
        text = self.text
        while True:
            if self.pos >= len(text):
                raise self.error("unterminated string")
            char = text[self.pos]
            if char == quote:
                self.pos += 1
                return "".join(parts)
            if char in _STRING_BREAKS:
                raise self.error("unescaped line break in string")
            if char != "\\":
                parts.append(char)
                self.pos += 1
                continue
            self.pos += 1
            escape = self.peek()
            if escape == "":
                raise self.error("unterminated string")
            if escape in _LINE_BREAKS:
                # A backslash before a line break continues the string.
                self.pos += 2 if text.startswith("\r\n", self.pos) else 1
            elif escape in _SIMPLE_ESCAPES:
                parts.append(_SIMPLE_ESCAPES[escape])
                self.pos += 1
            elif escape in {"x", "u"}:
                width = 2 if escape == "x" else 4
                digits = text[self.pos + 1 : self.pos + 1 + width]
                if len(digits) != width or any(
                    d not in "0123456789abcdefABCDEF" for d in digits
                ):
                    raise self.error("invalid hexadecimal escape")
                code = int(digits, 16)
                self.pos += 1 + width
                low = text[self.pos + 2 : self.pos + 6]
                if (
                    0xD800 <= code <= 0xDBFF
                    and text.startswith("\\u", self.pos)
                    and len(low) == 4
                    and all(d in "0123456789abcdefABCDEF" for d in low)
                    and 0xDC00 <= int(low, 16) <= 0xDFFF
                ):
                    # A UTF-16 surrogate pair, as json.dumps writes non-BMP
                    # characters: combine it into one code point.
                    code = 0x10000 + ((code - 0xD800) << 10) + (int(low, 16) - 0xDC00)
                    self.pos += 6
                parts.append(chr(code))
            else:
                parts.append(escape)
                self.pos += 1

    def number(self) -> int | float:
        """Read a number (JSON5 6).

        Returns:
            An ``int`` for a decimal or hexadecimal whole number, and a ``float``
            for ``Infinity``, ``NaN`` and any literal with a point or an exponent.
        """
        text = self.text
        sign = 1
        if self.peek() in "+-":
            sign = -1 if self.peek() == "-" else 1
            self.pos += 1
        if text.startswith("Infinity", self.pos):
            self.pos += len("Infinity")
            return sign * float("inf")
        if text.startswith("NaN", self.pos):
            self.pos += len("NaN")
            return float("nan")
        if text.startswith(("0x", "0X"), self.pos):
            start = self.pos + 2
            self.pos = start
            while self.pos < len(text) and text[self.pos] in "0123456789abcdefABCDEF":
                self.pos += 1
            if self.pos == start:
                raise self.error("invalid hexadecimal number")
            return sign * int(text[start : self.pos], 16)
        start = self.pos
        while self.pos < len(text) and text[self.pos] in "0123456789.eE+-":
            if text[self.pos] in "+-" and text[self.pos - 1] not in "eE":
                break
            self.pos += 1
        literal = text[start : self.pos]
        if not literal or literal == ".":
            raise self.error("invalid number")
        try:
            if any(mark in literal for mark in ".eE"):
                return sign * float(literal)
            return sign * int(literal, 10)
        except ValueError as exc:
            raise self.error(f"invalid number {literal!r}") from exc


def loads(text: str) -> object:
    """Parse *text* as JSON, JSONC, or JSON5 and return the Python value.

    Args:
        text: The whole document, one value with optional comments around it.

    Returns:
        The value, built from dicts, lists, strings, numbers, booleans and None.

    Raises:
        LenientJSONError: When *text* is not valid in any of the three dialects,
            or nests objects and arrays deeper than :data:`MAX_DEPTH`.

    Example:
        >>> loads("{a: 1, /* note */ 'b': [2, 3,],}")
        {'a': 1, 'b': [2, 3]}
    """
    parser = _Parser(text)
    try:
        return parser.document()
    except RecursionError:
        # A caller already deep in its own stack can run out before MAX_DEPTH.
        raise parser.error(NESTING_TOO_DEEP) from None
