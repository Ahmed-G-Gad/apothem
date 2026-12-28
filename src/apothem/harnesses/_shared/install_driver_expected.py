"""What an install writes at a target, for a folder whose uninstall finished.

No install record says any more which files there Apothem wrote. An uninstall
run again compares each file with what an install writes there from its shipped
source: a file with the same bytes is Apothem's and goes, anything else stays
(see :func:`install_driver_written.remove_written`). A file that names the
interpreter an install chose never matches, because nothing says which one it
was.
"""

from __future__ import annotations

import contextlib
import hashlib
from collections.abc import Callable
from pathlib import Path

from apothem.lib.propagation import HarnessRules, InstallEntry

from .install_driver_agent_emitters import AGENT_EMITTERS
from .install_driver_apply import RULE_RENDERERS, _cohort_members
from .install_driver_converters import (
    _gemini_command_text,
    _native_markdown_command_text,
)
from .install_driver_merge import render_content_tokens
from .install_driver_pathsafety import _root_for
from .install_driver_planvalidation import _generated_targets_for_entry, make_ignore
from .install_driver_shared import emission_name
from .install_driver_skill_emission import (
    _command_skill_files,
)
from .install_driver_treeops import _iter_relative_files, _native_skill_dir_files
from .install_driver_types import (
    SINGLE_FILE_MODES,
    IgnoreFn,
    _path_text,
    member_name,
    names_left_out,
    resolve_source,
)

#: The rendered-cohort modes that write one file per source member: the
#: renderer and the extension the target gets (``None`` keeps the source name).
_RENDERED: dict[str, tuple[Callable[[Path], str], str | None]] = {
    "gemini_commands": (_gemini_command_text, "toml"),
    "markdown_commands": (_native_markdown_command_text, None),
    **{mode: (renderer, None) for mode, renderer in RULE_RENDERERS.items()},
}


def _tree(folder: Path, ignore: IgnoreFn | None) -> dict[str, bytes]:
    """Return the files a copy of *folder* writes, keyed by relative path."""
    return {
        relative.as_posix(): (folder / relative).read_bytes()
        for relative in _iter_relative_files(folder, ignore)
    }


def _copied_file(
    source: Path,
    entry: InstallEntry,
    *,
    harness_root: Path | None,
    project_root: Path | None,
) -> bytes:
    """Return the bytes ``merge_tree_entries`` writes for the file *source*."""
    data = source.read_bytes()
    if b"${" in data and not entry.user_level:
        with contextlib.suppress(UnicodeDecodeError):
            data = render_content_tokens(
                data.decode("utf-8"),
                harness_root=harness_root,
                project_root=project_root,
            ).encode("utf-8")
    return data


def _rendered_member(
    entry: InstallEntry, src: Path, target: Path
) -> dict[str, bytes] | None:
    """Return the file a rendered-cohort mode writes at *target*, if any."""
    emitter = AGENT_EMITTERS.get(entry.mode)
    if emitter is not None:
        renderer, extension, exclude = (
            emitter.renderer,
            emitter.target_extension,
            emitter.exclude,
        )
    elif entry.mode in _RENDERED:
        renderer, extension = _RENDERED[entry.mode]
        exclude = frozenset()
    else:
        return None
    for source in _cohort_members(src, exclude):
        name = source.name if extension is None else f"{source.stem}.{extension}"
        if name == target.name:
            return {"": renderer(source).encode("utf-8")}
    return None


def _expected_bytes(
    entry: InstallEntry,
    target: Path,
    *,
    harness_name: str,
    harness_root: Path | None,
    project_root: Path | None,
    ignore: IgnoreFn | None,
) -> dict[str, bytes] | None:
    """Return what this release writes at *target* for *entry*, or ``None``."""
    src = resolve_source(entry.source)
    if not src.exists():
        return None
    if entry.mode == "replace_tree":
        return _tree(src, ignore)
    source = src / target.name
    if entry.mode == "merge_tree_entries":
        if source.is_dir():
            return _tree(source, ignore)
        if source.is_file():
            data = _copied_file(
                source, entry, harness_root=harness_root, project_root=project_root
            )
            return {"": data}
        return None
    if entry.mode == "native_skills" and source.is_dir():
        return _native_skill_dir_files(
            source, harness_name=emission_name(entry, harness_name), ignore=ignore
        )
    if entry.mode == "command_skills":
        command = src / f"{target.name}.md"
        if not command.is_file():
            return None
        return _command_skill_files(
            command,
            harness_name=emission_name(entry, harness_name),
            install_root=_root_for(harness_root, project_root),
        )
    return _rendered_member(entry, src, target)


def expected_digests(
    entry: InstallEntry,
    target: Path,
    *,
    harness_name: str,
    harness_root: Path | None,
    project_root: Path | None,
    ignore: IgnoreFn | None,
) -> dict[str, str] | None:
    """Return the SHA-256 of each file an install writes at a target.

    Args:
        entry: The manifest entry.
        target: The place.
        harness_name: The adapter's folder name.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.
        ignore: Which files inside a source folder to leave out.

    Returns:
        Path below *target* -> digest, like a recorded ``files`` map, with ``""`` for a
        file target. None when *entry* does not write *target* or its source cannot be
        read.
    """
    try:
        files = _expected_bytes(
            entry,
            target,
            harness_name=harness_name,
            harness_root=harness_root,
            project_root=project_root,
            ignore=ignore,
        )
    except (OSError, UnicodeDecodeError, ValueError):
        return None
    if files is None:
        return None
    return {path: hashlib.sha256(data).hexdigest() for path, data in files.items()}


def expected_lookup(
    rules: HarnessRules,
    *,
    harness_name: str,
    harness_root: Path | None,
    project_root: Path | None,
) -> Callable[[Path], dict[str, str] | None]:
    """Return a function that gives an install's digests at any target.

    A target belongs to the last entry that writes it, whose content the install
    left. What the install leaves out for the harness is left out here too (see
    :func:`~.install_driver_types.names_left_out`).

    The map is built on the first call.

    Args:
        rules: The harness's part of the manifest.
        harness_name: The adapter's folder name.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.

    Returns:
        A function from a path to its digests, or to None when no entry writes that
        path.
    """
    ignore = make_ignore(
        list(rules.exclude), dict(getattr(rules, "per_directory_filters", {}))
    )
    owners: dict[str, InstallEntry] = {}

    def lookup(target: Path) -> dict[str, str] | None:
        if not owners:
            for entry in rules.install:
                if entry.mode in SINGLE_FILE_MODES:
                    continue
                left_out = names_left_out(entry, rules, harness_name)
                for path in _generated_targets_for_entry(
                    entry,
                    harness_root=harness_root,
                    project_root=project_root,
                    exclude=rules.exclude,
                ):
                    if member_name(entry, path) not in left_out:
                        owners[_path_text(path)] = entry
        owner = owners.get(_path_text(target))
        if owner is None:
            return None
        return expected_digests(
            owner,
            target,
            harness_name=harness_name,
            harness_root=harness_root,
            project_root=project_root,
            ignore=ignore,
        )

    return lookup
