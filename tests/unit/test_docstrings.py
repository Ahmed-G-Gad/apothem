"""The docstrings under ``src/apothem/`` and ``scripts/`` say what the code does.

Three promises of ``src/apothem/rules/code-craft-comments.md`` can be checked by a
machine, and these tests check them: an example runs as shown, a public function
has the sections that apply to it, and an ``Args:`` section names the parameters
the signature has, all of them and no other. What a docstring says about a
parameter still needs a reader.
"""

from __future__ import annotations

import ast
import doctest
import importlib
import importlib.util
import re
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType

import pytest

from apothem.conformity import docstring_sections_grep

REPO_ROOT = Path(__file__).resolve().parents[2]
PACKAGE_ROOT = REPO_ROOT / "src" / "apothem"
SCRIPTS_ROOT = REPO_ROOT / "scripts"

# The names an entry describes: "name:", "*args:" or "first, second:".
_ENTRY = re.compile(r"((?:\*{0,2}\w+)(?:, \*{0,2}\w+)*):")


def _sources() -> list[Path]:
    """Return the Python files Apothem wrote, without the vendored packages."""
    vendored = PACKAGE_ROOT / "_vendor"
    return sorted(
        path
        for root in (PACKAGE_ROOT, SCRIPTS_ROOT)
        for path in root.rglob("*.py")
        if vendored not in path.parents
    )


def _name(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix()


def _load(path: Path) -> ModuleType:
    """Import *path*: a package module by its name, a script from its file."""
    if PACKAGE_ROOT in path.parents:
        parts = path.relative_to(PACKAGE_ROOT.parent).with_suffix("").parts
        return importlib.import_module(".".join(parts).removesuffix(".__init__"))
    # A name of its own, so the script never stands in for an installed module.
    name = "docstring_example_" + re.sub(r"\W", "_", path.stem)
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _documented_parameters(docstring: str) -> list[str] | None:
    """Return the names in the ``Args:`` section, or None when there is none.

    *docstring* is dedented. The names sit at the section's own indentation; a
    deeper line continues the entry above it.
    """
    lines = iter(docstring.splitlines())
    if not any(line == "Args:" for line in lines):
        return None
    names: list[str] = []
    indent = None
    for line in lines:
        if not line.strip():
            continue
        depth = len(line) - len(line.lstrip())
        if depth == 0:
            break
        indent = depth if indent is None else indent
        entry = _ENTRY.match(line.lstrip())
        if depth == indent and entry:
            names.extend(name.lstrip("*") for name in entry[1].split(", "))
    return names


def _signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    """Return *node*'s parameter names in order, without ``self`` and ``cls``."""
    given = node.args
    starred = [given.vararg] if given.vararg else []
    keywords = [given.kwarg] if given.kwarg else []
    ordered = [
        *given.posonlyargs,
        *given.args,
        *starred,
        *given.kwonlyargs,
        *keywords,
    ]
    return [arg.arg for arg in ordered if arg.arg not in {"self", "cls"}]


def _mismatches(path: Path) -> Iterator[str]:
    """Yield one line per function whose ``Args:`` section and signature disagree."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        documented = _documented_parameters(ast.get_docstring(node) or "")
        expected = _signature(node)
        if documented is not None and documented != expected:
            yield (
                f"{_name(path)}:{node.lineno}: {node.name}: "
                f"documents {documented}, takes {expected}"
            )


def _with_bare_prose(path: Path) -> str:
    """Return *path*'s source with each docstring that has no ``Args:`` section cut.

    ``docstring-sections-grep`` accepts a docstring that names a parameter in its
    prose, so that it suits any project. This repository asks for the section, and
    a docstring without its prose makes the validator ask for it too. The validator
    stays the one place that says which functions are exempt.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        docstring = ast.get_docstring(node)
        if docstring and _documented_parameters(docstring) is None:
            node.body[0] = ast.Expr(ast.Constant("Summary."))
    return ast.unparse(tree)


@pytest.mark.parametrize(
    "path",
    [path for path in _sources() if ">>> " in path.read_text(encoding="utf-8")],
    ids=_name,
)
def test_examples_run_as_shown(path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    if PACKAGE_ROOT not in path.parents:
        # Python does the same when it runs a script, so it finds its neighbors.
        monkeypatch.syspath_prepend(path.parent)
    result = doctest.testmod(_load(path))
    assert result.attempted > 0, "the file shows >>> outside a docstring"
    assert result.failed == 0, "an example's output differs; see the captured output"


def test_public_units_have_the_sections_that_apply() -> None:
    result = docstring_sections_grep.check(REPO_ROOT)
    assert result.units_inspected > 0
    found = [f"{f.path}:{f.line}: {f.unit}: {f.kind}" for f in result.findings]
    assert not found, "\n".join(["a docstring lacks a section:", *found])


def test_public_functions_describe_their_parameters_in_a_section() -> None:
    found = [
        f"{_name(path)}: {finding.unit}"
        for path in _sources()
        for finding in docstring_sections_grep.check_source(
            _with_bare_prose(path), _name(path)
        )[1]
        if finding.kind == "missing-args"
    ]
    assert not found, "\n".join(["no Args: section:", *found])


def test_the_section_check_sees_a_parameter_named_only_in_prose(tmp_path: Path) -> None:
    source = tmp_path / "module.py"
    source.write_text(
        '"""A module."""\n\n\n'
        "def double(number):\n"
        '    """Double *number*."""\n'
        "    total = number\n"
        "    return total + number\n",
        encoding="utf-8",
    )
    text = source.read_text(encoding="utf-8")
    assert docstring_sections_grep.check_source(text, "module.py")[1] == []
    found = docstring_sections_grep.check_source(_with_bare_prose(source), "module.py")
    assert [finding.kind for finding in found[1]] == ["missing-args"]


def test_parameter_sections_match_the_signature() -> None:
    found = [line for path in _sources() for line in _mismatches(path)]
    assert not found, "\n".join(["Args: and the signature disagree:", *found])


@pytest.mark.parametrize(
    ("docstring", "names"),
    [
        ("Do it.", None),
        ("Do it.\n\nArgs:\n    a: One.\n    b, c: Two.", ["a", "b", "c"]),
        ("Do it.\n\nArgs:\n    a: One\n        more: text.\n    *b: Two.", ["a", "b"]),
        (
            "Do it.\n\nArgs:\n    a: One.\n\n    b: Two.\n\nReturns:\n    c: x",
            ["a", "b"],
        ),
    ],
)
def test_reader_finds_the_documented_names(
    docstring: str, names: list[str] | None
) -> None:
    """The check above passes for nothing if the reader misses a section."""
    assert _documented_parameters(docstring) == names
