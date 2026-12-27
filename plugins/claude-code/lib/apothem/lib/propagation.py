"""Propagation-manifest loader for harness adapters.

The manifest at ``src/apothem/lib/propagation-manifest.yaml`` declares
per-harness install rules — ordered ``(source, target, mode)`` tuples,
exclude globs, stale-sweep entries, and per-directory filename filters.
This module loads the manifest and exposes typed accessors so adapter
modules consume the manifest declaratively instead of hardcoding the
rules as Python constants.

Status: manifest-driven. The canonical claude-code adapter at
``src/apothem/harnesses/claude_code/install.py`` consumes its
propagation rules from this loader via ``load_manifest`` — the manifest
IS the contract; the adapter holds no hardcoded install-layout
constants. The regression test at
``tests/unit/test_propagation_manifest.py`` verifies the manifest and
the adapter agree on the install layout.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from functools import lru_cache
from importlib.resources import as_file, files
from pathlib import Path
from string import Template
from typing import Final

import yaml

# The five preserve-first ownership classes. Class assignment is by
# authorship origin and durability — who authored the bytes at the target
# path, and what the propagation driver may do to them:
#
# - apothem-owned   — bytes Apothem authors and exclusively manages.
# - operator-owned  — bytes the operator owns; Apothem merges, never
#                     silently overwrites (backup + diff + authorization).
# - vendor-reserved — bytes the harness vendor manages; never a write target.
# - generated       — Apothem's reproducible derived output; regenerate freely.
# - immutable       — append-only records; in-place rewrite is refused.
OWNERSHIP_CLASSES: Final[frozenset[str]] = frozenset(
    {
        "apothem-owned",
        "operator-owned",
        "vendor-reserved",
        "generated",
        "immutable",
    }
)

_DEFAULT_OWNERSHIP_CLASS: Final[str] = "apothem-owned"

#: Test seam for the user home. ``None`` means ``Path.home()`` at call time, so a
#: test that patches ``Path.home`` or the ``HOME`` / ``USERPROFILE`` variables
#: moves it too; a test that wants a fixed home sets this instead.
USER_HOME: Path | None = None


def user_home() -> Path:
    """Return the user home every ``${USER_HOME}`` target resolves against."""
    return USER_HOME if USER_HOME is not None else Path.home()


#: The only folders a ``${USER_HOME}`` target may name, as home-relative POSIX
#: paths, closed by design: a typo then fails when the manifest loads and never
#: reaches ``~/.ssh``. Skill folders carry the skills cohort; support folders
#: carry the rules and templates corpus that skills cite, and the agent
#: definitions an instruction file points at for a harness with no documented
#: agent file format.
USER_LEVEL_SKILL_PREFIXES: Final[frozenset[str]] = frozenset(
    {".agents/skills", ".codebuddy/skills", ".kiro/skills", ".trae/skills"}
)
USER_LEVEL_SUPPORT_PREFIXES: Final[frozenset[str]] = frozenset(
    {".config/apothem/rules", ".config/apothem/templates", ".config/apothem/agents"}
)
USER_LEVEL_PREFIXES: Final[frozenset[str]] = (
    USER_LEVEL_SKILL_PREFIXES | USER_LEVEL_SUPPORT_PREFIXES
)

#: Install modes a user-level entry may use, and the source each requires.
_USER_LEVEL_SKILL_MODES: Final[dict[str, str]] = {
    "native_skills": "skills",
    "command_skills": "commands",
}
_USER_LEVEL_SUPPORT_MODE: Final[str] = "merge_tree_entries"

#: The emission identity every user-level skill folder is rendered with,
#: whichever harness writes it. It is passed to the emission calls only;
#: backups, results and the ledger keep the real harness name. It lives in
#: this leaf module so the converters can name it without importing the
#: install driver.
SHARED_EMISSION: Final[str] = "shared_skills"

_USER_HOME_TOKEN: Final[str] = "${USER_HOME}"  # noqa: S105  # a template token, not a secret
_USER_LEVEL_TARGET = re.compile(r"\$\{USER_HOME\}/(?P<prefix>[^$\\]+?)/?")


def user_level_prefix(template: str) -> str | None:
    """Return the allowed home-relative folder *template* names, else ``None``.

    Only the exact shape ``${USER_HOME}/<folder>[/]`` with a *folder* from
    :data:`USER_LEVEL_PREFIXES` qualifies.

    Args:
        template: A manifest ``target``, before its token is replaced.

    Returns:
        The folder name without slashes, or ``None``.
    """
    match = _USER_LEVEL_TARGET.fullmatch(template)
    if match is None or match.group("prefix") not in USER_LEVEL_PREFIXES:
        return None
    return match.group("prefix")


# Where a ``sentinel_merge`` anchor places the projected shared-profile body
# inside its managed block: after the template governance (the default) or
# before it, for a harness that may not process a long file in full.
PROFILE_POSITIONS: Final[frozenset[str]] = frozenset({"first", "last"})
_DEFAULT_PROFILE_POSITION: Final[str] = "last"


@dataclass(frozen=True)
class InstallEntry:
    """One propagation operation declared in the manifest."""

    #: What to install, as a path from the package root.
    source: str
    #: Where it goes, starting with a target token.
    target: str
    #: write_text, tree mode, or harness-specific conversion mode
    mode: str  # write_text, tree mode, or harness-specific conversion mode
    #: Who owns the target, one of OWNERSHIP_CLASSES.
    ownership_class: str = _DEFAULT_OWNERSHIP_CLASS
    #: Where the rendered profile goes in the anchor: before the template or
    #: after.
    profile_position: str = _DEFAULT_PROFILE_POSITION
    #: SHA-256 digests (see :func:`text_digest`) of earlier shipped renderings
    #: of this entry's template. An uninstall treats a file Apothem created
    #: whose content matches one of them as an unedited template copy, the same
    #: as a match with the current template. Only a ``write_text`` entry
    #: carries them.
    earlier_digests: tuple[str, ...] = ()

    @property
    def user_level(self) -> bool:
        """Return True when the target is a folder in the user home.

        Such a target does not depend on the harness or project root: every
        install that names it writes the same absolute folder, and the install
        ledger counts the installs that hold it.
        """
        return _USER_HOME_TOKEN in self.target


@dataclass(frozen=True)
class HarnessRules:
    """Per-harness propagation rules loaded from the manifest."""

    #: The operations an install applies, in order.
    install: list[InstallEntry]
    #: Glob patterns of file and folder names left out of every directory copy.
    exclude: list[str]
    #: Harness-root-relative paths every install backs up and removes.
    stale_sweep: list[str]
    #: Source folder -> the file names left out of its copy.
    per_directory_filters: dict[str, list[str]] = field(default_factory=dict)
    #: Install entries earlier releases applied and this one no longer does.
    #: An install removes what such an entry wrote, member by member, only as
    #: far as the install record shows Apothem wrote it, and an uninstall walks
    #: them as it walks :attr:`install`.
    retired: list[InstallEntry] = field(default_factory=list)
    #: Source folders delivered through a plugin the install writes and
    #: registers rather than through an install entry (the manifest ``plugin``
    #: key).
    plugin: list[str] = field(default_factory=list)


_MANIFEST_FILENAME: Final[str] = "propagation-manifest.yaml"

_DIGEST_PATTERN: Final = re.compile(r"[0-9a-f]{64}")


def text_digest(text: str) -> str:
    """Return the SHA-256 digest of *text* as ``earlier_digests`` records it.

    The digest covers the UTF-8 bytes of the text with every line ending
    folded to LF, so a copy a checkout or an editor re-wrapped to CRLF hashes
    the same as the template that was shipped.

    Args:
        text: The whole file, decoded.

    Returns:
        64 lowercase hexadecimal digits.
    """
    folded = text.replace("\r\n", "\n").replace("\r", "\n")
    return hashlib.sha256(folded.encode("utf-8")).hexdigest()


def _parse_earlier_digests(
    name: str, entry: dict[object, object], *, mode: str, ownership_class: str
) -> tuple[str, ...]:
    """Validate an install entry's ``earlier_digests`` list and return it."""
    raw = entry.get("earlier_digests")
    if raw is None:
        return ()
    where = f"harness '{name}' install entry '{entry['target']}'"
    if mode != "write_text" or ownership_class != "operator-owned":
        raise ValueError(
            f"{where} declares earlier_digests; only an operator-owned "
            "write_text entry may"
        )
    if not isinstance(raw, list):
        raise ValueError(f"{where}: earlier_digests must be a list of SHA-256 digests")
    digests: list[str] = []
    for item in raw:
        if not isinstance(item, str) or _DIGEST_PATTERN.fullmatch(item) is None:
            raise ValueError(
                f"{where}: earlier_digests entry {item!r} is not a lowercase "
                "64-character SHA-256 hex digest"
            )
        if item in digests:
            raise ValueError(f"{where}: earlier_digests lists {item} twice")
        digests.append(item)
    return tuple(digests)


def load_manifest() -> dict[str, HarnessRules]:
    """Load the propagation manifest and return per-harness rules.

    The parse is memoized per process and keyed by the manifest's path and
    modification time, so a batch command (install-all / update-all) that
    resolves rules once per harness parses the manifest only once. A
    manifest edited in place (different mtime) invalidates the cache on the
    next call.

    Returns:
        Mapping from harness name (e.g. ``"claude_code"``) to its
        ``HarnessRules`` record. Harnesses absent from the manifest are
        omitted from the returned mapping.

    Raises:
        FileNotFoundError: When the manifest file is missing from the
            package resources.
        ValueError: When the manifest is malformed (missing top-level
            ``harnesses`` key, unparseable YAML, or per-harness entries
            failing the schema).
    """
    # Resolve via importlib.resources and stay inside the as_file context
    # while reading: for a zipfile distribution the extracted file exists
    # only within the with-block (a path returned after the exit would
    # dangle). On-disk installs keep the (path, mtime) memoization; a zip
    # extraction gets a fresh temp path each call and simply re-parses.
    traversable = files("apothem.lib") / _MANIFEST_FILENAME
    with as_file(traversable) as concrete:
        path = Path(concrete)
        if not path.is_file():
            raise FileNotFoundError(f"propagation manifest not found at {path}")
        return _load_manifest_cached(str(path), path.stat().st_mtime_ns)


@lru_cache(maxsize=1)
def _load_manifest_cached(path_str: str, mtime_ns: int) -> dict[str, HarnessRules]:
    """Read and parse the manifest at ``path_str``; memoized by (path, mtime).

    Reading and YAML-parsing happen here so the bytes are read exactly once
    per (path, mtime). ``lru_cache`` does not memoize exceptions, so a
    malformed manifest re-parses (and re-raises ``ValueError``) on every call.
    """
    text = Path(path_str).read_text(encoding="utf-8")
    return _parse_manifest_text(text)


def _parse_manifest_text(text: str) -> dict[str, HarnessRules]:
    """Parse the manifest YAML text into per-harness rules (schema-validated)."""
    raw = yaml.safe_load(text)
    if not isinstance(raw, dict) or "harnesses" not in raw:
        raise ValueError(
            "propagation manifest is missing the top-level 'harnesses' key"
        )
    harnesses_raw = raw["harnesses"] or {}
    if not isinstance(harnesses_raw, dict):
        raise ValueError("'harnesses' must be a mapping of harness-name to rules")

    rules: dict[str, HarnessRules] = {}
    for name, body in harnesses_raw.items():
        if body is None:
            continue
        if not isinstance(body, dict):
            raise ValueError(f"harness '{name}' entry must be a mapping")
        install = [_parse_entry(name, entry) for entry in body.get("install") or []]
        _validate_user_level_block(name, install)
        retired = [_parse_entry(name, entry) for entry in body.get("retired") or []]
        for entry in retired:
            _validate_retired_entry(name, entry)
        rules[name] = HarnessRules(
            install=install,
            exclude=list(body.get("exclude") or []),
            stale_sweep=list(body.get("stale-sweep") or []),
            per_directory_filters={
                k: list(v or [])
                for k, v in (body.get("per-directory-filters") or {}).items()
            },
            retired=retired,
            plugin=[str(source) for source in body.get("plugin") or []],
        )
    return rules


#: The modes a ``retired`` entry may name: each writes one file or folder per
#: source member, so what it wrote can be found again member by member.
RETIRABLE_MODES: Final[frozenset[str]] = frozenset(
    {
        "native_skills",
        "command_skills",
        "merge_tree_entries",
        "claude_agents",
        "markdown_commands",
        "gemini_commands",
    }
)


def _validate_retired_entry(name: str, entry: InstallEntry) -> None:
    """Reject a ``retired`` entry that cannot be walked member by member."""
    where = f"harness '{name}' retired entry '{entry.target}'"
    if entry.user_level:
        raise ValueError(
            f"{where} names a user-level folder; other installs share it, so "
            "it cannot be retired for one harness"
        )
    if entry.mode not in RETIRABLE_MODES:
        raise ValueError(
            f"{where} uses mode '{entry.mode}'; a retired entry must use one of "
            f"{', '.join(sorted(RETIRABLE_MODES))}"
        )
    if entry.ownership_class != "apothem-owned":
        raise ValueError(f"{where} must be apothem-owned")


def _parse_entry(name: str, entry: object) -> InstallEntry:
    """Parse and validate one ``install`` or ``retired`` entry of *name*."""
    if not isinstance(entry, dict):
        raise ValueError(f"harness '{name}' install entry must be a mapping")
    # Surface a missing required key as the documented ValueError with
    # the harness name attached, not a bare KeyError.
    missing = [key for key in ("source", "target") if key not in entry]
    if missing:
        raise ValueError(
            f"harness '{name}' install entry is missing required "
            f"key(s): {', '.join(missing)}"
        )
    ownership_class = str(entry.get("ownership_class", _DEFAULT_OWNERSHIP_CLASS))
    if ownership_class not in OWNERSHIP_CLASSES:
        raise ValueError(
            f"harness '{name}' install entry declares unknown "
            f"ownership_class '{ownership_class}'"
        )
    profile_position = str(entry.get("profile_position", _DEFAULT_PROFILE_POSITION))
    if profile_position not in PROFILE_POSITIONS:
        raise ValueError(
            f"harness '{name}' install entry declares unknown "
            f"profile_position '{profile_position}' (expected "
            "'first' or 'last')"
        )
    mode = str(entry.get("mode", "replace_tree"))
    parsed = InstallEntry(
        source=str(entry["source"]),
        target=str(entry["target"]),
        mode=mode,
        ownership_class=ownership_class,
        profile_position=profile_position,
        earlier_digests=_parse_earlier_digests(
            name, entry, mode=mode, ownership_class=ownership_class
        ),
    )
    _validate_user_level_entry(name, parsed)
    return parsed


def _validate_user_level_entry(name: str, entry: InstallEntry) -> None:
    """Reject a ``${USER_HOME}`` entry outside the closed set the engine allows."""
    if not entry.user_level:
        return
    where = f"harness '{name}' user-level install entry '{entry.target}'"
    prefix = user_level_prefix(entry.target)
    if prefix is None:
        raise ValueError(
            f"{where} must be ${{USER_HOME}}/<folder> with <folder> one of: "
            f"{', '.join(sorted(USER_LEVEL_PREFIXES))}"
        )
    if entry.ownership_class != "apothem-owned":
        raise ValueError(f"{where} must be apothem-owned")
    leaf = prefix.rsplit("/", 1)[-1]
    if entry.mode in _USER_LEVEL_SKILL_MODES:
        required = _USER_LEVEL_SKILL_MODES[entry.mode]
        if prefix not in USER_LEVEL_SKILL_PREFIXES:
            raise ValueError(f"{where} must name a skills folder for {entry.mode}")
    elif entry.mode == _USER_LEVEL_SUPPORT_MODE:
        required = leaf
        if prefix not in USER_LEVEL_SUPPORT_PREFIXES:
            raise ValueError(f"{where} must name a support folder for {entry.mode}")
    else:
        raise ValueError(
            f"{where} is not allowed for mode '{entry.mode}' (expected one of: "
            f"{', '.join((*_USER_LEVEL_SKILL_MODES, _USER_LEVEL_SUPPORT_MODE))})"
        )
    if entry.source.rstrip("/") != required:
        raise ValueError(
            f"{where} must take its source from '{required}/' for {entry.mode}"
        )


def _validate_user_level_block(name: str, install: list[InstallEntry]) -> None:
    """Check the rules that relate one block's user-level entries to each other.

    The skills and commands entries of a block share one target string, so
    their folders cannot split across two user folders. The user-level
    entries come first in every block: a failure writing the user folder then
    aborts the install before anything in the project or the harness root
    changes, and the skill guard judges the install's own folder as it was
    before the install wrote into it (an entry written earlier in the same
    run would make the install's old record look live).
    """
    skill_targets = {
        entry.target.rstrip("/")
        for entry in install
        if entry.user_level and entry.mode in _USER_LEVEL_SKILL_MODES
    }
    if len(skill_targets) > 1:
        raise ValueError(
            f"harness '{name}' user-level skills and commands entries must share "
            f"one target, found: {', '.join(sorted(skill_targets))}"
        )
    seen_other_entry = False
    for entry in install:
        if not entry.user_level:
            seen_other_entry = True
        elif seen_other_entry:
            raise ValueError(
                f"harness '{name}' user-level install entry '{entry.target}' must "
                "come before the block's other install entries"
            )


def resolve_target(
    template: str,
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
) -> Path:
    """Substitute ``${HARNESS_ROOT}``, ``${PROJECT_ROOT}`` and ``${USER_HOME}``.

    Shared substitution helper consumed by every adapter that resolves
    manifest target paths into concrete filesystem locations. Supports
    three placeholders:

    - ``${HARNESS_ROOT}`` — the harness's user-scope configuration root
      (e.g., ``~/.claude`` for the Claude Code harness, ``~/.gemini`` for
      antigravity / gemini_cli).
    - ``${PROJECT_ROOT}`` — the operator-supplied project root, required
      by project-scope harnesses (e.g., ``<project>/.cursor/rules/`` for
      the grok_build harness; analogous targets for github_copilot and
      gemini_cli project-scope entries).
    - ``${USER_HOME}`` — the user home (:func:`user_home`). It always resolves,
      so it never survives as a literal: a target that names it depends on
      neither root.

    A placeholder may be absent from the template — substitution is
    a no-op for the absent placeholder. When a template references a
    placeholder whose corresponding root argument is ``None``, the
    substitution leaves the literal placeholder in place; the caller is
    responsible for surfacing the missing-root condition as an operator
    inquiry before the resulting path is written to.

    Args:
        template: The target path from the propagation manifest.
        harness_root: The value of ``${HARNESS_ROOT}``, or None when unknown.
        project_root: The value of ``${PROJECT_ROOT}``, or None when unknown.

    Returns:
        The path; it may still hold the placeholder of a root that is None.

    Raises:
        ValueError: The template names a placeholder other than the three above.
    """
    mapping: dict[str, str] = {"USER_HOME": str(user_home())}
    if harness_root is not None:
        mapping["HARNESS_ROOT"] = str(harness_root)
    if project_root is not None:
        mapping["PROJECT_ROOT"] = str(project_root)
    resolved = Template(template).safe_substitute(mapping)
    # A documented placeholder whose root argument is None deliberately
    # survives substitution (the caller surfaces the missing root); any
    # other residual ${...} token is a manifest typo and must not become
    # a literal path segment.
    permitted = {
        name for name in ("HARNESS_ROOT", "PROJECT_ROOT") if name not in mapping
    }
    unknown = set(re.findall(r"\$\{([^}]+)\}", resolved)) - permitted
    if unknown:
        raise ValueError(
            "unknown placeholder(s) in propagation target template "
            f"{template!r}: {', '.join(sorted(unknown))}"
        )
    return Path(resolved)


__all__ = [
    "OWNERSHIP_CLASSES",
    "USER_HOME",
    "USER_LEVEL_PREFIXES",
    "USER_LEVEL_SKILL_PREFIXES",
    "USER_LEVEL_SUPPORT_PREFIXES",
    "HarnessRules",
    "InstallEntry",
    "load_manifest",
    "resolve_target",
    "text_digest",
    "user_home",
    "user_level_prefix",
]
