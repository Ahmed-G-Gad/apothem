"""JSON-output helper for the Apothem CLI.

Writes a single JSON document to stdout terminated by a newline, so
shell consumers can ``jq .`` the result directly. Every document carries a
top-level ``schema_version`` as its first key (see :data:`JSON_SCHEMA_VERSION`).
"""

from __future__ import annotations

import json
import sys

#: Version of the CLI's JSON output contract, emitted as the first key of every
#: ``--json`` document. Adding a key keeps the version; renaming or removing a
#: key, or changing a value's type, bumps it. A document that is itself a
#: versioned artifact (``profile show`` emits a profile) carries that
#: artifact's own ``schema_version`` instead.
JSON_SCHEMA_VERSION = 1


def json_requested(argv: list[str]) -> bool:
    """Tell whether the command line asks for JSON output.

    This is for an error that Click raises before it has read the options.

    Args:
        argv: The words after the program's name.
    """
    for index, arg in enumerate(argv):
        if arg in {"--json", "--format=json"}:
            return True
        following = argv[index + 1] if index + 1 < len(argv) else ""
        if arg == "--format" and following.lower() == "json":
            return True
    return False


def emit_json(data: object) -> None:
    """Print one JSON document, with a line ending.

    An object without a ``schema_version`` gets one as its first key.

    Args:
        data: The value to print. Types that JSON lacks, such as paths, become text.
    """
    if isinstance(data, dict) and "schema_version" not in data:
        data = {"schema_version": JSON_SCHEMA_VERSION, **data}
    sys.stdout.write(json.dumps(data, default=str) + "\n")
