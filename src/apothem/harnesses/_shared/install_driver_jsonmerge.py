"""Structured-value merge for operator-owned JSON / YAML configs.

The key-merge primitives the install path folds Apothem's managed values into a
user's config with (the overlay merge, the hook-handler merge, the list
union), plus the lossless-rewrite guard: a user file that does not parse,
or that parses only as JSONC / JSON5 / commented YAML, is left byte-identical
when the merge changes no value and refused (``config.unparseable``) when it
would, so a re-serialization never silently drops the user's comments or
syntax.
"""

from __future__ import annotations

import contextlib
import re
from pathlib import Path
from typing import Final, TypeGuard

from apothem.lib.error_text import error_text

from .install_driver_types import MaterializationResult, _result, _with_detail

#: Substrings that identify an Apothem-managed hook handler when no harness root
#: is known (the legacy, unscoped check). Covers both the module-invocation
#: spelling and the installed script-path spelling.
_APOTHEM_HOOK_MARKERS: tuple[str, ...] = (
    "apothem.hooks.dispatch",
    "apothem.conformity.gate",
    "hooks/dispatch.py",
    "conformity/gate.py",
)

#: Module spellings that name Apothem's own hook entry points. They identify a
#: handler as Apothem's wherever it lives.
_APOTHEM_HOOK_MODULES: tuple[str, ...] = (
    "apothem.hooks.dispatch",
    "apothem.conformity.gate",
)

#: Installed script names Apothem's handlers run, under the harness root.
_APOTHEM_HOOK_SCRIPTS = r"(?:hooks/dispatch\.py|conformity/gate\.py)"

#: The dispatcher a project-scope hook registration runs, as a path below any
#: project root: the Apothem-owned support tree, optionally nested under the
#: harness name (CodeBuddy's tree is not nested), then ``hooks/dispatch.py``.
_NATIVE_DISPATCHER: Final[re.Pattern[str]] = re.compile(
    r"(?<![\w.-])\.apothem/support/(?:[\w-]+/)?hooks/dispatch\.py(?=[\s\"'/]|$)"
)

#: The ``--contract <id>`` argument every native registration passes.
_CONTRACT_ARGUMENT: Final[re.Pattern[str]] = re.compile(
    r"(?:^|\s)--contract(?:\s+|=)\S"
)


def is_handler_map(value: object) -> TypeGuard[dict[str, object]]:
    """Return True when *value* is a hook-handler map: event name to entry list.

    That is the ``hooks`` shape Claude Code and its kin use, which the
    handler-aware merge and strip own by handler. A ``hooks`` mapping of
    another shape (OpenClaw's ``hooks.internal`` settings block) is plain
    configuration and merges key by key like any other mapping.
    """
    return isinstance(value, dict) and all(
        isinstance(entries, list) for entries in value.values()
    )


def _handler_text(handler: dict[object, object]) -> str:
    """Return the command-bearing text of one hook handler."""
    parts = [str(handler.get("command", "")), str(handler.get("commandWindows", ""))]
    args = handler.get("args", [])
    if isinstance(args, list):
        parts.extend(str(arg) for arg in args)
    return " ".join(parts)


def mentions_native_dispatcher(text: str) -> bool:
    """Return True when *text* names the native hook dispatcher's path.

    Backslashes read as forward slashes, so a Windows spelling matches too, and
    so does the same path inside JSON text, where a quote after it is escaped.
    """
    return _NATIVE_DISPATCHER.search(text.replace("\\", "/")) is not None


def is_apothem_contract_command(command: str) -> bool:
    """Return True when *command* is a native hook registration Apothem wrote.

    A project-scope hook registration (Grok Build, Kiro, GitHub Copilot, CodeBuddy and
    the Devin Local config) runs ``<project>/.apothem/support/[<harness>/]hooks/
    dispatch.py --contract <id>``. That path and that argument together are what
    Apothem writes, so the test reads the command text alone: it does not depend
    on the project root the command was written under, which a renamed, moved or
    freshly cloned project changes, and it does not match a user's own script
    that merely shares the name ``hooks/dispatch.py``, or the module spellings
    ``python -m apothem.conformity.gate`` a user may run on purpose.
    """
    return (
        mentions_native_dispatcher(command)
        and _CONTRACT_ARGUMENT.search(command) is not None
    )


def is_apothem_hook(
    handler: object,
    *,
    harness_root: Path | None = None,
    project_scope: bool = False,
) -> bool:
    """Tell whether a hook handler is Apothem's.

    Args:
        handler: The handler.
        harness_root: The harness folder of the install. The handler must then run one
            of Apothem's scripts (``.../hooks/dispatch.py`` or
            ``.../conformity/gate.py``) below that folder, in the current or an earlier
            layout, resolved or with the unfilled ``${HARNESS_ROOT}`` token, or call
            Apothem's hook modules by name. A ``/elsewhere/hooks/dispatch.py`` of the
            user's stays. Without the folder a handler counts when its text holds one of
            Apothem's markers.
        project_scope: Whether the install is in a project, whose root is the user's
            whole repository. The root then does not count, and only
            :func:`is_apothem_contract_command` decides. The test for a harness folder
            would also take a ``<project>/**/hooks/dispatch.py`` or ``python -m
            apothem.conformity.gate`` that the user wrote for their own use.

    Returns:
        False also for anything that is not a mapping.
    """
    if not isinstance(handler, dict):
        return False
    text = _handler_text(handler)
    if project_scope:
        return is_apothem_contract_command(text)
    if harness_root is None:
        return any(marker in text for marker in _APOTHEM_HOOK_MARKERS)
    if any(module in text for module in _APOTHEM_HOOK_MODULES):
        return True
    roots = {
        harness_root.resolve().as_posix(),
        harness_root.as_posix(),
        "${HARNESS_ROOT}",
    }
    alternatives = "|".join(re.escape(root.rstrip("/")) for root in sorted(roots))
    pattern = rf"(?:{alternatives})/(?:[^\s\"']*/)?{_APOTHEM_HOOK_SCRIPTS}"
    return re.search(pattern, text) is not None


def _dedupe_json_list(existing: list[object], incoming: list[object]) -> list[object]:
    """Append incoming JSON values that are not already present."""
    merged = list(existing)
    for item in incoming:
        if item not in merged:
            merged.append(item)
    return merged


def _merge_hook_entry(
    existing_entries: list[object],
    incoming_entry: dict[str, object],
    *,
    harness_root: Path | None = None,
) -> dict[str, object]:
    """Merge one incoming hook matcher with existing non-Apothem handlers."""
    matcher = incoming_entry.get("matcher")
    preserved_handlers: list[object] = []
    for entry in existing_entries:
        if not isinstance(entry, dict) or entry.get("matcher") != matcher:
            continue
        handlers = entry.get("hooks", [])
        if not isinstance(handlers, list):
            continue
        preserved_handlers.extend(
            handler
            for handler in handlers
            if not is_apothem_hook(handler, harness_root=harness_root)
        )

    incoming_handlers = incoming_entry.get("hooks", [])
    if not isinstance(incoming_handlers, list):
        incoming_handlers = []

    merged_entry = dict(incoming_entry)
    merged_entry["hooks"] = preserved_handlers + incoming_handlers
    return merged_entry


def _merge_hooks(
    existing_hooks: dict[str, object],
    incoming_hooks: dict[str, object],
    *,
    harness_root: Path | None = None,
) -> dict[str, object]:
    """Merge Claude Code hook settings while replacing Apothem-owned handlers."""
    merged = dict(existing_hooks)
    for event_name, incoming_entries in incoming_hooks.items():
        if not isinstance(incoming_entries, list):
            merged[event_name] = incoming_entries
            continue
        existing_entries_obj = existing_hooks.get(event_name, [])
        existing_entries = (
            existing_entries_obj if isinstance(existing_entries_obj, list) else []
        )
        incoming_matchers = {
            entry.get("matcher")
            for entry in incoming_entries
            if isinstance(entry, dict)
        }
        retained = [
            entry
            for entry in existing_entries
            if not isinstance(entry, dict)
            or entry.get("matcher") not in incoming_matchers
        ]
        for incoming_entry in incoming_entries:
            if isinstance(incoming_entry, dict):
                retained.append(
                    _merge_hook_entry(
                        existing_entries, incoming_entry, harness_root=harness_root
                    )
                )
            else:
                retained.append(incoming_entry)
        merged[event_name] = retained
    return merged


#: Settings that replace an older spelling: the newer key, then the older one.
#: Claude Code's ``attribution`` block takes over from ``includeCoAuthoredBy``.
_REPLACED_KEYS: Final[tuple[tuple[str, str], ...]] = (
    ("attribution", "includeCoAuthoredBy"),
)


def without_replacing_keys(
    existing: dict[str, object], incoming: dict[str, object]
) -> dict[str, object]:
    """Drop each new key that would overrule an older spelling the user set.

    A user who set only the older spelling has made the choice. The newer key
    beside it would overrule that value without changing its text.

    Args:
        existing: The user's keys.
        incoming: The keys to add.

    Returns:
        A new mapping with the keys that remain.
    """
    dropped = {
        newer
        for newer, older in _REPLACED_KEYS
        if older in existing and newer not in existing
    }
    return {key: value for key, value in incoming.items() if key not in dropped}


def _merge_json_settings(
    existing: object, incoming: object, *, harness_root: Path | None = None
) -> object:
    """Merge JSON settings while preserving user-authored keys."""
    if isinstance(existing, dict) and isinstance(incoming, dict):
        incoming = without_replacing_keys(existing, incoming)
    return _merge_json_values(
        existing, incoming, prefer_existing=True, harness_root=harness_root
    )


def _overlay_json_settings(
    existing: object, incoming: object, *, harness_root: Path | None = None
) -> object:
    """Merge JSON settings while incoming managed values take precedence."""
    return _merge_json_values(
        existing, incoming, prefer_existing=False, harness_root=harness_root
    )


def _merge_json_values(
    existing: object,
    incoming: object,
    *,
    prefer_existing: bool,
    harness_root: Path | None = None,
) -> object:
    """Merge JSON objects, preserving keys absent from the incoming object.

    *harness_root* scopes hook-handler ownership (see :func:`is_apothem_hook`).
    """
    if isinstance(existing, dict) and isinstance(incoming, dict):
        merged: dict[str, object] = dict(existing)
        for key, value in incoming.items():
            current = existing.get(key)
            if key == "hooks" and isinstance(current, dict) and isinstance(value, dict):
                merged[key] = _merge_hooks(current, value, harness_root=harness_root)
            elif (
                prefer_existing
                and isinstance(current, list)
                and isinstance(value, list)
            ):
                merged[key] = _dedupe_json_list(current, value)
            elif isinstance(current, dict) and isinstance(value, dict):
                merged[key] = _merge_json_values(
                    current,
                    value,
                    prefer_existing=prefer_existing,
                    harness_root=harness_root,
                )
            elif key not in merged:
                merged[key] = value
            elif prefer_existing:
                merged[key] = current
            else:
                merged[key] = value
        return merged
    if isinstance(existing, list) and isinstance(incoming, list):
        if prefer_existing:
            return _dedupe_json_list(existing, incoming)
        return incoming
    return existing


#: Structured error code a refused user-config write carries in its
#: result ``detail`` (and the CLI surfaces as the error envelope's ``code``).
CONFIG_UNPARSEABLE_CODE: Final[str] = "config.unparseable"


#: A YAML comment starts at the beginning of a line or after whitespace.
_YAML_COMMENT_RE: Final[re.Pattern[str]] = re.compile(r"(?:^|\s)#", re.MULTILINE)


class _LossyRewriteError(ValueError):
    """The merge would have to rewrite a user config it cannot round-trip.

    Raised when the user's file does not parse, or when it parses only as
    JSONC / JSON5 / commented YAML and the merge must change a value: a
    strict re-serialization would drop the user's comments or syntax, so
    the write is refused and the file is left untouched.
    """

    def __init__(self, reason: str, fix: str) -> None:
        """Record the user-facing *reason* and *fix*."""
        super().__init__(reason)
        self.reason = reason
        self.fix = fix


def _changed_top_keys(existing: object, merged: object) -> list[str]:
    """Return the top-level keys whose value the merge adds or changes."""
    if not isinstance(merged, dict):
        return []
    current = existing if isinstance(existing, dict) else {}
    return [key for key, value in merged.items() if current.get(key) != value]


def _lossy_rewrite(
    target: Path, kind: str, plain_format: str, existing: object, merged: object
) -> _LossyRewriteError:
    """Build the refusal for a rewrite that would lose the user's *kind*."""
    keys = ", ".join(_changed_top_keys(existing, merged)) or "(none)"
    return _LossyRewriteError(
        f"{target} carries {kind}, which rewriting it would lose",
        f"Convert {target.name} to plain {plain_format} without comments, or add "
        f"these keys yourself and re-run: {keys}",
    )


#: YAML headers earlier releases wrote. A file that starts with one holds no
#: comment of the user's there, and the next rewrite replaces it.
_RETIRED_YAML_HEADERS: Final[tuple[str, ...]] = (
    "# hermes configuration — managed by Apothem\n"
    "# Do not edit manually; run `apothem update --harness hermes` to regenerate.\n",
)


def _yaml_has_operator_comments(existing_text: str, managed_header: str) -> bool:
    """Return True when *existing_text* carries comments Apothem did not write.

    Apothem's own leading header (re-prepended on every merge) is not a
    user comment, so it is ignored when the file starts with it. So is a
    header an earlier release wrote (:data:`_RETIRED_YAML_HEADERS`).
    """
    body = existing_text
    for header in (managed_header, *_RETIRED_YAML_HEADERS):
        if header and body.startswith(header):
            body = body[len(header) :]
            break
    return _YAML_COMMENT_RE.search(body) is not None


def _leading_comment_block(text: str) -> str:
    """Return the leading comment/blank lines of *text* (a managed YAML header).

    PyYAML drops comments on round-trip, so the incoming config's leading
    ``#`` header is captured here and re-prepended to a merged YAML body. This
    keeps the merge byte-stable: re-merging identical content reproduces the
    same header + body, so install stays idempotent.
    """
    kept: list[str] = []
    for line in text.splitlines(keepends=True):
        stripped = line.lstrip()
        if stripped == "" or stripped.startswith("#"):
            kept.append(line)
        else:
            break
    return "".join(kept)


def _refused_result(
    operation: str,
    target: Path,
    refusal: _LossyRewriteError,
    detail: dict[str, str],
    *,
    source: Path | None = None,
) -> MaterializationResult:
    """Return the ``error`` result for a refused user-config rewrite."""
    return _with_detail(
        _result("error", operation, target, refusal.reason, source=source),
        {**detail, "code": CONFIG_UNPARSEABLE_CODE, "fix": refusal.fix},
    )


def _merged_bytes(target: Path, before: str | None, merged: str) -> bytes:
    """Return the bytes to write for *merged*, keeping an unchanged file as is.

    :func:`_read_existing` reads in text mode, so a CRLF file arrives with LF
    line endings and the merge compares LF text. When the merge changes
    nothing, the target's own bytes are returned, so the no-op check sees the
    file as it is and leaves the user's line endings alone. They are
    returned only while they still read as *before*: a file changed after it
    was read gets the merged text, in the file's own line endings (see
    :func:`in_own_newlines`).
    """
    if before is not None and merged == before:
        with contextlib.suppress(OSError, UnicodeDecodeError):
            current = target.read_bytes()
            if _universal_newlines(current.decode("utf-8")) == before:
                return current
    return in_own_newlines(target, merged)


def in_own_newlines(target: Path, text: str) -> bytes:
    """Return text as bytes, with the line endings the file already has.

    They are CRLF when every line of the file ends in it, so that a write into a
    file saved on Windows changes only the lines it is about. They are LF for a
    file that mixes the two, that does not exist or that cannot be read.

    Args:
        target: The file.
        text: The text to write.

    Returns:
        The bytes to write to *target*.
    """
    try:
        current = target.read_bytes()
    except OSError:
        return text.encode("utf-8")
    if (ends := current.count(b"\n")) and current.count(b"\r\n") == ends:
        text = _universal_newlines(text).replace("\n", "\r\n")
    return text.encode("utf-8")


def _universal_newlines(text: str) -> str:
    """Return *text* with CRLF and CR line endings read as LF, as text mode does."""
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _read_existing(target: Path) -> str | None:
    """Return *target*'s text, ``None`` when absent.

    Raises:
        _LossyRewriteError: When the file exists but cannot be read as UTF-8 text,
            so the merge refuses it rather than treating it as empty, or when
            the text holds a NUL character. UTF-16 text saved without a byte
            order mark can decode as UTF-8, with a NUL beside each letter; it
            is refused as text in another encoding.
    """
    if not target.exists():
        return None
    try:
        text = target.read_text(encoding="utf-8")
    except OSError as exc:
        raise _LossyRewriteError(
            f"{target} cannot be read: {error_text(exc)}",
            f"Check that you can read {target.name}, then run the command again.",
        ) from exc
    except UnicodeDecodeError as exc:
        raise _not_utf8(target) from exc
    if "\0" in text:
        raise _not_utf8(target) if _reads_as_utf16(text) else _holds_nul(target, text)
    return text


def _reads_as_utf16(text: str) -> bool:
    """Return True when the NULs in *text* sit where UTF-16 puts them.

    Plain letters in UTF-16 have a NUL at every other place, before each letter or
    after it. A third of the text is enough: other scripts leave gaps.
    """
    places = {index % 2 for index, char in enumerate(text) if char == "\0"}
    return len(places) == 1 and len(text) > 1 and text.count("\0") * 3 >= len(text)


def _holds_nul(target: Path, text: str) -> _LossyRewriteError:
    """Return the refusal for a UTF-8 file with a NUL character, left as it is."""
    line = text.count("\n", 0, text.index("\0")) + 1
    more = text.count("\0") > 1
    what = "NUL characters (U+0000), the first" if more else "a NUL character (U+0000)"
    return _LossyRewriteError(
        f"{target} holds {what} on line {line}",
        f"Remove {'every' if more else 'the'} NUL character from {target.name}, "
        "then run the command again.",
    )


def _not_utf8(target: Path) -> _LossyRewriteError:
    """Return the refusal for a file in another encoding, which stays as it is."""
    return _LossyRewriteError(
        f"{target} is not UTF-8 text",
        f"Save {target.name} as UTF-8, then run the command again.",
    )
