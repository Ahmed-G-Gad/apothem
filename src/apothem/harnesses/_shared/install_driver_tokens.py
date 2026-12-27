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
    """Fill more ``${NAME}`` tokens in every template rendered inside the block.

    An adapter uses it for a value known only at install time, such as Claude
    Code's ``${PYTHON_BIN}`` for its hooks. The file is then written once in its
    final form, and a preview shows that form.

    Args:
        **tokens: Token name -> value.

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
    """Fill ``${HARNESS_ROOT}`` and ``${PROJECT_ROOT}`` inside a template's text.

    :func:`apothem.lib.propagation.resolve_target` does the same for the paths
    in the manifest. Here it lets a text name absolute paths, as the hook
    entries in ``settings.json`` and ``hooks.json`` name the dispatcher. The
    paths are written with ``/``, so the result stays valid inside a JSON string
    on every system. Tokens of an enclosing :func:`content_tokens` are filled
    too.

    Args:
        content: The template's text.
        harness_root: The harness folder, for a user-scope install.
        project_root: The project folder, for a project-scope install.

    Returns:
        The text; a token without a value stays as written.
    """
    if "${" not in content:
        return content
    mapping = content_token_values(harness_root, project_root)
    if not mapping:
        return content
    return Template(content).safe_substitute(mapping)
