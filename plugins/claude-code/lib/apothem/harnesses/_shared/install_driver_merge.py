"""Managed-block + JSON/YAML key-merge and the operator-owned write path."""

from __future__ import annotations

import contextlib
import difflib
import json
import re
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Final

from apothem.lib.harness_materializer import APOTHEM_BLOCK_END
from apothem.lib.install_ledger import OwnedEntry
from apothem.lib.propagation import InstallEntry, resolve_target
from apothem.lib.user_instructions import covered

from .install_driver_backup import write_bytes_safely
from .install_driver_evidence import block_prior, entry_prior
from .install_driver_jsonmerge import (
    _LossyRewriteError,
    _merge_json_settings,
    _merged_bytes,
    _overlay_json_settings,
    _read_existing,
    _refused_result,
    in_own_newlines,
)
from .install_driver_layout import (
    announces_in_profile_document,
    with_support_announcement,
)
from .install_driver_ownership import (
    MergeOutcome,
    RelocatedFn,
    _merge_native_content,
    adjust_prior,
    fold_block,
    prior_ownership,
)
from .install_driver_pathsafety import (
    _allowed_write_root,
    _root_for,
    _validate_target_path,
    _write_boundary,
)
from .install_driver_preview import prospective_result
from .install_driver_prior import _LegacyOwnership
from .install_driver_tokens import content_token_values as content_token_values
from .install_driver_tokens import content_tokens as content_tokens
from .install_driver_tokens import render_content_tokens as render_content_tokens
from .install_driver_types import (
    AuthorizationRequest,
    AuthorizeFn,
    MaterializationOutcome,
    MaterializationResult,
    _path_text,
    _result,
    _with_detail,
    resolve_source,
)


def apply_managed_block_anchor(
    target: Path,
    body: str,
    *,
    install_root: Path,
    harness_name: str,
    allowed_root: Path | None = None,
    dry_run: bool = False,
) -> MaterializationResult:
    """Write a managed block into an instruction file of the user's.

    The block is merged into the file by :func:`fold_block`, which keeps the
    text outside the markers as it is, and the file is backed up before it is
    replaced. Every adapter with such a file uses this to write the block it
    renders from the profile. The file keeps its own line endings, and one whose
    block is already current keeps its own bytes (see :func:`_merged_bytes`). A
    file that is not UTF-8 text is refused with ``config.unparseable``, and one
    reached through a link with the write guard's error; both stay as they are.

    Args:
        target: The file, which may not exist yet.
        body: The block's text, without the markers.
        install_root: The folder the install writes into.
        harness_name: The harness the backups are filed under.
        allowed_root: The folder no write may leave; None takes it from *install_root*.
        dry_run: True for a preview, which returns the result a write would have.

    Returns:
        The write's result, or an error when the file is refused.
    """
    refused = _validate_target_path(
        target,
        allowed_root=_write_boundary(allowed_root, install_root),
        operation="sentinel_merge",
        mutating=False,
    )
    if refused is not None:
        return refused
    try:
        before = _read_existing(target)
    except _LossyRewriteError as refusal:
        return _refused_result("sentinel_merge", target, refusal, {})
    merged = fold_block(before, body, block_prior(harness_name, install_root, target))
    if dry_run:
        return prospective_result(
            target, before=before, after=merged, operation="sentinel_merge"
        )
    return write_bytes_safely(
        target,
        _merged_bytes(target, before, merged),
        install_root=install_root,
        harness_name=harness_name,
        operation="sentinel_merge",
        allowed_root=allowed_root,
    )


#: Where the single-file-config adapters project the profile's managed block,
#: relative to the harness root.
PROFILE_DOCUMENT_RELATIVE: Final[str] = "apothem/rules/00-apothem-profile.md"


def profile_document_body(
    harness_root: Path, *, harness_id: str, harness_name: str, profile: dict[str, Any]
) -> str:
    """Return the managed block of the profile document.

    It is the block projected from the profile, plus the support announcement
    when the harness has no instruction file of its own.

    Args:
        harness_root: The harness folder.
        harness_id: The harness's public id.
        harness_name: The adapter's folder name.
        profile: The shared profile.

    Returns:
        The block's text, without the markers.
    """
    from apothem.lib.profile import coerce_profile
    from apothem.lib.profile_projection import project

    for_harness = coerce_profile(profile).for_harness(harness_id)
    body = project(for_harness, harness_id, harness_root).managed_block_body
    if announces_in_profile_document(harness_name):
        body = with_support_announcement(body, harness_name, harness_root)
    return body


def project_profile_document(
    harness_root: Path,
    *,
    harness_id: str,
    harness_name: str,
    profile: dict[str, Any],
    relative_path: str = PROFILE_DOCUMENT_RELATIVE,
    dry_run: bool = False,
) -> MaterializationResult:
    """Write the profile's projected managed block to a config adapter's anchor.

    The single-file-config adapters render a native config whose schema accepts
    only documented keys (skills pointers, MCP), so the profile's identity /
    preferences / rules / opted-in behaviors reach the harness through this
    dedicated Apothem profile document under the adapter's Apothem rules
    directory. Written through the gated managed-block anchor path, so it is
    operator-preserving and idempotent. A harness with no instruction anchor of
    its own (no ``sentinel_merge`` entry) also gets its support announcement
    here: this document is the instruction file such an install writes.
    """
    return apply_managed_block_anchor(
        harness_root / relative_path,
        profile_document_body(
            harness_root,
            harness_id=harness_id,
            harness_name=harness_name,
            profile=profile,
        ),
        install_root=harness_root,
        harness_name=harness_name,
        allowed_root=harness_root.parent,
        dry_run=dry_run,
    )


def _merged_json_text(
    target: Path, content: str, *, prefer_existing: bool = True
) -> str:
    """Return JSON text merged with an existing JSON target when possible."""
    incoming = json.loads(content)
    try:
        existing = json.loads(target.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):  # not JSON, or not UTF-8 text
        return json.dumps(incoming, indent=2, ensure_ascii=False) + "\n"
    merger = _merge_json_settings if prefer_existing else _overlay_json_settings
    merged = merger(existing, incoming)
    return json.dumps(merged, indent=2, ensure_ascii=False) + "\n"


def write_text_safely(
    target: Path,
    content: str,
    *,
    install_root: Path,
    harness_name: str,
    prefer_existing_json_values: bool = True,
    allowed_root: Path | None = None,
) -> MaterializationResult:
    """Write text with backup-before-replace and JSON-preserving merge.

    Args:
        target: The file to write.
        content: Its new text; a JSON target that exists is merged into.
        install_root: The folder being installed into.
        harness_name: The harness the backup is filed under.
        prefer_existing_json_values: Whether the file's own JSON values win over those
            in *content*.
        allowed_root: The folder writes must stay in, *install_root* by default.

    Returns:
        The write's result, or the error alone when the target is refused.
    """
    target_error = _validate_target_path(
        target,
        allowed_root=_write_boundary(allowed_root, install_root),
        operation="write_text",
    )
    if target_error is not None:
        return target_error
    output = content.encode("utf-8")
    if target.suffix.lower() == ".json" and target.exists():
        with contextlib.suppress(json.JSONDecodeError):
            merged = _merged_json_text(
                target,
                content,
                prefer_existing=prefer_existing_json_values,
            )
            output = in_own_newlines(target, merged)
    return write_bytes_safely(
        target,
        output,
        install_root=install_root,
        harness_name=harness_name,
        operation="write_text",
        allowed_root=allowed_root,
    )


def apply_operator_owned_content(
    target: Path,
    content: str,
    *,
    install_root: Path,
    harness_name: str,
    ownership_class: str = "operator-owned",
    allowed_root: Path | None = None,
    authorize: AuthorizeFn | None = None,
    retired: tuple[OwnedEntry, ...] = (),
    relocated: RelocatedFn | None = None,
    dry_run: bool = False,
) -> MaterializationResult:
    """Write rendered content into a native configuration of the user's.

    It does what :func:`_apply_operator_owned_file` does from a source file, for
    an adapter that renders its configuration from the profile. The content is
    merged by the file's format (JSON or YAML) so that the user's keys stay, and
    the result carries the change as a unified diff. The file is backed up
    before it is replaced, and nothing is written when nothing changes.

    Args:
        target: The file.
        content: The rendered content.
        install_root: The folder the install writes into.
        harness_name: The harness the backups are filed under.
        ownership_class: Whose file it is, for the result.
        allowed_root: The folder no write may leave; None takes it from *install_root*.
        authorize: Asked before a change that replaces something of the user's; False
            leaves the file as it is.
        retired: Entries an earlier release wrote at a place the adapter does not use
            now. When the file's install record says nothing about entries, they are
            removed while they still hold that release's value.
        relocated: Tells where the harness may have moved the entries Apothem owns (see
            :func:`adjust_prior`).
        dry_run: True for a preview, which returns the result or the refusal a write
            would have.

    Returns:
        The write's result, with its diff and the entries Apothem owns in the file;
        ``skipped`` when *authorize* declined.
    """
    write_allowed = _write_boundary(allowed_root, install_root)
    target_error = _validate_target_path(
        target, allowed_root=write_allowed, operation="write_text", mutating=not dry_run
    )
    if target_error is not None:
        return target_error
    detail: dict[str, str] = {"ownership_class": ownership_class}
    try:
        existing_text = _read_existing(target)
        merge = _merge_native_content(
            target,
            content,
            before=existing_text,
            harness_root=install_root,
            prior=adjust_prior(
                prior_ownership(harness_name, install_root, target),
                retired=retired,
                relocated=relocated,
                current=existing_text,
            ),
        )
    except _LossyRewriteError as refusal:
        return _refused_result("write_text", target, refusal, detail)
    merged = merge.text
    existed = existing_text is not None
    before = existing_text or ""
    diff = _unified_diff(before, merged, target)
    if diff:
        detail["diff"] = diff
    if existed and before != merged:
        detail["destructive_gate"] = "required"
    if dry_run:
        return prospective_result(
            target,
            before=existing_text,
            after=merged,
            operation="write_text",
            detail=detail,
        )
    if (
        existed
        and before != merged
        and authorize is not None
        and not authorize(
            AuthorizationRequest(
                harness=harness_name,
                path=_path_text(target),
                operation="write_text",
                ownership_class=ownership_class,
                diff=diff,
            )
        )
    ):
        return _with_detail(
            _result(
                "skipped",
                "write_text",
                target,
                "operator declined the native-config change",
            ),
            detail,
        )
    result = write_bytes_safely(
        target,
        _merged_bytes(target, existing_text, merged),
        install_root=install_root,
        harness_name=harness_name,
        operation="write_text",
        allowed_root=allowed_root,
    )
    return replace(_with_detail(result, detail), owned=merge.owned)


def _unified_diff(before: str, after: str, target: Path) -> str:
    """Return a unified diff from *before* to *after* for *target*.

    It is printed and goes into the JSON output, so the user's standing
    instructions are left out of it (:func:`~apothem.lib.user_instructions.covered`).
    """
    return "".join(
        difflib.unified_diff(
            covered(before, APOTHEM_BLOCK_END).splitlines(keepends=True),
            covered(after, APOTHEM_BLOCK_END).splitlines(keepends=True),
            fromfile=f"a/{target.name}",
            tofile=f"b/{target.name}",
        )
    )


_LEADING_HTML_COMMENTS = re.compile(r"\A(?:\s*<!--.*?-->)*\s*", re.S)


def _fold_profile_body(
    entry: InstallEntry, content: str, profile_body: str | None
) -> str:
    """Fold the projected *profile_body* into a ``sentinel_merge`` template.

    The default ``profile_position: last`` appends the profile after the
    template governance. ``first`` puts it ahead of the governance, after the
    template's leading HTML comments, for a harness that may
    not process a long instruction file in full. Any other entry, or no
    profile, returns *content* unchanged.
    """
    if entry.mode != "sentinel_merge" or not profile_body:
        return content
    if entry.profile_position != "first":
        return f"{content.rstrip()}\n\n{profile_body}"
    split = _LEADING_HTML_COMMENTS.match(content)
    head = split.group(0).strip() if split else ""
    rest = content[split.end() :] if split else content
    lead = f"{head}\n\n" if head else ""
    return f"{lead}{profile_body}\n\n{rest.strip()}"


def _anchor_content(
    entry: InstallEntry,
    content: str,
    profile_body: str | None,
    *,
    harness_name: str,
    root: Path,
) -> str:
    """Return a ``sentinel_merge`` template with its generated sections.

    The harness's support announcement follows the template governance (see
    :func:`with_support_announcement`), then the projected *profile_body* is
    folded in per :func:`_fold_profile_body`. Other entries are returned
    unchanged.
    """
    if entry.mode != "sentinel_merge":
        return content
    content = with_support_announcement(content, harness_name, root)
    return _fold_profile_body(entry, content, profile_body)


def _operator_owned_merge_text(
    entry: InstallEntry,
    target: Path,
    content: str,
    *,
    before: str | None,
    hook_root: Path | None = None,
    prior: tuple[OwnedEntry, ...] | _LegacyOwnership = (),
    project_scope: bool = False,
) -> MergeOutcome:
    """Return the prospective merged text (and ownership) for a target.

    *before* is the target's current text (``None`` when it does not exist).
    ``sentinel_merge`` entries fold *content* into the operator anchor as a
    sentinel-delimited managed block, preserving operator prose outside the
    block. ``write_text`` entries on an existing JSON target run the JSON
    merge with the incoming template authoritative: template-carried keys
    update in place so fixes ship to existing installs, while operator-added
    keys absent from the template are preserved, and the operator's bytes are
    kept when no value changes. An existing ``write_text`` target in a format
    Apothem cannot merge into is left exactly as it is (create-if-missing). The backup-before-replace and
    destructive-authorization gate still guard the write. A non-existent
    target merges to *content* verbatim.

    Raises:
        _LossyRewriteError: When an existing JSON target cannot be rewritten
            losslessly (see :func:`_merge_native_content`).
    """
    if entry.mode == "sentinel_merge":
        return MergeOutcome(fold_block(before, content, prior), None)
    if target.suffix.lower() != ".json":
        # A format Apothem cannot merge into (the GLM provider TOML): write the
        # template only when the file is absent; the operator owns it after.
        return MergeOutcome(content if before is None else before, None)
    return _merge_native_content(
        target,
        content,
        before=before,
        harness_root=hook_root,
        prior=prior,
        project_scope=project_scope,
    )


@dataclass(frozen=True)
class _OperatorOwnedPreview:
    """What writing one entry into a file of the user's would do.

    Attributes:
        target: The file.
        outcome: The outcome the write would report.
        diff: The change as a unified diff.
        gate_required: Whether the change replaces something of the user's, so that they
            are asked first.
        refusal: Why the write would refuse the file, or None.
    """

    target: Path
    outcome: MaterializationOutcome
    diff: str
    gate_required: bool
    refusal: _LossyRewriteError | None = None


def _operator_owned_preview(
    entry: InstallEntry,
    *,
    harness_root: Path | None,
    project_root: Path | None,
    profile_body: str | None = None,
    harness_name: str = "manual",
) -> _OperatorOwnedPreview | None:
    """Return the prospective outcome, unified diff and gate flag for an entry.

    Reads the source and the current target without writing, then computes the
    prospective merge exactly as :func:`_apply_operator_owned_file` would — the
    projected *profile_body* is folded into a ``sentinel_merge`` anchor so the
    preview reflects the same managed block the real write lands — and
    classifies the no-write outcome against the current on-disk bytes:

    - ``created`` when the target does not yet exist,
    - ``unchanged`` when the prospective merge reproduces the current bytes,
    - ``updated`` when the prospective merge changes existing bytes.

    The unified diff and the destructive-gate flag (``True`` only for an
    ``updated`` outcome, i.e. an overwrite of differing operator content)
    accompany the outcome so a dry-run preview can render the same diff the
    gated write would show. A target the real write would refuse (see
    :func:`_merge_native_content`) previews as ``error`` and carries the refusal.
    ``None`` when the source file is absent (nothing to preview — the plan
    validator already errors on a missing source, so this is a defensive
    fallback).
    """
    src = resolve_source(entry.source)
    if not src.is_file():
        return None
    target = resolve_target(
        entry.target, harness_root=harness_root, project_root=project_root
    )
    content = render_content_tokens(
        src.read_text(encoding="utf-8"),
        harness_root=harness_root,
        project_root=project_root,
    )
    content = _anchor_content(
        entry,
        content,
        profile_body,
        harness_name=harness_name,
        root=_root_for(harness_root, project_root),
    )
    try:
        existing_text = _read_existing(target)
        after = _operator_owned_merge_text(
            entry,
            target,
            content,
            before=existing_text,
            hook_root=harness_root or project_root,
            prior=entry_prior(
                entry.mode, harness_name, _root_for(harness_root, project_root), target
            ),
            project_scope=harness_root is None,
        ).text
    except _LossyRewriteError as refusal:
        return _OperatorOwnedPreview(target, "error", "", False, refusal)
    existed = existing_text is not None
    before = existing_text or ""
    diff = _unified_diff(before, after, target)
    gate_required = existed and before != after
    outcome: MaterializationOutcome = (
        "created" if not existed else ("updated" if gate_required else "unchanged")
    )
    return _OperatorOwnedPreview(target, outcome, diff, gate_required)


def _apply_operator_owned_file(
    entry: InstallEntry,
    *,
    target: Path,
    src: Path,
    root: Path,
    harness_name: str,
    allowed_root: Path,
    authorize: AuthorizeFn | None,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    profile_body: str | None = None,
) -> list[MaterializationResult]:
    """Merge-write an operator-owned file with backup, diff, and gate.

    The Apothem-managed content (a sentinel block for Markdown anchors, the
    key-merged object for JSON config) is folded into the operator's file so
    operator content is preserved. Path tokens inside the template body are
    rendered first per ``render_content_tokens``. For ``sentinel_merge`` anchors,
    *profile_body* (the projected shared-profile managed block) is folded into
    the template governance, after it or before it per the entry's
    ``profile_position``, so the anchor's managed block carries both. A
    unified diff is recorded on the result. When the change is a non-additive
    overwrite of an existing file and an *authorize* gate is supplied, the gate
    is consulted per target; declining skips the write and leaves the operator
    file untouched.
    """
    content = render_content_tokens(
        src.read_text(encoding="utf-8"),
        harness_root=harness_root,
        project_root=project_root,
    )
    content = _anchor_content(
        entry, content, profile_body, harness_name=harness_name, root=root
    )
    detail: dict[str, str] = {"ownership_class": entry.ownership_class}
    try:
        existing_text = _read_existing(target)
        merge = _operator_owned_merge_text(
            entry,
            target,
            content,
            before=existing_text,
            hook_root=harness_root or project_root,
            prior=entry_prior(entry.mode, harness_name, root, target),
            project_scope=harness_root is None,
        )
    except _LossyRewriteError as refusal:
        return [_refused_result(entry.mode, target, refusal, detail, source=src)]
    merged = merge.text
    existed = existing_text is not None
    before = existing_text or ""
    diff = _unified_diff(before, merged, target)
    if diff:
        detail["diff"] = diff
    if existed and before != merged:
        detail["destructive_gate"] = "required"
        if authorize is not None and not authorize(
            AuthorizationRequest(
                harness=harness_name,
                path=_path_text(target),
                operation=entry.mode,
                ownership_class=entry.ownership_class,
                diff=diff,
            )
        ):
            return [
                _with_detail(
                    _result(
                        "skipped",
                        entry.mode,
                        target,
                        "operator declined the managed-block change",
                        source=src,
                    ),
                    detail,
                )
            ]
    result = write_bytes_safely(
        target,
        _merged_bytes(target, existing_text, merged),
        install_root=root,
        harness_name=harness_name,
        operation=entry.mode,
        source=src,
        allowed_root=allowed_root,
    )
    return [replace(_with_detail(result, detail), owned=merge.owned)]


def apply_sentinel_merge(
    entry: InstallEntry,
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    harness_name: str = "manual",
    authorize: AuthorizeFn | None = None,
    profile_body: str | None = None,
) -> list[MaterializationResult]:
    """Write one managed block from its template.

    When *profile_body* is supplied (the projected shared profile), it is folded
    into the anchor's managed block alongside the template governance.

    Args:
        entry: The manifest entry to apply.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.
        harness_name: The harness the backups are filed under.
        authorize: Asked before the block changes in a file that exists; False leaves
            the file as it is.
        profile_body: The block projected from the shared profile, which goes into the
            managed block next to the template's text.

    Returns:
        One result; ``skipped`` when the template does not exist or *authorize*
        declined.
    """
    target = resolve_target(
        entry.target, harness_root=harness_root, project_root=project_root
    )
    src = resolve_source(entry.source)
    if not src.is_file():
        return [
            _result(
                "skipped",
                "sentinel_merge",
                target,
                "source file does not exist",
                source=src,
            )
        ]
    return _apply_operator_owned_file(
        entry,
        target=target,
        src=src,
        root=_root_for(harness_root, project_root),
        harness_name=harness_name,
        allowed_root=_allowed_write_root(harness_root, project_root),
        authorize=authorize,
        harness_root=harness_root,
        project_root=project_root,
        profile_body=profile_body,
    )
