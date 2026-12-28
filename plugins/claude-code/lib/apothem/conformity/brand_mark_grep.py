"""Flag brand-mark display/identifier form drift on brand-touched surfaces.

Why this enforcement exists. The brand-mark convention sub-mandate (the
display brand ``Apothem`` PascalCase versus the identifier
``apothem`` lowercase) carries a per-surface canonical form: human-
readable display surfaces render PascalCase; machine-resolved identifier
surfaces honor ecosystem-normalized lowercase (PEP-503, URL conventions,
package-manager naming). A wordmark spelled lowercase on a display
surface, or a Python distribution name spelled PascalCase, is drift the
M9 visual leverage + M14 sibling convergence + M3 ten-dimension
consistency bars catch at the pre-emission gate.

Detection strategy. Per-line scan over the brand-touched glob set. Each
occurrence of ``\\b(apothem|Apothem)\\b`` is classified against two
high-confidence pattern sets: an identifier-context set (URL paths,
package-manager install commands, environment variables, file basenames,
Python imports, suite folder, repo path) and a display-context set
(Markdown H1 with brand-name, site-title metadata, frontmatter title:,
alt-text, OG/Twitter meta-title, SVG title/desc). Drift findings emit
only when the classification is high-confidence: PascalCase form on an
identifier-context line, or lowercase form on a display-context line.
An occurrence that fits neither set passes this scan.

Prose. A sentence names the product ``Apothem``, in documentation, comments,
docstrings and messages alike. The prose scan flags the lowercase word where
only a sentence can put it: after a word such as *the*, *an*, *when* or
*that*, in the possessive, or before a verb (*is*, *writes*). It skips what is
spelled lowercase by design: inline code, paths, URLs, the command and its
subcommands (*the apothem command*, *run apothem verify*), the package, and
the geometry term, recognized by the words around it (*hexagon*, *polygon*).

Path filter. The matcher early-exits on out-of-scope paths, so tests and
plan-suite scratch are not inspected. The brand-touched globs at
``IN_SCOPE_PREFIXES`` and ``IN_SCOPE_FILENAMES`` get both scans. The paths at
``PROSE_SCOPE_PREFIXES`` get the prose scan only: they are mostly code, where
the display patterns would misread a field name.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from apothem.conformity._grep_base import GrepResult, is_third_party_vendored, run_grep

# Brand-mark occurrence regex. Word-boundary anchors prevent partial
# matches inside identifiers like ``ahmed-g-gad/apothem-internals`` (which
# remains a single match starting at the canonical token).
BRAND_RE: Final[re.Pattern[str]] = re.compile(r"\b(apothem|Apothem)\b")

# Identifier-context line patterns. When a line matches one of these,
# the canonical form on that line is lowercase ``apothem``. A
# PascalCase ``Apothem`` occurrence on such a line is identifier-on-
# display-surface drift.
IDENTIFIER_CONTEXT_PATTERNS: Final[tuple[re.Pattern[str], ...]] = tuple(
    re.compile(pat, re.IGNORECASE)
    for pat in (
        # URL paths
        r"github\.com/[\w-]+/apothem",
        r"apothem\.ahmedgad\.com",
        # Package-manager install commands
        r"\bbrew\s+install\s+\S*apothem",
        r"\bscoop\s+install\s+\S*apothem",
        r"\bwinget\s+install\s+\S*apothem",
        r"\bpacman\s+-S\s+\S*apothem",
        r"\b(apt|dnf|yum)\s+install\s+\S*apothem",
        # CLI invocations
        r"\$\s*apothem\b",
        r"\bapothem\s+--",
        # Python module references
        r"\bimport\s+apothem\b",
        r"\bfrom\s+apothem[\w.]*\s+import\b",
        # Versioned/typed file basenames
        r"\bapothem-v?\d",
        r"\bapothem[_.]\d",
        r"\bapothem\.(rb|json|ya?ml|toml|spec|whl|tar|deb|rpm)\b",
        # Env-var prefix (upper-snake identifier form)
        r"\bAPOTHEM_\w+",
        # Suite folder path
        r"/.plans/[\w-]*apothem",
        # Repo path under owner
        r"\bahmed-g-gad/[\w-]*apothem",
        # PEP-621 distribution name field
        r'^\s*name\s*=\s*"apothem"',
        # Homebrew formula filename
        r"/Formula/apothem",
        # Scoop manifest filename
        r"/bucket/apothem\.json",
        # Winget package-identifier segment
        r"ahmed-g-gad\.apothem",
        # PKGBUILD pkgname
        r"\bpkgname=apothem",
        # Docker image
        r"\bahmed-g-gad/apothem",
    )
)

# Display-context line patterns. When a line matches one of these, the
# canonical form on that line is PascalCase ``Apothem``. A lowercase
# ``apothem`` occurrence on such a line (outside URL/identifier sub-
# expressions also on the line) is display-form drift.
DISPLAY_CONTEXT_PATTERNS: Final[tuple[re.Pattern[str], ...]] = tuple(
    re.compile(pat)
    for pat in (
        # Markdown H1/H2 referencing the brand
        r"^#{1,6}\s+.*(?:Apothem|apothem)",
        # Site metadata fields
        r"^\s*site_name\s*:",
        r"^\s*site_description\s*:",
        # YAML frontmatter title field
        r'^\s*title\s*:\s*["\']?(?:Apothem|apothem)',
        # alt-text attribute
        r'\balt\s*=\s*["\'][^"\']*(?:Apothem|apothem)',
        # SVG accessibility elements
        r"<(?:title|desc|text)[^>]*>(?:Apothem|apothem)",
        # OG / Twitter meta tags
        r"\b(?:og:title|og:site_name|twitter:title|twitter:image:alt)\b",
        # JSON-LD name field
        r'"name"\s*:\s*"(?:Apothem|apothem)"',
        # CLI banner H1 wording
        r"\bApothem\s+v\d",
        # Homebrew formula desc field
        r'^\s*desc\s+"',
        # PEP-621 description field
        r'^\s*description\s*=\s*"',
        # AUR pkgdesc / .deb Description / .rpm Summary
        r"^\s*pkgdesc\s*=",
        r"^\s*Description\s*:",
        r"^\s*Summary\s*:",
        # Winget ShortDescription / Description
        r"^\s*(?:ShortDescription|Description|PackageName)\s*:",
    )
)

# In-scope path prefixes (relative to project root). The matcher's
# classification only fires when the inspected path starts with one of
# these or matches one of the IN_SCOPE_FILENAMES bare basenames.
IN_SCOPE_PREFIXES: Final[tuple[str, ...]] = (
    "site/",
    "assets/",
    ".github/",
    "bin/",
)

# Paths that get the prose scan only.
PROSE_SCOPE_PREFIXES: Final[tuple[str, ...]] = (
    "src/apothem/",
    "scripts/",
    "examples/",
    "evals/",
)

# The command's subcommands and the nouns that name the command or the package:
# before one of these the lowercase form is an identifier.
_IDENTIFIER_NEXT: Final[str] = (
    r"(?:quickstart|install|update|uninstall|verify|status|diff|rollback|backups"
    r"|migrate-workspace|harnesses|profile|doctor|completion|learning|routing"
    r"|commands?|shims?|launchers?|executables?|scripts?|packages?|modules?"
    r"|distributions?|wheels?|namespace|manifest)\b"
)
# Words that stand before a name in a sentence and never before one in code or
# in a command line.
_PROSE_LEAD: Final[str] = (
    r"(?:the|an?|this|that|each|every|any|when|whenever|if|because|since|which"
    r"|where|while|whether|how|what|until|unless|as|of|in|on|by|into|to|than"
    r"|newer|older|inside|outside|against)"
)
# Verbs that make the name a subject. A subcommand that ends in "s" is excluded
# by ``_IDENTIFIER_NEXT``.
_PROSE_VERB: Final[str] = (
    r"(?:is|was|has|had|does|did|can|cannot|could|may|must|will|would|should"
    r"|itself|never|also|[a-z]{3,}s)\b"
)
# A bare lowercase mark: not part of a path, a dotted name, a longer identifier
# or a quoted string.
_BARE_MARK: Final[str] = r"(?<![\w./\\@:$%{<\[\"'=*-])apothem(?![\w/\\:@=\"*-]|\.\w)"
# The name joined to a participle, as in "written by Apothem".
_BARE_COMPOUND: Final[str] = (
    r"(?<![\w./\\@:$%{<\[\"'=*-])apothem(?=-(?:authored|maintained|written)\b)"
)
PROSE_RE: Final[re.Pattern[str]] = re.compile(
    rf"{_BARE_MARK}'s\b"
    rf"|{_BARE_COMPOUND}"
    rf"|\b(?i:{_PROSE_LEAD})\s+{_BARE_MARK}(?!'|\s+{_IDENTIFIER_NEXT})"
    rf"|{_BARE_MARK}(?=\s+(?!{_IDENTIFIER_NEXT}){_PROSE_VERB})"
)
# The line is about the geometry term, or about the logo that draws it.
GEOMETRY_RE: Final[re.Pattern[str]] = re.compile(
    r"polygon|hexagon|geometr|emerald|Why \"apothem\"|apothem (?:mark|line|accent|distance)",
    re.IGNORECASE,
)
# The lowercase mark as a word of its own in a title or an attribute.
_DISPLAY_WORD_RE: Final[re.Pattern[str]] = re.compile(
    rf"(?<![\w./\\@:$%{{-])apothem(?![\w/\\:@-]|\.\w|\s+{_IDENTIFIER_NEXT})"
)
# Indentation and comment markers that open a line of wrapped prose.
_LINE_LEAD: Final[str] = " \t#/*>-"
_CODE_SPAN_RE: Final[re.Pattern[str]] = re.compile(r"``[^`]*``|`[^`]*`")

# In-scope bare filenames (root-level singletons).
IN_SCOPE_FILENAMES: Final[frozenset[str]] = frozenset(
    {
        "README.md",
        "CHANGELOG.md",
        "SUPPORT.md",
        "SECURITY.md",
        "LICENSE",
        "pyproject.toml",
        "scripts/installer/install.sh",
        "scripts/installer/install.ps1",
        "scripts/installer/update.sh",
        "scripts/installer/update.ps1",
        "scripts/installer/uninstall.sh",
        "scripts/installer/uninstall.ps1",
    }
)

GREP_NAME: Final[str] = "brand-mark-grep"
RULE_ANCHOR: Final[str] = (
    "rules/plain-language.md (brand-mark display/identifier casing)"
)
DISPLAY_FORM: Final[str] = "Apothem"
IDENTIFIER_FORM: Final[str] = "apothem"


@dataclass(frozen=True)
class Finding:
    """One brand-mark form-drift occurrence."""

    # The line, counted from 1.
    line: int
    # The form of the name that was found.
    match: str
    # "display-form-on-identifier-surface", "identifier-form-on-display-surface"
    # or "identifier-form-in-prose".
    drift: str
    # The first 200 characters of the line.
    context: str
    # The rule the finding cites.
    rule: str = RULE_ANCHOR


def _in_scope(path: Path | None) -> bool:
    """Return True when *path* is a file that shows the brand name.

    Files are in scope by a folder prefix or by their name. Text from stdin,
    without a path, is judged by its content alone, so it always is.
    """
    if path is None:
        return True  # CLI use without a target path; classify by content alone.
    # Normalize to forward-slash for cross-platform glob match.
    rel = path.as_posix()
    if path.name in IN_SCOPE_FILENAMES:
        return True
    for prefix in IN_SCOPE_PREFIXES:
        if rel.startswith(prefix) or f"/{prefix}" in rel:
            return True
    return False


def _in_prose_scope(path: Path | None) -> bool:
    """Return True when *path* gets the prose scan."""
    if path is None or _in_scope(path):
        return True
    rel = path.as_posix()
    if is_third_party_vendored(path):
        return False
    return any(
        rel.startswith(prefix) or f"/{prefix}" in rel for prefix in PROSE_SCOPE_PREFIXES
    )


def _prose_drift(line: str, next_line: str) -> list[str]:
    """Return each lowercase mark that *line* uses as the product's name.

    The first word of *next_line* decides a mark that ends the line: the text
    may go on with *command* or another word that keeps it an identifier.
    """
    if GEOMETRY_RE.search(line):
        return []
    text = _CODE_SPAN_RE.sub("``", line).rstrip()
    joined = f"{text} {next_line.lstrip(_LINE_LEAD).partition(' ')[0]}"
    return [
        IDENTIFIER_FORM
        for match in PROSE_RE.finditer(joined)
        if match.start() < len(text)
    ]


def _classify(line: str, occurrence: re.Match[str], *, markdown: bool) -> str | None:
    """Return the drift label of one occurrence, or None when its form fits.

    The capitalized form drifts only where the occurrence itself is part of an
    identifier, and the lowercase form only where it stands as a bare word on a
    display line, so a line that holds a URL beside a sentence passes. A line
    that starts with ``#`` is a heading only in Markdown.
    """
    if occurrence.group() == DISPLAY_FORM:
        in_identifier = any(
            found.start() <= occurrence.start() and occurrence.end() <= found.end()
            for pattern in IDENTIFIER_CONTEXT_PATTERNS
            for found in pattern.finditer(line)
        )
        is_display = any(p.search(line) for p in DISPLAY_CONTEXT_PATTERNS)
        if in_identifier and not is_display:
            return "display-form-on-identifier-surface"
        return None
    if not markdown and line.lstrip().startswith("#"):
        return None
    if GEOMETRY_RE.search(line) or not any(
        p.search(line) for p in DISPLAY_CONTEXT_PATTERNS
    ):
        return None
    spans = [m.span() for m in _CODE_SPAN_RE.finditer(line)]
    in_code = any(start <= occurrence.start() < end for start, end in spans)
    if in_code or not _DISPLAY_WORD_RE.match(line, occurrence.start()):
        return None
    return "identifier-form-on-display-surface"


def check(content: str, path: Path | None = None) -> GrepResult:
    """Scan content for the wrong form of the product's name.

    Args:
        content: The artifact body.
        path: Its path relative to the project root, which decides the scans
            it gets; None (stdin with no target) gets both.

    Returns:
        One finding per drifted occurrence; ``passed`` is True when there is
        none or the path is out of scope. Lines inside a fenced code block are
        not scanned.

    Example:
        >>> lowercase = "Apothem".lower()
        >>> comment = f"# When {lowercase} runs"
        >>> check(comment, Path("scripts/x.py")).findings[0].drift
        'identifier-form-in-prose'
        >>> check("Run the apothem command.", Path("scripts/x.py")).passed
        True
    """
    full_scan = _in_scope(path)
    markdown = path is None or path.suffix in {".md", ".mdx"}
    if not full_scan and not _in_prose_scope(path):
        return GrepResult(
            grep=GREP_NAME,
            path=str(path) if path is not None else None,
            passed=True,
            findings=[],
        )

    findings: list[Finding] = []
    inside_fence = False
    lines = content.splitlines()
    for line_index, line in enumerate(lines, start=1):
        if line.startswith("```"):
            inside_fence = not inside_fence
            continue
        if inside_fence:
            continue
        drifted = [
            (occurrence.group(), drift)
            for occurrence in (BRAND_RE.finditer(line) if full_scan else ())
            if (drift := _classify(line, occurrence, markdown=markdown)) is not None
        ]
        if not drifted:
            drifted = [
                (match, "identifier-form-in-prose")
                for match in _prose_drift(
                    line, lines[line_index] if line_index < len(lines) else ""
                )
            ]
        findings.extend(
            Finding(
                line=line_index,
                match=match,
                drift=drift,
                context=line.strip()[:200],
            )
            for match, drift in drifted
        )
    return GrepResult(
        grep=GREP_NAME,
        path=str(path) if path is not None else None,
        passed=not findings,
        findings=findings,
    )


if __name__ == "__main__":
    sys.exit(run_grep(check, sys.argv))
