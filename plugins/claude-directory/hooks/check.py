"""Check one tool call and print advice about it as JSON.

The scripts beside this file run it before Claude writes or edits a file, runs a
shell command or asks a question. Each argument names a file in ``messages/``,
which holds the advice of one check. The tool call arrives on standard input.

It reads the tool call and looks at which folder is the project. It writes no
file, sends nothing, and never approves a tool call. ``APOTHEM_HOOKS_DISABLE=1``
turns it off. On a Python older than 3.10 it ends with 3 before it reads the call,
so the script that started it tries the next Python.

``emit_hook_context.py`` is the same file as in Apothem's full version and also
holds checks that this plugin does not run.
"""

import sys

if sys.version_info < (3, 10):  # noqa: UP036 - any Python can be the first on PATH
    sys.exit(3)

import json
import os
from pathlib import Path

HOOKS = Path(__file__).resolve().parent
EVENT = "PreToolUse"
QUESTION_CHECK = "pretooluse-askuserquestion-recommended"


def main(names: list[str]) -> None:
    """Run some checks on the tool call and print one answer.

    Args:
        names: The checks, each the name of a file in ``messages/`` without ``.md``.
    """
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(HOOKS), str(HOOKS / "lib")]
    # Without this, Windows reads the call in the language's own code page.
    sys.stdin.reconfigure(encoding="utf-8-sig", errors="replace")
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        if names == [QUESTION_CHECK]:
            import askuserquestion_validator

            askuserquestion_validator.main([])
        else:
            import emit_hook_context

            files = [str(HOOKS / "messages" / f"{name}.md") for name in names]
            emit_hook_context.run_hook_entry(EVENT, files, False)
    except Exception as error:
        print(json.dumps({"systemMessage": f"Apothem could not run a check: {error}"}))


if __name__ == "__main__" and os.environ.get(
    "APOTHEM_HOOKS_DISABLE", ""
).strip().lower() not in {"1", "true", "yes", "on"}:
    main(sys.argv[1:])
