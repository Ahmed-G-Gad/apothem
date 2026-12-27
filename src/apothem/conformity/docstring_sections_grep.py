"""Report public Python units whose docstring lacks the required sections.

Why this validator exists. ``rules/code-craft-comments.md`` §2 fixes the
documentation block every public function, method, class and module carries:
a summary line, then parameters, returns, raised errors and the other parts
that apply. A reviewer finds a missing part by reading the signature next to
the docstring; this validator does that reading for the whole Python corpus,
so a sweep can be planned from a list rather than found by chance.

What counts. Python files under ``src/`` and ``scripts/`` (the vendored,
generated and cache folders are pruned). A module is public unless its file
name starts with ``_`` (``__init__.py`` and ``__main__.py`` are public). In a
public module, a top-level function or class whose name does not start with
``_`` is public, and so is such a method of a public class, ``__init__`` and
other dunder methods excepted.

What it reports, per public unit:

* ``missing-docstring`` — no docstring at all (modules included).
* ``missing-args`` — the unit takes parameters (``self`` and ``cls`` aside)
  and the docstring names none of them and has no parameters section. A click
  command is exempt: its docstring is the ``--help`` text, and each option
  carries its own help.
* ``missing-returns`` — the return annotation is a value other than ``None``
  and the docstring has no returns or yields section.
* ``missing-raises`` — the body raises (outside nested functions) an error
  that no enclosing ``try`` in the same function catches, and the docstring
  has no raises section.

A trivial unit is exempt from the section checks: a property, or a function
whose body is one ``return`` statement after its docstring. An ``@overload``
stub is not checked at all: the implementation carries the block. Google, NumPy
and Sphinx section spellings are all accepted, with the text below the heading
or on its line (``Returns: the number.``).

Posture. Advisory: findings are reported and never fail ``gate --all``. The
report lists the total and a bounded sample (:data:`SAMPLE_CAP`).

Exit semantics. Exits 0 (advisory); a root with no ``src/`` or ``scripts/``
folder is a legitimate empty scope.
"""

from __future__ import annotations

import ast
import builtins
import json
import re
import sys
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Final

from apothem.conformity._grep_base import (
    finish_root_report,
    is_project_dir,
    iter_tree_files,
    parse_root_args,
)
from apothem.conformity._safe_open import read_project_text

# What the report names as its source, and the rule each finding cites.
GREP_NAME: Final[str] = "docstring-sections-grep"
RULE_ANCHOR: Final[str] = "rules/code-craft-comments.md §2 (the documentation block)"

# The exit codes every validator shares: nothing blocking found, and a blocking
# finding.
EXIT_PASS: Final[int] = 0
EXIT_FAIL: Final[int] = 2

#: Folders under the root whose Python files are checked.
SCOPE_DIRS: Final[tuple[str, ...]] = ("src", "scripts")

#: Most findings listed in the report; ``finding_count`` is always the total.
SAMPLE_CAP: Final[int] = 200

# A section heading in the Google or NumPy spelling, alone on its line or
# followed by text, or the Sphinx field that stands for it.
_ARGS: Final[re.Pattern[str]] = re.compile(
    r"^\s*(?:Args|Arguments|Parameters|Params|Keyword Args|Keyword Arguments)\s*(?::.*)?$"
    r"|:param\b",
    re.MULTILINE,
)
_RETURNS: Final[re.Pattern[str]] = re.compile(
    r"^\s*(?:Returns?|Yields?)\s*(?::.*)?$|:returns?:|:yields?:",
    re.MULTILINE,
)
_RAISES: Final[re.Pattern[str]] = re.compile(
    r"^\s*(?:Raises|Raise|Exceptions)\s*(?::.*)?$|:raises?\b",
    re.MULTILINE,
)

# Nodes whose body is not part of the function that holds them.
_NESTED_SCOPES: Final = (
    ast.FunctionDef,
    ast.AsyncFunctionDef,
    ast.ClassDef,
    ast.Lambda,
)

#: ``try`` and, from Python 3.11, ``try`` with ``except*``.
_TRY_NODES: Final = (ast.Try, getattr(ast, "TryStar", ast.Try))

# Decorator names, without the module they come from.
_OVERLOAD: Final[frozenset[str]] = frozenset({"overload"})
_CLICK: Final[frozenset[str]] = frozenset({"command", "group"})


@dataclass(frozen=True)
class Finding:
    """One public unit missing a part of its documentation block.

    Attributes:
        path: The file, relative to the root, with ``/`` separators.
        line: The line the unit starts on; 1 for a module.
        unit: The function, class or ``Class.method``; ``<module>`` for a module.
        kind: What is missing: ``missing-docstring``, ``missing-args``,
            ``missing-returns`` or ``missing-raises``.
        rule: The rule section the finding cites.
    """

    path: str
    line: int
    unit: str
    kind: str
    rule: str = RULE_ANCHOR


@dataclass(frozen=True)
class GrepResult:
    """The result of one corpus sweep.

    Attributes:
        grep: The validator's name.
        root: The folder that was swept.
        files_inspected: How many Python files were read. One that does not
            parse counts here, but its units do not.
        units_inspected: How many public units were checked, modules included.
        passed: True when there are no findings.
        findings: Every finding, in file order. The report lists only the first
            :data:`SAMPLE_CAP`.
    """

    grep: str
    root: str
    files_inspected: int
    units_inspected: int
    passed: bool
    findings: list[Finding] = field(default_factory=list)

    def to_json(self) -> str:
        """Return the report as JSON: totals by kind and a bounded sample.

        Returns:
            Two-space-indented JSON text with ``advisory: true``.
        """
        by_kind = Counter(f.kind for f in self.findings)
        return json.dumps(
            {
                "grep": self.grep,
                "root": self.root,
                "files_inspected": self.files_inspected,
                "units_inspected": self.units_inspected,
                "passed": self.passed,
                "finding_count": len(self.findings),
                "finding_counts_by_kind": dict(sorted(by_kind.items())),
                "findings": [asdict(f) for f in self.findings[:SAMPLE_CAP]],
                "findings_truncated": len(self.findings) > SAMPLE_CAP,
                "advisory": True,
            },
            indent=2,
        )


def _public_module(path: Path) -> bool:
    """Return True unless the file name marks the module as private."""
    return not path.stem.startswith("_") or path.stem in {"__init__", "__main__"}


def _params(node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    """Return the names of *node*'s parameters, without ``self`` and ``cls``."""
    arguments = node.args
    names = [
        a.arg
        for a in (
            *arguments.posonlyargs,
            *arguments.args,
            *arguments.kwonlyargs,
        )
    ]
    if arguments.vararg is not None:
        names.append(arguments.vararg.arg)
    if arguments.kwarg is not None:
        names.append(arguments.kwarg.arg)
    return [name for name in names if name not in {"self", "cls"}]


def _returns_value(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """Return True when *node* is annotated to return something to document.

    ``None``, ``NoReturn`` and ``Never`` are nothing to document, and neither is
    a missing annotation. An annotation written as a string is read by its text.
    """
    annotation = node.returns
    if annotation is None:
        return False
    if isinstance(annotation, ast.Constant) and annotation.value in (None, "None"):
        return False
    name = annotation.value if isinstance(annotation, ast.Constant) else None
    return (name or _last_name(annotation)) not in {"None", "NoReturn", "Never"}


def _last_name(node: ast.AST | None) -> str | None:
    """Return ``c`` for ``c``, ``a.b.c`` or a call of either, else ``None``."""
    if isinstance(node, ast.Call):
        node = node.func
    if isinstance(node, ast.Attribute):
        return node.attr
    return node.id if isinstance(node, ast.Name) else None


def _catches(handler: ast.ExceptHandler, raised: str | None) -> bool:
    """Return True when *handler* surely catches an error class named *raised*."""
    if handler.type is None:
        return True
    types = handler.type.elts if isinstance(handler.type, ast.Tuple) else [handler.type]
    known = getattr(builtins, raised, None) if raised else None
    for name in map(_last_name, types):
        if name == "BaseException" or (raised is not None and name == raised):
            return True
        caught = getattr(builtins, name, None) if name else None
        if isinstance(known, type) and isinstance(caught, type):
            if issubclass(known, caught):
                return True
        elif name == "Exception" and raised is not None:
            # A class this module defines or imports is an Exception by
            # convention; only the builtin exits are not.
            return True
    return False


def _raises(node: ast.AST, handlers: tuple[ast.ExceptHandler, ...] = ()) -> bool:
    """Return True when an error raised in *node*'s own body can leave it.

    *handlers* are those of the ``try`` statements around *node* in the same
    function. Nested functions and classes are not entered.
    """
    if isinstance(node, ast.Raise):
        raised = _last_name(node.exc)
        return not any(_catches(handler, raised) for handler in handlers)
    if isinstance(node, _NESTED_SCOPES):
        return False
    if isinstance(node, _TRY_NODES):
        inner = (*handlers, *node.handlers)
        rest = (*node.handlers, *node.orelse, *node.finalbody)
        return any(_raises(child, inner) for child in node.body) or any(
            _raises(child, handlers) for child in rest
        )
    return any(_raises(child, handlers) for child in ast.iter_child_nodes(node))


def _decorated(
    node: ast.FunctionDef | ast.AsyncFunctionDef, names: frozenset[str]
) -> bool:
    """Return True when a decorator of *node* ends in one of *names*."""
    return any(_last_name(decorator) in names for decorator in node.decorator_list)


def _trivial(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """Return True for a unit whose summary line is its whole documentation.

    That is a property, its setter, getter or deleter, or a function whose body
    is one ``return`` statement after the docstring.
    """
    for decorator in node.decorator_list:
        name = decorator.id if isinstance(decorator, ast.Name) else None
        if name in {"property", "cached_property"}:
            return True
        if isinstance(decorator, ast.Attribute) and decorator.attr in {
            "setter",
            "getter",
            "deleter",
        }:
            return True
    body = node.body
    if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
    ):
        body = body[1:]
    return len(body) == 1 and isinstance(body[0], ast.Return)


def _check_function(
    node: ast.FunctionDef | ast.AsyncFunctionDef,
    qualname: str,
    rel: str,
    findings: list[Finding],
) -> None:
    """Add to *findings* each part of the block that *node* needs and lacks.

    *qualname* is the name to report and *rel* the file. A unit with no
    docstring gets that one finding, not one for each section as well.
    """
    if _decorated(node, _OVERLOAD):
        return
    doc = ast.get_docstring(node)
    if not doc:
        findings.append(Finding(rel, node.lineno, qualname, "missing-docstring"))
        return
    if _trivial(node):
        return
    params = _params(node)
    if (
        params
        and not _decorated(node, _CLICK)
        and not _ARGS.search(doc)
        and not any(re.search(rf"\b{re.escape(name)}\b", doc) for name in params)
    ):
        findings.append(Finding(rel, node.lineno, qualname, "missing-args"))
    if _returns_value(node) and not _RETURNS.search(doc):
        findings.append(Finding(rel, node.lineno, qualname, "missing-returns"))
    if any(_raises(child) for child in node.body) and not _RAISES.search(doc):
        findings.append(Finding(rel, node.lineno, qualname, "missing-raises"))


def check_source(source: str, rel: str) -> tuple[int, list[Finding]]:
    """Check one module's source; return ``(units inspected, findings)``.

    Args:
        source: The Python source text.
        rel: The path shown in findings, relative to the root.

    Returns:
        How many public units were inspected (the module included) and the
        findings; a file that does not parse gives ``(0, [])``.

    Example:
        >>> check_source("def f(x):\\n    pass\\n", "m.py")[1][1].kind
        'missing-docstring'
    """
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return 0, []
    findings: list[Finding] = []
    units = 1
    if not ast.get_docstring(tree):
        findings.append(Finding(rel, 1, "<module>", "missing-docstring"))
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name.startswith("_"):
                continue
            units += 1
            _check_function(node, node.name, rel, findings)
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            units += 1
            if not ast.get_docstring(node):
                findings.append(
                    Finding(rel, node.lineno, node.name, "missing-docstring")
                )
            for member in node.body:
                if not isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                if member.name.startswith("_"):
                    continue
                units += 1
                _check_function(member, f"{node.name}.{member.name}", rel, findings)
    return units, findings


def check(root: Path) -> GrepResult:
    """Sweep the Python files under ``src/`` and ``scripts/`` of *root*.

    A file that cannot be read or decoded is left out of the counts.

    Args:
        root: The project folder. A missing scope folder is skipped.

    Returns:
        The counts and every finding.
    """
    findings: list[Finding] = []
    files = 0
    units = 0
    for scope in SCOPE_DIRS:
        folder = root / scope
        if not is_project_dir(root, folder):
            continue
        for path in iter_tree_files(folder, (".py",)):
            if not _public_module(path):
                continue
            try:
                source = read_project_text(root, path)
            except (OSError, UnicodeDecodeError):
                continue
            files += 1
            rel = path.relative_to(root).as_posix()
            count, found = check_source(source, rel)
            units += count
            findings.extend(found)
    return GrepResult(
        grep=GREP_NAME,
        root=str(root),
        files_inspected=files,
        units_inspected=units,
        passed=not findings,
        findings=findings,
    )


def _main(argv: list[str]) -> int:
    """Sweep the root *argv* names, print the report and return the exit code."""
    root = parse_root_args(argv, prog=GREP_NAME, doc=__doc__).root
    result = check(root)
    return finish_root_report(
        result.to_json(),
        passed=result.passed,
        inspected=result.files_inspected,
        empty_scope_expected=True,
        advisory=True,
    )


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
