"""Surgical removal of Apothem's contribution from operator-owned configs."""

from __future__ import annotations

import contextlib
import json
from dataclasses import replace
from pathlib import Path

import yaml

from apothem.lib.harness_materializer import (
    extract_managed_block,
    split_bom,
)
from apothem.lib.install_ledger import LedgerRecord, LedgerTarget, OwnedEntry
from apothem.lib.propagation import text_digest

from .install_driver_backup import _guarded_unlink, backup_existing, write_bytes_safely
from .install_driver_blockfiles import without_block
from .install_driver_blocks import sentinel_refusal
from .install_driver_jsonmerge import (
    _leading_comment_block,
    _LossyRewriteError,
    in_own_newlines,
    is_apothem_hook,
    is_handler_map,
)
from .install_driver_ownership import (
    RelocatedFn,
    current_target,
    remove_owned_text,
    strip_owned,
)
from .install_driver_pathsafety import _validate_target_path, _write_boundary
from .install_driver_retention import unlisted_block_warnings
from .install_driver_types import (
    _REMOVE_KEY,
    MaterializationResult,
    _path_text,
    _result,
)


def _remove_apothem_hook_handlers(
    existing_entries: object,
    *,
    harness_root: Path | None = None,
    project_scope: bool = False,
) -> object:
    """Strip Apothem hook handlers from one hooks event's matcher list.

    The inverse of :func:`_merge_hooks` for a single event: walks the operator's
    matcher entries, drops every handler :func:`is_apothem_hook` recognizes, and
    drops a matcher entry once its ``hooks`` list is emptied (an empty-hooks
    matcher entry is meaningless — an Apothem matcher's sibling attributes such as
    ``sequential`` go with it). An operator-authored handler under any matcher
    survives, keeping that matcher entry alive. Returns :data:`_REMOVE_KEY` when
    no matcher entry survives, so the caller drops the ``hooks`` event entirely.
    """
    if not isinstance(existing_entries, list):
        return existing_entries
    retained: list[object] = []
    for entry in existing_entries:
        if not isinstance(entry, dict):
            retained.append(entry)
            continue
        handlers = entry.get("hooks")
        if not isinstance(handlers, list):
            retained.append(entry)
            continue
        kept_handlers = [
            handler
            for handler in handlers
            if not is_apothem_hook(
                handler, harness_root=harness_root, project_scope=project_scope
            )
        ]
        if not kept_handlers:
            # Every handler under this matcher was Apothem's: drop the entry.
            continue
        survivor = dict(entry)
        survivor["hooks"] = kept_handlers
        retained.append(survivor)
    if not retained:
        return _REMOVE_KEY
    return retained


def _remove_apothem_hooks(
    existing_hooks: object,
    template_hooks: object,
    *,
    harness_root: Path | None = None,
    project_scope: bool = False,
) -> object:
    """Strip Apothem-managed handlers from an operator ``hooks`` object.

    Each event the template contributed is filtered through
    :func:`_remove_apothem_hook_handlers`; an event the operator added that the
    template never wrote is preserved untouched. Returns :data:`_REMOVE_KEY` when
    the resulting hooks object is empty, so the parent drops the key.
    """
    if not isinstance(existing_hooks, dict):
        return existing_hooks
    template = template_hooks if isinstance(template_hooks, dict) else {}
    result: dict[str, object] = {}
    for event_name, existing_entries in existing_hooks.items():
        if event_name not in template:
            result[event_name] = existing_entries
            continue
        stripped = _remove_apothem_hook_handlers(
            existing_entries, harness_root=harness_root, project_scope=project_scope
        )
        if stripped is _REMOVE_KEY:
            continue
        result[event_name] = stripped
    if not result:
        return _REMOVE_KEY
    return result


def _remove_apothem_list_items(
    existing: list[object], template: list[object]
) -> object:
    """Drop the items the template contributed from an operator list.

    Removes one occurrence per template item (operator-added entries and
    operator duplicates beyond the template's count survive). Returns
    :data:`_REMOVE_KEY` only when the operator list is left empty *and* the
    template list was non-empty — an operator who kept an Apothem list key but
    emptied it of operator content carried only Apothem items, so the key goes.
    """
    remaining = list(existing)
    for item in template:
        with contextlib.suppress(ValueError):
            remaining.remove(item)
    if not remaining and template:
        return _REMOVE_KEY
    return remaining


def _remove_apothem_values(
    existing: object,
    template: object,
    *,
    harness_root: Path | None = None,
    project_scope: bool = False,
) -> object:
    """Return *existing* with Apothem's *template* contribution removed.

    The structural inverse of the install-side overlay merge. Recurses through
    mappings: a key whose operator value equals the template value is removed
    (it was purely Apothem's); a key the operator overrode to a different value
    or added beyond the template is kept; nested mappings recurse; ``hooks`` is
    handled by the dedicated handler-aware stripper; list-valued keys drop the
    template-contributed items and keep operator-added ones. Returns
    :data:`_REMOVE_KEY` when a mapping is emptied of all operator content so the
    parent drops the key. Non-mapping *existing* is returned unchanged (the
    caller decides container-level deletion).
    """
    if not isinstance(existing, dict) or not isinstance(template, dict):
        return existing
    result: dict[str, object] = {}
    for key, value in existing.items():
        if key not in template:
            # Operator-added key absent from the Apothem template: always kept.
            result[key] = value
            continue
        template_value = template[key]
        if (
            key == "hooks"
            and isinstance(value, dict)
            and is_handler_map(template_value)
        ):
            stripped_hooks = _remove_apothem_hooks(
                value,
                template_value,
                harness_root=harness_root,
                project_scope=project_scope,
            )
            if stripped_hooks is not _REMOVE_KEY:
                result[key] = stripped_hooks
            continue
        if isinstance(value, dict) and isinstance(template_value, dict):
            reduced = _remove_apothem_values(
                value,
                template_value,
                harness_root=harness_root,
                project_scope=project_scope,
            )
            if reduced is not _REMOVE_KEY:
                result[key] = reduced
            continue
        if isinstance(value, list) and isinstance(template_value, list):
            reduced_list = _remove_apothem_list_items(value, template_value)
            if reduced_list is not _REMOVE_KEY:
                result[key] = reduced_list
            continue
        if value == template_value:
            # Purely Apothem's contribution: drop it.
            continue
        # Operator overrode the value: keep the operator's version.
        result[key] = value
    if not result:
        return _REMOVE_KEY
    return result


def _drop_owned_top_keys(
    operator: dict[str, object], apothem_keys: frozenset[str]
) -> dict[str, object]:
    """Drop the *apothem_keys* top-level keys Apothem fully owns from *operator*.

    Profile-derived materializer keys (hermes ``auxiliary``, qwen ``mcpServers``)
    carry operator-data-shaped values the empty-profile template cannot
    reproduce, so the structured value match never recognizes them. The adapter
    declares the top-level namespaces it fully owns; those are removed wholesale
    here, while every other operator key flows on to the value-level recursion.
    """
    return {key: value for key, value in operator.items() if key not in apothem_keys}


def _strip_apothem_json(
    operator_text: str,
    template_text: str,
    *,
    apothem_keys: frozenset[str] = frozenset(),
    harness_root: Path | None = None,
    retired: tuple[OwnedEntry, ...] = (),
    project_scope: bool = False,
) -> str | None:
    """Return *operator_text* JSON with Apothem's *template_text* keys removed.

    Parses both documents, removes Apothem's recursive contribution (plus any
    *apothem_keys* top-level namespaces Apothem fully owns, and any *retired*
    entry an earlier release wrote, while it still holds that release's value),
    and re-dumps the operator remainder. Returns ``None`` when the remainder is
    an empty object (the file became Apothem-only and the caller should delete
    it). Returns the operator text unchanged when either side is unparseable
    JSON (never destroy content the merge inverse cannot reason about).
    """
    try:
        operator = json.loads(operator_text)
        template = json.loads(template_text)
    except json.JSONDecodeError:
        return operator_text
    if isinstance(operator, dict) and retired:
        operator = strip_owned(operator, retired)
    if isinstance(operator, dict) and apothem_keys:
        operator = _drop_owned_top_keys(operator, apothem_keys)
    reduced = _remove_apothem_values(
        operator, template, harness_root=harness_root, project_scope=project_scope
    )
    if reduced is _REMOVE_KEY:
        return None
    if isinstance(reduced, dict) and not reduced:
        return None
    return json.dumps(reduced, indent=2, ensure_ascii=False) + "\n"


def _strip_apothem_yaml(
    operator_text: str,
    template_text: str,
    *,
    apothem_keys: frozenset[str] = frozenset(),
    harness_root: Path | None = None,
    retired: tuple[OwnedEntry, ...] = (),
    project_scope: bool = False,
) -> str | None:
    """Return *operator_text* YAML with Apothem's *template_text* keys removed.

    The YAML mirror of :func:`_strip_apothem_json`: parse both documents, remove
    Apothem's recursive contribution (plus any *apothem_keys* top-level
    namespaces Apothem fully owns, and any *retired* entry an earlier release
    wrote, while it still holds that release's value), re-dump the operator
    remainder. Returns
    ``None`` when the remainder is empty (delete) and the operator text unchanged
    when either side is unparseable (never destroy what the inverse cannot map).
    PyYAML round-trips values, not comments, so a managed header comment is not
    reproduced — operator value keys are what survive. *retired* entries are
    removed first, as in :func:`_strip_apothem_json`.
    """
    try:
        operator = yaml.safe_load(operator_text)
        template = yaml.safe_load(template_text)
    except yaml.YAMLError:
        return operator_text
    if operator is None:
        # yaml.safe_load maps an empty OR a comment-only document to None.
        # Apothem only ever contributes value keys, never bare comments, so a
        # document that still carries text (operator comments) is pure operator
        # content — preserve it. Delete only when the document is genuinely
        # empty, mirroring _strip_apothem_json's "never destroy content the
        # inverse cannot reason about" contract.
        return None if not operator_text.strip() else operator_text
    if not isinstance(operator, dict):
        return operator_text
    if retired:
        stripped = strip_owned(operator, retired)
        operator = stripped if isinstance(stripped, dict) else operator
    if apothem_keys:
        operator = _drop_owned_top_keys(operator, apothem_keys)
    template_dict = template if isinstance(template, dict) else {}
    reduced = _remove_apothem_values(
        operator, template_dict, harness_root=harness_root, project_scope=project_scope
    )
    if reduced is _REMOVE_KEY:
        return None
    if isinstance(reduced, dict) and not reduced:
        return None
    return yaml.safe_dump(reduced, sort_keys=False, allow_unicode=True)


def _plain_file_remainder(
    existing: str,
    template_text: str,
    *,
    earlier_digests: tuple[str, ...],
    recorded: LedgerTarget | None,
) -> str | None:
    """Return what stays of a plain operator-owned file: ``None`` deletes it.

    Only a file Apothem created is deleted, and only while it is still an
    unedited template: an exact copy of the rendered *template_text*, or a copy
    whose digest (see :func:`apothem.lib.propagation.text_digest`) is one an
    earlier release shipped (*earlier_digests*). Anything else is the
    operator's and stays whole.

    An earlier release's copy needs an install record that does not say the
    operator placed it: with no record (never installed here, already
    uninstalled, or a lost ledger) nothing shows Apothem wrote that copy, so it
    stays. An exact copy of the current template is still deleted without a
    record, as before.
    """
    if recorded is not None and recorded.created is False:
        return existing
    if existing == template_text:
        return None
    if recorded is not None and text_digest(existing) in earlier_digests:
        return None
    return existing


def _surgical_remove_from_target(
    target: Path,
    template_text: str,
    *,
    mode: str,
    install_root: Path,
    harness_name: str,
    allowed_root: Path,
    apothem_keys: frozenset[str] = frozenset(),
    recorded: LedgerTarget | None = None,
    retired: tuple[OwnedEntry, ...] = (),
    earlier_digests: tuple[str, ...] = (),
    project_scope: bool = False,
    unrecorded: tuple[OwnedEntry, ...] = (),
) -> MaterializationResult | None:
    """Surgically remove Apothem's contribution from one operator-owned target.

    The reversal of the install-side operator-owned write. Backs the target up
    under the Apothem backup root first, then:

    - ``sentinel_merge`` anchors: strip the managed block via
      :func:`without_block`; delete when the remainder is whitespace-only,
      else atomic-rewrite the operator prose. A BEGIN marker with no END after
      it is a warning, and the file is left as it is. So is a file whose
      marker pairs no rule can place (see :func:`unclear_block_warning`) while
      an install record lists it, and, record or not, one where rule 3 fired
      (a BEGIN marker outside code whose END marker reads as code, with
      another pair after it).
    - ``.json`` / ``.yaml`` / ``.yml`` targets: remove only Apothem's keys/hooks
      via the recursive structured stripper (operator-added/overridden keys
      survive), plus any *apothem_keys* top-level namespaces Apothem fully owns;
      delete when the remainder is empty, else atomic-rewrite.
    - Any other suffix: delete when Apothem created the file and its content
      still equals the rendered template or a copy an earlier release shipped
      (one of *earlier_digests*); otherwise leave it in place (never destroy
      unrecognized operator content) — the backup already captured it.

    When *recorded* (the target's entry in the current install record) carries
    the entries Apothem owns in a JSON / YAML target, exactly those are removed
    (plus Apothem's hook handlers, by path) instead of every value equal to the
    template: an operator entry that happens to equal one of Apothem's own
    survives. A file Apothem did not create is never deleted.

    *retired* lists entries an earlier release wrote at a location the adapter
    no longer uses. When *recorded* predates ownership recording, they are
    removed while they still hold that release's value, under the same rule an
    update over such an install applies (see :func:`strip_owned`).
    *unrecorded* takes their place when there is no install record at all.

    Returns ``None`` when *target* does not exist (nothing to remove). The
    *template_text* is the rendered Apothem template (path tokens already
    substituted) the install wrote, used to identify Apothem's contribution
    when no ownership is recorded.
    """
    if not target.exists() or not target.is_file():
        return None
    if mode == "sentinel_merge" and (
        refusal := sentinel_refusal(target, recorded=recorded is not None)
    ):
        # Nothing is changed, so a link or a non-UTF-8 byte does not matter.
        return refusal
    if mode == "sentinel_merge" and not _holds_managed_block(target):
        # Nothing of Apothem's is left in the anchor, so there is nothing to
        # remove (and no reason to refuse a path reached through a link).
        return None
    target_error = _validate_target_path(
        target, allowed_root=allowed_root, operation="surgical_uninstall"
    )
    if target_error is not None:
        return target_error
    try:
        existing = target.read_text(encoding="utf-8")
    except OSError:  # pragma: no cover - defensive
        return None
    except UnicodeDecodeError:
        # An error, not a skip: the uninstall then keeps the install record,
        # so the file stays listed for status, rollback and the next attempt.
        return _result(
            "error",
            "surgical_uninstall",
            target,
            f"{target} is not UTF-8 text, so Apothem cannot tell its own "
            "content apart; left in place. Save it as UTF-8 or delete the "
            "Apothem block in it by hand, then run the uninstall again",
        )
    backup = backup_existing(
        target,
        install_root=install_root,
        harness_name=harness_name,
        allowed_root=allowed_root,
    )
    suffix = target.suffix.lower()
    remainder: str | None
    structured = suffix in {".json", ".yaml", ".yml"}
    # The parsers take no byte order mark; the rest of the file gets it back.
    bom, existing = split_bom(existing) if structured else ("", existing)
    if mode == "sentinel_merge":
        stripped = without_block(target, existing)
        remainder = None if not stripped.strip() else stripped
    elif structured and recorded is not None and recorded.owned is not None:
        try:
            remainder = remove_owned_text(
                target,
                existing,
                owned=recorded.owned,
                created=recorded.created,
                harness_root=install_root,
                managed_header=_leading_comment_block(template_text),
                project_scope=project_scope,
            )
        except _LossyRewriteError as refusal:
            return _result(
                "skipped",
                "surgical_uninstall",
                target,
                f"{refusal.reason}; {refusal.fix}",
                backup_path=backup,
            )
    elif suffix == ".json":
        remainder = _strip_apothem_json(
            existing,
            template_text,
            apothem_keys=apothem_keys,
            harness_root=install_root,
            retired=retired if recorded is not None else unrecorded,
            project_scope=project_scope,
        )
    elif suffix in {".yaml", ".yml"}:
        remainder = _strip_apothem_yaml(
            existing,
            template_text,
            apothem_keys=apothem_keys,
            harness_root=install_root,
            retired=retired if recorded is not None else unrecorded,
            project_scope=project_scope,
        )
    else:
        # Unrecognized operator content: only delete an unedited template copy
        # Apothem itself created (an operator's own copy is left alone).
        remainder = _plain_file_remainder(
            existing,
            template_text,
            earlier_digests=earlier_digests,
            recorded=recorded,
        )
    if remainder is None and suffix == ".json" and not _is_plain_json(existing):
        # Only Apothem's keys were left, but the file still carries the
        # operator's comments or other JSON5 syntax: deleting it would lose them.
        result = _result(
            "skipped",
            "surgical_uninstall",
            target,
            "holds only comments besides what Apothem removed; left in place",
            backup_path=backup,
        )
    elif remainder is None:
        result = _guarded_unlink(
            target, allowed_root=allowed_root, operation="surgical_uninstall"
        )
    elif remainder == existing:
        result = _result(
            "unchanged",
            "surgical_uninstall",
            target,
            "no Apothem contribution to remove",
        )
    else:
        result = write_bytes_safely(
            target,
            in_own_newlines(target, bom + remainder),
            install_root=install_root,
            harness_name=harness_name,
            operation="surgical_uninstall",
            allowed_root=allowed_root,
        )
    return replace(
        result,
        backup_path=_path_text(backup) if backup is not None else result.backup_path,
    )


def surgically_remove_materialized_config(
    target: Path,
    template_text: str,
    *,
    install_root: Path,
    harness_name: str,
    allowed_root: Path | None = None,
    apothem_keys: frozenset[str] = frozenset(),
    retired: tuple[OwnedEntry, ...] = (),
    relocated: RelocatedFn | None = None,
) -> MaterializationResult | None:
    """Take Apothem's keys out of a native configuration an adapter renders.

    An adapter's uninstall calls it for a configuration that is no manifest
    entry: Hermes ``config.yaml``, and the JSON of OpenClaw, OpenCode and Qwen
    Code. The user's keys stay, and a file with nothing else left is deleted.
    The file is backed up first.

    Args:
        target: The file.
        template_text: What the adapter renders from an empty profile, by which
            Apothem's part is recognized.
        install_root: The folder the harness is installed in.
        harness_name: The harness the backups are filed under.
        allowed_root: The folder no write may leave; None takes it from *install_root*.
        apothem_keys: Top-level keys that are Apothem's whole, such as Hermes
            ``auxiliary`` or Qwen ``mcpServers``. Their values come from the profile,
            which an empty one cannot reproduce, so they are removed whatever they hold.
        retired: Entries an earlier release wrote at a place the adapter does not use
            now. For an install recorded before owned entries were, they are removed
            while they still hold that release's value.
        relocated: Tells where the harness may have moved the entries that the record
            says Apothem owns. Those are removed too, while they hold the recorded
            value. Without an install record at this root it is asked with no entries,
            as an install over the same file would ask (see :func:`adjust_prior`).

    Returns:
        What was done to the file, or None when there is none.
    """
    recorded = current_target(harness_name, install_root, target)
    # An install that recorded owning nothing here (``owned == ()``) is asked
    # too, as :func:`adjust_prior` asks for it; only a record from before
    # ownership tracking (``owned is None``) is not.
    if relocated is not None and recorded is not None and recorded.owned is not None:
        moved = relocated(recorded.owned, _current_text(target))
        recorded = replace(recorded, owned=(*recorded.owned, *moved))
    unrecorded: tuple[OwnedEntry, ...] = ()
    if relocated is not None and recorded is None:
        unrecorded = relocated((), _current_text(target))
    return _surgical_remove_from_target(
        target,
        template_text,
        mode="write_text",
        install_root=install_root,
        harness_name=harness_name,
        allowed_root=_write_boundary(allowed_root, install_root),
        apothem_keys=apothem_keys,
        recorded=recorded,
        retired=retired,
        unrecorded=unrecorded,
    )


def _is_plain_json(text: str) -> bool:
    """Return True when *text* parses as strict JSON (no comments, no JSON5)."""
    try:
        json.loads(text)
    except ValueError:
        return False
    return True


def _holds_managed_block(target: Path) -> bool:
    """Return True when *target* still carries an Apothem managed block.

    Bytes that are not UTF-8 are read as U+FFFD, so the sentinels are still
    found in a file that has them; an unreadable file counts as holding one,
    so the caller reports it rather than passing over it. So does a BEGIN
    marker without its END, which the caller reports and leaves.
    """
    try:
        text = target.read_bytes().decode("utf-8", errors="replace")
    except OSError:
        return True
    return extract_managed_block(text) is not None


def strip_managed_anchor(
    target: Path, *, install_root: Path, harness_name: str, allowed_root: Path
) -> MaterializationResult | None:
    """Take Apothem's block out of a file it does not write now.

    An update calls it for a managed-block file that an earlier install wrote.
    Only the block goes, the user's text stays, and the file is deleted only
    when nothing else is left. It is backed up first. The result's operation is
    ``retire_anchor``, which the install record leaves out.

    Args:
        target: The file.
        install_root: The folder the harness is installed in.
        harness_name: The harness the backups are filed under.
        allowed_root: The folder no write may leave.

    Returns:
        What was done to the file, or None when there is none.
    """
    result = _surgical_remove_from_target(
        target,
        "",
        mode="sentinel_merge",
        install_root=install_root,
        harness_name=harness_name,
        allowed_root=allowed_root,
    )
    return None if result is None else replace(result, operation="retire_anchor")


def _current_text(target: Path) -> str | None:
    """Return *target*'s text, or ``None`` when it cannot be read as UTF-8."""
    try:
        return target.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def _remove_unlisted_anchors(
    record: LedgerRecord | None,
    handled: set[str],
    *,
    root: Path,
    harness_name: str,
    allowed_root: Path,
) -> list[MaterializationResult]:
    """Strip recorded sentinel anchors no current manifest entry covers.

    These are the bolt-on profile anchors (claude-code ``CLAUDE.md``, the
    single-file adapters' profile rule) and any sentinel entry removed from the
    manifest after install. The managed block self-delimits, so it strips without
    the template. Each path stripped is added to *handled*. With no install
    record, a bolt-on anchor keeps its block, with a warning that names it (see
    :func:`unlisted_block_warnings`).
    """
    if record is None:
        return unlisted_block_warnings(root, skip=handled)
    results: list[MaterializationResult] = []
    for recorded in record.targets:
        if recorded.path in handled or recorded.mode != "sentinel_merge":
            continue
        removal = _surgical_remove_from_target(
            Path(recorded.path),
            "",
            mode="sentinel_merge",
            install_root=root,
            harness_name=harness_name,
            allowed_root=allowed_root,
            recorded=recorded,
        )
        if removal is not None:
            results.append(removal)
        handled.add(recorded.path)
    return results
