"""always-on-budget-grep: body-budget conformity matcher for always-on rules.
Pointed at a rules directory it also holds the loaded always-on set and the rule
index to byte ceilings.

Why this enforcement exists. Always-on rules load into every session's
context as standing directives; aggregate body length is a multiplier on
every turn's cost. The token-budget-discipline rule caps each always-on
body at MAX_SUBSTANTIVE_WORDS (500) words (MAX_SUBSTANTIVE_TOKENS is the
older alias), with a pre-emptive warn-band at WARN_BAND_THRESHOLD nudging authors to plan a
path-filtered companion sub-rule before the hard ceiling triggers. Bodies
above the ceiling are decomposed into the demand-load companion-sub-rule
pattern ratified at rules/context-management.md and its companion
rules/context-management-scratch.md.

Unit. The counted unit is a whitespace-separated word, not a model token:
a word is often several model tokens. The report therefore names the unit
as words (``count-unit``, ``max-substantive-words``,
``substantive_words``); the 500 ceiling and its exclusions are unchanged.

Budget counter. The count is a whitespace-separated word count over the
rule body with three regions excluded:

  1. YAML frontmatter — content between the opening `---` and the second
     `---` delimiters at file head. Frontmatter declares the rule's
     classification, not its directive content.
  2. The trailing `## Bindings` section — bindings
     are pointers to peer artifacts, not standing directives. They
     consume context but do not raise body-content load.
  3. Companion-sub-rule pointers — the literal marker
     `(Companion Sub-Rule Anchor)` and the `See <path> §N` reference that
     follows it. The pointer names a demand-load surface; the surface itself
     loads on path-filter match and counts against its own (path-filtered)
     sibling rule, not the parent always-on body. Only the pointer is
     excluded: every other word on the marker's line is directive text and
     counts, so the marker cannot hide a sentence from the budget.

Loaded-size measurement. A harness that loads a rule file strips only the
frontmatter; the Bindings section and the pointer lines load with the rest.
The excluded regions are most of the always-on text, so the budget count
alone understates the standing context cost. Every finding therefore also
reports the frontmatter-stripped body as loaded (``loaded_bytes`` in UTF-8,
``loaded_chars``, ``loaded_words``), and the report sums them over the
always-on rules under ``always-on-loaded``. The per-finding figures are a
measurement and never change ``passed``; the aggregate ceiling below does.

Aggregate ceiling. The always-on set is small by decision: four core rules
plus the rule index. Its loaded size is therefore held to a byte ceiling
(``MAX_ALWAYS_ON_LOADED_BYTES``), and the index file to its own
(``MAX_INDEX_LOADED_BYTES``). Both apply when the matcher is pointed at the
shipped rules directory itself: an installed tree also holds the operator's own
rule files, which this ceiling does not govern. The report names the aggregate
ceiling under ``always-on-ceiling-bytes``; directory mode returns FAIL when the
aggregate or the index file is over its ceiling. The per-write ``check()`` entry
sees one file, so it enforces the body budget only; the byte ceilings are held
by the unit test over the shipped corpus.

Verdict matrix.
  pass — the rule is not always-on (alwaysApply false OR pathFilter
         non-empty), or the substantive word count is at or below the
         MAX_SUBSTANTIVE_WORDS ceiling. WARN_BAND_THRESHOLD-MAX
         counts produce an advisory in the finding payload but still
         pass the gate.
  FAIL — the substantive word count exceeds MAX_SUBSTANTIVE_WORDS;
         the rule must be decomposed into a path-filtered companion
         sub-rule with the parent body retaining only load-bearing
         anchors plus the `(Companion Sub-Rule Anchor)` pointer.
  FAIL — directory mode only: the loaded always-on set exceeds
         MAX_ALWAYS_ON_LOADED_BYTES, or the rule index exceeds
         MAX_INDEX_LOADED_BYTES.
  FAIL — directory mode only: the path-filtered rules one probe read
         loads (see PROBE_PATHS) exceed that probe's ceiling
         (PROBE_CEILINGS).

Path-loaded probes. A rule scoped by ``pathFilter`` is out of the always-on
set, but it loads whenever a file its globs match is read. The matcher reads
a fixed set of generic host-project paths, sums the loaded bytes of the scoped
rules each one matches, and reports the sums under ``path-loaded``. A rule whose
globs match every Markdown or source file shows up here even though the body
budget and the always-on ceiling never see it. Ordinary file reads, instruction
anchor reads (``CLAUDE.md``, ``AGENTS.md``) and documentation reads each have
their own ceiling; the anchor and documentation ceilings sit just above what
those reads load today, so they stop growth without cutting it.

Invocation. The matcher accepts either a single rule path on argv, a
directory (recurses over `*.md`), or `--stdin` reading the
rule body. When invoked with no path, defaults to scanning `rules/`
relative to the current working directory.
"""

from __future__ import annotations

import json
import re
import sys
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Final

# Module identity

GREP_NAME: Final[str] = "always-on-budget-grep"
RULE_ANCHOR: Final[str] = "D1 token-budget-discipline §Always-on body budget"
EXIT_PASS: Final[int] = 0
EXIT_FAIL: Final[int] = 2
STDIN_FLAG: Final[str] = "--stdin"

# Budget constants

# The rule names the ceiling MAX_SUBSTANTIVE_WORDS: the counted unit is a
# whitespace-separated word (see COUNT_UNIT). MAX_SUBSTANTIVE_TOKENS is kept
# as an alias for callers that import the older name.
MAX_SUBSTANTIVE_WORDS: Final[int] = 500
MAX_SUBSTANTIVE_TOKENS: Final[int] = MAX_SUBSTANTIVE_WORDS
WARN_BAND_THRESHOLD: Final[int] = 450
COUNT_UNIT: Final[str] = "whitespace-separated words"

# Aggregate byte ceilings over the frontmatter-stripped source text, the
# ``## Bindings`` section included. The ``claude_code``, ``opencode`` and
# ``antigravity`` adapters write each rule without that section and load less.
# The always-on set is the four core rules plus the rule index: 27,911 B of
# core text plus a 3,874 B index (31,785 B, measured 2026-12-04), with
# headroom for one revision of either. Raising a ceiling is a decision, not a drift fix (see
# rules/token-budget-discipline.md, "Aggregate Ceiling").
MAX_ALWAYS_ON_LOADED_BYTES: Final[int] = 40_250
MAX_INDEX_LOADED_BYTES: Final[int] = 5_250
INDEX_RULE_STEM: Final[str] = "apothem-rule-index"

# Path-loaded ceilings. A harness that reads a rule's ``paths`` globs loads the
# rule whenever a matching file is read, so a scoped rule whose globs match
# ``**/*.md`` or ``**/*.py`` costs nearly as much as an always-on one. Each
# probe below is a routine read of a generic host-project file; the scoped
# rules it matches are summed (loaded bytes, as above) and held to the ceiling
# of its class. Figures measured 2026-12-04.
#
# Ordinary files. A README inside a source tree is the heaviest: 108,062 B over
# 14 rules (the 13 that name README files plus clean-architecture-layers); the
# root README.md loads 96,399 B. clean-architecture-layers matches the whole
# source tree because a glob list cannot name every source-file type; the
# 11,663 B it adds to such a README fits under this ceiling. A new rule that
# matches every Markdown or source file trips this ceiling.
FILE_PROBE_PATHS: Final[tuple[str, ...]] = (
    "README.md",
    "CHANGELOG.md",
    "notes.md",
    "src/app/main.py",
    "web/app.ts",
    "package.json",
    "pyproject.toml",
    "config/settings.yaml",
    "packages/core/README.md",
)
MAX_PATH_LOADED_BYTES: Final[int] = 115_000
# Instruction anchors. Only the rules that govern an instruction file load on
# one: a CLAUDE.md read loads 4 rules (30,316 B: host-discovery and its
# companion, propagation, surgical-manipulation) and an AGENTS.md read 3
# (24,117 B: agents-md-convention, propagation, surgical-manipulation). A
# .github/copilot-instructions.md read loads 2 (12,352 B: propagation,
# surgical-manipulation); the rules that govern other .github files name
# those files, not the whole folder. The general authoring rules reach these
# files through the rule index instead. The ceiling is the largest read plus
# about 5%.
ANCHOR_PROBE_PATHS: Final[tuple[str, ...]] = (
    "CLAUDE.md",
    "AGENTS.md",
    ".github/copilot-instructions.md",
)
MAX_ANCHOR_PATH_LOADED_BYTES: Final[int] = 32_000
# Documentation pages: 124,786 B over 17 rules for docs/guide.md and
# 139,947 B over 20 rules for a page under site/content/docs/, each a rule that
# governs writing a docs page. The ceiling is the larger read plus about 5%.
DOCS_PROBE_PATHS: Final[tuple[str, ...]] = (
    "docs/guide.md",
    "site/content/docs/guide.mdx",
)
MAX_DOCS_PATH_LOADED_BYTES: Final[int] = 147_000
PROBE_PATHS: Final[tuple[str, ...]] = (
    FILE_PROBE_PATHS + ANCHOR_PROBE_PATHS + DOCS_PROBE_PATHS
)
PROBE_CEILINGS: Final[dict[str, int]] = {
    **dict.fromkeys(FILE_PROBE_PATHS, MAX_PATH_LOADED_BYTES),
    **dict.fromkeys(ANCHOR_PROBE_PATHS, MAX_ANCHOR_PATH_LOADED_BYTES),
    **dict.fromkeys(DOCS_PROBE_PATHS, MAX_DOCS_PATH_LOADED_BYTES),
}

# Region-exclusion markers

FRONTMATTER_DELIM: Final[str] = "---"
BINDINGS_HEADING_PREFIX: Final[str] = "## Bindings"
COMPANION_POINTER: Final[str] = "(Companion Sub-Rule Anchor)"
#: The marker plus an optional ``See <path>`` reference and one ``§`` anchor.
_POINTER_CLAUSE: Final[re.Pattern[str]] = re.compile(
    re.escape(COMPANION_POINTER) + r"(?:\s+See\s+`?[\w./-]+`?(?:\s+§[\w.]+)?)?"
)
RULE_GLOB: Final[str] = "*.md"
DEFAULT_SCAN_DIR: Final[str] = "rules"


@dataclass(frozen=True)
class Finding:
    """The budget verdict on one rule.

    Attributes:
        path: The file it read, or None for stdin.
        always_on: True when every session loads the rule.
        substantive_words: How many words count toward the budget.
        over_budget: True when they exceed it.
        warn_band: True when they come close to it.
        loaded_bytes: The size of the text a harness loads.
        loaded_chars: The same in characters.
        loaded_words: The same in words, counted or not.
        rule: The rule the finding cites.
    """

    path: str
    always_on: bool
    substantive_words: int
    over_budget: bool
    warn_band: bool
    loaded_bytes: int = 0
    loaded_chars: int = 0
    loaded_words: int = 0
    rule: str = RULE_ANCHOR


@dataclass(frozen=True)
class GrepResult:
    """Aggregated walk result for a single always-on-budget sweep.

    Attributes:
        grep: The validator's name.
        passed: The verdict.
        findings: One entry per rule read, over budget or not. A per-write check gives
            only the rule over budget.
        path_loaded: What the scoped rules load for each probe path, from
            :func:`measure_path_loaded`.
    """

    grep: str
    passed: bool
    findings: list[Finding] = field(default_factory=list)
    path_loaded: dict[str, dict[str, int]] = field(default_factory=dict)

    def to_json(self) -> str:
        """Return this report as a two-space-indented JSON string.

        Returns:
            The JSON text. Its payload carries ``{grep, passed, count-unit,
            max-substantive-words, warn-band-threshold, always-on-ceiling-bytes,
            always-on-loaded, path-loaded-ceiling-bytes, path-loaded, findings}``;
            ``always-on-loaded`` sums the loaded size of the always-on findings
            (``{rules, bytes, chars, words}``), ``always-on-ceiling-bytes`` is the byte
            ceiling that sum is held to in directory mode, ``path-loaded-ceiling-bytes``
            is the ceiling for ordinary file reads, ``path-loaded`` maps each probe path
            to the scoped rules it loads and the ceiling it is held to (``{rules, bytes,
            ceiling}``; empty unless the target is a directory), and each finding is
            flattened through ``dataclasses.asdict``.
        """
        always_on = [f for f in self.findings if f.always_on]
        payload = {
            "grep": self.grep,
            "passed": self.passed,
            "count-unit": COUNT_UNIT,
            "max-substantive-words": MAX_SUBSTANTIVE_WORDS,
            "warn-band-threshold": WARN_BAND_THRESHOLD,
            "always-on-ceiling-bytes": MAX_ALWAYS_ON_LOADED_BYTES,
            "always-on-loaded": {
                "rules": len(always_on),
                "bytes": sum(f.loaded_bytes for f in always_on),
                "chars": sum(f.loaded_chars for f in always_on),
                "words": sum(f.loaded_words for f in always_on),
            },
            "path-loaded-ceiling-bytes": MAX_PATH_LOADED_BYTES,
            "path-loaded": self.path_loaded,
            "findings": [asdict(f) for f in self.findings],
        }
        return json.dumps(payload, indent=2)


def parse_frontmatter(content: str) -> tuple[dict[str, str], str]:
    """Split frontmatter from body.

    Args:
        content: full rule file content.

    Returns:
        Tuple of (frontmatter mapping, body text). Frontmatter values are
        stripped of surrounding quotes; missing keys yield an empty
        mapping. When no frontmatter is present, returns ({}, content).

    The parser tolerates a leading HTML comment
    block on Markdown rules preceding the frontmatter — it locates the
    first `---` delimiter line that opens a YAML block whose immediate
    content lines look like `key: value` pairs.
    """
    lines = content.splitlines()
    start_index = -1
    for i, line in enumerate(lines):
        if line.strip() == FRONTMATTER_DELIM:
            start_index = i
            break
    if start_index == -1:
        return {}, content
    end_index = -1
    for i in range(start_index + 1, len(lines)):
        if lines[i].strip() == FRONTMATTER_DELIM:
            end_index = i
            break
    if end_index == -1:
        return {}, content
    fm: dict[str, str] = {}
    for raw in lines[start_index + 1 : end_index]:
        if ":" not in raw:
            continue
        key, _, value = raw.partition(":")
        fm[key.strip()] = value.strip().strip('"').strip("'")
    body = "\n".join(lines[end_index + 1 :])
    return fm, body


def loaded_body(content: str) -> str:
    """Return the rule text a harness loads: everything after the frontmatter.

    Uses the same delimiter search as :func:`parse_frontmatter` but slices
    the original text, so line endings and the trailing newline are kept and
    the byte count is the on-disk count. With no frontmatter block, the whole
    content loads.

    Args:
        content: The whole rule file.

    Returns:
        The text after the closing ``---``, or *content* when no block is closed.

    Example:
        >>> loaded_body("---\\nalwaysApply: true\\n---\\n# Rule\\n")
        '# Rule\\n'
    """
    lines = content.splitlines(keepends=True)
    start_index = -1
    for i, line in enumerate(lines):
        if line.strip() == FRONTMATTER_DELIM:
            start_index = i
            break
    if start_index == -1:
        return content
    for i in range(start_index + 1, len(lines)):
        if lines[i].strip() == FRONTMATTER_DELIM:
            return "".join(lines[i + 1 :])
    return content


def measure_loaded(content: str) -> tuple[int, int, int]:
    """Return ``(bytes, chars, words)`` of the loaded rule text.

    Bytes are UTF-8; words are whitespace-separated, the same unit the budget
    counter uses, but with nothing excluded beyond the frontmatter.

    Args:
        content: The rule file's whole text, frontmatter included.

    Returns:
        The three counts, in that order.

    Example:
        >>> measure_loaded("---\\nalwaysApply: true\\n---\\n# Rule\\n")
        (7, 7, 2)
    """
    body = loaded_body(content)
    return len(body.encode("utf-8")), len(body), len(body.split())


def is_always_on(frontmatter: dict[str, str]) -> bool:
    """Classify a rule as always-on per its frontmatter.

    A rule is always-on iff `alwaysApply` is the literal string `true`
    AND `pathFilter` is empty (absent or whitespace-only). Path-filtered
    rules demand-load on glob match and are exempt from the body budget.

    Args:
        frontmatter: The rule's keys and values, from :func:`parse_frontmatter`.

    Returns:
        True for an always-on rule.

    Example:
        >>> is_always_on({"alwaysApply": "true"})
        True
        >>> is_always_on({"alwaysApply": "true", "pathFilter": "**/*.py"})
        False
    """
    apply_value = frontmatter.get("alwaysApply", "").lower()
    path_filter = frontmatter.get("pathFilter", "").strip()
    return apply_value == "true" and path_filter == ""


def strip_bindings_section(body: str) -> str:
    """Remove the trailing `## Bindings` section.

    Bindings are reciprocal pointers to peer artifacts, not standing
    directives; they are excluded from the substantive token count per
    the rule's exclusion list.

    Args:
        body: The rule text without its frontmatter.

    Returns:
        The lines above the heading; *body* itself when it has none.
    """
    lines = body.splitlines()
    cut = -1
    for i, line in enumerate(lines):
        if line.lstrip().startswith(BINDINGS_HEADING_PREFIX):
            cut = i
            break
    if cut == -1:
        return body
    return "\n".join(lines[:cut])


def strip_companion_pointers(body: str) -> str:
    """Remove each companion-sub-rule pointer, keeping the rest of its line.

    The pointer is the ``(Companion Sub-Rule Anchor)`` marker plus the
    ``See <path> §N`` reference after it. It names a demand-load surface; the
    surface itself is weighed against its own path-filtered sibling rule, not
    the parent always-on body. Any other text on the line still counts.
    """
    return _POINTER_CLAUSE.sub(" ", body)


def count_substantive_words(body: str) -> int:
    """Count whitespace-separated words in the post-exclusion body.

    The count is reproducible and platform-stable; markdown markers are
    counted as words because they consume context just as words do. It is
    not a model-token count.
    """
    return len(body.split())


def measure(content: str) -> tuple[bool, int]:
    """Measure the always-on classification and the substantive word count.

    Args:
        content: The rule file's whole text, frontmatter included.

    Returns:
        Tuple of (always_on, substantive_word_count). When the rule is
        not always-on, the count is still reported for transparency but
        the verdict is always pass.
    """
    frontmatter, body = parse_frontmatter(content)
    always_on = is_always_on(frontmatter)
    body_no_bindings = strip_bindings_section(body)
    body_no_pointers = strip_companion_pointers(body_no_bindings)
    return always_on, count_substantive_words(body_no_pointers)


def _finding(content: str, path_str: str) -> Finding:
    """Measure one rule body and build its finding (budget + loaded size)."""
    always_on, words = measure(content)
    over = always_on and words > MAX_SUBSTANTIVE_WORDS
    warn = always_on and (not over) and words >= WARN_BAND_THRESHOLD
    loaded_bytes, loaded_chars, loaded_words = measure_loaded(content)
    return Finding(
        path=path_str,
        always_on=always_on,
        substantive_words=words,
        over_budget=over,
        warn_band=warn,
        loaded_bytes=loaded_bytes,
        loaded_chars=loaded_chars,
        loaded_words=loaded_words,
    )


def check_file(path: Path) -> Finding:
    """Apply the matcher to a single rule file."""
    return _finding(path.read_text(encoding="utf-8"), str(path))


def check(content: str, path: Path | None = None) -> GrepResult:
    """Per-Write dispatch entry consumed by `conformity/gate.py`.

    The gate calls this on every write. A file that is not a rule, or a rule
    that is not always on, passes without a finding.

    Args:
        content: The text about to be written.
        path: Where it goes, or None for stdin.

    Returns:
        A failing report with one finding for an over-budget rule; a passing one without
        findings otherwise.
    """
    path_str = str(path) if path is not None else "<stdin>"
    if path is not None and not path_str.endswith(".md"):
        return GrepResult(grep=GREP_NAME, passed=True, findings=[])
    finding = _finding(content, path_str)
    if not finding.over_budget:
        return GrepResult(grep=GREP_NAME, passed=True, findings=[])
    return GrepResult(grep=GREP_NAME, passed=False, findings=[finding])


def discover_rule_files(target: Path) -> list[Path]:
    """Resolve a target into the rule files to inspect.

    Args:
        target: A rule file, or a folder.

    Returns:
        The file itself, or every rule file below the folder in name order.

    Raises:
        FileNotFoundError: *target* does not exist.
    """
    if target.is_file():
        return [target]
    if target.is_dir():
        return sorted(target.rglob(RULE_GLOB))
    raise FileNotFoundError(f"target does not exist: {target}")


def over_byte_ceiling(findings: list[Finding], *, single_file: bool = False) -> bool:
    """Return True when the loaded always-on set or the index file is too big.

    The index ceiling applies to the index file wherever it appears in
    *findings*.

    Args:
        findings: The verdict on each rule read.
        single_file: The run read one file. The total of the always-on set says
            something only over a whole rules folder, so it is then not judged.

    Returns:
        True when either ceiling that applies is exceeded.
    """
    index_over = any(
        Path(f.path).stem == INDEX_RULE_STEM and f.loaded_bytes > MAX_INDEX_LOADED_BYTES
        for f in findings
    )
    if single_file:
        return index_over
    total = sum(f.loaded_bytes for f in findings if f.always_on)
    return index_over or total > MAX_ALWAYS_ON_LOADED_BYTES


def path_globs(frontmatter: dict[str, str]) -> list[str]:
    """Return the rule's ``pathFilter`` as a list of globs (empty when unscoped).

    Args:
        frontmatter: The rule's frontmatter fields as text.

    Returns:
        The globs, split at commas and stripped.

    Example:
        >>> path_globs({"pathFilter": "**/*.py, tests/**"})
        ['**/*.py', 'tests/**']
    """
    raw = frontmatter.get("pathFilter", "")
    return [item.strip() for item in raw.split(",") if item.strip()]


def _glob_regex(pattern: str) -> re.Pattern[str]:
    """Translate one ``.gitignore``-style glob to a regex over a relative path.

    A pattern with no inner ``/`` matches at any depth, a leading ``/``
    anchors it to the root, ``**/`` spans directories, and a trailing ``/**``
    matches everything below. This is how Claude Code matches a rule's
    ``paths`` against the file being read.
    """
    anchored = "/" in pattern.rstrip("/")
    body = pattern.lstrip("/")
    out: list[str] = []
    i = 0
    while i < len(body):
        if body.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif body.startswith("/**", i) and i + 3 == len(body):
            out.append("/.*")
            i += 3
        elif body.startswith("**", i):
            out.append(".*")
            i += 2
        elif body[i] == "*":
            out.append("[^/]*")
            i += 1
        elif body[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(body[i]))
            i += 1
    prefix = "" if anchored else "(?:.*/)?"
    return re.compile(prefix + "".join(out) + r"\Z")


def glob_matches(patterns: Sequence[str], path: str) -> bool:
    """Return True when any of *patterns* matches *path* or a directory above it.

    Args:
        patterns: Glob patterns, as a rule's ``pathFilter`` lists them.
        path: A file, relative to the project, with ``/`` between its parts.

    Returns:
        True on the first match; False for an empty list of patterns.
    """
    parts = path.split("/")
    candidates = ["/".join(parts[:end]) for end in range(1, len(parts) + 1)]
    regexes = [_glob_regex(pattern) for pattern in patterns]
    return any(rx.match(c) for rx in regexes for c in candidates)


def measure_path_loaded(paths: Sequence[Path]) -> dict[str, dict[str, int]]:
    """Return, per probe in :data:`PROBE_PATHS`, the scoped rules it loads.

    A rule counts toward a probe when it is not always-on and one of its
    ``pathFilter`` globs matches the probe path; its loaded bytes are the
    frontmatter-stripped text, as for the always-on set. Each entry also
    carries the probe's ceiling from :data:`PROBE_CEILINGS`.

    Args:
        paths: The rule files to measure.

    Returns:
        Probe path -> ``{"rules", "bytes", "ceiling"}``.
    """
    scoped: list[tuple[list[str], int]] = []
    for path in paths:
        content = path.read_text(encoding="utf-8")
        frontmatter, _ = parse_frontmatter(content)
        globs = path_globs(frontmatter)
        if globs and not is_always_on(frontmatter):
            scoped.append((globs, len(loaded_body(content).encode("utf-8"))))
    report: dict[str, dict[str, int]] = {}
    for probe in PROBE_PATHS:
        hits = [size for globs, size in scoped if glob_matches(globs, probe)]
        report[probe] = {
            "rules": len(hits),
            "bytes": sum(hits),
            "ceiling": PROBE_CEILINGS[probe],
        }
    return report


def over_path_ceiling(path_loaded: dict[str, dict[str, int]]) -> bool:
    """Return True when any probe loads more than its own ceiling."""
    return any(v["bytes"] > v["ceiling"] for v in path_loaded.values())


def _read_stdin_finding() -> Finding:
    """Measure a rule body read from stdin as one finding."""
    return _finding(sys.stdin.read(), "<stdin>")


def _parse_args(argv: list[str]) -> tuple[bool, Path]:
    """Return ``(read_stdin, target)``; usage errors exit ``EXIT_USAGE`` (3).

    The parser is imported here, not at module top, so ``check()`` stays
    stdlib-only for the gate's in-process load.
    """
    from apothem.conformity._grep_base import make_parser

    parser = make_parser(GREP_NAME, __doc__)
    parser.add_argument(
        "target",
        nargs="?",
        default=DEFAULT_SCAN_DIR,
        help=f"rule file or directory to measure (default: {DEFAULT_SCAN_DIR})",
    )
    parser.add_argument(
        STDIN_FLAG,
        dest="stdin",
        action="store_true",
        help="measure one rule body read from stdin",
    )
    args = parser.parse_args(argv[1:])
    target = Path(args.target)
    if not args.stdin and not target.exists():
        parser.error(f"target does not exist: {target}")
    return bool(args.stdin), target


def _main(argv: list[str]) -> int:
    """Check the root that *argv* names, print the report, return the exit code."""
    read_stdin, target = _parse_args(argv)
    if read_stdin:
        finding = _read_stdin_finding()
        result = GrepResult(
            grep=GREP_NAME,
            passed=not finding.over_budget,
            findings=[finding],
        )
        print(result.to_json())
        return EXIT_PASS if result.passed else EXIT_FAIL

    paths = discover_rule_files(target)
    findings = [check_file(p) for p in paths]
    failed = [f for f in findings if f.over_budget]
    single_file = target.is_file()
    # The probes weigh a whole rules directory; one file has no probe report.
    path_loaded = {} if single_file else measure_path_loaded(paths)
    result = GrepResult(
        grep=GREP_NAME,
        passed=not failed
        and not over_byte_ceiling(findings, single_file=single_file)
        and not over_path_ceiling(path_loaded),
        findings=findings,
        path_loaded=path_loaded,
    )
    print(result.to_json())
    return EXIT_PASS if result.passed else EXIT_FAIL


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
