"""Unit tests for the plugin source-tree assembler and manifest generator."""

from __future__ import annotations

import json
import re
from pathlib import Path

import jsonschema
import pytest
import yaml

from apothem.harnesses._shared.install_driver_layout import (
    harness_layout,
    reference_note,
)
from apothem.harnesses._shared.install_driver_skill_emission import (
    claude_code_command_skill_files,
    claude_code_skill_text,
)
from apothem.lib.plugin_tree import (
    PLUGIN_ICON_REL,
    PluginAssemblyError,
    assemble_plugin_tree,
    build_plugin_hooks_json,
    build_plugin_manifest,
    default_icon_source,
)

_REPO_ROOT = Path(__file__).resolve().parents[2]
_SRC_ROOT = _REPO_ROOT / "src" / "apothem"
_SCHEMA_PATH = _SRC_ROOT / "schemas" / "plugin.schema.json"


def _schema() -> dict[str, object]:
    return json.loads(_SCHEMA_PATH.read_text(encoding="utf-8"))


def test_build_manifest_validates_against_schema() -> None:
    manifest = build_plugin_manifest(_SRC_ROOT)
    jsonschema.validate(instance=manifest, schema=_schema())


def test_build_manifest_name_is_apothem() -> None:
    manifest = build_plugin_manifest(_SRC_ROOT)
    assert manifest["name"] == "apothem"


def test_build_manifest_carries_listing_fields() -> None:
    """displayName plus the https listing links Anthropic's directory reads."""
    manifest = build_plugin_manifest(_SRC_ROOT)
    assert manifest["displayName"] == "Apothem"
    for key in ("documentationUrl", "supportUrl"):
        value = manifest[key]
        assert isinstance(value, str)
        assert value.startswith("https://"), f"{key} must be an https:// URL"


@pytest.mark.parametrize(
    "key",
    [
        "documentationUrl",
        "supportUrl",
        "privacyPolicyUrl",
        "termsOfServiceUrl",
    ],
)
def test_schema_requires_https_listing_urls(key: str) -> None:
    manifest = build_plugin_manifest(_SRC_ROOT)
    manifest[key] = "http://example.com/page"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(instance=manifest, schema=_schema())


def test_build_manifest_arrays_non_empty_and_sorted() -> None:
    manifest = build_plugin_manifest(_SRC_ROOT)
    for key in ("agents", "skills"):
        members = manifest[key]
        assert isinstance(members, list)
        assert members, f"{key} array must be non-empty"
        assert members == sorted(members), f"{key} array must be sorted"


def test_assembled_manifest_declares_no_commands() -> None:
    """The commands ship as skills, so the assembled layout has no array."""
    assert "commands" not in build_plugin_manifest(_SRC_ROOT)


def test_nested_manifest_keeps_the_sorted_commands_array() -> None:
    manifest = build_plugin_manifest(_SRC_ROOT, catalog_prefix="./src/apothem/")
    commands = manifest["commands"]
    assert isinstance(commands, list)
    assert commands
    assert commands == sorted(commands)


def test_build_manifest_component_paths_are_plugin_root_relative() -> None:
    manifest = build_plugin_manifest(_SRC_ROOT)
    for key in ("agents", "skills"):
        members = manifest[key]
        assert isinstance(members, list)
        for path in members:
            assert isinstance(path, str)
            assert path.startswith("./"), f"{key} path {path!r} must start with ./"
    assert manifest["skills"] == ["./skills/"]


def test_build_manifest_excludes_documentation_files() -> None:
    nested = build_plugin_manifest(_SRC_ROOT, catalog_prefix="./src/apothem/")
    assembled = build_plugin_manifest(_SRC_ROOT)
    for manifest, keys in ((nested, ("commands", "agents")), (assembled, ("agents",))):
        for key in keys:
            members = manifest[key]
            assert isinstance(members, list)
            for path in members:
                assert not path.endswith("README.md"), f"doc file leaked into {key}"
                assert not path.endswith("AGENTS.md"), f"doc file leaked into {key}"


def test_build_manifest_repo_layout_prefix() -> None:
    manifest = build_plugin_manifest(_SRC_ROOT, catalog_prefix="./src/apothem/")
    commands = manifest["commands"]
    assert isinstance(commands, list)
    assert all(path.startswith("./src/apothem/commands/") for path in commands)
    assert manifest["skills"] == ["./src/apothem/skills/"]


def test_build_manifest_addresses_default_command_dir() -> None:
    """The repo-root manifest lists ./commands/ to suppress the Claude Code
    "default commands/ folder is ignored" note (the bare ./commands/ at the
    plugin root is the Gemini / Qwen extensions' TOML command folder)."""
    manifest = build_plugin_manifest(
        _SRC_ROOT,
        catalog_prefix="./src/apothem/",
        address_default_command_dir=True,
    )
    commands = manifest["commands"]
    assert isinstance(commands, list)
    assert commands[0] == "./commands/", "default ./commands/ must be addressed first"
    assert all(path.startswith("./src/apothem/commands/") for path in commands[1:]), (
        "every other command path keeps the nested prefix"
    )


def test_build_manifest_version_override() -> None:
    manifest = build_plugin_manifest(_SRC_ROOT, version="9.8.7")
    assert manifest["version"] == "9.8.7"


def test_build_manifest_missing_catalog_dir_raises(tmp_path: Path) -> None:
    with pytest.raises(PluginAssemblyError, match="skills"):
        build_plugin_manifest(tmp_path)


def test_assemble_produces_layout_contract(tmp_path: Path) -> None:
    dest = tmp_path / "plugin_root"
    result = assemble_plugin_tree(_SRC_ROOT, dest)
    assert result == dest

    manifest_path = dest / ".claude-plugin" / "plugin.json"
    assert manifest_path.is_file()
    jsonschema.validate(
        instance=json.loads(manifest_path.read_text(encoding="utf-8")),
        schema=_schema(),
    )

    assert (dest / "lib" / "apothem" / "__init__.py").is_file()
    assert (dest / "lib" / "apothem_lib.py").is_file()
    assert (dest / "lib" / "apothem" / "_vendor").is_dir()

    for name in ("skills", "agents", "rules", "hooks", "output-styles"):
        assert (dest / name).is_dir(), f"catalog dir {name} missing"
    assert not (dest / "commands").exists(), "commands ship as skills"


def test_assemble_shim_reexports_public_api(tmp_path: Path) -> None:
    dest = tmp_path / "plugin_root"
    assemble_plugin_tree(_SRC_ROOT, dest)
    shim = (dest / "lib" / "apothem_lib.py").read_text(encoding="utf-8")
    assert "from apothem.lib import profile, propagation, reporter" in shim
    assert "from apothem import harnesses as adapters" in shim


def test_assemble_is_idempotent(tmp_path: Path) -> None:
    dest = tmp_path / "plugin_root"
    assemble_plugin_tree(_SRC_ROOT, dest)
    first = json.loads(
        (dest / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    # Second run must not raise and must yield a stable manifest.
    assemble_plugin_tree(_SRC_ROOT, dest)
    second = json.loads(
        (dest / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    assert first == second
    assert (dest / "lib" / "apothem" / "__init__.py").is_file()


@pytest.fixture(scope="module")
def assembled(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return assemble_plugin_tree(
        _SRC_ROOT, tmp_path_factory.mktemp("assembled") / "plugin"
    )


def _command_stems() -> list[str]:
    return sorted(
        p.stem for p in (_SRC_ROOT / "commands").glob("*.md") if p.name != "README.md"
    )


def _native_stems() -> set[str]:
    return {p.parent.name for p in (_SRC_ROOT / "skills").glob("*/SKILL.md")}


def test_assemble_ships_each_command_as_a_split_skill(assembled: Path) -> None:
    native = _native_stems()
    emitted = [stem for stem in _command_stems() if stem not in native]
    assert emitted, "no command would be compared"
    for stem in emitted:
        source = (_SRC_ROOT / "commands" / f"{stem}.md").read_text(encoding="utf-8")
        files = claude_code_command_skill_files(source)
        for rel, text in files.items():
            on_disk = assembled / "skills" / stem / rel
            assert on_disk.read_bytes() == text.encode("utf-8"), (stem, rel)
        skill_dir = assembled / "skills" / stem
        shipped = {
            p.relative_to(skill_dir).as_posix()
            for p in skill_dir.rglob("*")
            if p.is_file()
        }
        assert shipped == set(files), stem


def test_assemble_keeps_the_native_skill_of_a_shadowed_command(assembled: Path) -> None:
    for stem in sorted(set(_command_stems()) & _native_stems()):
        source = (_SRC_ROOT / "skills" / stem / "SKILL.md").read_text(encoding="utf-8")
        shipped = (assembled / "skills" / stem / "SKILL.md").read_text(encoding="utf-8")
        assert shipped == claude_code_skill_text(source), stem
        assert "Full text in `references/" not in shipped, stem


def test_assemble_writes_a_reference_file_per_pointer(assembled: Path) -> None:
    for skill in sorted((assembled / "skills").glob("*/SKILL.md")):
        text = skill.read_text(encoding="utf-8")
        for rel in re.findall(r"Full text in `(references/[^`]+)`", text):
            reference = skill.parent / rel
            assert reference.read_text(encoding="utf-8").endswith("\n")


def test_assemble_leaves_no_commands_folder_and_removes_a_stale_one(
    tmp_path: Path,
) -> None:
    dest = tmp_path / "plugin_root"
    (dest / "commands").mkdir(parents=True)
    (dest / "commands" / "stale.md").write_text("stale\n", encoding="utf-8")
    assemble_plugin_tree(_SRC_ROOT, dest)
    assert not (dest / "commands").exists()
    manifest = json.loads(
        (dest / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    assert "commands" not in manifest
    assert manifest["skills"] == ["./skills/"]


def test_assemble_command_skills_are_idempotent(tmp_path: Path) -> None:
    dest = tmp_path / "plugin_root"
    assemble_plugin_tree(_SRC_ROOT, dest)
    first = {
        rel: (dest / rel).read_bytes()
        for rel in _tree_files(dest)
        if rel.startswith("skills/")
    }
    assemble_plugin_tree(_SRC_ROOT, dest)
    second = {
        rel: (dest / rel).read_bytes()
        for rel in _tree_files(dest)
        if rel.startswith("skills/")
    }
    assert first == second
    assert any("/references/" in rel for rel in first)


def test_plugin_skills_are_the_engine_skills_minus_the_note(
    assembled: Path, tmp_path: Path
) -> None:
    # `apothem install` writes the plugin with a note naming the folders it
    # installs under the Claude Code root; otherwise it is the published copy,
    # built-in names included, since both load them under the plugin prefix.
    from apothem.harnesses.claude_code import plugin as claude_plugin

    root = tmp_path / ".claude"
    claude_plugin.stage(tmp_path / "marketplace", grants=None, harness_root=root)
    note = reference_note(harness_layout("claude_code", root))
    for stem in sorted(set(_command_stems()) - _native_stems()):
        engine_dir = tmp_path / "marketplace" / "apothem" / "skills" / stem
        plugin_dir = assembled / "skills" / stem
        engine = (engine_dir / "SKILL.md").read_text(encoding="utf-8")
        assert engine.endswith(note), stem
        assert engine[: -len(note)] == (plugin_dir / "SKILL.md").read_text("utf-8"), (
            stem
        )
        for ref in sorted((plugin_dir / "references").glob("*.md")):
            assert (
                engine_dir / "references" / ref.name
            ).read_bytes() == ref.read_bytes()
        assert sorted(
            p.name for p in (engine_dir / "references").glob("*.md")
        ) == sorted(p.name for p in (plugin_dir / "references").glob("*.md"))


def test_assemble_missing_source_raises(tmp_path: Path) -> None:
    with pytest.raises(PluginAssemblyError, match="source package directory"):
        assemble_plugin_tree(tmp_path / "nonexistent", tmp_path / "dest")


def test_manifest_carries_hooks_field_assembled() -> None:
    """The assembled-tree manifest points hooks at the lib/apothem engine copy."""
    manifest = build_plugin_manifest(_SRC_ROOT)
    assert manifest["hooks"] == "./lib/apothem/hooks/hooks.json"


def test_manifest_carries_hooks_field_repo_layout() -> None:
    """The repo-root manifest points hooks at the in-tree src/apothem engine."""
    manifest = build_plugin_manifest(_SRC_ROOT, catalog_prefix="./src/apothem/")
    assert manifest["hooks"] == "./src/apothem/hooks/hooks.json"


def test_manifest_hooks_field_matches_schema_pattern() -> None:
    """The hooks field validates against the schema's leading-./ pattern."""
    manifest = build_plugin_manifest(_SRC_ROOT)
    jsonschema.validate(instance=manifest, schema=_schema())
    hooks = manifest["hooks"]
    assert isinstance(hooks, str)
    assert hooks.startswith("./")


def test_hooks_json_mirrors_engine_event_set() -> None:
    """The generated hooks.json carries the dispatch-routable event set."""
    hooks_json = build_plugin_hooks_json("lib/apothem")
    events = hooks_json["hooks"]
    assert isinstance(events, dict)
    # PreCompact and PostCompact are absent: Claude Code discards their
    # output, so the recovery context rides SessionStart(source=compact).
    assert set(events) == {
        "SessionStart",
        "PreToolUse",
        "PostToolUse",
        "PostToolUseFailure",
        "Stop",
    }


def test_hooks_json_pretooluse_matchers() -> None:
    """PreToolUse carries the five engine matchers, then the usage pause."""
    hooks_json = build_plugin_hooks_json("lib/apothem")
    events = hooks_json["hooks"]
    assert isinstance(events, dict)
    pretooluse = events["PreToolUse"]
    assert isinstance(pretooluse, list)
    matchers = [group["matcher"] for group in pretooluse]
    assert matchers == [
        "Write",
        "Edit",
        "NotebookEdit",
        "Bash|PowerShell",
        "AskUserQuestion",
        "*",
    ]


def test_hooks_json_registers_each_hook_once_through_bash() -> None:
    """Each hook is one shell-form command that invokes bash by name.

    A dual bash + powershell registration ran twice wherever both shells exist
    and errored on every call wherever one is missing; executing the stub path
    directly depended on the file's executable bit. Invoking ``bash`` keeps the
    hook independent of the tracked file mode.
    """
    hooks_json = build_plugin_hooks_json("lib/apothem")
    events = hooks_json["hooks"]
    assert isinstance(events, dict)
    for groups in events.values():
        assert isinstance(groups, list)
        for group in groups:
            commands = group["hooks"]
            assert isinstance(commands, list)
            for cmd in commands:
                assert "shell" not in cmd
                assert str(cmd["command"]).startswith('bash "${CLAUDE_PLUGIN_ROOT}/')
            names = [str(cmd["command"]).split()[-1] for cmd in commands]
            assert len(names) == len(set(names)), names


def test_hooks_json_commands_resolve_under_plugin_root() -> None:
    """Every command references the bootstrap stub under ${CLAUDE_PLUGIN_ROOT}."""
    hooks_json = build_plugin_hooks_json("lib/apothem")
    events = hooks_json["hooks"]
    assert isinstance(events, dict)
    for groups in events.values():
        assert isinstance(groups, list)
        for group in groups:
            for cmd in group["hooks"]:
                command = cmd["command"]
                assert isinstance(command, str)
                assert "${CLAUDE_PLUGIN_ROOT}/lib/apothem/hooks/lib/bootstrap.sh" in (
                    command
                )


def test_hooks_json_no_conformity_gate_entry() -> None:
    """The bootstrap-only hooks.json omits the gate.py --hook entries."""
    hooks_json = build_plugin_hooks_json("lib/apothem")
    serialized = json.dumps(hooks_json)
    assert "gate.py" not in serialized
    assert "conformity" not in serialized


def test_hooks_json_timeouts_mirror_engine() -> None:
    """Per-event timeouts mirror the engine settings.json block."""
    hooks_json = build_plugin_hooks_json("lib/apothem")
    events = hooks_json["hooks"]
    assert isinstance(events, dict)

    def _timeout(event: str) -> set[int | None]:
        groups = events[event]
        assert isinstance(groups, list)
        return {cmd.get("timeout") for group in groups for cmd in group["hooks"]}

    assert _timeout("SessionStart") == {30}
    assert _timeout("PreToolUse") == {30}
    # The async tracker carries no timeout (see the test below).
    assert _timeout("PostToolUse") == {None}
    assert _timeout("Stop") == {60}


def test_hooks_json_async_entries_carry_no_timeout() -> None:
    """An async command hook omits ``timeout``; every sync hook keeps one.

    Claude Code does not enforce ``timeout`` on a command hook run with
    ``async: true`` (https://code.claude.com/docs/en/hooks, common fields), so
    the field would promise a bound that never applies.
    """
    hooks_json = build_plugin_hooks_json("lib/apothem")
    events = hooks_json["hooks"]
    assert isinstance(events, dict)
    seen_async = False
    for groups in events.values():
        assert isinstance(groups, list)
        for group in groups:
            for cmd in group["hooks"]:
                if cmd.get("async") is True:
                    seen_async = True
                    assert "timeout" not in cmd, cmd
                else:
                    assert isinstance(cmd.get("timeout"), int), cmd
    assert seen_async, "expected the async PostToolUse tracker entry"


def test_engine_template_async_entry_keeps_its_timeout() -> None:
    """The engine template keeps ``timeout: 30`` on its async entry.

    Claude Code ignores the field on an async hook, but Grok Build and Devin Local
    import ``~/.claude/settings.json`` and run the hook synchronously, so the
    cap stays there. Every other template hook keeps an int timeout too.
    """
    template = json.loads(
        (
            _SRC_ROOT / "harnesses" / "claude_code" / "templates" / "settings.json"
        ).read_text(encoding="utf-8")
    )
    seen_async = False
    for groups in template["hooks"].values():
        for group in groups:
            for cmd in group["hooks"]:
                if cmd.get("type") != "command":
                    continue
                assert isinstance(cmd.get("timeout"), int), cmd
                if cmd.get("async") is True:
                    seen_async = True
                    assert cmd["timeout"] == 30, cmd
    assert seen_async, "expected the async PostToolUse tracker entry"


_LISTING_BUDGET_CHARS = 7_500


def test_model_invocable_skill_listing_fits_the_budget() -> None:
    """Names plus descriptions of the model-invocable plugin skills stay small.

    Claude Code lists them every session within a character budget of 1% of
    the context window, about 8,000 characters at 200K, shared with every
    other installed skill
    (https://code.claude.com/docs/en/skills#skill-descriptions-are-cut-short).
    7,500 leaves room for per-entry formatting. A skill marked
    ``disable-model-invocation: true`` is not listed and is excluded.
    """
    total = 0
    for path in sorted((_DIST_ROOT / "skills").glob("*/SKILL.md")):
        text = path.read_text(encoding="utf-8")
        fields = yaml.safe_load(text[4 : text.index("\n---\n", 4)])
        if fields.get("disable-model-invocation") is True:
            continue
        total += len(str(fields["name"])) + len(str(fields["description"]))
    assert total <= _LISTING_BUDGET_CHARS, total


def test_assemble_writes_hooks_json(tmp_path: Path) -> None:
    """The assembled tree materializes hooks.json beside the engine copy."""
    dest = tmp_path / "plugin_root"
    assemble_plugin_tree(_SRC_ROOT, dest)
    hooks_json_path = dest / "lib" / "apothem" / "hooks" / "hooks.json"
    assert hooks_json_path.is_file()
    loaded = json.loads(hooks_json_path.read_text(encoding="utf-8"))
    assert loaded == build_plugin_hooks_json("lib/apothem")


def test_committed_repo_hooks_json_matches_generator() -> None:
    """The committed src/apothem/hooks/hooks.json must not drift."""
    committed_path = _SRC_ROOT / "hooks" / "hooks.json"
    assert committed_path.is_file(), "repo-root hooks.json must exist"
    committed = json.loads(committed_path.read_text(encoding="utf-8"))
    assert committed == build_plugin_hooks_json("src/apothem")


def test_repo_root_carries_no_plugin_manifest() -> None:
    """The repository root is not a plugin, so it ships no plugin manifest.

    The marketplace installs ``plugins/claude-code``. A second manifest at the
    root was a hand-kept duplicate that no install path read, and it failed
    ``claude plugin validate --strict`` (a root ``CLAUDE.md`` is not plugin
    context). Only ``marketplace.json`` belongs in the root ``.claude-plugin``.
    """
    root_meta = _REPO_ROOT / ".claude-plugin"
    assert not (root_meta / "plugin.json").exists(), (
        "repo-root .claude-plugin/plugin.json is vestigial; the marketplace "
        "source is plugins/claude-code"
    )
    assert sorted(p.name for p in root_meta.iterdir()) == ["marketplace.json"]


def test_every_marketplace_source_carries_a_valid_manifest() -> None:
    """Each marketplace entry resolves to a directory with a valid manifest."""
    marketplace = json.loads(
        (_REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
    )
    plugins = marketplace["plugins"]
    assert plugins, "the marketplace lists no plugins"
    for entry in plugins:
        source = _REPO_ROOT / entry["source"]
        assert source.resolve() != _REPO_ROOT.resolve(), (
            f"{entry['name']}: the repository root cannot be a plugin source"
        )
        manifest = source / ".claude-plugin" / "plugin.json"
        assert manifest.is_file(), f"{entry['name']}: {manifest} is missing"
        jsonschema.validate(
            instance=json.loads(manifest.read_text(encoding="utf-8")),
            schema=_schema(),
        )


# Committed distribution tree
#
# The repository root is not a shippable plugin package: Cowork caps a plugin
# package at 5,000 files and the repo carries ~6,150, because site/ and tests/
# are 85% of it and neither is plugin content. Plugin packages have no
# exclusion mechanism, so the distribution unit is the assembled tree committed
# at plugins/claude-code/, which the marketplace points at.

_DIST_ROOT = _REPO_ROOT / "plugins" / "claude-code"

#: Cowork's documented per-plugin-package limits.
_COWORK_MAX_FILES = 5_000
_COWORK_MAX_BYTES = 200 * 1024**2


def _tree_files(root: Path) -> set[str]:
    """Return every file under ``root`` as a POSIX path relative to it."""
    return {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}


def test_assemble_prunes_catalog_doc_files(tmp_path: Path) -> None:
    """Catalog roots become discovery directories — no README/AGENTS may ship.

    Claude Code scans the default component folders directly, so a copied
    ``commands/README.md`` loads as a frontmatter-less command even though the
    manifest omits it.
    """
    dest = tmp_path / "plugin_root"
    assemble_plugin_tree(_SRC_ROOT, dest)
    for name in ("skills", "agents", "rules", "output-styles"):
        for doc in ("README.md", "AGENTS.md"):
            assert not (dest / name / doc).exists(), (
                f"{name}/{doc} leaked into the tree"
            )


def test_assemble_ships_output_styles_in_the_default_folder(tmp_path: Path) -> None:
    """Every source output style is selectable from the plugin alone.

    Claude Code scans a plugin's ``output-styles/`` folder when the manifest
    sets no ``outputStyles`` key (plugins reference, "Output styles"), so each
    style must sit there byte-for-byte and the manifest must leave the key out.
    """
    dest = tmp_path / "plugin_root"
    assemble_plugin_tree(_SRC_ROOT, dest)
    sources = sorted(
        path
        for path in (_SRC_ROOT / "output-styles").glob("*.md")
        if path.name not in {"README.md", "AGENTS.md"}
    )
    assert sources
    shipped = sorted(path.name for path in (dest / "output-styles").glob("*.md"))
    assert shipped == [path.name for path in sources]
    for source in sources:
        assert (
            dest / "output-styles" / source.name
        ).read_bytes() == source.read_bytes()
    manifest = json.loads(
        (dest / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    assert "outputStyles" not in manifest


def test_assemble_keeps_docs_nested_inside_skills(tmp_path: Path) -> None:
    """Pruning is catalog-root-only: a skill's own reference docs survive."""
    dest = tmp_path / "plugin_root"
    assemble_plugin_tree(_SRC_ROOT, dest)
    src_nested = {
        p.relative_to(_SRC_ROOT / "skills").as_posix()
        for p in (_SRC_ROOT / "skills").rglob("README.md")
        if p.parent != _SRC_ROOT / "skills"
    }
    dest_nested = {
        p.relative_to(dest / "skills").as_posix()
        for p in (dest / "skills").rglob("README.md")
        if p.parent != dest / "skills"
    }
    assert dest_nested == src_nested


#: The four files the assembler writes rather than copies. Copied files carry
#: their source bytes; only these pass through ``write_text``, so only these can
#: pick up the host's line-ending convention.
_GENERATED_FILES = (
    ".claude-plugin/plugin.json",
    "lib/apothem/hooks/hooks.json",
    "lib/apothem_lib.py",
    "README.md",
)


#: Header fields Claude Code documents for each plugin component that has a
#: header: skills (https://code.claude.com/docs/en/skills, "Frontmatter
#: reference"), plugin agents
#: (https://code.claude.com/docs/en/plugins/components, "Frontmatter fields in
#: plugin agents", ignored fields left out) and output styles
#: (https://code.claude.com/docs/en/output-styles), all retrieved 2026-12-25.
#: ``hooks`` and ``metadata`` are documented skill fields too, but they are maps:
#: a reader that shows one plain field per line cannot show them.
_HEADER_FIELDS = {
    "skills": frozenset(
        [
            "name",
            "description",
            "when_to_use",
            "argument-hint",
            "arguments",
            "disable-model-invocation",
            "user-invocable",
            "allowed-tools",
            "disallowed-tools",
            "model",
            "effort",
            "context",
            "agent",
            "background",
            "paths",
            "shell",
            "license",
            "compatibility",
        ]
    ),
    "agents": frozenset(
        [
            "name",
            "description",
            "model",
            "effort",
            "maxTurns",
            "autoCompactWindow",
            "tools",
            "disallowedTools",
            "skills",
            "memory",
            "background",
            "omitClaudeMd",
            "isolation",
            "color",
        ]
    ),
    "output-styles": frozenset(
        ["name", "description", "keep-coding-instructions", "force-for-plugin"]
    ),
}
_HEADER_LINE = re.compile(r"([A-Za-z][\w-]*): (\S.*)")


def _header_problems(rel: str, text: str) -> list[str]:
    """Return why the header of the shipped Markdown file *rel* is not plain."""
    folder = rel.split("/", 1)[0]
    is_component = folder in _HEADER_FIELDS and (
        folder != "skills" or rel.endswith("/SKILL.md")
    )
    if not text.startswith("---"):
        return ["no header"] if is_component else []
    if not is_component and folder != "lib":
        return ["a header in a file kind that has none"]
    match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    if match is None:
        return ["the header does not close"]
    lines = [_HEADER_LINE.fullmatch(line) for line in match[1].split("\n")]
    if not all(lines):
        return ["a line is not one plain `key: value`"]
    keys = [line[1] for line in lines if line]
    fields = yaml.safe_load(match[1])
    problems = []
    if len(keys) != len(set(keys)) or list(fields) != keys:
        problems.append("a key repeats or reads differently in YAML")
    if any(isinstance(v, (dict, list)) or v is None for v in fields.values()):
        problems.append("a value is not a single scalar")
    if is_component and (extra := set(keys) - _HEADER_FIELDS[folder]):
        problems.append(f"undocumented fields: {sorted(extra)}")
    if is_component and not isinstance(fields.get("description"), str):
        problems.append("description is not text")
    return problems


def test_every_shipped_header_is_plain_documented_fields() -> None:
    """The plugin directory page can show every header as fields.

    ``lib/apothem`` keeps Apothem's own keys, which its other conversions read,
    so there only the shape is held: one plain ``key: value`` per line.
    """
    found = {}
    for path in sorted(_DIST_ROOT.rglob("*.md")):
        rel = path.relative_to(_DIST_ROOT).as_posix()
        if problems := _header_problems(rel, path.read_text(encoding="utf-8")):
            found[rel] = problems
    assert not found


@pytest.mark.parametrize(
    ("rel", "header"),
    [
        ("agents/a.md", 'name: "a"\ndescription: "d"\n# why'),
        ("agents/a.md", 'name: "a"\ndescription: "d"\nversion: "1"'),
        ("skills/a/SKILL.md", 'description: "d"\nmetadata:\n  version: "1"'),
        ("skills/a/SKILL.md", 'description: "d"\nallowed-tools: [Read]'),
        ("skills/a/SKILL.md", "description: |\n  d"),
        ("skills/a/SKILL.md", 'description: "d"\ndescription: "e"'),
        ("skills/a/references/r.md", 'description: "d"'),
        ("rules/r.md", 'paths: "src/**"'),
        ("lib/apothem/agents/a.md", 'name: "a"\n# why'),
    ],
)
def test_the_header_check_finds_each_shape(rel: str, header: str) -> None:
    assert _header_problems(rel, f"---\n{header}\n---\n\nBody.\n")


def _plain_fields(text: str) -> dict[str, str] | None:
    """Read a header the way a simple page would: one ``key: value`` a line.

    Returns no fields for a file without a header and ``None`` for a header
    this reader cannot show. It knows no YAML beyond the quotes around a value.
    """
    lines = text.removeprefix("\ufeff").lstrip().splitlines()
    if not lines or lines[0].rstrip() != "---":
        return {}
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line == "---":
            return fields or None
        key, _, value = line.partition(": ")
        if not re.fullmatch(r"[A-Za-z][\w-]*", key) or key in fields:
            return None
        if not value.strip() or value[0] in "[{|>&*!#":
            return None
        quoted = len(value) > 1 and value[0] in "'\"" and value[-1] == value[0]
        fields[key] = value[1:-1] if quoted else value
    return None


def test_a_simple_reader_shows_every_shipped_header(tmp_path: Path) -> None:
    """No file of any kind in the plugin has a header a plain reader cannot show.

    Every text file is read, whatever its folder or suffix, and each value must
    also be the one a YAML reader gets.
    """
    for bad in ("a: b\n# c", "a:\n  b: c", "a: [b]", "a: |\n  b", "a: b\na: c", ""):
        assert _plain_fields(f"---\n{bad}\n---\n") is None, bad
    assert _plain_fields("---\na: b\n") is None

    dest = assemble_plugin_tree(_SRC_ROOT, tmp_path / "plugin")
    hidden, with_header, read = [], set(), set()
    for path in sorted(p for p in dest.rglob("*") if p.is_file()):
        rel = path.relative_to(dest)
        if path.suffix == ".png":
            continue
        text = path.read_text(encoding="utf-8")
        read.add(rel.parts[0])
        fields = _plain_fields(text)
        if fields:
            with_header.add(rel.parts[0])
            header = text.split("---\n", 2)[1]
            nodes = yaml.compose(header, Loader=yaml.SafeLoader).value
            if {key.value: value.value for key, value in nodes} != fields:
                fields = None
        if fields is None:
            hidden.append(rel.as_posix())
    assert not hidden
    assert with_header == {"agents", "skills", "output-styles", "lib"}
    assert read == {*with_header, "rules", "hooks", ".claude-plugin", "README.md"}


def test_readme_meets_the_directory_rules(tmp_path: Path) -> None:
    """Only the listed tree has a README; its names of settings are real ones."""
    readme = assemble_plugin_tree(_SRC_ROOT, tmp_path / "plugin") / "README.md"
    text = readme.read_text(encoding="utf-8")
    prose, install, rest = text.split("```", 2)
    assert install == (
        "text\n/plugin install apothem --marketplace ahmed-g-gad/apothem\n"
    )
    assert "```" not in rest
    assert len((prose + rest).split()) >= 40
    commands = set(re.findall(r"`/apothem:([\w-]+)`", text))
    assert len(commands) >= 3
    for name in commands:
        assert (readme.parent / "skills" / name / "SKILL.md").is_file(), name
    hooks = "".join(
        p.read_text(encoding="utf-8") for p in (_SRC_ROOT / "hooks").rglob("*.py")
    )
    assert "APOTHEM_HOOKS_DISABLE" in hooks
    assert '"pause_at_usage_percent": 90,' in hooks
    assert '"trace_exporter": "none",' in hooks
    assert not re.search(r"^\s*(?:import|from) (?:urllib|http|socket)", hooks, re.M)
    copy = assemble_plugin_tree(_SRC_ROOT, tmp_path / "copy", with_engine=False)
    assert not (copy / "README.md").exists()


def test_generated_files_use_lf_line_endings(tmp_path: Path) -> None:
    """Written files must be LF on every host, or the drift gate is unusable.

    ``write_text`` without ``newline=`` translates "\\n" to ``os.linesep``, so a
    Windows assembly emits CRLF. Git normalizes the committed bytes to LF, and
    the next Windows re-assembly then reports drift against a clone the author
    cannot reproduce locally. The drift test alone cannot catch this: both sides
    of its comparison are generated on the same host, so they always agree.
    """
    dest = tmp_path / "plugin_root"
    assemble_plugin_tree(_SRC_ROOT, dest)
    for rel in _GENERATED_FILES:
        raw = (dest / rel).read_bytes()
        assert b"\r\n" not in raw, f"{rel} carries CRLF; pass newline='\\n'"


def test_committed_dist_tree_generated_files_use_lf() -> None:
    """The committed copies carry LF, matching what a clone checks out."""
    for rel in _GENERATED_FILES:
        raw = (_DIST_ROOT / rel).read_bytes()
        assert b"\r\n" not in raw, f"committed {rel} carries CRLF"


def test_committed_dist_tree_exists() -> None:
    """The marketplace resolves ./plugins/claude-code from a clone."""
    assert (_DIST_ROOT / ".claude-plugin" / "plugin.json").is_file(), (
        "run: python scripts/dev/assemble_plugin_tree.py"
    )


def test_committed_dist_tree_matches_generator(tmp_path: Path) -> None:
    """The committed distribution tree must never drift from the generator."""
    reference = tmp_path / "claude-code"
    assemble_plugin_tree(_SRC_ROOT, reference)

    expected = _tree_files(reference)
    actual = _tree_files(_DIST_ROOT)
    assert expected == actual, (
        "plugins/claude-code has drifted; regenerate with "
        "python scripts/dev/assemble_plugin_tree.py"
    )
    differing = [
        rel
        for rel in sorted(expected)
        if (reference / rel).read_bytes() != (_DIST_ROOT / rel).read_bytes()
    ]
    assert not differing, f"content drift in {len(differing)} file(s): {differing[:5]}"


def test_committed_dist_tree_fits_cowork_limits() -> None:
    """The distribution tree must stay inside Cowork's per-package caps."""
    files = _tree_files(_DIST_ROOT)
    total = sum((_DIST_ROOT / rel).stat().st_size for rel in files)
    assert len(files) <= _COWORK_MAX_FILES, (
        f"{len(files)} files exceeds Cowork's {_COWORK_MAX_FILES}-file cap"
    )
    assert total <= _COWORK_MAX_BYTES, (
        f"{total} bytes exceeds Cowork's {_COWORK_MAX_BYTES}-byte cap"
    )


def test_marketplace_source_points_at_committed_dist_tree() -> None:
    """The marketplace must ship the scoped tree, never the repository root.

    ``"source": "./"`` makes the plugin package the whole repository, which
    installs in Claude Code (no file cap on a local clone) and fails in Cowork.
    """
    marketplace = json.loads(
        (_REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
    )
    plugins = marketplace["plugins"]
    assert isinstance(plugins, list)
    entry = next(item for item in plugins if item["name"] == "apothem")
    assert entry["source"] == "./plugins/claude-code"


# Directory-listing icon


def test_manifest_names_no_icon_unless_asked() -> None:
    assert "icon" not in build_plugin_manifest(_SRC_ROOT)
    manifest = build_plugin_manifest(_SRC_ROOT, icon=PLUGIN_ICON_REL)
    assert manifest["icon"] == "./.claude-plugin/icon.png"
    jsonschema.validate(instance=manifest, schema=_schema())


def test_full_tree_ships_the_repository_logo_as_icon(tmp_path: Path) -> None:
    """The listing icon is the 1024 px logo, copied byte for byte."""
    logo = _REPO_ROOT / "assets" / "logo-1024.png"
    assert default_icon_source(_SRC_ROOT) == logo.resolve()
    plugin = assemble_plugin_tree(_SRC_ROOT, tmp_path / "plugin")
    manifest = json.loads(
        (plugin / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    assert manifest["icon"] == PLUGIN_ICON_REL
    shipped = plugin / PLUGIN_ICON_REL.removeprefix("./")
    assert shipped.read_bytes() == logo.read_bytes()
    assert shipped.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_install_copy_carries_no_icon(tmp_path: Path) -> None:
    """The copy ``apothem install`` registers is the same from a checkout or a wheel."""
    plugin = assemble_plugin_tree(_SRC_ROOT, tmp_path / "plugin", with_engine=False)
    manifest = json.loads(
        (plugin / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    assert "icon" not in manifest
    assert not (plugin / PLUGIN_ICON_REL.removeprefix("./")).exists()


def test_explicit_icon_source_must_exist(tmp_path: Path) -> None:
    with pytest.raises(PluginAssemblyError, match="plugin icon missing"):
        assemble_plugin_tree(
            _SRC_ROOT, tmp_path / "plugin", icon_source=tmp_path / "absent.png"
        )


def test_no_icon_outside_a_checkout(tmp_path: Path) -> None:
    package = tmp_path / "site-packages" / "apothem"
    package.mkdir(parents=True)
    assert default_icon_source(package) is None


def test_assembler_script_names_the_icon_source() -> None:
    script = (_REPO_ROOT / "scripts" / "dev" / "assemble_plugin_tree.py").read_text(
        encoding="utf-8"
    )
    assert 'ICON_SOURCE = _REPO_ROOT / "assets" / "logo-1024.png"' in script
    assert script.count("icon_source=ICON_SOURCE") == 2
