"""Plugin source-tree assembler and manifest generator.

This module materializes the canonical ``.claude-plugin`` distribution unit:
a self-contained bundle of the Apothem engine plus its catalog (skills,
agents, rules, hooks; the commands ship as skills) that runs directly from the assembled tree —
the engine and its vendored dependencies import in place, and no package
installation occurs at any point.

:func:`assemble_plugin_tree` copies the ``apothem`` package verbatim into
``lib/apothem`` and writes a thin ``apothem_lib`` shim re-exporting its
public submodules; the engine is never renamed or rewritten.

The layout contract produced is::

    <plugin_root>/.claude-plugin/plugin.json
    <plugin_root>/README.md               (what the plugin runs and sends)
    <plugin_root>/lib/apothem/            (verbatim engine copy)
    <plugin_root>/lib/apothem_lib.py      (re-export shim)
    <plugin_root>/lib/apothem/_vendor/    (vendored deps, or empty .keep)
    <plugin_root>/skills|agents|hooks|rules|output-styles/  (catalog copies)
    <plugin_root>/skills/<command>/SKILL.md + references/  (split commands)
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Final

import jsonschema

from apothem.lib.claude_skill_frontmatter import drop_apothem_keys
from apothem.lib.frontmatter import split_frontmatter

#: Plugin identifier. The plugin *is* Apothem (verbatim engine reuse).
PLUGIN_NAME: Final[str] = "apothem"

#: Capability-led description embedded in the generated manifest. Names only
#: what the plugin itself delivers to Claude Code — slash-commands, agents,
#: skills, mechanical hooks, and behavioral rules referenced on-demand (the
#: SessionStart bootstrap points at the bundled rules; they are not auto-loaded
#: as always-on context plugin-alone). It deliberately omits always-on-rules
#: sync and MCP-server sync: those are engine capabilities, not plugin features.
PLUGIN_DESCRIPTION: Final[str] = (
    "Planning, research, review and audit commands, helper agents, reusable "
    "skills, safety hooks and working rules for Claude Code, with the Apothem "
    "engine that sets up the same profile in 20 AI coding tools."
)

#: Manifest metadata embedded in every generated plugin manifest.
PLUGIN_AUTHOR: Final[dict[str, str]] = {
    "name": "Ahmed G. Gad",
    "email": "me@ahmedgad.com",
    "url": "https://github.com/ahmed-g-gad",
}
PLUGIN_HOMEPAGE: Final[str] = "https://apothem.ahmedgad.com"
PLUGIN_REPOSITORY: Final[str] = "https://github.com/ahmed-g-gad/apothem"

#: Name shown in Claude Code's UI in place of the kebab-case ``name``.
PLUGIN_DISPLAY_NAME: Final[str] = "Apothem"

#: Directory-listing links. Anthropic's plugin directory reads these from
#: ``plugin.json``; Claude Code ignores them at load time. Each must be an
#: ``https://`` URL (manifest reference, "Directory listing fields",
#: retrieved 2026-12-19). They belong only in ``plugin.json``: a marketplace
#: entry that carries them fails ``claude plugin validate``.
#:
#: Hosts built on an SDK older than Claude Code 2.1.281 print "unrecognized
#: keys in plugin.json: 'documentationUrl', 'supportUrl'" and strip them; the
#: plugin still loads. Dropping the keys would silence that notice but remove
#: the listing links the directory needs, so they stay. Updating the host
#: clears the notice.
#:
#: The support link is the issue tracker SUPPORT.md routes defects and
#: questions to.
#:
#: TODO(clarify): ``privacyPolicyUrl`` and ``termsOfServiceUrl`` stay unset
#: until the user publishes those pages; their URLs cannot be derived from
#: the repository.
PLUGIN_LISTING_URLS: Final[dict[str, str]] = {
    "documentationUrl": "https://apothem.ahmedgad.com/docs",
    "supportUrl": "https://github.com/ahmed-g-gad/apothem/issues",
}
#: Directory-listing icon: the path ``plugin.json`` names, inside the plugin
#: root (manifest reference, "Directory listing fields": "the path of an image
#: file inside the plugin", retrieved 2026-12-27). The plugin directory's
#: validation asks for the icon in ``.claude-plugin/``, so that no command that
#: reads a content folder reads a picture. The assembler copies the repository's
#: 1024 px logo there; Claude Code ignores the field at load time.
PLUGIN_ICON_REL: Final[str] = "./.claude-plugin/icon.png"

#: Repository-relative source of the icon, resolved from the source package
#: (``<repo>/src/apothem`` -> ``<repo>/assets/logo-1024.png``). An installed
#: package has no ``assets/`` beside it, so its plugin copy carries no icon.
_ICON_SOURCE_REL: Final[Path] = Path("assets") / "logo-1024.png"

#: SPDX expression for the whole plugin. It ships the engine with its vendored
#: tree, including ``typing_extensions`` under PSF-2.0, so it declares the same
#: expression as the wheel (``pyproject.toml`` ``[project].license``).
PLUGIN_LICENSE: Final[str] = "MIT AND PSF-2.0"
PLUGIN_KEYWORDS: Final[tuple[str, ...]] = (
    "configuration",
    "profiles",
    "skills",
    "agents",
    "commands",
)

#: Documentation files that live beside catalog members but are never members.
_CATALOG_DOC_FILES: Final[frozenset[str]] = frozenset({"README.md", "AGENTS.md"})

#: Directory names that are pruned from the engine copy (never distributed).
_COPY_IGNORE: Final[tuple[str, ...]] = (
    "__pycache__",
    "*.pyc",
    "*.pyo",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
)

#: Catalog directory names copied from the engine source into the plugin root.
#: ``output-styles/`` is the plugin's default output-style folder: with no
#: ``outputStyles`` manifest key, Claude Code scans it, so the styles are
#: selectable plugin-alone
#: (https://code.claude.com/docs/en/plugins/manifest-reference,
#: "Output styles | output-styles/", retrieved 2026-12-22).
_CATALOG_DIRS: Final[tuple[str, ...]] = (
    "skills",
    "agents",
    "rules",
    "output-styles",
)

#: Source-relative directory of the slash-command definitions. The plugin does
#: not ship it as ``commands/``: each command becomes a skill directory under
#: ``skills/`` (see :func:`_emit_command_skills`), the form Claude Code
#: recommends for new plugin components and the only one that can carry
#: ``references/`` files (https://code.claude.com/docs/en/skills, retrieved
#: 2026-10-24). A plugin skill is invoked as ``/apothem:<name>``, as the
#: command was.
_COMMANDS_DIR: Final[str] = "commands"

#: Source-relative location of the hook message catalog.
_HOOK_MESSAGES_REL: Final[Path] = Path("hooks") / "messages"

#: Plugin-root-relative engine prefix for the assembled tree. The engine is
#: copied verbatim to ``lib/apothem`` by :func:`assemble_plugin_tree`, so the
#: bootstrap stubs, the dispatcher, and the message catalog all resolve under
#: this prefix when the plugin is installed alone from the assembled bundle.
_ASSEMBLED_ENGINE_ROOT_REL: Final[str] = "lib/apothem"

#: The hook-event block, mirrored from the engine's claude_code
#: ``settings.json`` template. Each entry is a dispatch-routable event the
#: bash bootstrap stub (``hooks/lib/bootstrap.sh``) can drive: the stub
#: self-locates a CPython interpreter and execs ``hooks/dispatch.py`` with the
#: event name and, where the event emits a Markdown context, the message file's
#: full path. Conformity-gate entries from ``settings.json``
#: (``gate.py --hook``) are intentionally NOT mirrored here: the bootstrap stub
#: drives only the dispatcher, and the gate's user-scope default applies under
#: a harness root (``~/.claude`` / ``~/.codex``), not a plugin-alone project
#: write — wiring it plugin-alone would require a CLI install. The per-event
#: timeouts and matchers track the ``settings.json`` block so the plugin-alone
#: and CLI-install postures stay coherent, except that an async entry carries
#: no timeout here: Claude Code does not enforce ``timeout`` on a command hook
#: run with ``async: true``, so the field would promise a bound that never
#: applies. The engine ``settings.json`` template keeps ``"timeout": 30`` on
#: that entry anyway: Grok Build and Devin Local import the file, run the hook
#: synchronously, and need the cap.
#:
#: ``PreCompact`` and ``PostCompact`` are not registered on Claude Code
#: surfaces: Claude Code discards both events' ``systemMessage`` and accepts no
#: ``additionalContext`` from them, so the post-compaction recovery context
#: travels on ``SessionStart`` with ``source: compact`` instead. Shell guards
#: match ``Bash|PowerShell`` so the PowerShell tool, where enabled, is covered
#: too.
#:
#: PreToolUse entries allow 30 seconds: a cold interpreter lookup on Windows
#: (``find_python.sh``) can take most of a second on its own, and a PreToolUse
#: hook that times out does not block the tool call, so the larger bound costs
#: nothing when the hook is fast. The ``*`` entry is the usage pause, which asks
#: the user before the next tool call once usage passes a pause point in the
#: profile's ``orchestration.limits``.
#:
#: Each tuple is ``(event_name, matcher, timeout_seconds, message_basenames,
#: run_async)``; ``timeout_seconds`` is ``None`` on an async entry. Every guard
#: for one matcher shares a single entry: the bootstrap passes all of its
#: messages to one dispatcher process, which reads the payload once and returns
#: one envelope, so a Write starts one interpreter rather than one per guard.
#: ``message_basenames`` is empty for events the dispatcher handles without a
#: Markdown context (``SessionStart`` runs the session-start bootstrap
#: directly). ``run_async`` marks a hook Claude Code runs in the background: the
#: compaction tracker only counts activity and its advisory may arrive on the
#: next turn, so it never delays a tool result
#: (https://code.claude.com/docs/en/hooks, "Run hooks in the background",
#: retrieved 2026-10-24).
_PLUGIN_HOOK_ENTRIES: Final[
    tuple[tuple[str, str, int | None, tuple[str, ...], bool], ...]
] = (
    ("SessionStart", "*", 30, (), False),
    (
        "PreToolUse",
        "Write",
        30,
        (
            "pretooluse-write",
            "pretooluse-write-plan-guard",
            "pretooluse-dependency-guard",
            "pretooluse-eval-guard",
        ),
        False,
    ),
    (
        "PreToolUse",
        "Edit",
        30,
        (
            "pretooluse-edit",
            "pretooluse-write-plan-guard",
            "pretooluse-dependency-guard",
            "pretooluse-eval-guard",
        ),
        False,
    ),
    (
        "PreToolUse",
        "NotebookEdit",
        30,
        ("pretooluse-notebookedit", "pretooluse-write-plan-guard"),
        False,
    ),
    (
        "PreToolUse",
        "Bash|PowerShell",
        30,
        ("pretooluse-bash", "pretooluse-bash-plan-guard", "pretooluse-eval-guard"),
        False,
    ),
    (
        "PreToolUse",
        "AskUserQuestion",
        30,
        ("pretooluse-askuserquestion-recommended",),
        False,
    ),
    ("PreToolUse", "*", 30, ("pretooluse-usage-pause",), False),
    ("PostToolUse", "*", None, ("posttooluse-proactive-compaction",), True),
    (
        "PostToolUseFailure",
        "*",
        None,
        ("posttoolusefailure-execution-signals",),
        True,
    ),
    ("Stop", "*", 60, ("stop",), False),
)

#: The thin alias shim re-exporting the engine's public submodules.
_SHIM_BODY: Final[
    str
] = '''"""Thin alias shim re-exporting the bundled Apothem engine's public API.

Importing ``apothem_lib`` makes the engine's public submodules reachable
under one flat namespace (``apothem_lib.profile``, ``apothem_lib.adapters``,
...) without requiring callers to know the bundled package layout.
"""

from __future__ import annotations

from apothem import __version__
from apothem import harnesses as adapters
from apothem.lib import profile, propagation, reporter

__all__ = [
    "__version__",
    "adapters",
    "profile",
    "propagation",
    "reporter",
]
'''

#: README at the plugin root. The plugin directory shows it as the listing's
#: description, requires at least 40 words outside code blocks, and asks that it
#: say everything the plugin runs, sends or fetches
#: (https://claude.com/docs/plugins/pre-submission-checklist, retrieved
#: 2026-12-25). A hook or command that starts to write, run or send something
#: new changes this text in the same change-set.
_PLUGIN_README: Final[str] = """# Apothem

Commands, helper agents, skills, output styles and working rules for planning,
research, review and audits.

## Install

```text
/plugin install apothem --marketplace ahmed-g-gad/apothem
```

## Try it

- `/apothem:plan` followed by what you want to build or write
- `/apothem:research` followed by a question you want answered from sources
- `/apothem:code-audit` followed by a folder path

You can also describe the task, and Claude picks a skill that fits.

## What it runs

- **Hooks.** At session start, before and after tool calls, and when a turn
  ends, a shell script runs on your machine and, when there is something to
  check, starts Python 3.10 or later. The hooks give Claude short advice and, at
  session start, a summary of the working rules and a list of the skills. If no
  Python is found, the hook says so and does nothing else.
- **What the hooks read.** The tool call, your Apothem profile, the project's
  plans, notes and memory index, and the end of the session transcript, for the
  context size and the model name.
- **A pause near a usage limit.** If you set up Apothem's status line, a hook
  asks you before work goes on past the percentage in your profile (90 by
  default). A strict check on questions Claude asks is off until you turn it on.
- **Files the hooks write.** Small counters and the path of your Python go in the
  plugin's data folder. The usage pause keeps its record in Apothem's state
  folder in your home folder. In a project that already has an `.apothem/`
  folder, a log there records the session id, tool name, time, duration, result
  and model of each tool call; `orchestration.blender: false` in your profile
  turns it off. With `enforcement.learning_loop` on (it is off by default), a
  background process also notes failed tool calls there.
- **Files the commands write.** Plans, reports and step records go under
  `.apothem/` in your project by default. Commands that change your files or run
  tools do so under your Claude Code permissions.
- **The engine.** The plugin carries the whole Apothem engine in `lib/`. It
  changes the settings of Claude Code or another tool only when one of its own
  commands, such as `apothem install`, is run.

## What it sends

- The hooks send nothing over the network.
- Step records go to an OpenTelemetry collector only if you set
  `orchestration.trace_exporter` to `otlp`. The address comes from your
  OpenTelemetry environment variables, or is this machine if you set none.
- The link checker contacts websites only with `--check-external`.
- Commands look things up with the web tools and connectors Claude has. Audit
  commands can run a package audit tool, such as `npm audit`, which sends
  package names and versions to its service.
- Commands can also use your own tools, such as `git`, under your permissions.
  `/apothem:release` asks you before it merges or publishes anything.

## Turn it off

Set the environment variable `APOTHEM_HOOKS_DISABLE=1` to silence the hooks, or
disable the plugin with `/plugin`.

[Documentation](https://apothem.ahmedgad.com/docs) ·
[Report a problem](https://github.com/ahmed-g-gad/apothem/issues)
"""


class PluginAssemblyError(RuntimeError):
    """Raised when the plugin source tree cannot be assembled.

    The message names the offending path so the caller can diagnose a
    malformed source (e.g. a missing catalog directory). The assembler
    never silently skips a malformed input.
    """


def _version_from_pyproject() -> str | None:
    """Read ``[project].version`` from the repo's ``pyproject.toml`` when present.

    The repo's own manifest must track the authoritative in-tree version
    rather than the version of whatever copy is installed in site-packages
    (an editable install can be stale). Walks upward from this module to the
    nearest ``pyproject.toml``.

    Returns:
        The declared version, or ``None`` when no ``pyproject.toml`` is found
        or it declares no project version.
    """
    for parent in Path(__file__).resolve().parents:
        candidate = parent / "pyproject.toml"
        if not candidate.is_file():
            continue
        text = candidate.read_text(encoding="utf-8")
        match = re.search(
            r"^\s*version\s*=\s*[\"']([^\"']+)[\"']", text, flags=re.MULTILINE
        )
        return match.group(1) if match else None
    return None


def _resolve_version(version: str | None) -> str:
    """Resolve the manifest version from the authoritative source.

    Precedence: an explicit argument, then the repo's ``pyproject.toml``,
    then the installed ``apothem.__version__`` as a last resort.

    Args:
        version: Explicit version, or ``None`` to resolve automatically.

    Returns:
        A ``MAJOR.MINOR.PATCH`` SemVer string.
    """
    if version is not None:
        return version
    declared = _version_from_pyproject()
    if declared is not None:
        return declared
    from apothem import __version__

    return __version__


def _enumerate_members(catalog_root: Path) -> dict[str, list[str]]:
    """Enumerate catalog members under ``catalog_root``.

    Skills are directories carrying a ``SKILL.md`` entry point (id = dirname).
    Agents, commands, and rules are flat ``*.md`` files (id = stem). Hooks are
    the hook message ``*.md`` files (id = stem). ``README.md`` and
    ``AGENTS.md`` index files are excluded — they are documentation, not
    catalog members.

    Args:
        catalog_root: The Apothem source package directory.

    Returns:
        A mapping of member kind to a sorted list of member ids.

    Raises:
        PluginAssemblyError: When a required catalog directory is absent.
    """

    def _require_dir(rel: Path) -> Path:
        path = catalog_root / rel
        if not path.is_dir():
            raise PluginAssemblyError(f"required catalog directory missing: {path}")
        return path

    skills_dir = _require_dir(Path("skills"))
    skills = sorted(
        child.name
        for child in skills_dir.iterdir()
        if child.is_dir() and (child / "SKILL.md").is_file()
    )

    def _markdown_stems(rel: Path) -> list[str]:
        directory = _require_dir(rel)
        return sorted(
            md.stem
            for md in directory.glob("*.md")
            if md.name not in _CATALOG_DOC_FILES
        )

    return {
        "skills": skills,
        "agents": _markdown_stems(Path("agents")),
        "commands": _markdown_stems(Path("commands")),
        "rules": _markdown_stems(Path("rules")),
        "hooks": _markdown_stems(_HOOK_MESSAGES_REL),
    }


def build_plugin_manifest(
    catalog_root: Path,
    *,
    version: str | None = None,
    catalog_prefix: str = "./",
    address_default_command_dir: bool = False,
    icon: str | None = None,
) -> dict[str, object]:
    """Build a Claude Code plugin manifest dict from the Apothem catalog.

    Enumerates every catalog member under ``catalog_root`` and assembles a
    manifest conforming to ``plugin.schema.json``. Commands and agents are
    declared as explicit file paths so the documentation files beside them
    are never registered as components; skills are declared as the skills
    directory (each immediate child carries a ``SKILL.md`` entry point).
    The assembled tree (``catalog_prefix == "./"``) declares no ``commands``:
    it ships each command as a skill, so only the nested layout, whose source
    commands stay in place, lists them.
    Rules and hook message contexts are engine cohorts consumed by the
    Apothem materializers, not plugin components, so they carry no manifest
    field. Output styles carry none either: the assembled tree ships them in
    the default ``output-styles/`` folder Claude Code scans when the manifest
    sets no ``outputStyles`` key. Component arrays are sorted for determinism:
    the same catalog always yields the same manifest.

    Args:
        catalog_root: The Apothem source package directory (the dir holding
            ``skills/``, ``agents/``, ``commands/``, ``rules/``, ``hooks/``).
        version: Explicit SemVer string, or ``None`` to resolve from
            ``pyproject.toml`` / ``apothem.__version__``.
        catalog_prefix: Plugin-root-relative prefix of the catalog
            directories, beginning with ``./`` — ``./`` when the catalog
            sits at the plugin root (the assembled tree), or
            ``./src/apothem/`` when the repository root is the plugin root.
        address_default_command_dir: When ``True``, prepend the plugin-root
            default ``./commands/`` directory to the ``commands`` array. The
            repository root is simultaneously this Claude Code plugin's root
            and the Gemini / Qwen extension root, so a bare ``./commands/``
            (holding the extensions' TOML passthrough command, not a Claude
            ``*.md`` command) sits at the plugin root. Claude Code v2.1.140+
            flags that default folder as "ignored" unless the manifest
            addresses it explicitly; listing it — the folder holds no
            ``*.md``, so no Claude command loads from it — suppresses the
            note while the explicit nested ``commands`` paths stay
            authoritative. Set ``True`` only when ``catalog_prefix`` is
            nested (the repository-root manifest); the assembled tree has no
            ``commands`` array.
        icon: Plugin-root-relative path of the listing icon, beginning with
            ``./``, or ``None`` to leave the ``icon`` key out. The caller
            names it only when the file exists in the tree it writes.

    Returns:
        A manifest dict validating against ``plugin.schema.json``.

    Raises:
        PluginAssemblyError: When a required catalog directory is absent.
        jsonschema.ValidationError: When the assembled manifest does not
            conform to the plugin schema.
    """
    members = _enumerate_members(catalog_root)
    command_paths = sorted(
        f"{catalog_prefix}commands/{stem}.md" for stem in members["commands"]
    )
    if address_default_command_dir:
        command_paths = ["./commands/", *command_paths]
    engine_root_rel = _engine_root_rel_for(catalog_prefix)
    manifest: dict[str, object] = {
        "name": PLUGIN_NAME,
        "displayName": PLUGIN_DISPLAY_NAME,
        "version": _resolve_version(version),
        "description": PLUGIN_DESCRIPTION,
        "author": dict(PLUGIN_AUTHOR),
        "homepage": PLUGIN_HOMEPAGE,
        "repository": PLUGIN_REPOSITORY,
        "license": PLUGIN_LICENSE,
        "keywords": list(PLUGIN_KEYWORDS),
        **({"icon": icon} if icon is not None else {}),
        **PLUGIN_LISTING_URLS,
        "commands": command_paths,
        "agents": sorted(
            f"{catalog_prefix}agents/{stem}.md" for stem in members["agents"]
        ),
        "skills": [f"{catalog_prefix}skills/"],
        "hooks": f"./{engine_root_rel}/hooks/hooks.json",
    }
    if catalog_prefix == "./":
        # The assembled tree ships its commands as skills and has no
        # ``commands/`` folder; the nested layout keeps its source commands.
        del manifest["commands"]
    _validate_manifest(manifest)
    return manifest


def default_icon_source(src_root: Path) -> Path | None:
    """Return the repository logo for *src_root*, or ``None`` outside a checkout.

    Args:
        src_root: The Apothem source package directory.

    Returns:
        ``<repo>/assets/logo-1024.png`` when *src_root* sits at
        ``<repo>/src/apothem`` and the file exists, else ``None``.
    """
    candidate = src_root.resolve().parent.parent / _ICON_SOURCE_REL
    return candidate if candidate.is_file() else None


def _engine_root_rel_for(catalog_prefix: str) -> str:
    """Map a catalog prefix to its plugin-root-relative engine prefix.

    The catalog directories and the engine sit at distinct locations in the
    two supported layouts:

    * Assembled tree (``catalog_prefix == "./"``): the catalog is at the
      plugin root, but the verbatim engine copy lives under ``lib/apothem``.
    * Repository-root manifest (``catalog_prefix == "./src/apothem/"``): the
      catalog and the engine share the ``src/apothem`` prefix.

    Args:
        catalog_prefix: The plugin-root-relative catalog prefix.

    Returns:
        The plugin-root-relative engine prefix (no leading ``./``, no
        trailing slash).
    """
    if catalog_prefix == "./":
        return _ASSEMBLED_ENGINE_ROOT_REL
    return catalog_prefix.strip("./")


def _bootstrap_command(engine_root_rel: str, suffix: str) -> str:
    """Render the ``command`` string for one plugin hook entry.

    The command runs the bash bootstrap stub under the plugin install
    directory (``${CLAUDE_PLUGIN_ROOT}``, which Claude Code substitutes and
    exports) through an explicit ``bash`` invocation. Invoking the interpreter
    by name, rather than executing the stub path, keeps the hook independent of
    the file's executable bit: a git checkout or a marketplace copy preserves
    the tracked mode, and a stub tracked without ``+x`` would otherwise exit 126
    on every call. The stub self-locates a CPython >= 3.10 interpreter and execs
    ``hooks/dispatch.py``; no CLI install or install-time ``${PYTHON_BIN}``
    substitution is required.

    Args:
        engine_root_rel: Plugin-root-relative engine prefix
            (``lib/apothem`` for the assembled tree, ``src/apothem`` for the
            repository-root manifest).
        suffix: The argument string appended after the stub path: the event
            name plus, where present, the quoted message-file path.

    Returns:
        The ``command`` string for one ``hooks.json`` command entry.
    """
    stub = f"${{CLAUDE_PLUGIN_ROOT}}/{engine_root_rel}/hooks/lib/bootstrap.sh"
    return f'bash "{stub}" {suffix}'


def _entry_command_block(
    engine_root_rel: str,
    event: str,
    timeout: int | None,
    messages: tuple[str, ...],
    run_async: bool = False,
) -> list[dict[str, object]]:
    """Return the single command hook for one plugin hook entry.

    Each dispatch-routable entry is registered exactly once, in shell form with
    Claude Code's default hook shell (``sh`` on macOS and Linux, Git Bash on
    Windows). A paired ``shell: powershell`` registration is deliberately not
    emitted: Claude Code offers no per-platform condition on a hook, so a pair
    runs twice wherever both shells exist and reports a hook error on every call
    wherever one is missing. Windows hosts without Git for Windows use the
    CLI install (``apothem install --harness claude-code``), whose hooks run
    in exec form against an install-resolved interpreter and need no shell.

    A ``PreToolUse`` entry sets ``onFailure`` to ``continue``. Left unset, a
    shell-form hook that cannot start can block the tool call on Windows
    without Git Bash; everywhere else the call goes ahead either way
    (https://code.claude.com/docs/en/hooks#block-the-action-when-a-hook-fails,
    retrieved 2026-12-25; Claude Code v2.1.295 or later).

    Args:
        engine_root_rel: Plugin-root-relative engine prefix.
        event: The hook event name (e.g. ``PreToolUse``).
        timeout: Per-entry timeout in seconds, mirrored from the engine's
            ``settings.json`` block. Left out of the entry when it is ``None``
            or when *run_async* is set, because Claude Code does not enforce a
            timeout on a command hook run with ``async: true``.
        messages: The message-file basenames (without ``.md``) the one
            dispatcher process evaluates; empty for events the dispatcher
            handles without a Markdown context.
        run_async: Emit ``"async": true`` so Claude Code runs the hook in the
            background.

    Returns:
        A one-element list holding the command-hook dict.
    """
    suffix = " ".join(
        [event]
        + [
            f'"${{CLAUDE_PLUGIN_ROOT}}/{engine_root_rel}/hooks/messages/{message}.md"'
            for message in messages
        ]
    )
    entry: dict[str, object] = {
        "type": "command",
        "command": _bootstrap_command(engine_root_rel, suffix),
    }
    if timeout is not None and not run_async:
        entry["timeout"] = timeout
    if run_async:
        entry["async"] = True
    if event == "PreToolUse":
        entry["onFailure"] = "continue"
    return [entry]


def build_plugin_hooks_json(engine_root_rel: str) -> dict[str, object]:
    """Build a Claude Code ``hooks.json`` mirroring the engine hook block.

    Produces the plugin-alone hook configuration: a ``hooks`` map keyed by
    event name, each event carrying matcher-grouped command blocks. Every
    command drives the bash bootstrap stub under ``${CLAUDE_PLUGIN_ROOT}``
    (one entry per matcher, every guard for it in one process), so the conformity nudges, the
    session bootstrap (which also carries the post-compaction recovery context
    on ``source: compact``) and the stop handler fire when the plugin is
    installed alone — without an Apothem
    CLI install or the install-time ``${PYTHON_BIN}`` / ``${HARNESS_ROOT}``
    substitution the engine ``settings.json`` relies on.

    The event set, matchers, and per-event timeouts mirror the engine's
    claude_code ``settings.json`` block (an async entry carries no timeout),
    minus the ``gate.py --hook``
    conformity entries (the bootstrap stub drives only the dispatcher, and the
    gate's scope default targets a harness root, not a plugin-alone project
    write — see ``_PLUGIN_HOOK_ENTRIES``).

    Args:
        engine_root_rel: Plugin-root-relative engine prefix —
            ``lib/apothem`` for the assembled tree (``catalog_prefix="./"``),
            or ``src/apothem`` for the repository-root manifest
            (``catalog_prefix="./src/apothem/"``).

    Returns:
        A ``hooks.json`` dict carrying the ``hooks`` event map.
    """
    # Accumulate one command-list per (event, matcher) — mirroring the engine
    # ``settings.json`` grouping. ``dict`` preserves first-seen order, so the
    # emitted event and matcher ordering is deterministic across runs.
    accumulators: dict[tuple[str, str], list[dict[str, object]]] = {}
    for event, matcher, timeout, messages, run_async in _PLUGIN_HOOK_ENTRIES:
        commands = accumulators.setdefault((event, matcher), [])
        commands.extend(
            _entry_command_block(engine_root_rel, event, timeout, messages, run_async)
        )
    events: dict[str, list[dict[str, object]]] = {}
    for (event, matcher), commands in accumulators.items():
        events.setdefault(event, []).append({"matcher": matcher, "hooks": commands})
    return {"hooks": events}


def _plugin_schema_path() -> Path:
    """Return the path to the bundled ``plugin.schema.json`` fixture."""
    return Path(__file__).resolve().parent.parent / "schemas" / "plugin.schema.json"


def _validate_manifest(manifest: dict[str, object]) -> None:
    """Validate a manifest against ``plugin.schema.json``.

    Args:
        manifest: The manifest dict to validate.

    Raises:
        jsonschema.ValidationError: When the manifest does not conform.
    """
    schema = json.loads(_plugin_schema_path().read_text(encoding="utf-8"))
    jsonschema.validate(instance=manifest, schema=schema)


def _translate_catalog_skills(skills_dir: Path) -> None:
    """Rewrite each catalog ``SKILL.md`` in Claude Code's frontmatter spelling.

    Uses the same translation as the claude_code install's ``native_skills``
    mode (imported lazily: ``lib`` does not depend on the harness package at
    import time). Files are rewritten with ``\\n`` newlines so the committed
    tree stays byte-identical across platforms.
    """
    from apothem.harnesses._shared.install_driver_skill_emission import (
        claude_code_skill_text,
    )

    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        text = skill_md.read_text(encoding="utf-8")
        translated = claude_code_skill_text(text)
        if translated != text:
            skill_md.write_text(translated, encoding="utf-8", newline="\n")


def _plain_catalog_headers(dest_root: Path) -> None:
    """Leave only fields Claude Code documents in the agent and rule headers.

    Agents lose the Apothem-only keys and any header comment. Rules lose the
    header: a plugin has no rule component, so nothing reads a field there, and
    ``apothem-rule-index.md`` says when to read each rule. Skills are handled by
    :func:`_translate_catalog_skills`; the ``lib/apothem`` engine copy keeps the
    source form, which the other harness conversions read.
    """
    for agent in sorted((dest_root / "agents").glob("*.md")):
        text = drop_apothem_keys(agent.read_text(encoding="utf-8"))
        agent.write_text(text, encoding="utf-8", newline="\n")
    for rule in sorted((dest_root / "rules").glob("*.md")):
        parts = split_frontmatter(rule.read_text(encoding="utf-8"))
        if parts is not None:
            rule.write_text(parts[1].lstrip("\n"), encoding="utf-8", newline="\n")


def _emit_command_skills(commands_dir: Path, skills_dir: Path) -> None:
    """Write each source command as a skill directory under *skills_dir*.

    The files are those of the claude_code install's ``command_skills`` mode
    (:func:`claude_code_command_skill_files`) without the ``## Installed
    Reference Paths`` note, which names a per-install root: a ``SKILL.md`` plus
    its ``references/`` files. A command whose name is already a native skill
    would keep that skill, as the install does; no name is both.
    Files are written with ``\\n`` newlines so the committed tree stays
    byte-identical across platforms.
    """
    from apothem.harnesses._shared.install_driver_skill_emission import (
        claude_code_command_skill_files,
    )

    for command in sorted(commands_dir.glob("*.md")):
        if command.name in _CATALOG_DOC_FILES:
            continue
        skill_dir = skills_dir / command.stem
        if (skill_dir / "SKILL.md").exists():
            continue
        files = claude_code_command_skill_files(command.read_text(encoding="utf-8"))
        for name, text in sorted(files.items()):
            target = skill_dir / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8", newline="\n")


def assemble_plugin_tree(
    src_root: Path,
    dest_root: Path,
    *,
    with_engine: bool = True,
    icon_source: Path | None = None,
) -> Path:
    """Materialize the canonical plugin source tree at ``dest_root``.

    Copies the Apothem engine verbatim into ``lib/apothem``,
    writes the ``apothem_lib`` re-export shim, ensures the ``_vendor``
    directory exists, copies the catalog directories, and writes the
    plugin ``README.md`` and the generated ``plugin.json``. The operation is idempotent: re-running
    overwrites the engine copy, shim, and catalog cleanly.

    With *with_engine* false only the catalog (skills, the commands as skills,
    agents, output styles) and ``plugin.json`` are written: no engine copy,
    no rules, no README, no hook message folder, and no ``hooks`` key, so the plugin
    registers no hook. That is the copy ``apothem install`` registers with
    Claude Code (see :mod:`apothem.harnesses.claude_code.plugin`), whose
    ``settings.json`` already registers the same hooks. Its skills, commands
    and agents carry the same names as the full tree's.

    The listing icon is copied to :data:`PLUGIN_ICON_REL` and named in the
    manifest when an image is found: *icon_source*, else, for the full tree
    only, the repository logo :func:`default_icon_source` finds beside a
    checkout. Without one the manifest carries no ``icon`` key.

    Args:
        src_root: The Apothem source package directory.
        dest_root: The plugin root to populate.
        with_engine: Copy the engine and register the plugin hooks.
        icon_source: The image to ship as the listing icon, or ``None`` to
            use :func:`default_icon_source` when *with_engine* is true.

    Returns:
        ``dest_root``.

    Raises:
        PluginAssemblyError: When ``src_root`` is not a directory or a
            required catalog directory is absent.
    """
    if not src_root.is_dir():
        raise PluginAssemblyError(f"source package directory missing: {src_root}")

    # The local copy ``apothem install`` registers is never listed in a
    # directory, so only the full tree looks for the repository logo; that
    # keeps an install from a checkout byte-identical to one from a wheel.
    icon_file = icon_source
    if icon_file is None and with_engine:
        icon_file = default_icon_source(src_root)
    if icon_file is not None and not icon_file.is_file():
        raise PluginAssemblyError(f"plugin icon missing: {icon_file}")

    # Build the manifest first so a malformed source fails before any write.
    manifest = build_plugin_manifest(
        src_root, icon=PLUGIN_ICON_REL if icon_file is not None else None
    )
    if not with_engine:
        del manifest["hooks"]
        _validate_manifest(manifest)

    dest_root.mkdir(parents=True, exist_ok=True)
    if icon_file is not None:
        icon_dest = dest_root / PLUGIN_ICON_REL.removeprefix("./")
        icon_dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(icon_file, icon_dest)
    if not with_engine:
        # The rules are left out too: the plugin loads none of them, and the
        # only pointer to them is the session-start hook this copy leaves out.
        _copy_catalog(
            src_root,
            dest_root,
            dirs=tuple(name for name in _CATALOG_DIRS if name != "rules"),
        )
        _write_manifest(dest_root, manifest)
        return dest_root

    # 1. Engine copy: lib/apothem (verbatim, pruned of caches).
    lib_dir = dest_root / "lib"
    lib_dir.mkdir(parents=True, exist_ok=True)
    engine_dest = lib_dir / "apothem"
    if engine_dest.exists():
        shutil.rmtree(engine_dest)
    shutil.copytree(
        src_root,
        engine_dest,
        ignore=shutil.ignore_patterns(*_COPY_IGNORE),
    )

    # 2. Vendored deps: copy src _vendor if present, else create empty .keep.
    vendor_dest = engine_dest / "_vendor"
    src_vendor = src_root / "_vendor"
    if src_vendor.is_dir():
        if vendor_dest.exists():
            shutil.rmtree(vendor_dest)
        shutil.copytree(
            src_vendor,
            vendor_dest,
            ignore=shutil.ignore_patterns(*_COPY_IGNORE),
        )
    else:
        vendor_dest.mkdir(parents=True, exist_ok=True)
        (vendor_dest / ".keep").write_text("", encoding="utf-8")

    # 3. Alias shim: lib/apothem_lib.py.
    #    newline="\n" on every generated file: the assembled tree is committed
    #    and held to this generator by a drift gate, so the output has to be
    #    byte-identical across platforms. Without it Python translates "\n" to
    #    os.linesep, git normalizes the committed bytes to LF, and a Windows
    #    re-assembly then reports drift against a clone the author cannot
    #    reproduce. Copied files are unaffected — they carry source bytes.
    (lib_dir / "apothem_lib.py").write_text(_SHIM_BODY, encoding="utf-8", newline="\n")

    # 4. Catalog dirs (see _copy_catalog).
    _copy_catalog(src_root, dest_root)

    # 5. Hook message catalog: hooks/messages copied to plugin-root hooks/.
    hooks_src = src_root / _HOOK_MESSAGES_REL
    if not hooks_src.is_dir():
        raise PluginAssemblyError(f"required catalog directory missing: {hooks_src}")
    hooks_dest = dest_root / "hooks"
    if hooks_dest.exists():
        shutil.rmtree(hooks_dest)
    shutil.copytree(
        hooks_src,
        hooks_dest,
        ignore=shutil.ignore_patterns(*_COPY_IGNORE),
    )

    # 6. Plugin hooks.json: written beside the verbatim engine copy so the
    #    bootstrap stubs, dispatcher, and message catalog all resolve under the
    #    same ``lib/apothem`` prefix the manifest's ``hooks`` field points at.
    #    The engine copy (step 1) already materialized ``lib/apothem/hooks/``,
    #    so the directory exists.
    hooks_json = build_plugin_hooks_json(_ASSEMBLED_ENGINE_ROOT_REL)
    engine_hooks_dir = engine_dest / "hooks"
    (engine_hooks_dir / "hooks.json").write_text(
        json.dumps(hooks_json, indent=2, sort_keys=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    # 7. README: only the full tree, the one a directory lists.
    (dest_root / "README.md").write_text(_PLUGIN_README, encoding="utf-8", newline="\n")

    # 8. Manifest: .claude-plugin/plugin.json.
    _write_manifest(dest_root, manifest)
    return dest_root


def _write_manifest(dest_root: Path, manifest: dict[str, object]) -> None:
    """Write *manifest* to ``<dest_root>/.claude-plugin/plugin.json``."""
    plugin_meta_dir = dest_root / ".claude-plugin"
    plugin_meta_dir.mkdir(parents=True, exist_ok=True)
    (plugin_meta_dir / "plugin.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def _copy_catalog(
    src_root: Path, dest_root: Path, *, dirs: tuple[str, ...] = _CATALOG_DIRS
) -> None:
    """Copy the catalog folders *dirs* to *dest_root* and write the commands as skills."""
    # 4. Catalog dirs: skills/agents/rules/output-styles copied to plugin root.
    #    The catalog directories become harness DISCOVERY directories at the
    #    plugin root, where every top-level entry is interpreted as a component.
    #    ``build_plugin_manifest`` already omits the directory READMEs from the
    #    manifest arrays, but Claude Code also scans the default component
    #    folders directly, so a copied ``README.md`` is still loaded — and
    #    reported as a frontmatter-less component. Prune the same doc set the
    #    manifest omits, at the catalog root only: a README nested inside a
    #    skill directory is that skill's own reference material, not a stray.
    for name in dirs:
        src_dir = src_root / name
        if not src_dir.is_dir():
            raise PluginAssemblyError(f"required catalog directory missing: {src_dir}")
        dest_dir = dest_root / name
        if dest_dir.exists():
            shutil.rmtree(dest_dir)
        shutil.copytree(
            src_dir,
            dest_dir,
            ignore=shutil.ignore_patterns(*_COPY_IGNORE),
        )
        for doc_name in _CATALOG_DOC_FILES:
            (dest_dir / doc_name).unlink(missing_ok=True)

    # 4b. Skill frontmatter: rename source keys to the spelling Claude Code
    #     reads (userInvocable -> user-invocable), as the claude_code install
    #     does. Only the plugin-root catalog changes; the lib/apothem engine
    #     copy keeps the source form.
    _translate_catalog_skills(dest_root / "skills")

    #     Agent and rule headers get the same treatment.
    _plain_catalog_headers(dest_root)

    # 4c. Commands: shipped as skills (SKILL.md plus references/), not copied
    #     to a plugin-root commands/ folder. Runs after 4b so a command that
    #     shares a name with a native skill is detected and skipped.
    commands_src = src_root / _COMMANDS_DIR
    if not commands_src.is_dir():
        raise PluginAssemblyError(f"required catalog directory missing: {commands_src}")
    commands_dest = dest_root / _COMMANDS_DIR
    if commands_dest.exists():
        shutil.rmtree(commands_dest)
    _emit_command_skills(commands_src, dest_root / "skills")
