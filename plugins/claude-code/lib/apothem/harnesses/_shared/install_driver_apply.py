"""Per-mode install-entry appliers (write_text, replace_tree, merge_tree, agents, commands)."""

from __future__ import annotations

import contextlib
from collections.abc import Callable
from pathlib import Path

from apothem.lib.propagation import (
    InstallEntry,
    resolve_target,
)

from .install_driver_backup import _replace_path, write_bytes_safely
from .install_driver_converters import (
    _antigravity_rule_text,
    _claude_rule_text,
    _gemini_command_text,
    _native_markdown_command_text,
    _opencode_rule_text,
)
from .install_driver_folders import prepare_target_directory
from .install_driver_merge import (
    _apply_operator_owned_file,
    render_content_tokens,
    write_text_safely,
)
from .install_driver_pathsafety import (
    _allowed_write_root,
    _root_for,
)
from .install_driver_shared import emission_name, entry_write_root
from .install_driver_skill_emission import (
    _command_skill_files,
)
from .install_driver_skillguard import SkillGuard
from .install_driver_treeops import (
    _directory_contents_equal,
    _generated_directory_matches,
    _native_skill_dir_files,
    _skill_children,
    _write_generated_directory,
    copy_around_kept,
    replace_tree,
)
from .install_driver_types import (
    AuthorizeFn,
    IgnoreFn,
    MaterializationResult,
    _is_excluded_path,
    _result,
    resolve_source,
)


def apply_write_text(
    entry: InstallEntry,
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    harness_name: str = "manual",
    authorize: AuthorizeFn | None = None,
) -> list[MaterializationResult]:
    """Write one file from its template.

    A file of the user's, such as ``settings.json`` or ``hooks.json``, is merged
    so that their keys stay, and a change to one of them is shown and asked
    about. A file of Apothem's, such as plugin metadata, is written as it is.

    Args:
        entry: The manifest entry to apply.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.
        harness_name: The harness the backups are filed under.
        authorize: Asked before a change that replaces something of the user's; None
            replaces it, with a backup.

    Returns:
        The result of the merge or the write; one ``skipped`` result when the source
        file does not exist.
    """
    target = resolve_target(
        entry.target, harness_root=harness_root, project_root=project_root
    )
    src = resolve_source(entry.source)
    if not src.is_file():
        return [
            _result(
                "skipped",
                "write_text",
                target,
                "source file does not exist",
                source=src,
            )
        ]
    root = _root_for(harness_root, project_root)
    allowed_root = _allowed_write_root(harness_root, project_root)
    if entry.ownership_class == "operator-owned":
        return _apply_operator_owned_file(
            entry,
            target=target,
            src=src,
            root=root,
            harness_name=harness_name,
            allowed_root=allowed_root,
            authorize=authorize,
            harness_root=harness_root,
            project_root=project_root,
        )
    return [
        write_text_safely(
            target,
            render_content_tokens(
                src.read_text(encoding="utf-8"),
                harness_root=harness_root,
                project_root=project_root,
            ),
            install_root=root,
            harness_name=harness_name,
            allowed_root=allowed_root,
        )
    ]


def apply_replace_tree(
    entry: InstallEntry,
    ignore: IgnoreFn,
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    harness_name: str = "manual",
) -> list[MaterializationResult]:
    """Replace a folder with its source.

    Args:
        entry: The manifest entry to apply.
        ignore: Which files to leave out.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.
        harness_name: The harness the backups are filed under.

    Returns:
        One result, for the whole tree.
    """
    src = resolve_source(entry.source)
    dst = resolve_target(
        entry.target, harness_root=harness_root, project_root=project_root
    )
    return [
        replace_tree(
            src,
            dst,
            ignore,
            install_root=_root_for(harness_root, project_root),
            harness_name=harness_name,
            allowed_root=_allowed_write_root(harness_root, project_root),
        )
    ]


def apply_merge_tree_entries(
    entry: InstallEntry,
    ignore: IgnoreFn,
    exclude: list[str],
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    harness_name: str = "manual",
) -> list[MaterializationResult]:
    """Merge a source directory by replacing only its direct child entries.

    A user-level target is written as it is in the source: content tokens are
    not rendered, so the bytes cannot depend on which harness writes them.

    Args:
        entry: The manifest entry to apply.
        ignore: Which files inside a child folder to leave out.
        exclude: Names of direct children to leave out.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.
        harness_name: The harness the backups are filed under.

    Returns:
        One result per child entry; one ``skipped`` result when the source folder does
        not exist, or the error alone when the target is refused.
    """
    src = resolve_source(entry.source)
    dst = resolve_target(
        entry.target, harness_root=harness_root, project_root=project_root
    )
    if not src.is_dir():
        return [
            _result(
                "skipped",
                "merge_tree_entries",
                dst,
                "source directory does not exist",
                source=src,
            )
        ]
    allowed_root = entry_write_root(entry, harness_root, project_root)
    target_error = prepare_target_directory(
        dst, allowed_root=allowed_root, operation="merge_tree_entries"
    )
    if target_error is not None:
        return [target_error]
    root = _root_for(harness_root, project_root)
    results: list[MaterializationResult] = []
    for source_path in sorted(src.iterdir()):
        if _is_excluded_path(source_path, exclude):
            continue
        # The copytree ignore callback only runs for nested directory copies.
        if source_path.name in ignore(str(src), [source_path.name]):
            continue
        target = dst / source_path.name
        if source_path.is_dir():
            if _directory_contents_equal(source_path, target, ignore):
                results.append(
                    _result(
                        "unchanged",
                        "merge_tree_entries",
                        target,
                        "directory already matches",
                        source=source_path,
                    )
                )
                continue
            removed = _replace_path(
                target,
                install_root=root,
                harness_name=harness_name,
                allowed_root=allowed_root,
            )
            if removed is not None and removed.outcome == "error":
                results.append(removed)
                continue
            left = copy_around_kept(source_path, target, removed, ignore)
            results.append(
                _result(
                    "updated" if removed else "created",
                    "merge_tree_entries",
                    target,
                    "copied directory entry" + left,
                    detail=dict(removed.detail) if removed else None,
                    source=source_path,
                    backup_path=(
                        Path(removed.backup_path)
                        if removed and removed.backup_path
                        else None
                    ),
                )
            )
        elif source_path.is_file():
            data = source_path.read_bytes()
            if b"${" in data and not entry.user_level:
                # Render install-time path tokens in text entries (e.g. the
                # statusline command pointing at its installed render script).
                with contextlib.suppress(UnicodeDecodeError):
                    data = render_content_tokens(
                        data.decode("utf-8"),
                        harness_root=harness_root,
                        project_root=project_root,
                    ).encode("utf-8")
            results.append(
                write_bytes_safely(
                    target,
                    data,
                    install_root=root,
                    harness_name=harness_name,
                    operation="merge_tree_entries",
                    source=source_path,
                    allowed_root=allowed_root,
                )
            )
    return results


def apply_command_skills(
    entry: InstallEntry,
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    harness_name: str = "manual",
    skip: frozenset[str] = frozenset(),
) -> list[MaterializationResult]:
    """Install each Markdown command as a skill folder.

    Args:
        entry: The manifest entry to apply.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.
        harness_name: The harness the backups are filed under.
        skip: Commands to leave out. Either a skill of the same name goes to the same
            folder and wins (:func:`skills_sharing_command_target`), or the harness uses
            the name itself (:func:`names_left_out`).

    Returns:
        One result per path handled; one ``skipped`` result when the source folder does
        not exist, or the error alone when the target is refused.
    """
    src = resolve_source(entry.source)
    dst = resolve_target(
        entry.target, harness_root=harness_root, project_root=project_root
    )
    if not src.is_dir():
        return [
            _result(
                "skipped",
                "command_skills",
                dst,
                "source directory does not exist",
                source=src,
            )
        ]
    allowed_root = entry_write_root(entry, harness_root, project_root)
    target_error = prepare_target_directory(
        dst, allowed_root=allowed_root, operation="command_skills"
    )
    if target_error is not None:
        return [target_error]
    root = _root_for(harness_root, project_root)
    skill_guard = SkillGuard.for_entry(entry)
    guard = skill_guard.check if skill_guard is not None else None
    results: list[MaterializationResult] = []
    for source_path in sorted(src.glob("*.md")):
        if source_path.name in _COHORT_DOC_FILES or source_path.stem in skip:
            continue
        skill_dir = dst / source_path.stem
        files = _command_skill_files(
            source_path,
            harness_name=emission_name(entry, harness_name),
            install_root=root,
        )
        conflict = (
            guard(skill_dir, _generated_directory_matches(skill_dir, files))
            if guard is not None
            else None
        )
        results.append(
            conflict
            or _write_generated_directory(
                skill_dir,
                files,
                root=root,
                harness_name=harness_name,
                operation="command_skills",
                source=source_path,
                allowed_root=allowed_root,
                staged=entry.user_level,
            )
        )
    return results


def apply_native_skills(
    entry: InstallEntry,
    *,
    ignore: IgnoreFn | None = None,
    exclude: list[str] | None = None,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    harness_name: str = "manual",
) -> list[MaterializationResult]:
    """Install skill directories in the harness's native skill form.

    Like ``merge_tree_entries`` for a skills cohort (direct children replaced
    one by one, user siblings kept), but each skill directory is emitted
    through :func:`_native_skill_emission`: the harness may translate
    ``SKILL.md`` frontmatter and add sidecar files. Plain files at the cohort
    root are copied unchanged.

    Args:
        entry: The manifest entry to apply.
        ignore: Which files inside a skill folder to leave out.
        exclude: Names of direct children to leave out.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.
        harness_name: The harness whose skill form is written.

    Returns:
        One result per path handled; one ``skipped`` result when the source folder does
        not exist, or the error alone when the target is refused.
    """
    src = resolve_source(entry.source)
    dst = resolve_target(
        entry.target, harness_root=harness_root, project_root=project_root
    )
    if not src.is_dir():
        return [
            _result(
                "skipped",
                "native_skills",
                dst,
                "source directory does not exist",
                source=src,
            )
        ]
    allowed_root = entry_write_root(entry, harness_root, project_root)
    target_error = prepare_target_directory(
        dst, allowed_root=allowed_root, operation="native_skills"
    )
    if target_error is not None:
        return [target_error]
    root = _root_for(harness_root, project_root)
    skill_guard = SkillGuard.for_entry(entry)
    guard = skill_guard.check if skill_guard is not None else None
    results: list[MaterializationResult] = []
    for source_path in _skill_children(src, ignore, exclude):
        if source_path.is_dir():
            files = _native_skill_dir_files(
                source_path,
                harness_name=emission_name(entry, harness_name),
                ignore=ignore,
            )
            skill_dir = dst / source_path.name
            conflict = (
                guard(skill_dir, _generated_directory_matches(skill_dir, files, ignore))
                if guard is not None
                else None
            )
            results.append(
                conflict
                or _write_generated_directory(
                    skill_dir,
                    files,
                    root=root,
                    harness_name=harness_name,
                    operation="native_skills",
                    source=source_path,
                    allowed_root=allowed_root,
                    ignore=ignore,
                    staged=entry.user_level,
                )
            )
        elif source_path.is_file():
            results.append(
                write_bytes_safely(
                    dst / source_path.name,
                    source_path.read_bytes(),
                    install_root=root,
                    harness_name=harness_name,
                    operation="native_skills",
                    source=source_path,
                    allowed_root=allowed_root,
                )
            )
    return results


#: Documentation companions that live beside cohort members but are never
#: materialized as members themselves.
_COHORT_DOC_FILES: frozenset[str] = frozenset({"README.md", "AGENTS.md"})

#: A per-harness Markdown-to-native cohort renderer: ``source_path`` -> the
#: native definition text (encoded UTF-8 before it is written). Both the
#: ``apply_*_agents`` and the ``apply_*_commands`` families supply one.
CohortRenderer = Callable[[Path], str]


def _cohort_members(src: Path, exclude: frozenset[str] = frozenset()) -> list[Path]:
    """Return the ``*.md`` members of a source cohort directory, in sorted order.

    The documentation companions (:data:`_COHORT_DOC_FILES`) are never members,
    and a member whose stem is in *exclude* is left out. The rendered-cohort
    applier, the plan builder and the dry-run preview all enumerate through
    this one function, so what an install writes, what the plan lists and what
    an uninstall removes cannot drift apart.
    """
    return [
        source_path
        for source_path in sorted(src.glob("*.md"))
        if source_path.name not in _COHORT_DOC_FILES and source_path.stem not in exclude
    ]


def _apply_rendered_cohort(
    entry: InstallEntry,
    *,
    renderer: CohortRenderer,
    operation: str,
    target_extension: str | None = None,
    remove_stale_markdown: bool = False,
    exclude: frozenset[str] = frozenset(),
    harness_root: Path | None = None,
    project_root: Path | None = None,
    harness_name: str = "manual",
) -> list[MaterializationResult]:
    """Materialize a source ``*.md`` cohort into a target directory.

    Every rendered-cohort mode (the ``apply_*_agents`` family and the
    ``apply_*_commands`` family) goes through here, and what differs between
    harnesses is a parameter. Documentation companions are left out.

    Args:
        entry: The manifest entry to apply.
        renderer: The harness's Markdown-to-native text renderer.
        operation: The mode name recorded on every emitted result.
        target_extension: When given (e.g. ``"toml"``), the target file keeps
            the source stem with this extension (``codex`` writes ``.toml``);
            when ``None`` the target reuses the source file name verbatim.
        remove_stale_markdown: When ``True``, a same-named ``.md`` left by an
            earlier install is backed up and removed before the renamed target
            is written (``codex``, which changed its extension to ``.toml``).
            Its removal result is recorded; an error outcome skips that member.
        exclude: Stems of source members this target is not given (see
            :func:`_cohort_members`); a skipped member is neither rendered nor
            written, and an earlier copy of it is left alone.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.
        harness_name: The harness the backups are filed under.
    """
    src = resolve_source(entry.source)
    dst = resolve_target(
        entry.target, harness_root=harness_root, project_root=project_root
    )
    if not src.is_dir():
        return [
            _result(
                "skipped",
                operation,
                dst,
                "source directory does not exist",
                source=src,
            )
        ]
    allowed_root = _allowed_write_root(harness_root, project_root)
    target_error = prepare_target_directory(
        dst, allowed_root=allowed_root, operation=operation
    )
    if target_error is not None:
        return [target_error]
    root = _root_for(harness_root, project_root)
    results: list[MaterializationResult] = []
    for source_path in _cohort_members(src, exclude):
        if remove_stale_markdown:
            removed = _replace_path(
                dst / source_path.name,
                install_root=root,
                harness_name=harness_name,
                allowed_root=allowed_root,
            )
            if removed is not None:
                results.append(removed)
                if removed.outcome == "error":
                    continue
        target_name = (
            f"{source_path.stem}.{target_extension}"
            if target_extension is not None
            else source_path.name
        )
        results.append(
            write_bytes_safely(
                dst / target_name,
                renderer(source_path).encode("utf-8"),
                install_root=root,
                harness_name=harness_name,
                operation=operation,
                source=source_path,
                allowed_root=allowed_root,
            )
        )
    return results


def apply_gemini_commands(
    entry: InstallEntry,
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    harness_name: str = "manual",
    exclude: frozenset[str] = frozenset(),
) -> list[MaterializationResult]:
    """Install Markdown command files as Gemini CLI TOML slash commands.

    A command whose stem is in *exclude* is not written.
    """
    return _apply_rendered_cohort(
        entry,
        renderer=_gemini_command_text,
        operation="gemini_commands",
        target_extension="toml",
        exclude=exclude,
        harness_root=harness_root,
        project_root=project_root,
        harness_name=harness_name,
    )


def apply_markdown_commands(
    entry: InstallEntry,
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    harness_name: str = "manual",
    exclude: frozenset[str] = frozenset(),
) -> list[MaterializationResult]:
    """Install Markdown command files as native Markdown slash commands.

    A command whose stem is in *exclude* is not written.
    """
    return _apply_rendered_cohort(
        entry,
        renderer=_native_markdown_command_text,
        operation="markdown_commands",
        exclude=exclude,
        harness_root=harness_root,
        project_root=project_root,
        harness_name=harness_name,
    )


def apply_claude_rules(
    entry: InstallEntry,
    *,
    ignore: IgnoreFn | None = None,
    exclude: list[str] | None = None,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    harness_name: str = "manual",
) -> list[MaterializationResult]:
    """Install the rules in the form Claude Code reads (see :func:`_claude_rule_text`).

    ``pathFilter`` becomes ``paths:``, and the closing ``## Bindings`` section
    is left out.

    Args:
        entry: The manifest entry to apply.
        ignore: Not used; every applier in the table takes it.
        exclude: Not used; every applier in the table takes it.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.
        harness_name: The harness the backups are filed under.

    Returns:
        What the cohort writer returns for each rule file.
    """
    del ignore, exclude
    return _apply_rendered_cohort(
        entry,
        renderer=_claude_rule_text,
        operation="claude_rules",
        harness_root=harness_root,
        project_root=project_root,
        harness_name=harness_name,
    )


def apply_opencode_rules(
    entry: InstallEntry,
    *,
    ignore: IgnoreFn | None = None,
    exclude: list[str] | None = None,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    harness_name: str = "manual",
) -> list[MaterializationResult]:
    """Install the rules for OpenCode, without their closing ``## Bindings`` section.

    Args:
        entry: The manifest entry to apply.
        ignore: Not used; every applier in the table takes it.
        exclude: Not used; every applier in the table takes it.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.
        harness_name: The harness the backups are filed under.

    Returns:
        What the cohort writer returns for each rule file.
    """
    del ignore, exclude
    return _apply_rendered_cohort(
        entry,
        renderer=_opencode_rule_text,
        operation="opencode_rules",
        harness_root=harness_root,
        project_root=project_root,
        harness_name=harness_name,
    )


def apply_antigravity_rules(
    entry: InstallEntry,
    *,
    ignore: IgnoreFn | None = None,
    exclude: list[str] | None = None,
    harness_root: Path | None = None,
    project_root: Path | None = None,
    harness_name: str = "manual",
) -> list[MaterializationResult]:
    """Install the rules for Antigravity, each with a valid ``trigger``.

    Args:
        entry: The manifest entry to apply.
        ignore: Not used; every applier in the table takes it.
        exclude: Not used; every applier in the table takes it.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.
        harness_name: The harness the backups are filed under.

    Returns:
        What the cohort writer returns for each rule file.
    """
    del ignore, exclude
    return _apply_rendered_cohort(
        entry,
        renderer=_antigravity_rule_text,
        operation="antigravity_rules",
        harness_root=harness_root,
        project_root=project_root,
        harness_name=harness_name,
    )


#: Harness-specific emission modes. Each applier takes the entry plus the
#: ``ignore`` / ``exclude`` / ``harness_root`` / ``project_root`` /
#: ``harness_name`` keywords; the install dispatcher looks a mode up here, so
#: adding one is a single row.
HARNESS_EMISSION_APPLIERS: dict[str, Callable[..., list[MaterializationResult]]] = {
    "antigravity_rules": apply_antigravity_rules,
    "claude_rules": apply_claude_rules,
    "native_skills": apply_native_skills,
    "opencode_rules": apply_opencode_rules,
}

#: The rule-cohort modes and the renderer each writes a member with; every one
#: keeps the source file name.
RULE_RENDERERS: dict[str, Callable[[Path], str]] = {
    "claude_rules": _claude_rule_text,
    "antigravity_rules": _antigravity_rule_text,
    "opencode_rules": _opencode_rule_text,
}
