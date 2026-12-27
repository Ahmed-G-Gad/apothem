"""Ownership-recording merge and removal for operator-owned JSON / YAML configs.

Install merges Apothem's keys into settings files the operator also edits
(Claude Code ``settings.json`` permission lists, Qwen Code ``mcpServers``,
OpenCode ``mcp``, the Hermes ``config.yaml``). Equality with Apothem's template
is not proof of ownership: an operator's own ``permissions.allow`` entry
``"Read"`` or ``$schema`` key can equal Apothem's value. So each merge records,
per target, the exact entries Apothem added (:class:`OwnedEntry` in the install
ledger), and the next install and uninstall act only on those:

* install strips the previously-owned entries first, then merges the incoming
  config into the operator's remainder (lists are unioned, operator items
  first), and records what it added;
* uninstall removes the owned entries, plus Apothem's hook handlers (identified
  by path, see :func:`is_apothem_hook`), and drops containers Apothem created
  once they are empty.

An install whose ledger record predates ownership recording falls back once to
the old equality rule, then records ownership from then on.
"""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final

import yaml

from apothem.lib import lenient_json
from apothem.lib.harness_materializer import merge_managed_block, split_bom
from apothem.lib.install_ledger import OwnedEntry

from .install_driver_jsonmerge import (
    _leading_comment_block,
    _lossy_rewrite,
    _LossyRewriteError,
    _yaml_has_operator_comments,
    is_apothem_hook,
    is_handler_map,
    without_replacing_keys,
)
from .install_driver_prior import LEGACY_OWNERSHIP as LEGACY_OWNERSHIP
from .install_driver_prior import PriorOwnership as PriorOwnership
from .install_driver_prior import RelocatedFn as RelocatedFn
from .install_driver_prior import _LegacyOwnership
from .install_driver_prior import adjust_prior as adjust_prior
from .install_driver_prior import current_target as current_target
from .install_driver_prior import prior_ownership as prior_ownership

_MISSING: Final[object] = object()


@dataclass(frozen=True)
class MergeOutcome:
    """The merged text for a file, and the entries Apothem now owns in it.

    Attributes:
        text: The text to write.
        owned: The entries, or None for a format without entries to own, such as a
            Markdown or TOML file.
    """

    text: str
    owned: tuple[OwnedEntry, ...] | None


def fold_block(before: str | None, content: str, prior: PriorOwnership) -> str:
    """Return *before* with *content* merged in as Apothem's managed block.

    *prior* is ``install_driver_evidence.block_prior`` for the file: when an
    install record lists it, under any spelling of the folder, a marker pair
    with no certain place may be Apothem's block, so the merge leaves the
    file as it is (see :func:`merge_managed_block`).
    """
    return merge_managed_block(before or "", content, recorded=prior != ())


def _navigate(doc: object, path: tuple[str, ...]) -> object:
    """Return the value at *path* inside nested mappings, or ``_MISSING``."""
    node = doc
    for key in path:
        if not isinstance(node, dict) or key not in node:
            return _MISSING
        node = node[key]
    return node


def strip_owned(doc: object, owned: tuple[OwnedEntry, ...]) -> object:
    """Return a copy of a document without the entries Apothem owns.

    A ``key`` goes while it still holds the value Apothem wrote; one the user
    edited stays. An ``item`` goes from its list. A ``container`` goes only once
    it is empty, deepest first, so what the user added inside a mapping or list
    of Apothem's stays.

    Args:
        doc: The document, which is not changed.
        owned: Apothem's entries.

    Returns:
        The copy; *doc* is not changed.
    """
    result = copy.deepcopy(doc)
    if not isinstance(result, dict):
        return result
    for entry in owned:
        if entry.kind == "item":
            holder = _navigate(result, entry.path)
            if isinstance(holder, list) and entry.value in holder:
                holder.remove(entry.value)
        elif entry.kind == "key" and entry.path:
            parent = _navigate(result, entry.path[:-1])
            key = entry.path[-1]
            if (
                isinstance(parent, dict)
                and key in parent
                and parent[key] == entry.value
            ):
                del parent[key]
    containers = sorted(
        (entry for entry in owned if entry.kind == "container" and entry.path),
        key=lambda entry: len(entry.path),
        reverse=True,
    )
    for entry in containers:
        parent = _navigate(result, entry.path[:-1])
        key = entry.path[-1]
        if isinstance(parent, dict) and parent.get(key, _MISSING) in ({}, []):
            del parent[key]
    return result


def _strip_equal(existing: object, incoming: object) -> object:
    """Legacy ownership: drop the values of *existing* equal to *incoming*'s.

    Used once, for a target whose ledger record predates ownership recording:
    keys and list items equal to Apothem's incoming values are taken to be
    Apothem's own (the previous behaviour). ``hooks`` are left to the
    handler-aware hook merge.
    """
    if not isinstance(existing, dict) or not isinstance(incoming, dict):
        return existing
    result: dict[str, object] = {}
    for key, value in existing.items():
        if key not in incoming or key == "hooks":
            result[key] = value
            continue
        theirs = incoming[key]
        if isinstance(value, dict) and isinstance(theirs, dict):
            reduced = _strip_equal(value, theirs)
            if reduced or not value:
                result[key] = reduced
        elif isinstance(value, list) and isinstance(theirs, list):
            kept = [item for item in value if item not in theirs]
            if kept or not value:
                result[key] = kept
        elif value != theirs:
            result[key] = value
    return result


def _merge_hooks_into_operator(
    existing: dict[str, object], incoming: dict[str, object]
) -> dict[str, object]:
    """Add Apothem's hook entries to the operator's hooks without altering theirs.

    *existing* holds only the operator's entries (Apothem's handlers were
    stripped first). For each incoming matcher entry, Apothem's handlers are
    appended to the operator's first entry with the same matcher, which keeps
    its own settings (``sequential``, ``timeout``, ...); with no such entry,
    Apothem's entry is added as is. Removing Apothem's handlers later therefore
    leaves the operator's entries exactly as they were.
    """
    merged: dict[str, object] = dict(existing)
    for event, incoming_entries in incoming.items():
        if not isinstance(incoming_entries, list):
            merged[event] = incoming_entries
            continue
        current = existing.get(event)
        entries: list[object] = (
            [copy.deepcopy(entry) for entry in current]
            if isinstance(current, list)
            else []
        )
        for incoming_entry in incoming_entries:
            if not isinstance(incoming_entry, dict):
                entries.append(incoming_entry)
                continue
            handlers = incoming_entry.get("hooks")
            host = next(
                (
                    index
                    for index, entry in enumerate(entries)
                    if isinstance(entry, dict)
                    and entry.get("matcher") == incoming_entry.get("matcher")
                    and isinstance(entry.get("hooks"), list)
                ),
                None,
            )
            if host is None or not isinstance(handlers, list):
                entries.append(copy.deepcopy(incoming_entry))
                continue
            entry = entries[host]
            if isinstance(entry, dict) and isinstance(entry.get("hooks"), list):
                entries[host] = {**entry, "hooks": [*entry["hooks"], *handlers]}
        merged[event] = entries
    return merged


def ownership_merge(
    base: dict[str, object],
    incoming: dict[str, object],
    *,
    harness_root: Path | None,
) -> dict[str, object]:
    """Merge new content into the user's own.

    Mappings are merged key by key, and a list is the user's items, then the new
    ones that are not among them. ``hooks`` are merged without changing the
    user's handlers. Any other value is replaced by the new one. Keys only the
    user has are kept.

    Args:
        base: The user's content, with Apothem's entries taken out.
        incoming: Apothem's content.
        harness_root: The harness folder, passed on to nested mappings.

    Returns:
        A new mapping; neither argument is changed.
    """
    merged: dict[str, object] = dict(base)
    for key, value in incoming.items():
        current = base.get(key, _MISSING)
        if key == "hooks" and isinstance(current, dict) and is_handler_map(value):
            merged[key] = _merge_hooks_into_operator(current, value)
        elif isinstance(current, dict) and isinstance(value, dict):
            merged[key] = ownership_merge(current, value, harness_root=harness_root)
        elif isinstance(current, list) and isinstance(value, list):
            merged[key] = current + [item for item in value if item not in current]
        else:
            merged[key] = value
    return merged


def owned_additions(
    base: object, incoming: dict[str, object], path: tuple[str, ...] = ()
) -> list[OwnedEntry]:
    """List the entries that new content adds to the user's own.

    The handlers in a ``hooks`` mapping are recognized by their path and not
    listed; only such a mapping itself is, as a container, when Apothem creates
    it. A key the user left empty (``skills:`` with nothing under it) holds
    nothing of theirs, so Apothem's value there counts as its own, as for an
    absent key.

    Args:
        base: The user's content.
        incoming: Apothem's content.
        path: The keys that lead to *incoming*.

    Returns:
        The entries, a container before what it holds.
    """
    owned: list[OwnedEntry] = []
    for key, value in incoming.items():
        at = (*path, key)
        current = base.get(key, _MISSING) if isinstance(base, dict) else _MISSING
        if current is None:
            current = _MISSING
        if key == "hooks" and is_handler_map(value):
            if current is _MISSING:
                owned.append(OwnedEntry(at, "container"))
            continue
        if isinstance(value, dict):
            if current is _MISSING:
                owned.append(OwnedEntry(at, "container"))
                owned.extend(owned_additions({}, value, at))
            elif isinstance(current, dict):
                owned.extend(owned_additions(current, value, at))
        elif isinstance(value, list):
            if current is _MISSING:
                owned.append(OwnedEntry(at, "container"))
                owned.extend(OwnedEntry(at, "item", item) for item in value)
            elif isinstance(current, list):
                owned.extend(
                    OwnedEntry(at, "item", item)
                    for item in value
                    if item not in current
                )
        elif current is _MISSING:
            owned.append(OwnedEntry(at, "key", value))
    return owned


def _shape_conflict(
    base: object, incoming: dict[str, object], path: tuple[str, ...] = ()
) -> tuple[tuple[str, ...], str, object] | None:
    """Return where *incoming* needs a mapping or list that *base* holds otherwise.

    The result is the key path, the shape Apothem needs there (``"mapping"`` or
    ``"list"``) and the operator's value, or ``None``. A missing key or a null
    value is no conflict (Apothem fills it), and neither is a scalar Apothem
    writes: scalars take the incoming value. A mapping or list cannot replace an
    operator's scalar, or the other container shape, without losing that value.
    """
    if not isinstance(base, dict):
        return None
    for key, value in incoming.items():
        current = base.get(key)
        if current is None or not isinstance(value, (dict, list)):
            continue
        at = (*path, key)
        if isinstance(value, dict) and isinstance(current, dict):
            nested = _shape_conflict(current, value, at)
            if nested is not None:
                return nested
        elif not (isinstance(value, list) and isinstance(current, list)):
            return at, "mapping" if isinstance(value, dict) else "list", current
    return None


def _shape_conflict_refusal(
    target: Path, path: tuple[str, ...], wanted: str, current: object
) -> _LossyRewriteError:
    """Build the refusal for an operator value that is not the shape Apothem needs."""
    dotted = ".".join(path)
    held = (
        "a mapping"
        if isinstance(current, dict)
        else "a list"
        if isinstance(current, list)
        else "a scalar value"
    )
    return _LossyRewriteError(
        f"{target} holds {held} at {dotted}, where Apothem writes a {wanted}",
        f"Make {dotted} in {target.name} a {wanted}, or remove it, and re-run.",
    )


def _merge_mapping(
    target: Path,
    existing: dict[str, object],
    incoming: dict[str, object],
    *,
    prior: PriorOwnership,
    harness_root: Path | None,
    project_scope: bool = False,
) -> tuple[dict[str, object], tuple[OwnedEntry, ...]]:
    """Return the merged mapping and the entries Apothem owns in it.

    The base the incoming config merges into is the operator's own content:
    Apothem's previously-owned entries and its hook handlers removed first.

    Raises:
        _LossyRewriteError: When the operator holds a scalar, or the other
            container shape, where Apothem writes a mapping or list: replacing
            it would lose the value, and Apothem would record no ownership of
            the entry it wrote in its place.
    """
    operator_only = copy.deepcopy(existing)
    _strip_hook_handlers(operator_only, harness_root, project_scope=project_scope)
    if isinstance(prior, _LegacyOwnership):
        if operator_only.get("hooks") == {}:
            del operator_only["hooks"]
        retired_removed = strip_owned(operator_only, prior.retired)
        base_obj = _strip_equal(retired_removed, incoming)
    else:
        base_obj = strip_owned(operator_only, prior)
    base = base_obj if isinstance(base_obj, dict) else {}
    incoming = without_replacing_keys(base, incoming)
    conflict = _shape_conflict(base, incoming)
    if conflict is not None:
        raise _shape_conflict_refusal(target, *conflict)
    merged = ownership_merge(base, incoming, harness_root=harness_root)
    return merged, tuple(owned_additions(base, incoming))


def _operator_json_merge(
    target: Path,
    existing_text: str,
    content: str,
    *,
    harness_root: Path | None = None,
    prior: PriorOwnership = (),
    project_scope: bool = False,
) -> MergeOutcome:
    """Merge Apothem's JSON *content* into an existing operator JSON config.

    When the merge changes no value, the operator's bytes come back untouched,
    so their formatting is kept. A file that parses only as JSONC or JSON5
    cannot be rewritten without losing its comments or syntax, so a needed
    change raises :class:`_LossyRewriteError`; so does a file that does not
    parse at all, unless the incoming config is empty (nothing to merge).
    """
    incoming = json.loads(content)
    strict = True
    try:
        existing = json.loads(existing_text)
    except json.JSONDecodeError:
        strict = False
        try:
            existing = lenient_json.loads(existing_text)
        except lenient_json.LenientJSONError as exc:
            if incoming == {}:
                return MergeOutcome(existing_text, ())
            raise _LossyRewriteError(
                f"{target} is not valid JSON, JSONC or JSON5: {exc}",
                f"Repair {target.name} (or move it aside) and re-run.",
            ) from exc
    if not isinstance(existing, dict) or not isinstance(incoming, dict):
        return MergeOutcome(existing_text, ())
    merged, owned = _merge_mapping(
        target,
        existing,
        incoming,
        prior=prior,
        harness_root=harness_root,
        project_scope=project_scope,
    )
    if merged == existing:
        return MergeOutcome(existing_text, owned)
    if not strict:
        raise _lossy_rewrite(
            target,
            "comments, trailing commas or JSON5 syntax",
            "JSON",
            existing,
            merged,
        )
    return MergeOutcome(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", owned)


def _operator_yaml_merge(
    target: Path,
    existing_text: str,
    content: str,
    *,
    harness_root: Path | None = None,
    prior: PriorOwnership = (),
    project_scope: bool = False,
) -> MergeOutcome:
    """Merge Apothem's YAML *content* into an existing operator YAML config.

    The YAML mirror of :func:`_operator_json_merge`. PyYAML round-trips values,
    not comments, so a needed change to a file that carries operator comments,
    or to a file that is not a YAML mapping, raises :class:`_LossyRewriteError`.
    """
    incoming = yaml.safe_load(content)
    if not isinstance(incoming, dict):
        return MergeOutcome(content, None)
    try:
        existing = yaml.safe_load(existing_text)
    except yaml.YAMLError as exc:
        if not incoming:
            return MergeOutcome(existing_text, ())
        raise _LossyRewriteError(
            f"{target} is not valid YAML: {exc}",
            f"Repair {target.name} (or move it aside) and re-run.",
        ) from exc
    if existing is None:
        existing = {}
    if not isinstance(existing, dict):
        if not incoming:
            return MergeOutcome(existing_text, ())
        raise _LossyRewriteError(
            f"{target} is not a YAML mapping",
            f"Repair {target.name} (or move it aside) and re-run.",
        )
    merged, owned = _merge_mapping(
        target,
        existing,
        incoming,
        prior=prior,
        harness_root=harness_root,
        project_scope=project_scope,
    )
    if merged == existing:
        return MergeOutcome(existing_text, owned)
    header = _leading_comment_block(content)
    if _yaml_has_operator_comments(existing_text, header):
        raise _lossy_rewrite(target, "comments", "YAML", existing, merged)
    dumped = yaml.safe_dump(merged, sort_keys=False, allow_unicode=True)
    return MergeOutcome(header + dumped, owned)


def _fresh_ownership(target: Path, content: str) -> tuple[OwnedEntry, ...] | None:
    """Return the entries Apothem owns in a file it creates from *content*."""
    suffix = target.suffix.lower()
    try:
        if suffix == ".json":
            parsed = json.loads(content)
        elif suffix in {".yaml", ".yml"}:
            parsed = yaml.safe_load(content)
        else:
            return None
    except (json.JSONDecodeError, yaml.YAMLError):
        return None
    if parsed is None:
        parsed = {}
    return tuple(owned_additions({}, parsed)) if isinstance(parsed, dict) else ()


def _merge_native_content(
    target: Path,
    content: str,
    *,
    before: str | None,
    harness_root: Path | None = None,
    prior: PriorOwnership = (),
    project_scope: bool = False,
) -> MergeOutcome:
    """Return the prospective merged text (and ownership) for a config file.

    *before* is the operator's current file text (``None`` when the target does
    not exist). JSON and YAML targets key-merge with it, preserving operator
    keys and keeping the operator's bytes when no value changes, and a byte
    order mark the file starts with; other
    suffixes, absent targets and empty files render *content* verbatim.

    Raises:
        _LossyRewriteError: When the existing file cannot be rewritten losslessly.
    """
    bom, existing_text = split_bom(before or "")
    if not existing_text.strip():
        return MergeOutcome(content, _fresh_ownership(target, content))
    suffix = target.suffix.lower()
    if suffix == ".json":
        merge = _operator_json_merge
    elif suffix in {".yaml", ".yml"}:
        merge = _operator_yaml_merge
    else:
        return MergeOutcome(content, None)
    outcome = merge(
        target,
        existing_text,
        content,
        harness_root=harness_root,
        prior=prior,
        project_scope=project_scope,
    )
    return replace(outcome, text=bom + outcome.text)


def _strip_hook_handlers(
    doc: dict[str, object],
    harness_root: Path | None,
    *,
    project_scope: bool = False,
) -> None:
    """Remove Apothem's hook handlers from *doc* in place.

    A matcher entry left with no handler is dropped, then an event left with
    no matcher entry; the ``hooks`` mapping itself is left (empty) for the
    ownership pass to remove when Apothem created it.
    """
    hooks = doc.get("hooks")
    if not isinstance(hooks, dict):
        return
    for event in list(hooks):
        entries = hooks[event]
        if not isinstance(entries, list):
            continue
        kept: list[object] = []
        for entry in entries:
            handlers = entry.get("hooks") if isinstance(entry, dict) else None
            if not isinstance(handlers, list):
                kept.append(entry)
                continue
            survivors = [
                handler
                for handler in handlers
                if not is_apothem_hook(
                    handler, harness_root=harness_root, project_scope=project_scope
                )
            ]
            if survivors:
                kept.append({**entry, "hooks": survivors})
        if kept:
            hooks[event] = kept
        else:
            del hooks[event]


def remove_owned_text(
    target: Path,
    existing_text: str,
    *,
    owned: tuple[OwnedEntry, ...],
    created: bool | None,
    harness_root: Path | None,
    managed_header: str = "",
    project_scope: bool = False,
) -> str | None:
    """Return a file's text without the entries Apothem owns.

    Args:
        target: The file, whose suffix gives the format.
        existing_text: The file's text.
        owned: Apothem's entries.
        created: Whether Apothem created the file; None when unknown.
        harness_root: The harness folder, by which Apothem's hook handlers are
            recognized.
        managed_header: The comment Apothem puts at the top of a file it renders.
        project_scope: Whether the install is in a project (see
            :func:`is_apothem_hook`).

    Returns:
        The text to write back: unchanged when there is nothing of Apothem's to remove
        or the file does not parse, and ``{}`` for an emptied JSON file the user made.
        None when nothing is left and Apothem created the file, which the caller then
        deletes.

    Raises:
        _LossyRewriteError: When removing Apothem's entries would require
            rewriting a file that carries comments or JSONC / JSON5 syntax.
    """
    suffix = target.suffix.lower()
    strict = True
    doc: object
    if suffix == ".json":
        try:
            doc = json.loads(existing_text)
        except json.JSONDecodeError:
            strict = False
            try:
                doc = lenient_json.loads(existing_text)
            except lenient_json.LenientJSONError:
                return existing_text
    else:
        try:
            doc = yaml.safe_load(existing_text)
        except yaml.YAMLError:
            return existing_text
        if doc is None:
            return None if not existing_text.strip() else existing_text
        strict = not _yaml_has_operator_comments(existing_text, managed_header)
    if not isinstance(doc, dict):
        return existing_text
    working = copy.deepcopy(doc)
    _strip_hook_handlers(working, harness_root, project_scope=project_scope)
    reduced = strip_owned(working, owned)
    if not reduced and (created is True or (created is None and reduced != doc)):
        return None
    if reduced == doc:
        return existing_text
    if not strict:
        raise _LossyRewriteError(
            f"{target} carries comments or JSON5 syntax; removing Apothem's "
            "entries would rewrite it without them",
            f"Remove Apothem's entries from {target.name} by hand.",
        )
    if not reduced:
        return "{}\n" if suffix == ".json" else ""
    if suffix == ".json":
        return json.dumps(reduced, indent=2, ensure_ascii=False) + "\n"
    return yaml.safe_dump(reduced, sort_keys=False, allow_unicode=True)
