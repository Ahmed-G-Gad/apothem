"""Block emission of artifacts containing hardcoded credentials.

Why this enforcement exists. The production-ready discipline M15 + the
code-craft security sub-discipline M13.8 both forbid hardcoded secrets in
source. A leaked AWS access key, GitHub token, JWT, or RSA private key costs
hours of credential rotation and may produce a real-world breach. The
pre-emission gate's mechanical bar 15 (M15 supply-chain) catches the literal
patterns distinctive enough that false-positive rate is acceptable while
true-positive coverage is high. The patterns curated below are the common
vendor-issued credential prefixes plus a generic high-entropy fallback.

Detection strategy. The grep applies a list of named patterns each tagged
with the credential class. A hit on any pattern produces a finding with the
line, the redacted match (first eight characters plus ellipsis to avoid
re-leaking the secret in the report), and the class label. Fenced code
blocks are NOT excluded — secrets pasted into a code block are still secrets
in source control. Lines carrying a verbatim authorship-banner identifier
are exempted from the entropy check only: a named pattern is reported on every
line.
"""

from __future__ import annotations

import codecs
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from apothem.conformity._grep_base import GrepResult, run_grep


@dataclass(frozen=True)
class SecretPattern:
    """One kind of credential and how to recognize it.

    Attributes:
        label: The kind, as a finding names it.
        pattern: What it looks like.
    """

    label: str
    pattern: re.Pattern[str]


# Curated credential-class patterns. Each label names the issuer or class
# so the operator can route the rotation. Patterns are anchored on the
# distinctive vendor prefix where one exists; the entropy heuristic catches
# the rest.
SECRET_PATTERNS: Final[tuple[SecretPattern, ...]] = (
    SecretPattern("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    SecretPattern(
        "GitHub personal access token", re.compile(r"\bghp_[A-Za-z0-9]{36}\b")
    ),
    SecretPattern("GitHub OAuth access token", re.compile(r"\bgho_[A-Za-z0-9]{36}\b")),
    SecretPattern(
        "GitHub server-to-server token", re.compile(r"\bghs_[A-Za-z0-9]{36}\b")
    ),
    SecretPattern(
        "GitHub app/refresh token",
        re.compile(r"\b(?:ghu|ghr)_[A-Za-z0-9]{36}\b"),
    ),
    SecretPattern(
        "GitHub fine-grained token",
        re.compile(r"\bgithub_pat_[A-Za-z0-9_]{36,}"),
    ),
    SecretPattern("OpenAI-style API key", re.compile(r"\bsk-[A-Za-z0-9]{32,}\b")),
    # These keys hold "-" and "_", and can end in either one. So do names made of
    # words: the "body" group is checked by _spells_words.
    SecretPattern(
        "OpenAI project API key",
        re.compile(r"\bsk-(?:proj|svcacct|admin)-(?P<body>[A-Za-z0-9_-]{32,})"),
    ),
    SecretPattern(
        "Anthropic API key", re.compile(r"\bsk-ant-(?P<body>[A-Za-z0-9_-]{32,})")
    ),
    SecretPattern("Google API key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    SecretPattern(
        "JWT (JSON Web Token)",
        re.compile(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b"),
    ),
    SecretPattern(
        "RSA private key header",
        re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC |DSA |PGP )?PRIVATE KEY-----"),
    ),
    SecretPattern("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
)

# A part of a hyphenated name: letters in lower case, in capitals or in camel
# case, with a number after them or alone.
_WORD_RE: Final[re.Pattern[str]] = re.compile(
    r"(?:[A-Z]+|[A-Za-z]?[a-z]*(?:[A-Z][a-z]+)*)[0-9]*"
)

# A key body has at least this many characters in parts that are not words. An
# issued key has far more; a commit id or a "2fa" in a branch name stays below it.
_MIN_RANDOM_CHARS: Final[int] = 20

# Canonical-banner identifiers. Lines containing any of these substrings
# are exempted from the entropy check, because the banner is a verbatim
# authorship surface. A named credential pattern is never exempted.
BANNER_ALLOW_LIST: Final[tuple[str, ...]] = (
    "ahmedgad.com",
    "me@ahmedgad.com",
    "github.com/ahmed-g-gad",
    "Ahmed G. Gad",
    "@ahmed-g-gad",
)

# Vendor-published documentation placeholders. AWS documents this access-key
# id and secret access key as the example values for its credential formats
# (IAM user guide, "Manage access keys"); they grant nothing, and docs or code
# samples quote them verbatim. Only an exact match is exempt: the rest of the
# line is still scanned, and any other key — including one that merely
# resembles a placeholder — is still reported.
DOCUMENTATION_EXAMPLE_CREDENTIALS: Final[frozenset[str]] = frozenset(
    {
        "AKIAIOSFODNN7EXAMPLE",
        "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
    }
)

# Generic high-entropy heuristic. A standalone alphanumeric token of this
# minimum length whose Shannon entropy exceeds the threshold is suspect.
# These thresholds favor precision over recall — common identifier shapes
# (kebab-case names, hex-coded constants) sit well below the entropy bar.
ENTROPY_TOKEN_MIN_LENGTH: Final[int] = 32
ENTROPY_BITS_PER_CHAR_THRESHOLD: Final[float] = 4.5
ENTROPY_TOKEN_RE: Final[re.Pattern[str]] = re.compile(r"\b[A-Za-z0-9_+/=-]{32,}\b")

# How many leading characters to keep when redacting the matched value
# in the finding report. Leaking the full secret in the audit log defeats
# the grep's purpose.
REDACT_PREFIX_LENGTH: Final[int] = 8

GREP_NAME: Final[str] = "secret-leak-grep"
RULE_ANCHOR: Final[str] = "M13.8 security + M15 production-ready"


@dataclass(frozen=True)
class Finding:
    """One credential found in the text.

    Attributes:
        line: The line, counted from 1.
        label: The kind of credential.
        redacted_match: The start of the match, with the rest hidden.
        rule: The rule the finding cites.
    """

    line: int
    label: str
    redacted_match: str
    rule: str = RULE_ANCHOR


def _line_in_banner(line: str) -> bool:
    """True iff the line carries a canonical-banner identifier."""
    return any(token in line for token in BANNER_ALLOW_LIST)


def _redact(value: str) -> str:
    """Show the first few characters; mask the rest."""
    if len(value) <= REDACT_PREFIX_LENGTH:
        return "***"
    return f"{value[:REDACT_PREFIX_LENGTH]}…(redacted, {len(value)} chars)"


def _spells_words(match: re.Match[str]) -> bool:
    """True iff the match's ``body`` group is words or filler, not a random key."""
    body = match.groupdict().get("body")
    if body is None:
        return False
    random_chars = sum(
        len(part)
        for part in re.split(r"[-_]+", body)
        if _WORD_RE.fullmatch(part) is None and len(set(part.lower())) > 2
    )
    return random_chars < _MIN_RANDOM_CHARS


def _shannon_entropy_bits_per_char(value: str) -> float:
    """Compute Shannon entropy in bits per character."""
    if not value:
        return 0.0
    counts: dict[str, int] = {}
    for char in value:
        counts[char] = counts.get(char, 0) + 1
    total = len(value)
    return -sum((c / total) * math.log2(c / total) for c in counts.values())


def decode_any_text(data: bytes) -> str:
    """Decode file content of any encoding, to look for a credential in it.

    A byte order mark names the encoding. Without one the bytes are read as
    UTF-8 with NUL dropped, so plain letters in unmarked UTF-16 still join up.

    Args:
        data: The file's bytes.

    Returns:
        The text. A byte that does not decode is U+FFFD, so nothing is left out.
    """
    for mark, encoding in (
        (codecs.BOM_UTF32_LE, "utf-32"),
        (codecs.BOM_UTF32_BE, "utf-32"),
        (codecs.BOM_UTF16_LE, "utf-16"),
        (codecs.BOM_UTF16_BE, "utf-16"),
    ):
        if data.startswith(mark):
            return data.decode(encoding, "replace")
    return data.decode("utf-8-sig", "replace").replace("\0", "")


def named_credentials(content: str) -> list[Finding]:
    """Return each credential of a known issuer in *content*, redacted.

    No line is exempt. A match that is exactly a published documentation
    placeholder is not a finding, and neither is an ``sk-ant-`` or ``sk-proj-``
    style match that spells words or filler, such as a branch name.
    """
    return [
        Finding(
            line=line_index,
            label=secret.label,
            redacted_match=_redact(match.group()),
        )
        for line_index, line in enumerate(content.splitlines(), start=1)
        for secret in SECRET_PATTERNS
        for match in secret.pattern.finditer(line)
        if match.group() not in DOCUMENTATION_EXAMPLE_CREDENTIALS
        and not _spells_words(match)
    ]


def check(content: str, path: Path | None = None) -> GrepResult:
    """Find credentials in *content*.

    A text that matches a named pattern is a finding, and so is a long token
    whose characters are random enough. A match that is exactly a placeholder a
    vendor publishes in its documentation
    (:data:`DOCUMENTATION_EXAMPLE_CREDENTIALS`) is not.

    Args:
        content: The file's text.
        path: The file the text belongs to, or None for stdin.

    Returns:
        The report; each finding carries the match redacted, never the secret.
    """
    findings = named_credentials(content)
    named_lines = {finding.line for finding in findings}
    for line_index, line in enumerate(content.splitlines(), start=1):
        # Generic high-entropy fallback. Skip lines already covered by a
        # named pattern to avoid double-reporting the same token, and lines
        # with an authorship-banner identifier.
        if line_index in named_lines or _line_in_banner(line):
            continue
        for match in ENTROPY_TOKEN_RE.finditer(line):
            token = match.group()
            if token in DOCUMENTATION_EXAMPLE_CREDENTIALS:
                continue
            entropy = _shannon_entropy_bits_per_char(token)
            if entropy >= ENTROPY_BITS_PER_CHAR_THRESHOLD:
                findings.append(
                    Finding(
                        line=line_index,
                        label=(
                            f"high-entropy token "
                            f"({entropy:.2f} bits/char ≥ "
                            f"{ENTROPY_BITS_PER_CHAR_THRESHOLD})"
                        ),
                        redacted_match=_redact(token),
                    )
                )
    findings.sort(key=lambda finding: finding.line)
    return GrepResult(
        grep=GREP_NAME,
        path=str(path) if path is not None else None,
        passed=not findings,
        findings=findings,
    )


if __name__ == "__main__":
    sys.exit(run_grep(check, sys.argv))
