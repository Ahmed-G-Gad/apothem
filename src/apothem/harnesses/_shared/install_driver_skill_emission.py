"""How each harness gets a source skill: its ``SKILL.md`` and the files beside it.

A source skill or command goes through :func:`_native_skill_emission`, which
writes the keys the harness reads and leaves out what would do harm there. A
command also becomes a skill folder here (:func:`_command_skill_files`); where
the harness reads only the first part of a long ``SKILL.md``, the rest moves to
files under ``references/``.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from pathlib import Path
from typing import Final

from apothem.lib.claude_skill_frontmatter import (
    drop_apothem_keys,
    fold_apothem_metadata,
)
from apothem.lib.claude_skill_split import (
    NOTE_RESERVE_BYTES,
    PLAIN_LEGEND,
    split_command_skill,
)
from apothem.lib.frontmatter import field_value_in_text, split_frontmatter
from apothem.lib.propagation import SHARED_EMISSION

from .install_driver_converters import _yaml_scalar
from .install_driver_layout import (
    REFERENCE_NOTE_HEADING,
    harness_layout,
    reference_note,
    shared_reference_note,
)


def _installed_reference_note(harness_name: str, install_root: Path) -> str:
    """Return the generated skill note for installed reference paths.

    The note names, for each cited corpus directory the harness installs
    (``rules/``, ``templates/``, ``schemas/``, ``hooks/``, ``conformity/``),
    the directory its manifest entry targets under *install_root*, so every
    path it names is one the install writes. The shared emission
    (:data:`SHARED_EMISSION`) names the user-level corpus folders instead, the
    same text for every writer (:func:`shared_reference_note`).
    """
    if harness_name == SHARED_EMISSION:
        return shared_reference_note()
    return reference_note(harness_layout(harness_name, install_root))


#: Codex policy file written beside a user-only skill's ``SKILL.md``. Codex
#: ignores ``disable-model-invocation``; it reads
#: ``policy.allow_implicit_invocation`` (default ``true``) from
#: ``agents/openai.yaml``, and ``false`` still allows explicit ``$skill``
#: invocation (https://learn.chatgpt.com/docs/build-skills, retrieved 2026-10-02).
_CODEX_POLICY_PATH: Final[str] = "agents/openai.yaml"
_CODEX_USER_ONLY_POLICY: Final[str] = (
    "# Written by Apothem: the skill sets disable-model-invocation: true.\n"
    "policy:\n"
    "  allow_implicit_invocation: false\n"
)


#: The key that hides a skill from the ``/`` menu, as every harness that has it
#: spells it. The source corpus writes it in camel case.
SKILL_KEY_RENAMES: Final[dict[str, str]] = {"userInvocable": "user-invocable"}


def _edit_frontmatter(text: str, edit: Callable[[str, str], str | None]) -> str:
    """Return *text* with *edit* applied to each top-level frontmatter field.

    Args:
        text: The whole skill file.
        edit: Takes a field's key and its line, and returns the line to write in its
            place, or ``None`` to leave the field out. It sees only unindented
            ``key: value`` lines, so a field it leaves out must hold one line.

    Returns:
        The rewritten text; the body and every other line are untouched.
    """
    parts = split_frontmatter(text)
    if parts is None:
        return text
    block, rest = parts
    lines: list[str] = []
    for line in block.split("\n"):
        key, sep, _ = line.partition(":")
        if not sep or key != key.strip():
            lines.append(line)
            continue
        edited = edit(key, line)
        if edited is not None:
            lines.append(edited)
    return "\n".join(lines) + rest


def _with_native_key_names(text: str) -> str:
    """Return *text* with the keys of :data:`SKILL_KEY_RENAMES` renamed."""

    def rename(key: str, line: str) -> str:
        return SKILL_KEY_RENAMES.get(key, key) + line[len(key) :]

    return _edit_frontmatter(text, rename)


def _source_disables_model_invocation(skill_text: str) -> bool:
    """Return True when *skill_text* sets ``disable-model-invocation: true``."""
    value = field_value_in_text(skill_text, "disable-model-invocation") or ""
    return value.strip().lower() == "true"


def _antigravity_skill_text(text: str) -> str:
    """Return *text* with ``user-invocable`` in the form Antigravity reads.

    Antigravity hides a skill from its ``/`` menu with ``disable-slash-command:
    true``, the opposite sense (https://antigravity.google/docs/skills, retrieved
    2026-12-27).
    """

    def hide(key: str, line: str) -> str | None:
        if key != "user-invocable":
            return line
        hidden = line.partition(":")[2].strip().lower() == "false"
        return "disable-slash-command: true" if hidden else None

    return _edit_frontmatter(text, hide)


#: What a manual-only skill's description opens with in Hermes.
HERMES_MANUAL_LEAD: Final[str] = "Only when the user asks for it: "


def _hermes_skill_text(text: str) -> str:
    """Return *text* with a manual-only skill saying so at the start.

    Hermes has no key that keeps a skill from the model. Its prompt lists the first
    60 characters of each description and asks the model to load every skill that is
    even partly relevant, so the condition has to come first
    (https://github.com/NousResearch/hermes-agent/blob/v1.1.1/agent/prompt_builder.py,
    retrieved 2026-12-27).
    """
    if not _source_disables_model_invocation(text):
        return text
    description = field_value_in_text(text, "description") or ""

    def lead(key: str, line: str) -> str:
        if key != "description" or not description:
            return line
        return f"description: {_yaml_scalar(HERMES_MANUAL_LEAD + description)}"

    return _edit_frontmatter(text, lead)


def _qwen_skill_text(text: str) -> str:
    """Return *text* without its tool list.

    In Qwen Code a skill's tool list is a grant: each entry becomes an allow rule for
    the rest of the session, and a one-shot run cannot load a skill that has one
    without a rule of its own
    (https://github.com/QwenLM/qwen-code/blob/v0.32.0/docs/users/features/headless.md,
    retrieved 2026-12-27).
    """
    return _edit_frontmatter(
        text, lambda key, line: None if key == "allowed-tools" else line
    )


#: Where the detail of a description's first sentence starts.
_DETAIL: Final[re.Pattern[str]] = re.compile(r": |; | \(")
_FIRST_REQUEST: Final[re.Pattern[str]] = re.compile(r"\bUse for '[^']+'")


def short_description(description: str) -> str:
    """Return *description* cut to what the skill does and the first request it is for.

    A description that names no request keeps its whole first sentence.

    Args:
        description: The description of a skill.

    Returns:
        The short text, which ends with a period.

    >>> short_description("Tests one unit: edges. Use for 'write tests' or 'cover x'.")
    "Tests one unit. Use for 'write tests'."
    """
    sentence = description.partition(". ")[0].rstrip(".")
    request = _FIRST_REQUEST.search(description)
    if request is None:
        return f"{sentence}."
    return f"{_DETAIL.split(sentence, maxsplit=1)[0]}. {request.group(0)}."


def _shared_skill_text(text: str) -> str:
    """Return *text* with a ``metadata`` map that holds a short description.

    Muse Code gives its list of skills 32 KB. Past that it shows only the first
    sentence of a description, which drops the request the skill is for, unless
    ``metadata.short-description`` holds a text to show instead (seen in Muse Code
    1.5.5 on 2026-12-28). Grok Build documents the same key for its list of skills
    (https://docs.grok.com/build/features/skills-plugins-marketplaces, retrieved
    2026-12-27).
    """
    description = field_value_in_text(text, "description")
    return fold_apothem_metadata(
        text,
        {"short-description": short_description(description)} if description else {},
    )


#: Harness or emission name -> what its ``SKILL.md`` needs beyond the key names.
_SKILL_REWRITES: Final[dict[str, Callable[[str], str]]] = {
    SHARED_EMISSION: _shared_skill_text,
    "antigravity": _antigravity_skill_text,
    "claude_code": drop_apothem_keys,
    "hermes": _hermes_skill_text,
    "qwen_code": _qwen_skill_text,
}


def _native_skill_emission(
    harness_name: str, skill_text: str
) -> tuple[str, dict[str, str]]:
    """Return a harness's ``SKILL.md`` text and its sidecar files.

    Every harness gets the key names of :data:`SKILL_KEY_RENAMES`, then its own
    rewrite from :data:`_SKILL_REWRITES`, when it has one. A sidecar maps a
    skill-directory-relative POSIX path to file text. The one sidecar is Codex's
    policy file for a skill that disables model invocation. It also goes with
    :data:`SHARED_EMISSION`, for the skill folders in the user home that several
    installs write, because Codex reads such a folder whether or not the Codex
    adapter is installed; every other reader ignores the file.

    Args:
        harness_name: The registry id of the harness, or :data:`SHARED_EMISSION`.
        skill_text: The source ``SKILL.md``.

    Returns:
        The text to write, and the sidecar files by path.
    """
    text = _with_native_key_names(skill_text)
    rewrite = _SKILL_REWRITES.get(harness_name)
    if rewrite is not None:
        text = rewrite(text)
    if harness_name in {
        "codex",
        SHARED_EMISSION,
    } and _source_disables_model_invocation(skill_text):
        return text, {_CODEX_POLICY_PATH: _CODEX_USER_ONLY_POLICY}
    return text, {}


def claude_code_skill_text(skill_text: str) -> str:
    """Return a source ``SKILL.md`` in the form the Claude Code plugin ships."""
    return _native_skill_emission("claude_code", skill_text)[0]


def claude_code_command_skill_files(
    source_text: str, *, note: str = ""
) -> dict[str, str]:
    """Return the files of the skill that a command becomes in Claude Code.

    ``SKILL.md`` keeps the procedure and points to files under ``references/``
    for the rest (see :func:`split_command_skill`). When nothing can move there,
    it differs from the source only in its frontmatter.

    Args:
        source_text: The command file's text.
        note: The ``## Installed Reference Paths`` note of the install root, which goes
            last. The plugin has none.

    Returns:
        Each file's path below the skill folder mapped to its text; ``SKILL.md`` is
        always there.
    """
    split = split_command_skill(claude_code_skill_text(source_text))
    return {"SKILL.md": split.skill.rstrip() + "\n" + note, **split.references}


#: The most of a ``SKILL.md`` that Antigravity puts in the context when the skill is
#: used: it cuts the rest off without a word
#: (https://antigravity.google/docs/skills, retrieved 2026-12-27).
ANTIGRAVITY_SKILL_BYTES: Final[int] = 24_000


def _command_skill_files(
    source_path: Path, *, harness_name: str, install_root: Path
) -> dict[str, bytes]:
    """Return the files of a command rendered as a native skill directory.

    Claude Code and Antigravity read only the first part of a long ``SKILL.md``, so
    for them the rest of a long command goes to files under ``references/``.
    """
    source = source_path.read_text(encoding="utf-8")
    note = (
        ""
        if REFERENCE_NOTE_HEADING in source
        else _installed_reference_note(harness_name, install_root)
    )
    if harness_name == "claude_code":
        files = claude_code_command_skill_files(source, note=note)
    elif harness_name == "antigravity":
        split = split_command_skill(
            _native_skill_emission(harness_name, source)[0],
            budget=ANTIGRAVITY_SKILL_BYTES - NOTE_RESERVE_BYTES,
            legend=PLAIN_LEGEND,
        )
        files = {"SKILL.md": split.skill.rstrip() + "\n" + note, **split.references}
    else:
        text = source if not note else source.rstrip() + "\n" + note
        text, sidecars = _native_skill_emission(harness_name, text)
        files = {"SKILL.md": text, **sidecars}
    return {name: body.encode("utf-8") for name, body in files.items()}
