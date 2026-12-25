---
name: "code-craft-python"
description: "Python bindings on top of the code-craft floor in code-craft-conventions: design principles in Python terms, type hinting for the version the project supports, the host's docstring syntax filled per code-craft-comments, specific exception handling, the host's test framework, Python security guardrails, and Python anti-pattern interception. Applies to Python files only."
pathFilter: "**/*.py, **/pyproject.toml, **/setup.py, **/setup.cfg, **/requirements*.txt, **/Pipfile, **/tox.ini, **/pytest.ini, **/conftest.py, **/.flake8, **/mypy.ini, **/ruff.toml, **/.ruff.toml, **/uv.toml, **/uv.lock, **/.python-version, **/pyrightconfig.json"
alwaysApply: false
---

# Rule: Code Craft — Python

## What this rule enforces

This rule holds the **Python bindings** on top of the language-agnostic floor in `rules/code-craft-conventions.md`, which applies first. Every Python artifact the agent produces — script, hook, helper, library, test, configuration generator, migration script, snippet — meets that floor plus the Python specifics here. The host's own configuration and siblings win over every default below except the security directives in §4. The specifics are design principles in Python terms, type hinting in the syntax `requires-python` allows, the host's docstring syntax filled with the content `rules/code-craft-comments.md` requires, specific-exception handling, the host's test framework, Python security guardrails, and proactive anti-pattern interception. Nothing here applies outside Python. Correctness and readability come before premature optimization.

## Pre-conditions

Applies whenever a Python artifact matching the `pathFilter` glob list — Python source, lockfiles, lint / format / type-check / test configurations, packaging manifests, virtualenv pinning files — is authored, modified, or reviewed. The §6 seriousness scaling sets the FLOOR per level: any Python file touch activates at least the EXPLORING row even when the surrounding session is EXPLORING globally — never lower. Ecosystem-internal Python under `scripts/`, `hooks/`, and `tests/` honors this rule alongside host-project Python.

## Required behavior

### 1. Design Principles

The outcome is code whose parts can be changed and tested one at a time. For object-oriented modules SOLID is the default way there; functional, procedural, notebook and data-pipeline code reaches it through small pure functions, explicit inputs and clear module boundaries, and is not reshaped into classes to satisfy this list:

- **SRP.** Every class, function, and module has exactly one reason to change. If a class name requires "and" to describe its purpose, it violates SRP — split it.
- **OCP.** Open for extension via composition, `Protocol`, and strategy patterns — closed for modification. Use registries, plugin patterns, and dispatch tables over growing `if/elif` chains.
- **LSP.** Every subclass perfectly substitutable for its parent — no weakened postconditions, no strengthened preconditions, no unexpected exceptions. If overriding tempts you to change the contract, use composition instead.
- **ISP.** `Protocol` classes with narrow interfaces over monolithic ABCs. A `Readable` protocol with `read()` beats a `FileHandler` ABC with `read()`, `write()`, `delete()`, `rename()`.
- **DIP.** Where a high-level module needs a swappable or external dependency, both sides depend on a `Protocol` / `ABC` abstraction, with the concrete implementation injected at composition root (`main()` or a DI container). A direct import of a stable library or helper is fine. Cross-layer injection discipline (which language-agnostic patterns to apply where) lives in `rules/clean-architecture-layers.md` §2.3 — this rule covers Python materialization only (`Protocol` / `ABC` choice, composition-root wiring style, `from __future__ import annotations` for forward references in interface modules).

### 2. Implementation & Style

#### 2.1 Version Detection

Before generating Python code, determine the project's minimum supported version from, in priority order: `requires-python` in `pyproject.toml`, `python_requires` in `setup.cfg` / `setup.py`, `.python-version`, `tox.ini` envlist, CI matrix. If undetermined, look up the oldest version the Python project still supports at <https://devguide.python.org/versions/> and use that. Below 3.10: use `Optional[X]` not `X | None`, `Union[A, B]` not `A | B`, and omit `match`/`case`. Below 3.11: omit `Self`, and use `asyncio.gather` not `TaskGroup`. The (3.10+) / (3.11+) annotations below are conditional — emit modern syntax only when the detected target supports it.

#### 2.2 Formatting & Naming (M13.2)

- **PEP 8** baseline. Use the formatter and linter the host configures, with its line length and rule set; when it configures none, default to **`ruff`** for both. Import order: (1) stdlib, (2) third-party, (3) local. Absolute imports by default; explicit relative imports where the host uses them.
- `snake_case` functions / variables / modules, `PascalCase` classes / type aliases, `UPPER_SNAKE_CASE` constants, `_leading_underscore` internal / private.
- Single-character names only in conventional roles: loop indices, `_` for discarded, and the symbols of the formula or field being implemented (`x`, `n`, `X`, `y`). Names reveal intent: `calculate_portfolio_risk()` not `process_data()`.

#### 2.3 Type Hinting

As strict as the host's type checker is configured to be. With none configured, annotate every public signature and any attribute or variable whose type is not obvious from its value:

- Modern syntax (3.10+): `list[int]`, `dict[str, T]`, `X | None` — never `List`, `Dict`, `Optional` from `typing`.
- **Avoid `Any`** — prefer `object`, `Protocol`, `TypeVar`, `Generic`, or `@overload`, because `Any` switches checking off. It fits third-party boundary types with incomplete stubs, JSON deserialization results pre-validation, and `**kwargs` forwarding to external APIs; say why in a comment where the reason is not plain.
- Name complex types with the `type` statement (3.12+; `TypeAlias`, deprecated since 3.12, below it), `Literal` for constrained strings, `Final` for constants, `ClassVar` for class-level, `Self` (3.11+) for builder returns.
- `Protocol` over `ABC` for structural subtyping. Return type annotations mandatory including `-> None`.

#### 2.4 Documentation (M13.1, M13.11)

- Docstrings use the section syntax the host's Python files already use (discovered per `rules/code-craft-conventions.md` §1); their content — summary, parameters, returns, raises, example, references, notes — follows `rules/code-craft-comments.md` §2. Module docstrings carry the file header of §1 there.
- The why-not-what comment rule and the no-commented-out-code rule of the floor apply unchanged.

#### 2.5 Error & Resource Management (M13.3)

- Catch **specific exceptions** — never bare `except:` or generic `except Exception:` (unless re-raising at outermost boundary).
- `try / except / else / finally` used logically. Custom exception hierarchies rooted in project-level base. Exceptions carry context in message and attributes.
- Never raise exceptions as a signaling mechanism between layers (Python's EAFP idiom for guard checks is acceptable). Use `contextlib.suppress()` over empty `except` blocks.
- **Always context managers (`with`)** for I/O and resources. `@contextmanager` or `__enter__` / `__exit__` for custom lifecycle. `ExitStack` for dynamic resource counts. Never rely on GC for cleanup.

#### 2.6 Modern Patterns

- **`dataclasses` / `attrs`** for data-holding classes, over hand-written `__init__` / `__repr__` / `__eq__`. Use `field(default_factory=...)` for mutable defaults.
- **External data validation** through the library the host already uses; **Pydantic** is a common choice when it has none. **`Enum`** for fixed constant sets — never magic strings / ints (M13.10).
- **`pathlib.Path`** over `os.path`. **f-strings** for formatting, except in logging calls, which take their values as arguments (`logger.info("read %s", path)`) so an unlogged message is never built. **`functools.cache` / `lru_cache`** for expensive pure functions.
- **`itertools` + generators** for lazy evaluation. **`__slots__`** for memory-dense classes. **`match` / `case`** (3.10+) for complex dispatch.
- **`asyncio`** for I/O-bound concurrency (M13.9). Never block the event loop with sync I/O. Use `TaskGroup` (3.11+) for structured concurrency. `async with` / `async for` for async resources and iterators.
- **`logging.getLogger(__name__)`** per module (M13.5). Structured output through the host's logging library where it uses one. `print()` is for a command-line tool's own output, not for operational logs.

### 3. Testing Directives (M13.6)

- **The host's test framework.** Write tests in the framework the project already uses; default to **`pytest`** when it has none. The pytest names below map to the host framework's own equivalents. Test files mirror source: `src/domain/user.py` → `tests/domain/test_user.py`.
- **Arrange, act and assert easy to tell apart**, in the layout the host's tests use. One behavior per test. Names describe behavior: `test_calculate_risk_raises_on_insufficient_data`.
- Cover **happy paths, edge cases** (boundary, empty, None, Unicode), and **failure modes** (invalid input, missing deps, timeouts). Every bug fix ships a regression test in the same change-set.
- **Fixtures** scoped to the narrowest sufficient scope. **`parametrize`** when input varies but the assertion pattern is constant. **`pytest.raises(match=...)`** for exception testing.
- **`unittest.mock.patch`** at the import site, not the definition. **`tmp_path`** for filesystem. **`monkeypatch`** for env vars. **Factory functions** for complex test data.
- Test behavior, never implementation details. Prefer a fake or an adapter you own over mocking a third-party interface, because a mock of someone else's interface keeps passing when that interface changes. Control the clock instead of calling `sleep()`.

### 4. Security Directives (M13.8)

#### 4.1 Secrets & Configuration

- **Zero hardcoded secrets.** Keys, passwords, tokens from env vars or secret managers. `os.environ["KEY"]` (hard fail), never `get("KEY", "default")` for secrets.
- `.env` in `.gitignore`. Always verify before commit.

#### 4.2 Input Validation & Injection Prevention

- **Validate all external data** at system boundaries. **SQL**: parameterized queries only. **Commands**: never `shell=True` with untrusted input — use `subprocess.run(["cmd", arg])`.
- **Paths**: `pathlib.Path.resolve()` + verify within bounds. **Deserialization**: never `pickle` / `yaml.load()` for untrusted data — use `json` / `yaml.safe_load()` / Pydantic.
- **Templates**: auto-escaping (Jinja2 `autoescape=True`). **Regex**: avoid catastrophic backtracking; timeout user-supplied patterns.

#### 4.3 Dependency & Runtime Safety

- **Pin deps** in applications with the host's lockfile or exact `==` pins; ranges only in library `pyproject.toml`. **Audit** regularly with a vulnerability scanner (for example `pip-audit`). Use the environment and dependency tool the host already uses; when it has none, ask, with the current official packaging guidance cited.
- Never log secrets / PII. Structured logging with sanitized messages. Minimal privilege — never root unless required.

### 5. Architectural Guardrails

#### 5.1 Quality Audit

Audit for missing abstractions, leaky abstractions, god objects, feature envy (methods using another class's data more than their own), primitive obsession (raw `str` / `int` / `dict` where domain types add safety), inappropriate intimacy — triggered when a class or module under review is hard to hold in one reading, or when the same knowledge is repeated across files; a host lint limit on size or complexity sets the line where there is one. Fix one that lies inside the change at hand as its own step; report one outside it as a follow-up (`rules/refactoring-discipline.md`, `rules/surgical-manipulation.md`).

#### 5.2 Refactoring & Output

- **Concrete, scoped refactorings** — never vague. Atomic: one structural change per refactoring. Preserve all tests. Update all affected type hints, docstrings, imports.
- **Output**: concise working solution first → brief architectural rationale → surgical changes matching surrounding codebase conventions.

#### 5.3 Anti-Pattern Interception

Intercept during design: `isinstance` chains → `Protocol` / strategy. Mutable defaults → `field(default_factory=...)`. Global state → injected dependency. Circular imports → redesign boundaries. `import *` → explicit. String constants → `Enum`. `os.path` → `pathlib`. `print()` → `logging`. Sync I/O in async → flag.

### 6. Seriousness Scaling

| Level | Enforcement |
| ----- | ----------- |
| EXPLORING | Host style + type hints + specific exceptions. §1 awareness only |
| PERSONAL_USE | Full style. §1 on public API. Public docstrings. Clear tests. No hardcoded secrets |
| SHARED | All sections apply. Design violations are findings. Changed behavior is covered by tests, at the host's threshold where it sets one. Security audit |
| PUBLIC_LAUNCH | Full + the host's type checker at the strictest setting it passes. Every public API documented. Dependency audit. Security as quality gate |

### 7. Anti-Patterns

- **DON'T** use bare `except:` or `except Exception:` (unless re-raising at the outermost boundary) — **BECAUSE** it swallows errors and masks bugs.
- **DON'T** declare mutable defaults (`def f(items=[])`) — **BECAUSE** the default is shared across calls.
- **DON'T** reach for `Any` where a narrower type fits — **BECAUSE** it disables type checking where you need it most.
- **DON'T** subclass built-ins (`dict`, `list`) — **BECAUSE** C methods bypass overrides. Use `UserDict` / `UserList`.
- **DON'T** write monolithic test functions with multiple Act-Assert pairs — **BECAUSE** the first failure masks the rest.
- **DON'T** suppress with `# type: ignore` without an error code + justifying comment — **BECAUSE** blanket suppression hides real errors.
- **DON'T** inherit concrete classes for reuse — **BECAUSE** brittle hierarchies. Use composition + `Protocol`.

## Disclosure surface

Every Python artifact emission, refit, or anti-pattern interception is recorded in the disclosure ledger per `rules/disclosure-ledger.md`:

- `[Discovery — source: pyproject.toml | setup.cfg | .python-version | tox.ini; value: <minimum-version>; honored]` for every version-detection outcome that shapes type-hint syntax.
- `[Discovery — source: ruff.toml | .ruff.toml | pyproject.toml [tool.ruff]; value: <ruleset>; honored]` for honored lint-config discoveries.
- `[Refinement — improvement: maintainability; intercepted: <anti-pattern>; refactor: <description>]` for proactive anti-pattern interceptions during design.
- `[Default — applied: <auto-decision>; class: pure-formatting-normalization]` for ruff / black formatter normalizations on existing files where the host has an agreed style.

## Failure tells

`def f(items=[])` (mutable default — shared across calls). `except:` / `except Exception: pass` (silent swallow — M13.3 violation). `Any` where a narrower type fits, with no reason given (typecheck disabled where it matters most). `from typing import Optional, Union` in a project with `requires-python = ">=3.10"` (legacy syntax where modern is available). `subprocess.run(cmd, shell=True)` with untrusted input (shell injection — M13.8). `pickle.loads(untrusted_bytes)` (deserialization attack surface). `yaml.load(untrusted)` without `Loader=yaml.SafeLoader` (RCE attack surface). `print()` for operational logs (M13.5 — should go through the host's logger). Tests written as `unittest.TestCase` subclasses in a project with `pytest` configured (test-framework drift — M13.6). `# TODO: fix this` without a tracking issue (open marker per `rules/definitiveness.md` M8). `os.path.join(a, b)` in a 3.10+ codebase (legacy API — should be `pathlib.Path(a) / b`). Magic numbers in business logic without named constants (M13.10). Public function with no docstring (M13.11). A test using `time.sleep(3)` to wait for a side effect (timing dependency instead of mocking time).

## Bindings

- **Drives →** ● Every Python artifact's quality floor across every host project (SOLID enforcement, type-hint discipline, docstring requirement, pytest convention, security guardrails). ● Every `scripts/**/*.py`, `hooks/*.py` and `tests/*.py` touch under the path-filter. ● Every Python-language manifestation of the owning-expert role declared at `rules/cognitive-identity.md` §1. ◐ The Python-language materialization of clean architecture layer discipline (the §1 DIP discussion cross-references `rules/clean-architecture-layers.md` §2.3).
- **Satisfies →** ● the fifteen-mandate registry row **M13 — Code Craft** at the Python per-language tier. ● CM-28 (Python code craft — rule-delegated mandate; this rule is the specification CM-28 delegates to).
- **Established by ↑** ● the fifteen-mandate registry (establishes M13). ● CM-28. ● `rules/code-craft-conventions.md` (the language-agnostic floor these bindings sit on). ● PEP 8, PEP 484, PEP 604, PEP 612, PEP 695 (the upstream Python language standards this rule projects).
- **Gated by ←** ● The path-filter (17 glob patterns covering `*.py`, `pyproject.toml`, `setup.cfg`, `requirements*.txt`, `Pipfile`, `tox.ini`, `pytest.ini`, `conftest.py`, lint configs) — this rule activates only on Python-language artifact touches. ● `rules/code-craft-conventions.md` (applies first; these bindings only add to it). ● the trivial-vs-non-trivial threshold (trivial-scope Python edits run an abbreviated check covering M13.7 lint / format only).
- **Cross-bound with ↔** ↔ `rules/code-craft-conventions.md` (universal-delegation stub yields to this rule when the artifact's path matches; the universal floor M13.1–M13.11 is materialized here in Python idioms). ↔ `rules/code-craft-shell.md` + `rules/code-craft-markdown.md` (sibling per-language code-craft rules; consistent body shape across the trio). ↔ `rules/clean-architecture-layers.md` (Python materializes the layer discipline through `Protocol` / `ABC` choice + composition-root patterns; §1 DIP cross-references that rule's §2.3). ↔ `rules/cognitive-identity.md` (the owning-expert role's Python-language manifestation). ↔ `rules/code-craft-comments.md` (the docstring content this rule's syntax carries). ↔ `rules/clean-room-generation.md` (Python code emission passes the Writing Protocol §2 + Code Generation §4 before this rule's path-filtered guardrails apply). ↔ `rules/operational-mandates.md` §CM-28 (the inline registry entry that delegates here). ↔ `rules/performance-discipline.md` §1.1 (the per-class performance budgets apply to Python artifacts under this rule's path-filter). ↔ `rules/refactoring-discipline.md` (the per-language quality bar a refactor's deficiency-elevation targets). ↔ `rules/host-discovery-manifests.md` (↔ reciprocal of the peer's Cross-bound citation). ↔ `rules/pre-emission-gate.md` (↔ reciprocal of the peer's Cross-bound citation). ↔ `rules/pre-emission-gate-bars.md` (this rule is among the M-rules named in the gate's "Failure → action" column; the bar-level catalog cross-binds each). ↔ `rules/production-ready-prs.md` (↔ reciprocal of the peer's Cross-bound citation). ↔ `rules/surgical-manipulation.md` (scoped, atomic refactoring is the per-language form of surgical mutation). ↔ `rules/ten-dimension-check.md` (per-dimension materialization for code). ↔ `rules/ten-dimension-check-dimensions.md` (↔ reciprocal of the peer's Cross-bound citation).
