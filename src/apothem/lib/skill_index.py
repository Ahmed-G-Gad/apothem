"""Session-start skill index: a compact, build-time list of the shipped skills.

Claude Code lists every skill name in its context but drops descriptions once
the listing outgrows its character budget, starting with the least-invoked
skills. A model that no longer sees a description may not know the skill exists
for its task. The index closes that gap: one short line per domain group, naming
the skills and a few words on what each group is for, delivered once at session
start so discovery survives listing truncation.

The index is generated, not scanned at hook time. :func:`build_index_message`
reads the catalog (``skills/*/SKILL.md`` and ``commands/*.md`` frontmatter) and
renders ``hooks/messages/skill-index.md``; the committed file is held to this
generator by a drift test, and ``scripts/dev/generate_skill_index.py`` rewrites
it. The SessionStart bootstrap reads the file when it exists and injects the
model-facing text; nothing is computed in the session.

Cues come from :data:`CATALOG_CUES`, a curated map of name to domain and cue,
not from descriptions: descriptions are rewritten often, and the index must not
change when they do. A catalog name with no entry fails generation, so a new
skill cannot ship undiscoverable by omission. Stdlib-only apart from the
frontmatter probe and the built-in name list, so the generator runs from a
bare checkout.

A name Claude Code uses for its own command or skill (``plan``,
``goal``; :func:`apothem.lib.harness_builtin_names.builtin_names`) is
listed in its namespaced form, ``apothem:<name>``, with ``manual`` in its cue
when it runs only on request. Every install puts Apothem's copy under that
form, and the bare name would reach Claude Code's own feature. The form
carries no leading ``/``, so it is the same in every session.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Final

from apothem.lib.frontmatter import field_value_in_text
from apothem.lib.harness_builtin_names import builtin_names

__all__ = [
    "CATALOG_CUES",
    "DOMAINS",
    "INDEX_MAX_CHARS",
    "INDEX_MESSAGE_REL",
    "RESERVED_PREFIX",
    "IndexEntry",
    "SkillIndexError",
    "build_index_message",
    "collect_entries",
    "render_index_body",
]

#: Source-package-relative path of the generated message file.
INDEX_MESSAGE_REL: Final[Path] = Path("hooks") / "messages" / "skill-index.md"

#: Ceiling on the model-facing index text, in characters. The index costs its
#: size on every session start, so it stays near 430 tokens. 1750 leaves room
#: for the ``apothem:`` form of the names Claude Code uses itself.
INDEX_MAX_CHARS: Final[int] = 1750

#: Prefix a manual plugin skill is typed with, on both install paths. The
#: bootstrap rewrites it to a bare ``/`` only when no Claude Code settings file
#: turns an Apothem plugin on, where the skills carry no plugin namespace.
MANUAL_PREFIX: Final[str] = "/apothem:"

#: Prefix of a name Claude Code uses for its own feature. It has no leading
#: ``/``, so the bootstrap's rewrite of :data:`MANUAL_PREFIX` leaves it as is.
RESERVED_PREFIX: Final[str] = "apothem:"


def _reserved() -> frozenset[str]:
    """Return the names Claude Code uses for its own commands and skills."""
    return builtin_names("claude_code")


#: Domain groups in render order: ``(key, label, cue)``. The cue is the 3-6
#: word statement of what the group is for.
DOMAINS: Final[tuple[tuple[str, str, str], ...]] = (
    ("planning", "Planning", "specs and phased plans"),
    ("research", "Research", "question to findings"),
    ("decisions", "Decisions", "choose, schedule, allocate"),
    ("review", "Review and audit", "find and rank defects"),
    ("engineering", "Engineering", "build, test, refactor"),
    ("authoring", "Authoring and design", "documents, diagrams, UI"),
    ("operations", "Operations and release", "ship, repair, rotate"),
)

#: Curated cue map: catalog name to ``(domain key, short cue)``. An empty cue
#: means the name states its own purpose. Every shipped name needs an entry.
#: Cues stay to a few words: the whole index shares a 1,750 character cap
#: across more than seventy names, so only names that do not explain themselves
#: carry one. ``plan`` and ``research`` carry none: each stands beside its
#: ``<family>-{...}`` stages, which marks it as the whole pipeline.
CATALOG_CUES: Final[dict[str, tuple[str, str]]] = {
    # Planning
    "plan": ("planning", ""),
    "plan-spec": ("planning", ""),
    "plan-generate": ("planning", ""),
    "plan-review": ("planning", ""),
    "plan-design": ("planning", ""),
    "plan-audit": ("planning", ""),
    "plan-amend": ("planning", ""),
    "plan-status": ("planning", ""),
    "plan-execute": ("planning", "one phase"),
    "plan-verify": ("planning", ""),
    "plan-doc": ("planning", ""),
    # Research
    "research": ("research", ""),
    "research-ideate": ("research", ""),
    "research-spec": ("research", ""),
    "research-theory": ("research", ""),
    "research-sources": ("research", ""),
    "research-synthesis": ("research", ""),
    "research-design": ("research", ""),
    "research-experiment": ("research", ""),
    "research-analysis": ("research", ""),
    "research-paper": ("research", ""),
    "research-review": ("research", ""),
    "research-proposal": ("research", ""),
    "research-publish": ("research", ""),
    "research-disseminate": ("research", ""),
    "knowledge-wiki": ("research", "wiki, notes, synthesis"),
    "paper-toolkit": ("research", ""),
    "research-architect": ("research", ""),
    # Decisions: choosing, scheduling and allocating come up in any task, not
    # only in research, so they sit in their own group.
    "decision-matrix": ("decisions", "few options"),
    "optimize": ("decisions", "schedules, routes"),
    "perspectives": ("decisions", "contested question"),
    "metaheuristic-architect": ("decisions", ""),
    # Review and audit
    "audit": ("review", "all areas"),
    "code-audit": ("review", "code"),
    "architecture-review": ("review", ""),
    "a11y-audit": ("review", ""),
    "dependency-audit": ("review", ""),
    "docs-review": ("review", ""),
    "security-audit": ("review", ""),
    "supply-chain-audit": ("review", ""),
    "threat-model-audit": ("review", ""),
    "ux-review": ("review", "usability"),
    # ecosystem-audit reviews the agent setup, not the project, so its cue
    # keeps a general audit request on audit.
    "ecosystem-audit": ("review", "agent config"),
    "vuln-triage": ("review", ""),
    "academic-reviewer": ("review", ""),
    # Engineering
    "dev-toolkit": ("engineering", "debug, specs"),
    "test-suite": ("engineering", ""),
    "test-authoring": ("engineering", ""),
    "surgical-guard": ("engineering", "minimal edit"),
    "refactor-extract": ("engineering", ""),
    "eval": ("engineering", "run evals"),
    "eval-harness": ("engineering", ""),
    "prompt-engineering": ("engineering", "prompts, agent teams"),
    "dependency-upgrade": ("engineering", ""),
    "prompt-architect": ("engineering", ""),
    "software-architect": ("engineering", ""),
    # Authoring and design
    "document-authoring": ("authoring", ""),
    "diagram-authoring": ("authoring", ""),
    "media-authoring": ("authoring", "video, audio"),
    "teaching-pack": ("authoring", ""),
    "ui-design": ("authoring", ""),
    "projectify": ("authoring", "import, export chat projects"),
    "deck-architect": ("authoring", ""),
    "manuscript-architect": ("authoring", ""),
    "monograph-architect": ("authoring", ""),
    "thesis-architect": ("authoring", ""),
    # Operations and release
    "release": ("operations", "check, ship"),
    "freshify": ("operations", "clean repo"),
    "elevate": ("operations", "fix, harden"),
    "incident-runbook": ("operations", ""),
    "issue-lifecycle": ("operations", ""),
    # security-audit's description says it looks for leaked secrets, so the
    # cue sends a leaked credential to the rotation instead.
    "secret-rotation": ("operations", "leaked key"),
    "goal": ("operations", ""),
}


class SkillIndexError(RuntimeError):
    """Raised when the index cannot be generated from the catalog."""


@dataclass(frozen=True)
class IndexEntry:
    """One shipped skill as the index sees it.

    Attributes:
        name: The name the skill or command ships under.
        manual: Whether it runs only when the user types its name.
    """

    name: str
    manual: bool


def _is_true(value: str | None) -> bool:
    return (value or "").strip().lower() == "true"


def collect_entries(src_root: Path) -> list[IndexEntry]:
    """Return the shipped, listable skills in name order.

    A command ships as a skill, so the set is the union of ``skills/*/SKILL.md``
    and ``commands/*.md``. A command sharing a name with a skill is the same
    shipped skill, and the skill's frontmatter wins, as in the install. A member
    that is not user-invocable is a reference template read by path and is not
    listed. ``manual`` is true when the member sets
    ``disable-model-invocation: true``.

    Args:
        src_root: The folder that holds ``skills`` and ``commands``.

    Returns:
        One entry per shipped skill or command the model or a user can call by name.

    Raises:
        SkillIndexError: When a catalog directory is absent.
    """
    skills_dir = src_root / "skills"
    commands_dir = src_root / "commands"
    for directory in (skills_dir, commands_dir):
        if not directory.is_dir():
            raise SkillIndexError(f"catalog directory missing: {directory}")

    found: dict[str, IndexEntry | None] = {}
    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        text = skill_md.read_text(encoding="utf-8")
        name = skill_md.parent.name
        if field_value_in_text(text, "userInvocable") == "false":
            found[name] = None
            continue
        found[name] = IndexEntry(
            name, _is_true(field_value_in_text(text, "disable-model-invocation"))
        )
    for command_md in sorted(commands_dir.glob("*.md")):
        if command_md.name == "README.md" or command_md.stem in found:
            continue
        text = command_md.read_text(encoding="utf-8")
        found[command_md.stem] = IndexEntry(
            command_md.stem,
            _is_true(field_value_in_text(text, "disable-model-invocation")),
        )
    return sorted(
        (entry for entry in found.values() if entry is not None),
        key=lambda entry: entry.name,
    )


def _item(entry: IndexEntry, cue: str) -> str:
    """Return the name as the index prints it, with *cue* in parentheses."""
    if entry.name in _reserved():
        label = f"{RESERVED_PREFIX}{entry.name}"
        if entry.manual:
            cue = f"manual, {cue}" if cue else "manual"
    elif entry.manual:
        label = f"{MANUAL_PREFIX}{entry.name}"
    else:
        label = entry.name
    return f"{label} ({cue})" if cue else label


def _collapsed(names: list[str], *, by_last_word: bool) -> dict[str, str]:
    """Map each name that shares its first or last word to its joint item.

    Three or more names with the same first word render as ``family-{a,b,c}``;
    with *by_last_word*, three or more with the same last word render as
    ``{a,b,c}-kind``. The shared word is the longest repeated text in the index.
    """
    rests: dict[str, dict[str, str]] = {}
    for name in names:
        if by_last_word:
            rest, sep, word = name.rpartition("-")
        else:
            word, sep, rest = name.partition("-")
        if sep:
            rests.setdefault(word, {})[name] = rest
    items: dict[str, str] = {}
    for word, by_name in rests.items():
        if len(by_name) >= 3:
            braces = f"{{{','.join(sorted(by_name.values()))}}}"
            joint = f"{braces}-{word}" if by_last_word else f"{word}-{braces}"
            items.update(dict.fromkeys(by_name, joint))
    return items


def _group_items(members: list[IndexEntry]) -> list[str]:
    """Return the rendered items of one group, manual names last.

    Names with no cue that share a word collapse into one item
    (:func:`_collapsed`). Sharing the last word counts for manual names only:
    the model never calls those itself, so it needs no whole name to match.
    Everything else renders one item per name.
    """
    items: list[str] = []
    for manual, prefix in ((False, ""), (True, MANUAL_PREFIX)):
        kind = sorted((e for e in members if e.manual is manual), key=lambda e: e.name)
        plain = [
            e.name
            for e in kind
            if not CATALOG_CUES[e.name][1] and e.name not in _reserved()
        ]
        joint = _collapsed(plain, by_last_word=False)
        if manual:
            rest = [name for name in plain if name not in joint]
            joint |= _collapsed(rest, by_last_word=True)
        for entry in kind:
            if entry.name in joint:
                item = f"{prefix}{joint[entry.name]}"
            else:
                item = _item(entry, CATALOG_CUES[entry.name][1])
            if item not in items:
                items.append(item)
    return items


def render_index_body(entries: list[IndexEntry]) -> str:
    """Render the model-facing index text for *entries*.

    One line per domain group: the group label and cue, then its names with a
    short cue where the name does not explain itself. Manual names come last.

    Args:
        entries: The shipped skills and commands.

    Returns:
        The index text without a final newline.

    Raises:
        SkillIndexError: When a name has no cue-map entry, or the text exceeds
            :data:`INDEX_MAX_CHARS`.
    """
    unmapped = sorted(e.name for e in entries if e.name not in CATALOG_CUES)
    if unmapped:
        raise SkillIndexError(
            "skills missing from CATALOG_CUES in apothem/lib/skill_index.py: "
            + ", ".join(unmapped)
        )
    # The blank line keeps the header alone in the first paragraph, which the
    # reference inventory uses as the message's one-line description.
    lines = [f"Skills by task. {MANUAL_PREFIX}name = manual, run only on request.", ""]
    for key, label, group_cue in DOMAINS:
        members = [e for e in entries if CATALOG_CUES[e.name][0] == key]
        if members:
            lines.append(f"{label} ({group_cue}): {', '.join(_group_items(members))}")
    body = "\n".join(lines)
    if len(body) > INDEX_MAX_CHARS:
        raise SkillIndexError(
            f"skill index is {len(body)} characters; the cap is {INDEX_MAX_CHARS}"
        )
    return body


def build_index_message(src_root: Path) -> str:
    """Return the full text of ``hooks/messages/skill-index.md``.

    The message keeps the file shape of the other hook messages: the
    model-facing body and a closing ``## Bindings`` section, with a
    generated-file notice between body and Bindings. The notice follows the body
    because the reference inventory takes a message's description from its first
    line. The emitters strip the comments and the Bindings section before the
    text reaches the model.

    Args:
        src_root: The folder that holds ``skills`` and ``commands``.

    Returns:
        The file's text, ending in a newline.

    Raises:
        SkillIndexError: A catalog folder is absent, a name has no cue, or the index is
            over its size cap.
    """
    body = render_index_body(collect_entries(src_root))
    return (
        f"{body}\n"
        "\n"
        "<!-- Generated by scripts/dev/generate_skill_index.py from the skill and"
        " command catalog; do not edit by hand. -->\n"
        "\n"
        "## Bindings\n"
        "\n"
        "- **Drives →** The session-start skill index: the shipped skills"
        " grouped by task, so discovery survives skill-listing truncation."
        " `hooks/session_start_bootstrap.py` (the handler that injects it).\n"
        "- **Established by ↑** `lib/skill_index.py` (the generator and its"
        " curated cue map) and the SessionStart registration in"
        " `hooks/hooks.json`.\n"
        "- **Cross-bound with ↔** `hooks/messages/sessionstart.md` (the"
        " standing posture this index travels beside).\n"
    )
