"""Module-boundary pins for the install_driver decomposition.

These tests fail loudly if the decomposed install driver silently re-forms into
a god-object, if the public re-export surface regresses, if a concern-module
balloons past the size ceiling, or if the intra-package import graph grows a
cycle. They are the structural counterpart to the behavior-diff oracle in
``test_install_driver_behavior_diff.py`` (which pins runtime behavior).
"""

from __future__ import annotations

import ast
import io
import tokenize
from pathlib import Path

import pytest

from apothem.harnesses._shared import install_driver

SHARED = Path(install_driver.__file__).resolve().parent
SHIM = SHARED / "install_driver.py"

# The decomposition's concern-modules. Adding or removing one is a deliberate
# structural change that must update this pin.
EXPECTED_MODULES = {
    "install_driver_types",
    "install_driver_pathsafety",
    "install_driver_keys",
    "install_driver_homelink",
    "install_driver_backup",
    "install_driver_datahome",
    "install_driver_digests",
    "install_driver_written",
    "install_driver_blockfiles",
    "install_driver_blocks",
    "install_driver_blocktext",
    "install_driver_steps",
    "install_driver_viewer",
    "install_driver_outcome",
    "install_driver_evidence",
    "install_driver_expected",
    "install_driver_folders",
    "install_driver_converters",
    "install_driver_hookfile",
    "install_driver_layout",
    "install_driver_merge",
    "install_driver_tokens",
    "install_driver_jsonmerge",
    "install_driver_ownership",
    "install_driver_prior",
    "install_driver_removal",
    "install_driver_removed",
    "install_driver_reversal",
    "install_driver_retention",
    "install_driver_replaced",
    "install_driver_retire",
    "install_driver_planvalidation",
    "install_driver_prospects",
    "install_driver_preview",
    "install_driver_shared",
    "install_driver_holders",
    "install_driver_sharedback",
    "install_driver_sharedlock",
    "install_driver_skill_emission",
    "install_driver_skillguard",
    "install_driver_treeops",
    "install_driver_undo",
    "install_driver_keptlinks",
    "install_driver_apply",
    "install_driver_agent_emitters",
    "install_driver_agent_comma_tools",
    "install_driver_agent_copilot_grok_build",
    "install_driver_agent_kimi_devin",
    "install_driver_agent_kiro",
    "install_driver_agent_apply",
    "install_driver_materialize",
    "install_driver_lifecycle",
    "install_driver_verify",
}

# The most lines of code a module may hold, just above the largest one, so that
# a module growing back toward a god-object fails. Blank lines, comments and
# docstrings do not count: a module is not split because it is well described.
# The shim, which holds no code of its own, is held by its whole length.
MODULE_CODE_LINE_CEILING = 520
SHIM_LINE_CEILING = 320

_DOCUMENTED = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
_NOT_CODE = frozenset(
    {
        tokenize.COMMENT,
        tokenize.NL,
        tokenize.NEWLINE,
        tokenize.INDENT,
        tokenize.DEDENT,
        tokenize.ENDMARKER,
    }
)

# Symbols consumers reach through the shim by module-qualified or by-name access
# (public __all__ plus the internal seams adapters/tests depend on). The shim
# MUST keep all of them resolvable from its own import path.
CONSUMER_PRIVATE_SURFACE = {
    "_OUTCOMES",
    "_capability_projection_results",
    "_compensating_rollback",
    "_directory_contents_equal",
    "_dispatch_install_entry",
    "_install_lock_path",
    "_is_apothem_hook",
    "_merge_json_values",
    "_write_file_atomically",
    "_filesystem_is_case_insensitive",
    "_materialize_data_surfaces",
    "_validate_target_path",
    "_within_allowed_root",
    "project_profile_document",
    "render_content_tokens",
}

# External names the shim re-exports as module attributes for consumers that
# access install_driver.<name> (not part of __all__ but reachable).
EXTERNAL_REEXPORTS = {"install_ledger", "load_manifest", "resolve_target"}


def _concern_modules() -> dict[str, Path]:
    return {path.stem: path for path in SHARED.glob("install_driver_*.py")}


def _code_lines(source: str) -> int:
    """Count the lines that hold code, without blanks, comments and docstrings."""
    described: set[int] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, _DOCUMENTED) and ast.get_docstring(node) is not None:
            docstring = node.body[0]
            described.update(range(docstring.lineno, docstring.end_lineno + 1))
    code: set[int] = set()
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type not in _NOT_CODE:
            code.update(range(token.start[0], token.end[0] + 1))
    return len(code - described)


def test_only_code_counts_toward_the_ceiling() -> None:
    source = (
        '"""A module.\n\nMore about it.\n"""\n\n'
        "# A comment.\n"
        "def one() -> str:\n"
        '    """Return a text."""\n'
        '    return """two\n    lines"""\n'
    )
    assert _code_lines(source) == 3


def test_concern_module_set_is_pinned() -> None:
    assert set(_concern_modules()) == EXPECTED_MODULES


def test_shim_re_exports_full_public_surface() -> None:
    for name in install_driver.__all__:
        assert hasattr(install_driver, name), f"shim lost public symbol {name}"
    assert len(install_driver.__all__) == 55


def test_shim_exposes_consumer_private_surface() -> None:
    missing = sorted(
        name
        for name in CONSUMER_PRIVATE_SURFACE | EXTERNAL_REEXPORTS
        if not hasattr(install_driver, name)
    )
    assert not missing, f"shim no longer exposes consumer-reached symbols: {missing}"


def test_shim_is_a_thin_re_export_not_a_god_object() -> None:
    tree = ast.parse(SHIM.read_text(encoding="utf-8"))
    defs = [
        node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    ]
    assert not defs, (
        f"shim must hold no defs/classes (re-export only); found {[d.name for d in defs]}"
    )
    assert SHIM.read_text(encoding="utf-8").count("\n") <= SHIM_LINE_CEILING


@pytest.mark.parametrize(("stem", "path"), sorted(_concern_modules().items()))
def test_module_under_size_ceiling(stem: str, path: Path) -> None:
    lines = _code_lines(path.read_text(encoding="utf-8"))
    assert lines <= MODULE_CODE_LINE_CEILING, (
        f"{stem} grew to {lines} lines of code (ceiling {MODULE_CODE_LINE_CEILING})"
    )


def test_intra_package_import_graph_is_acyclic() -> None:
    modules = _concern_modules()
    graph: dict[str, set[str]] = {stem: set() for stem in modules}
    for stem, path in modules.items():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.ImportFrom)
                and node.level == 1
                and node.module in modules
            ):
                graph[stem].add(node.module)
    # DFS cycle detection.
    color = dict.fromkeys(modules, 0)

    def visit(u: str, stack: list[str]) -> list[str] | None:
        color[u] = 1
        for v in sorted(graph[u]):
            if color[v] == 1:
                return [*stack, u, v]
            if color[v] == 0:
                found = visit(v, [*stack, u])
                if found:
                    return found
        color[u] = 2
        return None

    for stem in sorted(modules):
        if color[stem] == 0:
            cycle = visit(stem, [])
            assert cycle is None, f"import cycle: {' -> '.join(cycle)}"
