"""Keep the eval cases that carry a rule or an output style in step with it.

Why this exists. A plugin eval run loads no rules and no ``CLAUDE.md`` and
selects no output style, so a case that measures one carries its text in
``append_system_prompt``. A rule is measured with a pair of cases that differ
only by that field: the ``rule-on`` case carries the text, the ``rule-off``
case does not. An output style has one case. The text is a copy, and a copy
drifts the moment its source changes. This script rewrites every copy from its
source; ``--check`` reports drift and exits 1 without writing.

The copied text is the source as a harness delivers it at runtime: the file
without its YAML frontmatter and without the trailing ``## Bindings`` section
(maintainer cross-references, stripped from runtime bodies). A rule case names
its rule with the tag ``rule:<name>`` and its condition with
``condition:rule-on`` or ``condition:rule-off``. An output-style case carries
the tags ``class:output-style`` and ``component:output-style-<name>``.

Exit codes: 0 in sync (or rewritten); 1 drift found with ``--check``.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC = REPO_ROOT / "src"
EVALS = REPO_ROOT / "evals"
RULES = SRC / "apothem" / "rules"
OUTPUT_STYLES = SRC / "apothem" / "output-styles"

try:
    import yaml
except ModuleNotFoundError:
    # A bare interpreter: fall back to the PyYAML copy vendored with the engine.
    # Only then, so importing this module (the eval-suite test does) never puts
    # the vendored tree ahead of the installed packages for the rest of a run.
    sys.path.insert(0, str(SRC / "apothem" / "_vendor"))
    import yaml

_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
_BINDINGS = re.compile(r"^## Bindings\b.*\Z", re.MULTILINE | re.DOTALL)


def runtime_rule_text(rule_path: Path) -> str:
    """Return a rule's or an output style's text as delivered at runtime.

    Args:
        rule_path: The source Markdown file.

    Returns:
        The body without its frontmatter and its ``## Bindings`` section,
        stripped, with one final newline.
    """
    text = rule_path.read_text(encoding="utf-8")
    match = _FRONTMATTER.match(text)
    body = text[match.end() :] if match else text
    body = _BINDINGS.sub("", body)
    return body.strip() + "\n"


class _Dumper(yaml.SafeDumper):
    """Block style for multi-line strings, flow style for scalar lists."""


def _str_presenter(dumper: yaml.SafeDumper, value: str) -> yaml.ScalarNode:
    if "\n" in value:
        return dumper.represent_scalar("tag:yaml.org,2002:str", value, style="|")
    return dumper.represent_scalar("tag:yaml.org,2002:str", value)


def _list_presenter(dumper: yaml.SafeDumper, value: list[Any]) -> yaml.SequenceNode:
    flow = all(isinstance(item, (str, int, float, bool)) for item in value)
    return dumper.represent_sequence("tag:yaml.org,2002:seq", value, flow_style=flow)


_Dumper.add_representer(str, _str_presenter)
_Dumper.add_representer(list, _list_presenter)


def dump_frontmatter(fields: dict[str, Any]) -> str:
    """Render a frontmatter mapping in the layout the eval cases use.

    Args:
        fields: The mapping, written in its own key order.

    Returns:
        ``---``, the YAML (multi-line strings as blocks, scalar lists on one
        line) and ``---``, ready to precede the body.
    """
    text = yaml.dump(
        fields,
        Dumper=_Dumper,
        sort_keys=False,
        allow_unicode=True,
        width=100,
        default_flow_style=False,
    )
    return f"---\n{text}---\n"


def split_markdown(path: Path) -> tuple[dict[str, Any], str]:
    """Split a case Markdown file into its frontmatter and its body.

    Args:
        path: The case file.

    Returns:
        ``(frontmatter mapping, body)``; the mapping is empty when the file
        has no frontmatter block.

    Raises:
        ValueError: The frontmatter is YAML but not a mapping.
    """
    text = path.read_text(encoding="utf-8")
    match = _FRONTMATTER.match(text)
    if match is None:
        return {}, text
    fields = yaml.safe_load(match.group(1)) or {}
    if not isinstance(fields, dict):
        raise ValueError(f"{path}: frontmatter is not a mapping")
    return fields, text[match.end() :]


def _tagged_cases(evals: Path, marker: str, prefix: str) -> list[tuple[Path, str]]:
    """Return ``(prompt.md, name)`` for every case tagged *marker*.

    The name is what follows *prefix* in the case's one tag that starts with
    it. A case with no such tag, or with several, raises ``ValueError``.
    """
    found = []
    for prompt in sorted(evals.rglob("prompt.md")):
        fields, _body = split_markdown(prompt)
        tags = [str(tag) for tag in fields.get("tags", [])]
        if marker not in tags:
            continue
        names = [tag.removeprefix(prefix) for tag in tags if tag.startswith(prefix)]
        if len(names) != 1:
            raise ValueError(
                f"{prompt}: a {marker} case names exactly one {prefix}<name> tag"
            )
        found.append((prompt, names[0]))
    return found


def rule_on_cases(evals: Path) -> list[tuple[Path, str]]:
    """List the cases that carry a rule's text.

    Args:
        evals: The ``evals/`` folder.

    Returns:
        ``(prompt.md, rule name)`` for every ``condition:rule-on`` case,
        sorted by path.

    Raises:
        ValueError: A case names no rule, or more than one.
    """
    return _tagged_cases(evals, "condition:rule-on", "rule:")


def output_style_cases(evals: Path) -> list[tuple[Path, str]]:
    """List the cases that carry an output style's text.

    Args:
        evals: The ``evals/`` folder.

    Returns:
        ``(prompt.md, style name)`` for every ``class:output-style`` case,
        sorted by path.

    Raises:
        ValueError: A case names no output style, or more than one.
    """
    return _tagged_cases(evals, "class:output-style", "component:output-style-")


def _sync_cases(
    evals: Path, cases: list[tuple[Path, str]], sources: Path, *, check: bool
) -> list[str]:
    """Compare each case with ``<sources>/<name>.md``; rewrite it unless *check*."""
    drift = []
    for prompt, name in cases:
        source = sources / f"{name}.md"
        if not source.is_file():
            drift.append(f"{prompt}: no source file at {source}")
            continue
        expected = runtime_rule_text(source)
        fields, body = split_markdown(prompt)
        if str(fields.get("append_system_prompt", "")).strip() == expected.strip():
            continue
        drift.append(f"{prompt.relative_to(evals.parent)}: out of step with {name}.md")
        if not check:
            fields["append_system_prompt"] = expected
            prompt.write_text(
                dump_frontmatter(fields) + body, encoding="utf-8", newline="\n"
            )
    return drift


def sync(evals: Path, rules: Path, *, check: bool) -> list[str]:
    """Bring each rule-on case's text in step with its rule.

    Args:
        evals: The ``evals/`` folder.
        rules: The folder that holds the rule files.
        check: Report drift without writing.

    Returns:
        One line per case that was out of step or whose rule is missing;
        empty when every case matches.
    """
    return _sync_cases(evals, rule_on_cases(evals), rules, check=check)


def sync_output_styles(evals: Path, styles: Path, *, check: bool) -> list[str]:
    """Bring each output-style case's text in step with its style.

    Args:
        evals: The ``evals/`` folder.
        styles: The folder that holds the output-style files.
        check: Report drift without writing.

    Returns:
        One line per case that was out of step or whose style is missing;
        empty when every case matches.
    """
    return _sync_cases(evals, output_style_cases(evals), styles, check=check)


def main(argv: list[str] | None = None) -> int:
    """Sync or check the rule and output-style cases.

    Args:
        argv: Command-line arguments; ``None`` reads ``sys.argv``.

    Returns:
        0 when every case is in step or was rewritten; 1 when ``--check``
        found drift.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--check", action="store_true", help="Report drift; write nothing."
    )
    args = parser.parse_args(argv)
    drift = [
        *sync(EVALS, RULES, check=args.check),
        *sync_output_styles(EVALS, OUTPUT_STYLES, check=args.check),
    ]
    for line in drift:
        print(line)
    if drift and args.check:
        print(
            f"sync-eval-rule-cases: {len(drift)} case(s) out of step; "
            "run python scripts/dev/sync_eval_rule_cases.py",
            file=sys.stderr,
        )
        return 1
    verb = "rewrote" if drift else "in step:"
    total = len(rule_on_cases(EVALS)) + len(output_style_cases(EVALS))
    print(f"sync-eval-rule-cases: {verb} {len(drift) or total} case(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
