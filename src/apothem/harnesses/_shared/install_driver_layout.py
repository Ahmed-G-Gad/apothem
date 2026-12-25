"""Where an install places the corpus directories Apothem bodies cite.

Apothem rules, skills, commands and helper definitions cite support files by
repository-style paths: ``rules/<name>.md``, ``templates/...``,
``schemas/...``, ``agents/...``, ``hooks/...`` and ``conformity/...``. Each
harness install copies those directories to its own locations
(``~/.claude/rules/`` and ``~/.claude/.apothem/support/templates/`` for one,
``~/.config/apothem/rules/`` for another). This module derives each location
from the propagation manifest's install entries, so the text that tells the
model where the files are (the instruction anchor's announcement and the
per-skill reference note) names exactly the directories the install writes,
and nothing it does not.
"""

from __future__ import annotations

import os
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from apothem.lib.propagation import HarnessRules, resolve_target, user_home

#: Corpus directories whose files Apothem bodies cite by relative path, in the
#: order the announcement lists them. ``agents`` counts only where an install
#: copies the helper definitions file for file (a support folder); a harness
#: that converts them to its own agent format places no citation target.
CITED_CORPUS_DIRS: Final[tuple[str, ...]] = (
    "rules",
    "templates",
    "schemas",
    "agents",
    "hooks",
    "conformity",
)

#: Install modes that write every source file under its own relative path, so
#: a citation ``<dir>/<path>`` names a file under the installed directory.
#: Converting modes that rename files (TOML commands, skill-wrapped commands)
#: are not citation targets.
_PATH_KEEPING_MODES: Final[frozenset[str]] = frozenset(
    {
        "merge_tree_entries",
        "replace_tree",
        "claude_rules",
        "antigravity_rules",
        "opencode_rules",
    }
)

#: Heading of the per-skill note generated command skills carry.
REFERENCE_NOTE_HEADING: Final[str] = "## Installed Reference Paths"

#: Heading of the announcement an instruction anchor carries.
ANNOUNCEMENT_HEADING: Final[str] = "## Apothem support files"

#: The rule that names every other rule and when to read it. The announcement
#: points at it when the install places it, so a harness that loads no rule
#: files at launch still reaches the whole rule set.
RULE_INDEX_CITATION: Final[str] = "rules/apothem-rule-index.md"


@dataclass(frozen=True)
class CorpusLayout:
    """Where one install placed each cited corpus directory.

    ``dirs`` pairs each installed corpus directory name with its location.
    ``base`` is the project root of a project-scope install: its locations are
    shown relative to it, because the files that name them live in the project
    (and may be committed), where an absolute path would be specific to one
    machine. A user-scope install shows absolute paths (``base`` is ``None``).
    """

    dirs: tuple[tuple[str, Path], ...]
    base: Path | None = None

    def __bool__(self) -> bool:
        """Return True when the install places at least one cited directory."""
        return bool(self.dirs)

    def display(self, path: Path) -> str:
        """Return *path* as the text a note or announcement shows.

        Under a project-scope ``base`` a path is shown relative to it. One
        outside it, a user-level folder in the home, is shown as ``~/...``, so a
        file that may be committed never carries a user name.

        Returns:
            The path in forward-slash form.
        """
        if self.base is not None:
            try:
                return path.relative_to(self.base).as_posix()
            except ValueError:
                try:
                    return (Path("~") / path.relative_to(user_home())).as_posix()
                except ValueError:
                    return path.as_posix()
        return path.as_posix()

    def in_project(self, path: Path) -> bool:
        """Return True when *path* sits inside the project of a project-scope layout.

        A user-level folder in the home (``~/.config/apothem/rules``) is outside
        it, so the text that names it must not say it is in the project or
        relative to the project root.

        Returns:
            ``False`` also for a layout with no project.
        """
        if self.base is None:
            return False
        try:
            path.relative_to(self.base)
        except ValueError:
            return False
        return True

    @property
    def support_root(self) -> Path | None:
        """Return the directory most of the cited directories sit in.

        Ties go to the parent of the earliest directory in
        :data:`CITED_CORPUS_DIRS` order. ``None`` when nothing is installed.
        """
        if not self.dirs:
            return None
        counts = Counter(path.parent for _, path in self.dirs)
        best = max(counts.values())
        return next(path.parent for _, path in self.dirs if counts[path.parent] == best)

    def resolve(self, citation: str) -> Path | None:
        """Return the installed path a citation names, or ``None``.

        *citation* is a repository-style path such as ``rules/naming.md``;
        ``None`` when its first segment is not an installed directory.

        Returns:
            The path, which is not checked to exist, or ``None``.
        """
        head, _, rest = citation.partition("/")
        for name, path in self.dirs:
            if name == head:
                return path / rest if rest else path
        return None

    def path_lines(self) -> list[str]:
        """Return one Markdown bullet per installed directory."""
        return [
            f"- `{name}/<path>` is `{self.display(path)}/<path>`"
            for name, path in self.dirs
        ]


def _load_rules(harness_name: str) -> HarnessRules:
    """Return *harness_name*'s manifest rules through the driver.

    Imported at call time: the driver imports this module while it initializes,
    and resolving the rules through it keeps a test's patched ``load_rules`` in
    effect.
    """
    from apothem.harnesses._shared import install_driver

    return install_driver.load_rules(harness_name)


def _normalized(path: Path) -> Path:
    """Return *path* with ``..`` segments folded, without touching the disk."""
    return Path(os.path.normpath(path))


def corpus_layout(
    rules: HarnessRules,
    *,
    harness_root: Path | None = None,
    project_root: Path | None = None,
) -> CorpusLayout:
    """Return where *rules* install each cited corpus directory.

    The location comes from the first install entry whose source is the corpus
    directory and whose mode keeps each file's relative path. A directory the
    harness does not install is absent from the layout.

    Returns:
        The layout; empty when *rules* install no cited directory.
    """
    found: dict[str, Path] = {}
    for entry in rules.install:
        name = entry.source.rstrip("/")
        if (
            name not in CITED_CORPUS_DIRS
            or name in found
            or entry.mode not in _PATH_KEEPING_MODES
        ):
            continue
        target = resolve_target(
            entry.target, harness_root=harness_root, project_root=project_root
        )
        found[name] = _normalized(target)
    dirs = tuple((name, found[name]) for name in CITED_CORPUS_DIRS if name in found)
    base = _normalized(project_root) if harness_root is None and project_root else None
    return CorpusLayout(dirs=dirs, base=base)


def harness_layout(harness_name: str, root: Path) -> CorpusLayout:
    """Return *harness_name*'s corpus layout for an install into *root*.

    *root* is the harness root of a user-scope harness or the project root of
    a project-scope one (a harness whose manifest targets use
    ``${PROJECT_ROOT}``). A harness absent from the manifest has no layout.

    Returns:
        The layout, empty for a harness the manifest does not list.
    """
    try:
        rules = _load_rules(harness_name)
    except RuntimeError:
        return CorpusLayout(dirs=())
    if any("${PROJECT_ROOT}" in entry.target for entry in rules.install):
        return corpus_layout(rules, project_root=root)
    return corpus_layout(rules, harness_root=root)


def _example_citations(layout: CorpusLayout) -> str:
    """Return the installed citation forms as an inline list."""
    forms = [
        "`rules/<name>.md`" if name == "rules" else f"`{name}/...`"
        for name, _ in layout.dirs
    ]
    if len(forms) == 1:
        return forms[0]
    return ", ".join(forms[:-1]) + f", and {forms[-1]}"


def _rule_index_shipped() -> bool:
    """Return True when the rules the install copies include the rule index.

    Read from the package's own ``rules/`` directory, the source of every rules
    install, so the announcement never points at a file the install does not
    write. Imported at call time for the reason :func:`_load_rules` is.
    """
    from apothem.harnesses._shared import install_driver

    return (install_driver.APOTHEM_SRC / RULE_INDEX_CITATION).is_file()


def _rule_index_line(layout: CorpusLayout) -> str:
    """Return the sentence that points at the installed rule index, or ``""``."""
    index = layout.resolve(RULE_INDEX_CITATION)
    if index is None or not _rule_index_shipped():
        return ""
    return (
        f"Start with the rule index at `{layout.display(index)}`: it names "
        "every rule and when to read it."
    )


def support_announcement(layout: CorpusLayout) -> str:
    """Return the anchor section that names the installed support files.

    Harness-neutral: anchors that several tools load carry it unchanged. Empty
    when the install places no cited corpus directory. When the install places
    the rule index, one sentence points at it.

    Args:
        layout: Where the install puts each cited corpus directory.

    Returns:
        The section's text, or ``""``.
    """
    root = layout.support_root
    if root is None:
        return ""
    in_project = layout.in_project(root)
    index_line = _rule_index_line(layout)
    where = (
        f"`{layout.display(root)}/` in this project"
        if in_project
        else f"`{layout.display(root)}`"
    )
    relative = ", relative to this project's root" if in_project else ""
    lines = [
        ANNOUNCEMENT_HEADING,
        "",
        f"Apothem's support root is {where}. Apothem rules, skills, commands, "
        "and helper definitions cite support files by repository-style paths "
        f"such as {_example_citations(layout)}. Resolve each citation against "
        f"the installed directory for its first segment{relative}:",
        "",
        *layout.path_lines(),
        "",
        *([index_line, ""] if index_line else []),
        "A cited path whose first segment is not listed here is not installed.",
    ]
    return "\n".join(lines)


def with_support_announcement(text: str, harness_name: str, root: Path) -> str:
    """Return *text* followed by *harness_name*'s support announcement.

    *root* is the install root (see :func:`harness_layout`). *text* comes back
    unchanged when the harness installs no cited corpus directory.

    Returns:
        The combined text, or *text* itself.
    """
    announcement = support_announcement(harness_layout(harness_name, root))
    if not announcement:
        return text
    return f"{text.rstrip()}\n\n{announcement}\n"


def announces_in_profile_document(harness_name: str) -> bool:
    """Return True when the profile document is the harness's anchor.

    A harness whose manifest folds a managed block into an instruction file
    (a ``sentinel_merge`` entry) announces its support files there; the
    single-file-config adapters write no such file, so the profile document
    they project is where the announcement goes.

    Args:
        harness_name: The harness's package name, as the manifest spells it.

    Returns:
        ``False`` also for a harness the manifest does not list.
    """
    try:
        rules = _load_rules(harness_name)
    except RuntimeError:
        return False
    return not any(entry.mode == "sentinel_merge" for entry in rules.install)


def shared_corpus_layout() -> CorpusLayout:
    """Return where every writer of the shared skill folders places the corpus.

    The skill folders in the user home are one copy read by many tools, so the
    note they carry cannot name a root: it names the user-level corpus folders
    every writer installs, spelled ``~/...``. The layout takes no root, so the
    note is the same bytes whoever writes it. A test pins it to the manifest
    entries of every harness that writes those folders.

    Returns:
        The layout, with the rules and templates folders.
    """
    support = Path("~/.config/apothem")
    return CorpusLayout(
        dirs=(("rules", support / "rules"), ("templates", support / "templates"))
    )


def reference_note(layout: CorpusLayout) -> str:
    """Return the note a generated command skill carries.

    It names the installed directory of every cited corpus directory; an empty
    layout yields a note that says no support files are installed.

    Returns:
        The note's text, starting with a blank line and its heading.
    """
    if not layout:
        return (
            f"\n{REFERENCE_NOTE_HEADING}\n\n"
            "This install places no Apothem support files beside this skill; a "
            "repository-style reference such as `rules/...` resolves only to a "
            "project-local file with the same relative path.\n"
        )
    relative = (
        " Paths are relative to the project root."
        if any(layout.in_project(path) for _, path in layout.dirs)
        else ""
    )
    bullets = "\n".join(layout.path_lines())
    return (
        f"\n{REFERENCE_NOTE_HEADING}\n\n"
        "When this skill is installed by Apothem, resolve a repository-style "
        "reference against the installed directory for its first segment, "
        "unless a project-local file with the same relative path exists."
        f"{relative}\n\n{bullets}\n"
    )


#: Closing sentence of the shared note. The note names only the two corpus
#: folders every writer installs; a skill may also cite a folder only some
#: installs have (Codex's hooks, say), and the instruction file of such an
#: install names it in its 'Apothem support files' section.
SHARED_NOTE_TAIL: Final[str] = (
    "\n"
    "For a cited path whose first segment is not listed above, use the "
    "directory the instruction file's 'Apothem support files' section names for "
    "it, when that section lists one.\n"
)


def shared_reference_note() -> str:
    """Return the note every writer of the shared skill folders appends.

    The same bytes whoever writes it: the two user-level corpus folders, then a
    pointer to the instruction file for any other first segment.
    """
    return reference_note(shared_corpus_layout()) + SHARED_NOTE_TAIL
