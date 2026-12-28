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

from .install_driver_backup import _guarded_unlink, backup_existing, write_bytes_safely
from .install_driver_blockfiles import without_block
from .install_driver_blocks import sentinel_refusal
from .install_driver_digests import file_digest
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

    The inverse of :func:`_merge_hooks` for a single event: walks the user's
    matcher entries, drops every handler :func:`is_apothem_hook` recognizes, and
    drops a matcher entry once its ``hooks`` list is emptied (an empty-hooks
    matcher entry is meaningless — an Apothem matcher's sibling attributes such as
    ``sequential`` go with it). A user-authored handler under any matcher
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
    """Strip Apothem-managed handlers from a user ``hooks`` object.

    Each event the template contributed is filtered through
    :func:`_remove_apothem_hook_handlers`; an event the user added that the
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
    """Drop the items the template contributed from a user list.

    Removes one occurrence per template item (user-added entries and
    user duplicates beyond the template's count survive). Returns
    :data:`_REMOVE_KEY` only when the user list is left empty *and* the
    template list was non-empty — a user who kept an Apothem list key but
    emptied it of user content carried only Apothem items, so the key goes.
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
    mappings: a key whose user value equals the template value is removed
    (it was purely Apothem's); a key the user overrode to a different value
    or added beyond the template is kept; nested mappings recurse; ``hooks`` is
    handled by the dedicated handler-aware stripper; list-valued keys drop the
    template-contributed items and keep user-added ones. Returns
    :data:`_REMOVE_KEY` when a mapping is emptied of all user content so the
    parent drops the key. Non-mapping *existing* is returned unchanged (the
    caller decides container-level deletion).
    """
    if not isinstance(existing, dict) or not isinstance(template, dict):
        return existing
    result: dict[str, object] = {}
    for key, value in existing.items():
        if key not in template:
            # User-added key absent from the Apothem template: always kept.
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
        # User overrode the value: keep the user's version.
        result[key] = value
    if not result:
        return _REMOVE_KEY
    return result


def _strip_apothem_json(
    operator_text: str,
    template_text: str,
    *,
    harness_root: Path | None = None,
    moved: tuple[OwnedEntry, ...] = (),
    project_scope: bool = False,
) -> str | None:
    """Return *operator_text* JSON with Apothem's *template_text* keys removed.

    Parses both documents, removes the entries of Apothem's that were *moved*
    elsewhere, while each still holds its value, then Apothem's recursive
    contribution, and re-dumps the user remainder. Returns ``None`` when the
    remainder is an empty object (the file became Apothem-only and the caller
    should delete it). Returns the user text unchanged when either side is
    unparseable JSON (never destroy content the merge inverse cannot reason
    about).
    """
    try:
        operator = json.loads(operator_text)
        template = json.loads(template_text)
    except json.JSONDecodeError:
        return operator_text
    if isinstance(operator, dict) and moved:
        operator = strip_owned(operator, moved)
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
    harness_root: Path | None = None,
    moved: tuple[OwnedEntry, ...] = (),
    project_scope: bool = False,
) -> str | None:
    """Return *operator_text* YAML with Apothem's *template_text* keys removed.

    The YAML mirror of :func:`_strip_apothem_json`: parse both documents,
    remove the *moved* entries, then Apothem's recursive contribution, re-dump
    the user remainder. Returns ``None`` when the remainder is empty (delete)
    and the user text unchanged when either side is unparseable (never destroy
    what the inverse cannot map). PyYAML round-trips values, not comments, so a
    managed header comment is not reproduced — user value keys are what
    survive.
    """
    try:
        operator = yaml.safe_load(operator_text)
        template = yaml.safe_load(template_text)
    except yaml.YAMLError:
        return operator_text
    if operator is None:
        # yaml.safe_load maps an empty OR a comment-only document to None.
        # Apothem only ever contributes value keys, never bare comments, so a
        # document that still carries text (user comments) is pure user
        # content — preserve it. Delete only when the document is
        # empty, mirroring _strip_apothem_json's "never destroy content the
        # inverse cannot reason about" contract.
        return None if not operator_text.strip() else operator_text
    if not isinstance(operator, dict):
        return operator_text
    if moved:
        stripped = strip_owned(operator, moved)
        operator = stripped if isinstance(stripped, dict) else operator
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
    target: Path, existing: str, template_text: str, *, recorded: LedgerTarget | None
) -> str | None:
    """Return what stays of a plain operator-owned file: ``None`` deletes it.

    Only a file Apothem created is deleted, and only while nobody edited it: it
    is an exact copy of the rendered *template_text*, or it still has the
    checksum the install recorded for it. Anything else is the user's and stays
    whole. An exact copy of the template is deleted without a record too.
    """
    if recorded is not None and recorded.created is False:
        return existing
    if existing == template_text:
        return None
    if recorded is not None and recorded.digest is not None:
        return None if file_digest(target) == recorded.digest else existing
    return existing


def _surgical_remove_from_target(
    target: Path,
    template_text: str,
    *,
    mode: str,
    install_root: Path,
    harness_name: str,
    allowed_root: Path,
    recorded: LedgerTarget | None = None,
    project_scope: bool = False,
    unrecorded: tuple[OwnedEntry, ...] = (),
) -> MaterializationResult | None:
    """Surgically remove Apothem's contribution from one operator-owned target.

    The reversal of the install-side operator-owned write. Backs the target up
    under the Apothem backup root first, then:

    - ``sentinel_merge`` anchors: strip the managed block via
      :func:`without_block`; delete when the remainder is whitespace-only,
      else atomic-rewrite the user prose. A BEGIN marker with no END after
      it is a warning, and the file is left as it is. So is a file whose
      marker pairs no rule can place (see :func:`unclear_block_warning`) while
      an install record lists it, and, record or not, one where rule 3 fired
      (a BEGIN marker outside code whose END marker reads as code, with
      another pair after it).
    - ``.json`` / ``.yaml`` / ``.yml`` targets: remove only Apothem's keys/hooks
      via the recursive structured stripper (user-added/overridden keys
      survive); delete when the remainder is empty, else atomic-rewrite.
    - Any other suffix: delete when Apothem created the file and nobody edited
      it (see :func:`_plain_file_remainder`); otherwise leave it in place (never
      destroy unrecognized user content) — the backup already captured it.

    When *recorded* (the target's entry in the current install record) carries
    the entries Apothem owns in a JSON / YAML target, exactly those are removed
    (plus Apothem's hook handlers, by path) instead of every value equal to the
    template: a user entry that happens to equal one of Apothem's own
    survives. A file Apothem did not create is never deleted.

    *unrecorded* lists, when there is no install record, the entries of
    Apothem's that were moved elsewhere in the file. They are removed while they
    still hold Apothem's value (see :func:`strip_owned`).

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
            harness_root=install_root,
            moved=unrecorded,
            project_scope=project_scope,
        )
    elif suffix in {".yaml", ".yml"}:
        remainder = _strip_apothem_yaml(
            existing,
            template_text,
            harness_root=install_root,
            moved=unrecorded,
            project_scope=project_scope,
        )
    else:
        # Unrecognized user content: only delete an unedited template copy
        # Apothem itself created (a user's own copy is left alone).
        remainder = _plain_file_remainder(
            target, existing, template_text, recorded=recorded
        )
    if remainder is None and suffix == ".json" and not _is_plain_json(existing):
        # Only Apothem's keys were left, but the file still carries the
        # user's comments or other JSON5 syntax: deleting it would lose them.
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
        relocated: Tells where the harness may have moved the entries that the record
            says Apothem owns. Those are removed too, while they hold the recorded
            value. Without an install record at this root it is asked with no entries,
            as an install over the same file would ask (see :func:`adjust_prior`).

    Returns:
        What was done to the file, or None when there is none.
    """
    recorded = current_target(harness_name, install_root, target)
    # An install that recorded owning nothing here (``owned == ()``) is asked
    # too, as :func:`adjust_prior` asks for it.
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
        recorded=recorded,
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
