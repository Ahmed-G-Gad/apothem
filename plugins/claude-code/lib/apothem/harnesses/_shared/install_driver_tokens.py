"""The ``${NAME}`` placeholders inside a template's text.

An install substitutes the absolute harness or project folder, and the values
an adapter resolves for one pass (:func:`content_tokens`), in every template it
renders. The placeholders in a target's path are resolved by
:func:`apothem.lib.propagation.resolve_target`.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
from string import Template

#: Extra template tokens for the current install pass (see content_tokens).
_EXTRA_TOKENS: ContextVar[Mapping[str, str] | None] = ContextVar(
    "apothem_extra_content_tokens", default=None
)


@contextmanager
def content_tokens(**tokens: str) -> Iterator[None]:
    """Substitute ``${NAME}`` tokens in every template rendered inside the block.

    Lets an adapter resolve an install-time value (Claude Code's
    ``${PYTHON_BIN}`` hook interpreter) while the template is rendered, so the
    file is written once in its final form and a preview shows that form.

    Returns:
        A context manager; leaving it restores the tokens set before.
    """
    reset = _EXTRA_TOKENS.set({**(_EXTRA_TOKENS.get() or {}), **tokens})
    try:
        yield
    finally:
        _EXTRA_TOKENS.reset(reset)


def content_token_values(
    harness_root: Path | None, project_root: Path | None = None
) -> dict[str, str]:
    """Return the ``${NAME}`` values :func:`render_content_tokens` substitutes.

    The tokens an enclosing :func:`content_tokens` block set, then the resolved
    ``HARNESS_ROOT`` and ``PROJECT_ROOT`` in forward-slash form for each root
    given.

    Args:
        harness_root: The harness folder, or ``None`` to leave its token out.
        project_root: The project folder, or ``None`` to leave its token out.

    Returns:
        Token name to value.
    """
    mapping: dict[str, str] = dict(_EXTRA_TOKENS.get() or {})
    if harness_root is not None:
        mapping["HARNESS_ROOT"] = harness_root.resolve().as_posix()
    if project_root is not None:
        mapping["PROJECT_ROOT"] = project_root.resolve().as_posix()
    return mapping


def render_content_tokens(
    content: str,
    *,
    harness_root: Path | None,
    project_root: Path | None = None,
) -> str:
    """Substitute ``${HARNESS_ROOT}`` / ``${PROJECT_ROOT}`` inside template text.

    The content-side mirror of :func:`apothem.lib.propagation.resolve_target`:
    target paths resolve placeholders at the manifest layer, and this helper
    resolves the same placeholders inside the template's *body* so a template
    can embed install-time absolute paths — the hook entries in
    ``settings.json`` and ``hooks.json`` point at the dispatcher's on-disk
    location this way. Substituted paths use forward-slash form so the result
    stays valid inside JSON string literals on every platform. An absent root
    leaves its placeholder untouched, matching the path-resolution helper.
    Tokens set by an enclosing :func:`content_tokens` block (Claude Code's
    ``${PYTHON_BIN}``) are substituted too.

    Returns:
        The text; a token with no value stays as written.
    """
    if "${" not in content:
        return content
    mapping = content_token_values(harness_root, project_root)
    if not mapping:
        return content
    return Template(content).safe_substitute(mapping)
