"""Write an error the system raised so that the path in it reads as typed.

Python writes the path of an :class:`OSError` with each backslash doubled, so a
Windows path in a message differs from the path in the file manager. The
messages that show such an error to the user take its text from here.
"""

from __future__ import annotations

__all__ = ["error_text"]


def error_text(exc: BaseException) -> str:
    r"""Return ``str(exc)`` with single backslashes in the paths an error names.

    Only the doubling goes: a control character in a file name stays escaped, so
    a message cannot move the cursor of the terminal that prints it.

    Args:
        exc: The error to word. Only an :class:`OSError` names paths; any other gives
            its plain text.

    Example:
        >>> print(error_text(PermissionError(13, "Permission denied", r"C:\a\b")))
        [Errno 13] Permission denied: 'C:\a\b'

    Returns:
        The text to put in a message.
    """
    text = str(exc)
    if not isinstance(exc, OSError):
        return text
    for name in (exc.filename, exc.filename2):
        if name is not None:
            shown = repr(name)
            text = text.replace(shown, shown.replace("\\\\", "\\"))
    return text
