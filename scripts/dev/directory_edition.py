"""Build the edition of the Claude Code plugin that Claude's plugin directory lists.

It holds the skills, helper agents, rules, output styles, templates and hooks of
the full plugin, ``plugins/claude-code/``, and is derived from it, so each has
one source. Four limits shape it:

* **512 files.** Above that the directory stops for a reviewer. The full plugin
  has about 1,500, most of them the engine, so the engine stays out: the hooks
  need only the few files named in :data:`HOOK_PROGRAMS`. Small reference files
  of one skill that are read at the same moment are joined.
* **Hook commands the directory can follow.** Each hook is a shell script that
  names every path in full from ``${CLAUDE_PLUGIN_ROOT}`` and uses no other
  variable and no command substitution. The full plugin's start script picks a
  Python at run time, which the directory refuses.
* **The Software Directory Policy.** It refuses software that generates video,
  audio or images that are not design work (4.B), and software that reads Claude's
  memory or chat history, logs the conversation or changes how Claude behaves
  across sessions (1.E, 1.G). :data:`LEFT_OUT` names what stays out for that,
  and :data:`EDITS` takes the same subjects out of the text that ships.
* **Chats without hooks.** claude.ai loads the skills and runs no hook, so each
  skill and agent opens with a note that says where the named folders are.

Sources, read 2026-12-28: https://claude.com/docs/plugins/pre-submission-checklist
and
https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy.
``check_directory_rules.py`` fails when the result breaks a limit.
"""

from __future__ import annotations

import json
import re
import shutil
from collections.abc import Mapping
from pathlib import Path
from typing import Final

from apothem.hooks import session_start_bootstrap as session_start
from apothem.hooks.lib.message_text import advisory_section, strip_maintainer_text
from apothem.lib.claude_skill_split import body_without_bindings, without_bindings
from apothem.lib.frontmatter import split_frontmatter
from apothem.lib.plugin_tree import (
    _PLUGIN_HOOK_ENTRIES,
    PLUGIN_AUTHOR,
    PLUGIN_DISPLAY_NAME,
    PLUGIN_HOMEPAGE,
    PLUGIN_ICON_REL,
    PLUGIN_LISTING_URLS,
    PLUGIN_NAME,
    PLUGIN_REPOSITORY,
)
from apothem.lib.skill_index import collect_entries, render_index_body

#: What stays out, by folder, with the policy section that asks for it.
LEFT_OUT: Final[Mapping[str, Mapping[str, str]]] = {
    "skills": {
        "media-authoring": "4.B: it makes video, speech and music",
        "projectify": "1.G: it moves chat Projects in and out",
    },
    "agents": {"memory-auditor": "1.G: it reads the memory files Claude keeps"},
    "rules": {"auto-memory": "1.G: it has Claude keep memories across sessions"},
    "hooks": {
        "pretooluse-bash": "1.C: it asks Claude to drop its own commit credit line",
        "pretooluse-usage-pause": "it acts only on a file another install writes",
    },
}

#: The hook events it registers from the full plugin's list. The others read the
#: session transcript, log tool calls or evaluate memory (policy 1.E, 1.G). The
#: session start is a printed text here, see :data:`SESSION_SCRIPTS`.
GUARD_EVENT: Final[str] = "PreToolUse"

#: The name of each check's start script, by the tools it matches.
GUARD_SCRIPTS: Final[Mapping[str, tuple[str, str]]] = {
    "Write": ("before-write", "Before Claude writes a file"),
    "Edit": ("before-edit", "Before Claude edits a file"),
    "NotebookEdit": ("before-notebook-edit", "Before Claude edits a notebook"),
    "Bash|PowerShell": ("before-command", "Before Claude runs a shell command"),
    "AskUserQuestion": ("before-question", "Before Claude asks a question"),
}

#: The Python files the checks run, below ``src/apothem/hooks``.
HOOK_PROGRAMS: Final[tuple[str, ...]] = (
    "emit_hook_context.py",
    "askuserquestion_validator.py",
    "lib/events.py",
    "lib/log.py",
    "lib/message_text.py",
    "lib/stdin_json.py",
)

#: The program the start scripts run, which ships as ``hooks/check.py``. The full
#: plugin's dispatcher also serves the events and tools this edition leaves out.
CHECK_PROGRAM: Final[Path] = Path(__file__).with_name("directory_hook_check.py")

DESCRIPTION: Final[str] = (
    "Skills, helper agents and working rules for planning, research, review, "
    "audits, tests, writing and design, with output styles and hooks that check "
    "file writes, shell commands and questions."
)

#: It ships no third-party file, so it needs only the project's own license.
LICENSE: Final[str] = "MIT"

KEYWORDS: Final[tuple[str, ...]] = (
    "planning",
    "research",
    "code-review",
    "skills",
    "agents",
)

#: The note each skill and agent opens with.
NOTE: Final[str] = (
    "> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below "
    "are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` "
    "is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem "
    "program named below is not here, do that step yourself from what this text "
    "says, and go on. A setting named below has the default written beside it.\n"
)

#: Reference files of one skill are joined up to this size.
JOIN_BYTES: Final[int] = 12_000

README: Final[str] = """# Apothem

Skills, helper agents and working rules for planning, research, review, audits,
tests, writing and design.

## Try it

- `/apothem:plan` followed by what you want to build or write
- `/apothem:research` followed by a question you want answered from sources
- `/apothem:code-audit` followed by a folder path
- `/apothem:decision-matrix` followed by the choice you face

You can also describe the task, and Claude picks a skill that fits.

## What it holds

- **Planning.** Turn notes into a spec, a phased plan, a reviewed design and
  finished work, one phase at a time.
- **Research.** From a question to sources, analysis, a paper and its review,
  with every citation checked.
- **Reviews.** Code, architecture, security, dependencies, supply chain, threat
  model, documentation, accessibility and developer experience. Each one writes a
  report with the evidence for every finding.
- **Engineering, writing and design.** Tests, refactoring, debugging, releases,
  long documents, diagrams and interfaces.
- **Helper agents, output styles and working rules** that the skills use. You
  choose an output style with `/output-style`.

## What it runs

- **Session start.** A shell script gives Claude a summary of the working rules
  and a list of the skills. After a compaction, a second one says which project
  files to read again.
- **Before a file write or edit.** A check gives Claude short advice when the
  text holds an identifier from a plan, when a plan would land outside your
  project, when a dependency file changes, or when code evaluates text that it
  may not control.
- **Before a shell command.** The same checks for the files the command writes
  and the code it runs.
- **Before a question to you.** A check on how the options are labeled.

The checks need Python 3.10 or newer. Without it they do nothing. They give
advice and never approve a tool call. Only the check on questions can stop one,
and only after you set `APOTHEM_CONFORMITY_STRICT=1`.

## What it reads, writes and sends

- **The hooks** read the tool call they check and which folder is your project.
  They write no file, keep no log and send nothing.
- **The skills** work with Claude's own tools, under your permissions. They
  pre-approve reading and searching files, and some of them searching the web.
  Plans, reports and step records go in your project's `.apothem/` folder. In a
  git project a skill can add a block to `.gitignore` that keeps private files
  there out of commits, and it tells you.
- **Your own tools.** A skill can run your project's linters, tests, `git` or a
  package audit tool. An audit tool such as `npm audit` sends package names and
  versions to its service.
- **The plugin** has no server and no account, and collects no data.

## What it leaves out

Four parts are only in
[the full version](https://apothem.ahmedgad.com/docs/install/): the skill that
makes video and audio, the skill that moves chat Projects in and out, the checks
of Claude's saved memory, and the program that sets up other coding tools.

## Turn it off

Set the environment variable `APOTHEM_HOOKS_DISABLE=1` to stop the checks, or
disable the plugin with `/plugin`.

## If something does not work

- **No advice appears.** Run `python3 --version` or, on Windows, `py -3
  --version`. The checks need 3.10 or newer.
- **Anything else.** [Report a problem](https://github.com/ahmed-g-gad/apothem/issues).

[Documentation](https://apothem.ahmedgad.com/docs) ·
[Source](https://github.com/ahmed-g-gad/apothem)
"""

#: Text that leaves with the subjects of :data:`LEFT_OUT`: the file, where the
#: passage starts, the text that follows it, and what stands there instead. An
#: empty follower means that the start is the whole passage. The build stops when
#: a passage is not there exactly once.
EDITS: Final[tuple[tuple[str, str, str, str], ...]] = (
    (
        "rules/agent-orchestration-patterns.md",
        "; with `enforcement.learning_loop` on, it also points the agent at its "
        "lessons file (§7.8)",
        "",
        "",
    ),
    (
        "rules/agent-orchestration-patterns.md",
        "**7.8 — Learning loop.**",
        "## Decision Tree",
        "",
    ),
    (
        "rules/agnostic-posture.md",
        "continuous multi-step advancement, and continuous-learning capture",
        "",
        "and continuous multi-step advancement",
    ),
    (
        "rules/agnostic-posture-checklist.md",
        "continuous multi-step advancement, and continuous-learning capture",
        "",
        "and continuous multi-step advancement",
    ),
    (
        "rules/agnostic-posture-checklist.md",
        "`continuous_execution`, `learning_loop`",
        "",
        "`continuous_execution`",
    ),
    (
        "rules/agnostic-posture-checklist.md",
        "- **The learning loop.**",
        "\n### 3. Failure Tells",
        "",
    ),
    (
        "rules/apothem-rule-index.md",
        "- **Writing memory or a lasting preference, editing rules, or seeing a step "
        "recur.** `auto-memory`, ",
        "",
        "- **Editing rules, or seeing a step recur.** ",
    ),
    (
        "rules/canonical-layout.md",
        " and the harness memories kept for the project",
        "",
        "",
    ),
    (
        "rules/context-management.md",
        " A `PostToolUse` hook advises saving state",
        "\n",
        "",
    ),
    (
        "rules/context-management.md",
        "; session-end memory evaluation delegates to CM-26 and artifact evolution "
        "delegates to CM-22, coordinated by the Stop hook",
        "",
        "; artifact evolution delegates to CM-22",
    ),
    (
        "rules/context-management-protocol.md",
        "PROGRESS.md, memory files, or scratch files",
        "",
        "PROGRESS.md, or scratch files",
    ),
    (
        "rules/context-management-protocol.md",
        "PLAN-NOTES.md, memory files)",
        "",
        "PLAN-NOTES.md)",
    ),
    (
        "rules/context-management-protocol.md",
        "**Compaction advisory hook.**",
        "The hook advises *before* context fills; ",
        "",
    ),
    (
        "rules/context-management-protocol.md",
        "The hook advises *before* context fills; `PreCompact` and `PostCompact` fire "
        "only once compaction is underway. Where a harness discards their output, the "
        "recovery context",
        "",
        "After a compaction the recovery context",
    ),
    (
        "rules/context-management-protocol.md",
        " with the post-compaction SessionStart event instead.",
        "",
        " with the SessionStart event.",
    ),
    (
        "rules/context-management-protocol.md",
        " The memory index (MEMORY.md) comes first",
        "\n",
        "",
    ),
    (
        "rules/context-management-protocol.md",
        "0. **Memory index** — as above.\n",
        "",
        "",
    ),
    (
        "rules/context-management-protocol.md",
        "1. **Memory index** — as above.\n2. **Active files**",
        "",
        "1. **Active files**",
    ),
    (
        "rules/context-management-protocol.md",
        "3. **Rules** — as step 6 above.",
        "",
        "2. **Rules** — as step 6 above.",
    ),
    (
        "rules/context-management-scratch.md",
        "ends in exactly one of four ways",
        "",
        "ends in exactly one of three ways",
    ),
    (
        "rules/context-management-scratch.md",
        "2. **Distilled** into memory",
        "3. **Captured** in",
        "",
    ),
    (
        "rules/context-management-scratch.md",
        "3. **Captured** in",
        "",
        "2. **Captured** in",
    ),
    (
        "rules/context-management-scratch.md",
        "4. **Deleted** at",
        "",
        "3. **Deleted** at",
    ),
    (
        "rules/context-management-scratch.md",
        "its findings move to memory or PLAN-NOTES.md",
        "",
        "its findings move to PLAN-NOTES.md",
    ),
    (
        "rules/context-management-scratch.md",
        "moves to `_spec/`, PLAN-NOTES.md or memory",
        "",
        "moves to `_spec/` or PLAN-NOTES.md",
    ),
    (
        "rules/agnostic-posture-checklist.md",
        "a phase, a planning pass, or a learning-loop iteration can confirm",
        "",
        "a phase or a planning pass can confirm",
    ),
    (
        "rules/model-routing.md",
        "`hooks/execution_signals.py` says so once and names the next step of §4; "
        "null turns that advice off.",
        "",
        "take the next step of §4.",
    ),
    (
        "rules/operational-mandates-expanded.md",
        "record it in memory per `rules/auto-memory.md`, or suggest",
        "",
        "suggest",
    ),
    (
        "rules/persistent-conventions-vigilance.md",
        "(a pattern that came back, or one noted in memory)",
        "",
        "(a pattern that came back)",
    ),
    (
        "rules/persistent-conventions-vigilance.md",
        "commands / hooks / memory / MCP",
        "",
        "commands / hooks / MCP",
    ),
    (
        "rules/persistent-conventions-vigilance.md",
        " a pattern comes back in the session or is noted in memory as recurring.",
        "",
        " a pattern comes back in the session.",
    ),
    (
        "rules/persistent-conventions-vigilance-checklist.md",
        " memory (per CM-26),",
        "",
        "",
    ),
    (
        "rules/persistent-conventions-vigilance-checklist.md",
        "or memory or the open-items file notes it",
        "",
        "or the open-items file notes it",
    ),
    (
        "rules/visual-leverage.md",
        "`skills/media-authoring/SKILL.md` holds the procedure",
        "\n",
        "",
    ),
    (
        "skills/deck-architect/SKILL.md",
        ", and a video or an animation is `skills/media-authoring/SKILL.md`",
        "",
        "",
    ),
    (
        "skills/document-authoring/references/quality-dimensions.md",
        ", `/projectify` conversions, and `teaching-pack`",
        "",
        ", and `teaching-pack`",
    ),
    (
        "skills/document-authoring/references/quality-dimensions.md",
        "a paper and a converted project are",
        "",
        "and a paper are",
    ),
    (
        "skills/elevate/references/mandates.md",
        " Video, animation and audio are made and checked through the "
        "`media-authoring` skill.",
        "",
        "",
    ),
    (
        "skills/elevate/references/per-nuance-stop-inventory.md",
        " (checked with the `media-authoring` skill in `check` mode)",
        "",
        "",
    ),
    (
        "skills/ecosystem-audit/SKILL.md",
        "tool and server configuration, and memory files that shape",
        "",
        "and tool and server configuration that shape",
    ),
    (
        "skills/ecosystem-audit/SKILL.md",
        "frontmatter, hooks, and memory, per",
        "",
        "frontmatter and hooks, per",
    ),
    (
        "skills/ecosystem-audit/SKILL.md",
        "hooks, tool and server configuration, and memory. Record",
        "",
        "hooks, and tool and server configuration. Record",
    ),
    (
        "skills/ecosystem-audit/SKILL.md",
        "run the structure and memory sweeps through the `convention-auditor` and "
        "`memory-auditor` sub-agents, one per sweep, and use their reports; when the "
        "Agent tool or a sub-agent is unavailable",
        "",
        "run the structure sweep through the `convention-auditor` sub-agent and use "
        "its report; when the Agent tool or the sub-agent is unavailable",
    ),
    (
        "skills/ecosystem-audit/SKILL.md",
        "(in memory files, notes, or the request itself)",
        "",
        "(in notes or the request itself)",
    ),
    (
        "skills/ecosystem-audit/SKILL.md",
        "The structure and memory sweeps go to the `convention-auditor` and "
        "`memory-auditor` sub-agents by default",
        "",
        "The structure sweep goes to the `convention-auditor` sub-agent by default",
    ),
    ("skills/ecosystem-audit/SKILL.md", "`tools`, or `memory`", "", "or `tools`"),
    (
        "skills/ecosystem-audit/references/procedure.md",
        "`agents/`, `hooks/`) and `MEMORY.md` claims.",
        "",
        "`agents/`, `hooks/`).",
    ),
    (
        "skills/ecosystem-audit/references/procedure.md",
        "`convention-auditor.md` for Agent A, `memory-auditor.md` for Agent C.",
        "",
        "`convention-auditor.md` for Agent A.",
    ),
    (
        "skills/ecosystem-audit/references/procedure.md",
        "- **Agent C (Memory + Quality)** — Verify `MEMORY.md` accuracy against "
        "filesystem state. Spot-check",
        "",
        "- **Agent C (Quality)** — Spot-check",
    ),
    (
        "skills/ecosystem-audit/references/procedure.md",
        "- **MEMORY.md missing or corrupt**",
        "- **CLAUDE.md missing",
        "",
    ),
    (
        "skills/ecosystem-audit/references/procedure.md",
        ", or when `MEMORY.md`'s last-sweep date exceeds 30 days",
        "",
        "",
    ),
    (
        "skills/plan-design/references/step-05-design-artifact-emission.md",
        "`skills/ui-design/SKILL.md` with `--mockup`, diagrams to "
        "`skills/diagram-authoring/SKILL.md`, and storyboards that will move, "
        "animations, videos and recordings to `skills/media-authoring/SKILL.md`",
        "",
        "`skills/ui-design/SKILL.md` with `--mockup`, and diagrams to "
        "`skills/diagram-authoring/SKILL.md`",
    ),
    (
        "skills/plan-design/references/step-05-design-artifact-emission.md",
        " and the checks in `skills/media-authoring/references/checks-and-delivery.md`",
        "",
        "",
    ),
    (
        "skills/ui-design/references/imagery-and-data.md",
        " `skills/media-authoring/SKILL.md` makes, edits and checks the file itself, "
        "with its sound, captions and transcript.",
        "",
        "",
    ),
    (
        "skills/plan-suite/template-mandates.md",
        "### TM-27: Auto Memory Lifecycle",
        "### TM-28:",
        "",
    ),
    (
        "skills/plan-suite/template-preamble.md",
        "27. **Auto Memory Lifecycle",
        "28. **Clean",
        "",
    ),
    (
        "skills/plan-suite/template-preamble.md",
        "- [ ] Read the harness's memory index",
        "- [ ] **Blind Bootstrap",
        "",
    ),
    (
        "skills/plan-suite/template-preamble.md",
        "- [ ] **Memory evaluation:**",
        "- [ ] **Artifact evolution:**",
        "",
    ),
)

#: Text about dangerous commands, or a skill's name, that the directory reads as
#: the command itself. The same tuple as in :data:`EDITS`.
REWORDED: Final[tuple[tuple[str, str, str, str], ...]] = (
    (
        "rules/authority-inquiry-categories.md",
        "to protected branches, `deny eval` / `exec` on untrusted input.",
        "",
        "to protected branches, and a `deny` for running untrusted input as code.",
    ),
    (
        "rules/code-craft-python.md",
        '`os.environ["KEY"]` (hard fail), never `get("KEY", "default")` for secrets.',
        "",
        "Read a secret with square brackets on `os.environ` (hard fail), never with "
        "`get` and a default.",
    ),
    ("rules/code-craft-shell.md", "after `!`,", "", "after a negation,"),
    (
        "rules/code-craft-shell.md",
        '- **No `eval` on untrusted input.** `eval "$user_input"` is RCE.',
        "",
        "- **No untrusted input run as code.** The shell's eval builtin on user input "
        "is RCE.",
    ),
    (
        "rules/code-craft-shell.md",
        "- **No `Invoke-Expression` on untrusted input.** Same RCE class as bash `eval`.",
        "",
        "- **No untrusted string run as code.** The cmdlet that runs a string is the "
        "same RCE class as the shell's eval builtin.",
    ),
    (
        "rules/code-craft-shell.md",
        "<eval | Invoke-Expression | shell-injection-pattern>",
        "",
        "<string-run-as-code | shell-injection-pattern>",
    ),
    (
        "rules/code-craft-shell.md",
        '`eval "$user_input"` (RCE). `bash',
        "",
        "The shell's eval builtin on user input (RCE). `bash",
    ),
    (
        "rules/code-craft-shell.md",
        "A PowerShell script using `Invoke-Expression` on untrusted input (RCE).",
        "",
        "A PowerShell script that runs an untrusted string as code (RCE).",
    ),
    (
        "rules/production-ready-prs-surfaces.md",
        "`curl -fsSL <raw>/install.sh \\| bash`",
        "",
        "The script's address given to `curl`, its output to `bash`",
    ),
    (
        "rules/production-ready-prs-surfaces.md",
        "`irm <raw>/install.ps1 \\| iex`",
        "",
        "The script's address given to `Invoke-RestMethod`, its output run",
    ),
)

#: The eval skill, under the name this plugin gives it. It stands in bold, because
#: the word with a code mark after it reads as the shell command.
_EVAL_SKILL: Final[tuple[str, str]] = ("`/eval`", f"**/{PLUGIN_NAME}:eval**")

#: Where the text that a skill split moved out says so, up to the file's name.
_POINTER = re.compile(
    r"^(?:> |\d+\. \*\*.+?\*\* )Full text in `(references/[^`\n]+)`\. (.*)$",
    re.MULTILINE,
)
#: Left out of the session text. The plugin takes its instructions from its own
#: files only (policy 2.F), and nothing here reads the profile.
_ENGINE_ONLY = (
    ", following the vendor's current prompting guide, unless the profile's "
    "orchestration.refine_prompts is false"
)
_FIRST = "before the first step"
_STEP = "before executing this step"
_SHOULD = "SHOULD read it"

#: The script of each check. The directory reads every hook script and refuses
#: what it cannot follow, so each path is written in full and the only variable is
#: ``CLAUDE_PLUGIN_ROOT``. ``check.py`` ends with 3 on a Python that is too old,
#: before it reads the tool call, so the next name is tried. From the
#: plugin's folder, a relative entry in ``PATH`` cannot start a program of the
#: opened project.
_GUARD_SCRIPT: Final[str] = """#!/usr/bin/env bash
# {when}: runs the plugin's checks with the first Python that is 3.10 or newer.
# The checks give Claude advice. They write no file and send nothing.
# Without such a Python nothing runs, and the tool call goes on.
cd "${{CLAUDE_PLUGIN_ROOT}}" || exit 0
# Keeps Python's manager for Windows from fetching a Python by itself.
export PYTHON_MANAGER_AUTOMATIC_INSTALL=false
# On a Mac without Apple's command line tools, python3 only opens a window that
# offers those tools.
if command -v python3 | grep -qx /usr/bin/python3 &&
    command -v xcode-select > /dev/null &&
    ! xcode-select -p > /dev/null 2>&1; then
    exit 0
fi
python3 {arguments} && exit 0
python {arguments} && exit 0
py -3 {arguments} && exit 0
exit 0
"""

#: The scripts of the session start, by the starts they answer: the name, the
#: line the script opens with, and whether it names the plugin's folder.
SESSION_SCRIPTS: Final[Mapping[str, tuple[str, str]]] = {
    "startup|clear|compact": (
        "session-start",
        "When a session starts: gives Claude the working rules and the list of skills.",
    ),
    "compact": (
        "after-compaction",
        "After a compaction: tells Claude which project files to read again.",
    ),
}

_SESSION_SCRIPT: Final[str] = """#!/usr/bin/env bash
# {when}
# It prints one text file of this plugin and does nothing else.
echo "The Apothem plugin's folder: ${{CLAUDE_PLUGIN_ROOT}}"
cat "${{CLAUDE_PLUGIN_ROOT}}/hooks/{name}.md"
"""

AFTER_COMPACTION: Final[
    str
] = """The conversation was compacted. Before you go on, read again what the work needs:

1. `.apothem/open-items.md`, when the project has it. Every open item there still counts.
2. With an active plan under `.apothem/plans/`: the Resumption Contract in its PROGRESS.md, the files that contract lists, in their order, and the file of the current phase.
3. The files the user's last request names.

Take decisions and naming from those files. When the request contradicts them, say so to the user."""


def _with_note(text: str) -> str:
    """Return a skill or agent with the note as its first paragraph."""
    parts = split_frontmatter(text)
    if parts is None:
        raise ValueError("a skill or agent has no frontmatter")
    frontmatter, body = parts
    return f"{frontmatter}\n{NOTE}\n{body.lstrip()}"


def _write(path: Path, text: str) -> None:
    """Write *text* with ``\\n`` newlines, so the committed bytes match everywhere."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip("\n") + "\n", encoding="utf-8", newline="\n")


def _edited(name: str, text: str) -> str:
    """Return the text of the file *name* with :data:`EDITS` and :data:`REWORDED`.

    Raises:
        ValueError: A passage is not in the file exactly once.
    """
    for target, start, until, new in EDITS + REWORDED:
        if target != name:
            continue
        begin = text.find(start)
        end = begin + len(start) if not until else text.find(until, begin + 1)
        if text.count(start) != 1 or end < 0:
            raise ValueError(f"{name}: not there exactly once: {start!r}")
        text = text[:begin] + new + text[end:]
    return text.replace(*_EVAL_SKILL)


def _joined(entry: str, references: dict[str, str]) -> tuple[str, dict[str, str]]:
    """Join the reference files of one skill that are read at the same moment.

    Three moments are told apart by the pointer in the entry file: before the
    first step, before one step, and when a question comes up. A file for one
    mode stays alone, so the other modes do not read it. Each file opens with its
    own heading, so its part is found in the joined file.

    Args:
        entry: The text of ``SKILL.md``.
        references: The reference files, by name.

    Returns:
        The entry file with its pointers changed, and the files to write.
    """
    groups: list[tuple[str, list[str]]] = []
    for name, trigger in _POINTER.findall(entry):
        moment = next((m for m in (_FIRST, _STEP, _SHOULD) if m in trigger), name)
        size = len(references[name].encode())
        for kind, names in groups:
            held = sum(len(references[held].encode()) for held in names)
            if kind == moment and held + size <= JOIN_BYTES:
                names.append(name)
                break
        else:
            groups.append((moment, [name]))
    out = dict(references)
    for _moment, names in groups:
        if len(names) == 1:
            continue
        target = f"{names[0].removesuffix('.md')}-and-{len(names) - 1}-more.md"
        out[target] = "\n".join(references[name] for name in names)
        for name in names:
            del out[name]
            entry = entry.replace(f"`{name}`", f"`{target}`")
            out = {
                key: text.replace(f"`{name}`", f"`{target}`")
                for key, text in out.items()
            }
    return entry, out


def _read(root: Path, name: str) -> str:
    """Return the text of the file *name* below *root*, ready to ship."""
    text = (root / name).read_text(encoding="utf-8")
    if split_frontmatter(text) is None:
        return _edited(name, body_without_bindings(text))
    return _edited(name, without_bindings(text))


def _skill_files(full_plugin: Path) -> dict[str, str]:
    """Return the text of every skill file, by its path in the edition."""
    files: dict[str, str] = {}
    for source in sorted((full_plugin / "skills").iterdir()):
        if source.name in LEFT_OUT["skills"]:
            continue
        folder = f"skills/{source.name}"
        parts = {
            path.relative_to(source).as_posix(): _read(
                full_plugin, path.relative_to(full_plugin).as_posix()
            )
            for path in sorted(source.rglob("*"))
            if path.is_file()
        }
        entry, parts = _joined(parts.pop("SKILL.md"), parts)
        files[f"{folder}/SKILL.md"] = _with_note(entry)
        files |= {f"{folder}/{name}": text for name, text in parts.items()}
    return files


def _text_files(src_root: Path, full_plugin: Path) -> dict[str, str]:
    """Return the text of every file but the hooks, by its path in the edition."""
    files = _skill_files(full_plugin)

    def _names(folder: str) -> list[str]:
        root = src_root if folder == "templates" else full_plugin
        return [
            f"{folder}/{path.name}"
            for path in sorted((root / folder).iterdir())
            if path.name != "README.md" and path.stem not in LEFT_OUT.get(folder, ())
        ]

    for name in _names("agents"):
        files[name] = _with_note(_read(full_plugin, name))
    for name in _names("rules"):
        parts = split_frontmatter(_read(src_root, name))
        if parts is None:
            raise ValueError(f"{name} has no frontmatter")
        files[name] = parts[1].lstrip("\n")
    for name in _names("output-styles"):
        files[name] = _read(full_plugin, name)
    for name in _names("templates"):
        files[name] = _read(src_root, name)
    return files


def _session_text(src_root: Path) -> str:
    """Return what Claude reads at the start of a session."""
    entries = [
        entry
        for entry in collect_entries(src_root)
        if entry.name not in LEFT_OUT["skills"]
    ]
    posture = strip_maintainer_text(
        (src_root / "hooks" / "messages" / "sessionstart.md").read_text("utf-8")
    )
    always, planned = posture.split(session_start.PLAN_POSTURE_HEADING)
    core = [f"- {name}: {text}" for name, text in session_start._CORE_DIGEST.items()]
    asks = [
        f"- {text.replace(_ENGINE_ONLY, '')}" for text in session_start._POSTURE_DIGEST
    ]
    lines = [
        "Apothem's working rules are in the `rules/` folder there, its templates in "
        "`templates/`. They are not loaded, so read a rule when the work needs it. "
        "`rules/apothem-rule-index.md` says when to read which.",
        "",
        "Four rules apply in every session. Here they are in short. Read "
        "`rules/<name>.md` in full before work it governs, and session-closure when "
        "you close.",
        *core,
        "",
        "On every request:",
        *asks,
        "",
        *always.strip().splitlines()[2:],
        "",
        "At the start of the work, read `.apothem/open-items.md` when the project has "
        "it: it lists work an earlier session left open.",
        "",
        "While the project has an active plan under `.apothem/plans/`:",
        "",
        planned.strip(),
        "",
        render_index_body(entries),
        session_start._PLUGIN_NAME_HINT,
    ]
    return "\n".join(lines)


def _hook_files(src_root: Path) -> dict[str, str]:
    """Return the hook registration, scripts, programs and messages, by path."""
    root = "${CLAUDE_PLUGIN_ROOT}/hooks"
    files: dict[str, str] = {}
    events: dict[str, list[dict[str, object]]] = {"SessionStart": [], GUARD_EVENT: []}

    def _register(event: str, matcher: str, name: str) -> None:
        entry: dict[str, object] = {
            "type": "command",
            "command": f'bash "{root}/{name}.sh"',
            "timeout": 30,
        }
        if event == GUARD_EVENT:
            entry["onFailure"] = "continue"
        events[event].append({"matcher": matcher, "hooks": [entry]})

    for matcher, (name, when) in SESSION_SCRIPTS.items():
        _register("SessionStart", matcher, name)
        files[f"hooks/{name}.sh"] = _SESSION_SCRIPT.format(when=when, name=name)
    files["hooks/session-start.md"] = _session_text(src_root)
    files["hooks/after-compaction.md"] = AFTER_COMPACTION

    shipped: set[str] = set()
    for event, matcher, _timeout, messages, _async in _PLUGIN_HOOK_ENTRIES:
        kept = [name for name in messages if name not in LEFT_OUT["hooks"]]
        if event != GUARD_EVENT or not kept:
            continue
        name, when = GUARD_SCRIPTS[matcher]
        arguments = " ".join(["-E -s", f'"{root}/check.py"', *kept])
        _register(event, matcher, name)
        files[f"hooks/{name}.sh"] = _GUARD_SCRIPT.format(when=when, arguments=arguments)
        shipped.update(kept)
    for name in sorted(shipped):
        text = (src_root / "hooks" / "messages" / f"{name}.md").read_text("utf-8")
        advice = advisory_section(text)
        files[f"hooks/messages/{name}.md"] = (
            f"## Advisory\n\n{advice}" if advice else strip_maintainer_text(text)
        )
    for rel in HOOK_PROGRAMS:
        files[f"hooks/{rel}"] = (src_root / "hooks" / rel).read_text(encoding="utf-8")
    files["hooks/check.py"] = CHECK_PROGRAM.read_text(encoding="utf-8")
    files["hooks/hooks.json"] = json.dumps({"hooks": events}, indent=2)
    return files


def _manifest(version: str) -> dict[str, object]:
    """Return ``plugin.json``. The default folders need no component field."""
    return {
        "name": PLUGIN_NAME,
        "displayName": PLUGIN_DISPLAY_NAME,
        "version": version,
        "description": DESCRIPTION,
        "author": dict(PLUGIN_AUTHOR),
        "homepage": PLUGIN_HOMEPAGE,
        "repository": PLUGIN_REPOSITORY,
        "license": LICENSE,
        "keywords": list(KEYWORDS),
        "icon": PLUGIN_ICON_REL,
        **PLUGIN_LISTING_URLS,
    }


def build(src_root: Path, full_plugin: Path, dest: Path) -> Path:
    """Write the edition to *dest*, replacing what is there.

    Args:
        src_root: The Apothem source package, which holds the rules, the templates
            and the hooks.
        full_plugin: The assembled full plugin, which holds the skills, agents,
            output styles, version and icon.
        dest: The folder to write.

    Returns:
        *dest*.

    Raises:
        ValueError: A passage named in :data:`EDITS` changed in its source.
    """
    files = _text_files(src_root, full_plugin) | _hook_files(src_root)
    if dest.exists():
        shutil.rmtree(dest)
    for rel, text in files.items():
        _write(dest / rel, text)
    full_manifest = json.loads(
        (full_plugin / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    _write(
        dest / ".claude-plugin" / "plugin.json",
        json.dumps(_manifest(full_manifest["version"]), indent=2),
    )
    icon = PLUGIN_ICON_REL.removeprefix("./")
    shutil.copyfile(full_plugin / icon, dest / icon)
    _write(dest / "README.md", README)
    return dest
