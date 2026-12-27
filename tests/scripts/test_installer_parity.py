"""Mechanical parity guard for the paired POSIX / PowerShell installers.

``scripts/installer/install.sh`` and ``update.sh`` (POSIX) and their
``install.ps1`` / ``update.ps1`` siblings (PowerShell) are hand-duplicated:
each independently reimplements the same trust model — release-tag
recognition, the verification-bypass opt-out, and the source-precedence
order. The pairs drifted already: the POSIX ``is_release_tag`` accepted
pre-release and malformed tags that the anchored PowerShell
``Test-ReleaseTag`` regex rejected, taking a pinned pre-release down the wrong
verify branch, and once install.sh was fixed, update.sh kept the loose copy.
In the other direction, ``Test-ReleaseTag`` applied its regex with ``-match``,
which ignores case, so ``V1.2.3`` passed it and failed ``is_release_tag``. Its
``$`` anchor also matched before a final newline, so ``v1.2.3`` with a
trailing newline passed it and failed ``is_release_tag`` too. With no ref
pinned, ``Resolve-LatestTag`` also filtered ``git ls-remote`` output with
``-match``, so it resolved a ``V9.9.9`` tag that ``resolve_latest_tag`` skips.

Full unification of the scripts is out of scope. These tests are a drift
guard over the extractable decision-table constants: they read the scripts and
assert that the SemVer recognition shape, the latest-tag filter, the
verification-bypass environment variable name, and the source-precedence order
agree, and that the pairs say the same thing where it matters: the tag gate
(signature, key pin, and the signed tag object naming its release), the
cosign check of the tag's commit, the checksum-mode caveat and its gate,
what a swap into APOTHEM_HOME does with what is there, and how a script
finishes an engine run that ends as partial (exit code 2). PowerShell writes
``-`` where the POSIX scripts write an em dash, and ``-Yes`` where they write
``--yes``, so the compared phrases stop short of those. The release-tag shape,
the latest-tag filter, the tag-gate messages and the partial-run line are
guarded for both the install and the update pair; the other checks cover the
install pair. A future edit to one script that does not mirror its sibling
trips a finding here instead of shipping a silent divergence.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import zlib
from pathlib import Path

import pytest

REPO_ROOT: Path = Path(__file__).resolve().parents[2]
INSTALLER: Path = REPO_ROOT / "scripts" / "installer"

SCRIPTS: dict[str, str] = {
    name: (INSTALLER / name).read_text(encoding="utf-8")
    for name in ("install.sh", "install.ps1", "update.sh", "update.ps1")
}
SH: str = SCRIPTS["install.sh"]
PS1: str = SCRIPTS["install.ps1"]

# Each POSIX script beside the PowerShell sibling whose Test-ReleaseTag its
# is_release_tag mirrors.
RELEASE_TAG_PAIRS: tuple[tuple[str, str], ...] = (
    ("install.sh", "install.ps1"),
    ("update.sh", "update.ps1"),
)

# Python's model of Test-ReleaseTag. Python's `$`, like .NET's, also matches
# before a final newline, and Python's `re` has no `\z` before 3.14, so the
# model takes a full match of the unanchored pattern instead.
PS1_RELEASE_TAG_MODEL = re.compile(r"v[0-9]+\.[0-9]+\.[0-9]+")
# The anchored .NET regex both PowerShell scripts' Test-ReleaseTag match
# against. `\z` matches only at the end of the string.
PS1_RELEASE_TAG_REGEX = "^" + PS1_RELEASE_TAG_MODEL.pattern + r"\z"
# The .NET regex both PowerShell scripts' Resolve-LatestTag match against each
# `git ls-remote --tags` line. It is anchored on the object name and the tab
# before the ref, so a tag whose own name holds `refs/tags/v...` does not
# pass. `$` suffices at the end, since PowerShell hands over each line of a
# native command's output without its newline.
PS1_LS_REMOTE_TAG_REGEX = r"^[0-9a-f]+\trefs/tags/(v[0-9]+\.[0-9]+\.[0-9]+)(\^\{\})?$"

VALID_TAGS: tuple[str, ...] = ("v1.2.3", "v10.20.30", "v0.0.1")
NON_RELEASE_REFS: tuple[str, ...] = (
    "v1.2.3-rc1",
    "v1x.2.3",
    "main",
    "abc123",
    "v1.2",
    # An upper-case `V`. Both checks are case-sensitive: the `case` glob in
    # is_release_tag, and Test-ReleaseTag's -cmatch.
    "V1.2.3",
    # A trailing newline, as `Get-Content -Raw` keeps from a file. The first
    # reject gate in is_release_tag drops it, and Test-ReleaseTag's `\z` does
    # too, where `$` would match before the newline.
    "v1.2.3\n",
    # Refs of only `v`, digits, and dots, which the first reject gate passes.
    "v1.2.3.4",
    "v1..2.3",
    "v1.2.3.",
    "v1.2.3v",
    "vv1.2.3",
    "v.1.2.3",
    "",
)


@pytest.mark.parametrize(("sh_name", "ps1_name"), RELEASE_TAG_PAIRS)
def test_release_tag_recognition_is_strict_semver_in_both(
    sh_name: str, ps1_name: str
) -> None:
    """Each pair recognises a release tag as strict, anchored SemVer.

    The ``.ps1`` ``Test-ReleaseTag`` uses the anchored regex
    ``^v[0-9]+\\.[0-9]+\\.[0-9]+\\z``. The ``.sh`` ``is_release_tag`` cannot use
    a regex (POSIX ``case`` globs have no anchors or ``+`` quantifier), so it
    pairs the ``v[0-9]*.[0-9]*.[0-9]*`` shape glob with two reject gates: a
    ``*[!v0-9.]*`` gate that drops any tag carrying a character outside the
    strict ``v``/digit/dot set, and a ``?*v* | *.*.*.*`` gate that drops a
    ``v`` after the first character or a third dot. All three must be present
    so neither script silently loosens back to matching pre-release
    (``v1.2.3-rc1``) or malformed (``v1x.2.3``, ``v1.2.3.4``) tags.
    """
    sh, ps1 = SCRIPTS[sh_name], SCRIPTS[ps1_name]
    # PowerShell: the anchored strict-SemVer regex.
    assert PS1_RELEASE_TAG_REGEX in ps1, (
        f"{ps1_name} no longer anchors Test-ReleaseTag to strict SemVer"
    )
    # POSIX: the reject gate that rejects any non-[v0-9.] character, plus the
    # digit-anchored component shape. Together they mirror the ps1 regex.
    assert "*[!v0-9.]*)" in sh, (
        f"{sh_name} lost the non-SemVer-character reject gate in is_release_tag; "
        "without it the case glob matches v1.2.3-rc1 and v1x.2.3"
    )
    assert "?*v* | *.*.*.*)" in sh, (
        f"{sh_name} lost the extra-v / third-dot reject gate in is_release_tag; "
        "without it the case glob matches v1.2.3.4 and v1.2.3v"
    )
    assert "v[0-9]*.[0-9]*.[0-9]*)" in sh, (
        f"{sh_name} lost the three-component SemVer shape glob in is_release_tag"
    )


def test_install_and_update_define_the_same_is_release_tag() -> None:
    """update.sh carries install.sh's ``is_release_tag`` unchanged.

    update.sh says its tag helpers mirror install.sh's. It kept the loose
    single-glob copy after install.sh gained the reject gate, and so sent
    ``v1.2.3-rc1`` to ``git verify-tag`` where update.ps1 refused it.
    """
    assert _sh_function(SCRIPTS["update.sh"], "is_release_tag") == (
        _sh_function(SH, "is_release_tag")
    ), "update.sh's is_release_tag has drifted from install.sh's"


@pytest.mark.skipif(
    sys.platform == "win32" or shutil.which("sh") is None,
    reason="runs the POSIX is_release_tag under sh",
)
@pytest.mark.parametrize(("sh_name", "ps1_name"), RELEASE_TAG_PAIRS)
def test_posix_is_release_tag_agrees_with_the_ps1_regex(
    sh_name: str, ps1_name: str
) -> None:
    """Each script's own ``is_release_tag``, run under sh, agrees with the
    ``.ps1`` regex on every ref.

    The substring checks and the Python model in :func:`_sh_is_release_tag`
    can pass while the shell function behaves differently, for example with
    its gates reordered. This runs the definition the script ships. The
    ``.ps1`` side is :data:`PS1_RELEASE_TAG_MODEL`, since Python cannot run
    the ``\\z`` in :data:`PS1_RELEASE_TAG_REGEX` on every supported version.
    """
    refs = (*VALID_TAGS, *NON_RELEASE_REFS)
    program = (
        _sh_function(SCRIPTS[sh_name], "is_release_tag")
        + '\nfor ref in "$@"; do\n'
        + '    if is_release_tag "$ref"; then echo release; else echo other; fi\n'
        + "done\n"
    )
    result = subprocess.run(
        ["sh", "-c", program, "sh", *refs],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    verdicts = dict(zip(refs, result.stdout.splitlines(), strict=True))
    disagreements = {
        ref: verdict
        for ref, verdict in verdicts.items()
        if (verdict == "release") != bool(PS1_RELEASE_TAG_MODEL.fullmatch(ref))
    }
    assert not disagreements, (
        f"{sh_name}'s is_release_tag disagrees with {ps1_name}'s Test-ReleaseTag "
        f"(ref: {sh_name} verdict): {disagreements}"
    )


def _sh_function(script: str, name: str) -> str:
    """Return the definition of shell function NAME, from ``NAME() {`` to the
    closing ``}`` at column 0 (or, for a subshell body, from ``NAME() (`` to
    the closing ``)`` at column 0), as SCRIPT carries it."""
    match = re.search(
        rf"^{name}\(\) (?:\{{\n.*?^\}}|\(\n.*?^\))$", script, re.MULTILINE | re.DOTALL
    )
    assert match, f"no {name}() definition found"
    return match.group(0)


@pytest.mark.parametrize("ps1_name", [ps1_name for _, ps1_name in RELEASE_TAG_PAIRS])
def test_ps1_test_release_tag_matches_case_sensitively(ps1_name: str) -> None:
    """Each ``.ps1`` ``Test-ReleaseTag`` applies the ``\\z``-anchored regex
    with ``-cmatch``.

    PowerShell's ``-match`` and ``-imatch`` ignore case, so with either one the
    ``.ps1`` took ``V1.2.3`` for a release tag while the POSIX ``case`` glob in
    ``is_release_tag`` rejected it. PowerShell reads operator names without
    case, so ``-CMatch`` passes too. A ``$`` anchor in place of ``\\z`` also
    matches before a final newline, so the ``.ps1`` took ``v1.2.3`` with a
    trailing newline for a release tag.
    """
    function = _ps1_function(SCRIPTS[ps1_name], "Test-ReleaseTag")
    pattern = r"(?i:-cmatch)\s+'" + re.escape(PS1_RELEASE_TAG_REGEX) + "'"
    assert re.search(pattern, function), (
        f"{ps1_name}'s Test-ReleaseTag no longer applies the release-tag regex "
        "with the case-sensitive -cmatch and the \\z end anchor; -match "
        "accepts V1.2.3 and $ accepts a trailing newline, which "
        "is_release_tag rejects"
    )


_PWSH = shutil.which("pwsh") or shutil.which("powershell")


def _ps1_load_function(name: str) -> tuple[str, ...]:
    """Return PowerShell statements that parse the script named by
    ``$env:RELEASE_TAG_SCRIPT`` and store the body of its function NAME, as a
    script block, in ``$body``.

    The script is parsed, not run, so none of its top-level code executes.
    The statements set the strict mode and error preference both installer
    scripts set, so the function runs as it does inside them.
    """
    return (
        "Set-StrictMode -Version Latest",
        "$ErrorActionPreference = 'Stop'",
        "$tokens = $null",
        "$parseErrors = $null",
        "$ast = [Management.Automation.Language.Parser]::ParseFile("
        "$env:RELEASE_TAG_SCRIPT, [ref]$tokens, [ref]$parseErrors)",
        "if ($parseErrors) { throw ($parseErrors -join ' | ') }",
        "$definition = $ast.Find({ param($node) "
        "$node -is [Management.Automation.Language.FunctionDefinitionAst] "
        f"-and $node.Name -eq '{name}' }}, $true)",
        f"if (-not $definition) {{ throw 'no {name} definition' }}",
        "$body = $definition.Body.GetScriptBlock()",
    )


def _run_powershell(
    command: str, ps1_name: str, *, shell: str | None = None, **env: str
) -> subprocess.CompletedProcess[str]:
    """Run COMMAND under PowerShell (SHELL, or _PWSH), with
    ``$env:RELEASE_TAG_SCRIPT`` naming the installer script PS1_NAME and ENV
    added to the environment.

    The inputs arrive through the environment, so no value is quoted into
    PowerShell source.
    """
    shell = shell or _PWSH
    assert shell is not None
    return subprocess.run(
        [
            shell,
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-Command",
            command,
        ],
        env={
            **os.environ,
            **env,
            "RELEASE_TAG_SCRIPT": str(INSTALLER / ps1_name),
            "NO_COLOR": "1",
            "POWERSHELL_TELEMETRY_OPTOUT": "1",
        },
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )


# Print "release" or "other" for each ref in the JSON array
# $env:RELEASE_TAG_REFS, as the script's Test-ReleaseTag classifies it.
_CLASSIFY_REFS = "; ".join(
    (
        *_ps1_load_function("Test-ReleaseTag"),
        "foreach ($candidate in ($env:RELEASE_TAG_REFS | ConvertFrom-Json)) "
        "{ if (& $body $candidate) { 'release' } else { 'other' } }",
    )
)


@pytest.mark.skipif(_PWSH is None, reason="no PowerShell on this host")
@pytest.mark.parametrize("ps1_name", [ps1_name for _, ps1_name in RELEASE_TAG_PAIRS])
def test_powershell_test_release_tag_accepts_only_release_tags(ps1_name: str) -> None:
    """Each script's own ``Test-ReleaseTag``, run under PowerShell, accepts
    every valid tag and rejects every other ref, ``V1.2.3`` and ``v1.2.3``
    with a trailing newline included.

    :func:`test_ps1_test_release_tag_matches_case_sensitively` reads the source,
    and :data:`PS1_RELEASE_TAG_MODEL` models ``-cmatch`` and ``\\z`` in
    Python. Both can pass while the shipped function behaves differently, so
    this runs it. The refs travel as JSON, so the newline arrives intact.
    """
    refs = (*VALID_TAGS, *NON_RELEASE_REFS)
    result = _run_powershell(
        _CLASSIFY_REFS, ps1_name, RELEASE_TAG_REFS=json.dumps(refs)
    )
    assert result.returncode == 0, result.stdout + result.stderr
    verdicts = dict(zip(refs, result.stdout.splitlines(), strict=True))
    wrong = {
        ref: verdict
        for ref, verdict in verdicts.items()
        if (verdict == "release") != (ref in VALID_TAGS)
    }
    assert not wrong, (
        f"{ps1_name}'s Test-ReleaseTag misclassifies (ref: verdict): {wrong}"
    )


def _ps1_function(script: str, name: str) -> str:
    """Return the definition of PowerShell function NAME, from
    ``function NAME {`` to the closing ``}`` at column 0, as SCRIPT carries it.
    """
    match = re.search(
        rf"^function {re.escape(name)} \{{\n.*?^\}}$",
        script,
        re.MULTILINE | re.DOTALL,
    )
    assert match, f"no function {name} definition found"
    return match.group(0)


@pytest.mark.parametrize("ps1_name", [ps1_name for _, ps1_name in RELEASE_TAG_PAIRS])
def test_ps1_resolve_latest_tag_filters_case_sensitively(ps1_name: str) -> None:
    """Each ``.ps1`` ``Resolve-LatestTag`` filters ``git ls-remote`` lines with
    ``-cmatch``.

    With ``-match``, which ignores case, it took a ``V9.9.9`` tag above the
    newest release for the latest release tag, while the ``sed`` filter in the
    POSIX ``resolve_latest_tag`` respects case and skipped it.
    """
    function = _ps1_function(SCRIPTS[ps1_name], "Resolve-LatestTag")
    pattern = r"(?i:-cmatch)\s+'" + re.escape(PS1_LS_REMOTE_TAG_REGEX) + "'"
    assert re.search(pattern, function), (
        f"{ps1_name}'s Resolve-LatestTag no longer filters git ls-remote lines "
        "with the case-sensitive -cmatch; -match resolves V9.9.9, which "
        "resolve_latest_tag skips"
    )


# `git ls-remote --tags` output, one "<sha>\trefs/tags/<tag>" line per tag plus
# a "<tag>^{}" peel line per annotated tag, beside the tag both resolvers must
# pick from it, or None for none. Neither script's release-tag check accepts a
# `V` tag, so neither resolver may pick one, whatever its number. `v1.10.0`
# outranks `v1.2.3` by number, not by text. A remote with one release tag
# resolves to that tag, not to its last character.
_SHA = "0123456789abcdef0123456789abcdef01234567"
LS_REMOTE_TAG_CASES = (
    pytest.param(
        (
            f"{_SHA}\trefs/tags/V9.9.9",
            f"{_SHA}\trefs/tags/V9.9.9^{{}}",
            f"{_SHA}\trefs/tags/v1.2.3",
            f"{_SHA}\trefs/tags/v1.2.3^{{}}",
            f"{_SHA}\trefs/tags/v1.10.0",
            f"{_SHA}\trefs/tags/v2.0.0-rc1",
        ),
        "v1.10.0",
        id="upper-case-tag-above-the-releases",
    ),
    pytest.param(
        (f"{_SHA}\trefs/tags/V1.0.0", f"{_SHA}\trefs/tags/V1.0.0^{{}}"),
        None,
        id="upper-case-tag-only",
    ),
    pytest.param(
        (f"{_SHA}\trefs/tags/v1.1.0", f"{_SHA}\trefs/tags/v1.1.0^{{}}"),
        "v1.1.0",
        id="one-release-tag",
    ),
    pytest.param(
        (
            f"{_SHA}\trefs/tags/v1.1.0",
            f"{_SHA}\trefs/tags/x/refs/tags/v9.9.9",
            f"{_SHA}\trefs/tags/x/refs/tags/v9.9.9^{{}}",
        ),
        "v1.1.0",
        id="tag-name-that-holds-a-release-ref",
    ),
)


@pytest.mark.skipif(
    _PWSH is None or sys.platform == "win32" or shutil.which("sh") is None,
    reason="runs Resolve-LatestTag under PowerShell and resolve_latest_tag under sh",
)
@pytest.mark.parametrize(("sh_name", "ps1_name"), RELEASE_TAG_PAIRS)
@pytest.mark.parametrize(("lines", "expected"), LS_REMOTE_TAG_CASES)
def test_resolve_latest_tag_picks_the_same_tag_in_both(
    sh_name: str, ps1_name: str, lines: tuple[str, ...], expected: str | None
) -> None:
    """Each script's own ``Resolve-LatestTag``, run under PowerShell, picks
    the same tag as its POSIX sibling's ``resolve_latest_tag``, run under sh,
    from the same ``git ls-remote --tags`` lines.

    :func:`test_ps1_resolve_latest_tag_filters_case_sensitively` reads the
    source, which can pass while the shipped function behaves differently, so
    this runs both functions. Each one calls a stub ``git`` that prints LINES,
    so no repository or network is involved.
    """
    resolved = {
        ps1_name: _ps1_resolve_latest_tag(ps1_name, lines),
        sh_name: _sh_resolve_latest_tag(sh_name, lines),
    }
    assert resolved == {ps1_name: expected, sh_name: expected}, (
        f"{ps1_name}'s Resolve-LatestTag and {sh_name}'s resolve_latest_tag "
        f"should both resolve {expected!r} (script: tag): {resolved}"
    )


# Run the script's Resolve-LatestTag with `git` shadowed by a function, which
# PowerShell resolves ahead of git on PATH. The script's own
# Invoke-GitOutsideRepository is defined too, since ls-remote runs through it.
# The stub writes each element of the JSON array $env:LS_REMOTE_LINES as one
# output line and sets $LASTEXITCODE to 0, as a successful
# `git ls-remote --tags` does, but only when it runs from the empty folder
# with GIT_CEILING_DIRECTORIES set; anywhere else it fails, as no tag found.
_RESOLVE_LATEST_TAG = "; ".join(
    (
        *_ps1_load_function("Resolve-LatestTag"),
        "$outside = $ast.Find({ param($node) "
        "$node -is [Management.Automation.Language.FunctionDefinitionAst] "
        "-and $node.Name -eq 'Invoke-GitOutsideRepository' }, $true)",
        "if (-not $outside) { throw 'no Invoke-GitOutsideRepository definition' }",
        ". ([scriptblock]::Create($outside.Extent.Text))",
        "function git { "
        "if (-not $env:GIT_CEILING_DIRECTORIES -or "
        "(Split-Path -Leaf (Get-Location).Path) -notlike 'apothem-git-*') "
        "{ $global:LASTEXITCODE = 1; return }; "
        "$global:LASTEXITCODE = 0; "
        "foreach ($line in ($env:LS_REMOTE_LINES | ConvertFrom-Json)) { $line } }",
        "& $body 'https://example.invalid/apothem.git'",
    )
)


@pytest.mark.skipif(_PWSH is None, reason="no PowerShell on this host")
@pytest.mark.parametrize("ps1_name", [ps1_name for _, ps1_name in RELEASE_TAG_PAIRS])
@pytest.mark.parametrize(("lines", "expected"), LS_REMOTE_TAG_CASES)
def test_powershell_resolve_latest_tag_picks_the_expected_tag(
    ps1_name: str, lines: tuple[str, ...], expected: str | None
) -> None:
    """Each script's own ``Resolve-LatestTag``, run under PowerShell, picks
    the expected tag from each case; this half of the sh comparison runs on
    Windows too."""
    assert _ps1_resolve_latest_tag(ps1_name, lines) == expected


@pytest.mark.skipif(_PWSH is None, reason="no PowerShell on this host")
@pytest.mark.parametrize("ps1_name", [ps1_name for _, ps1_name in RELEASE_TAG_PAIRS])
def test_powershell_resolve_latest_tag_skips_a_tag_too_large_for_version(
    ps1_name: str,
) -> None:
    """A tag whose numbers do not fit ``[version]`` (each part is an Int32) is
    skipped instead of stopping the run with a cast error."""
    lines = (
        f"{_SHA}\trefs/tags/v1.2.3",
        f"{_SHA}\trefs/tags/v1.2.99999999999",
        f"{_SHA}\trefs/tags/v1.2.99999999999^{{}}",
    )
    assert _ps1_resolve_latest_tag(ps1_name, lines) == "v1.2.3"


def _ps1_resolve_latest_tag(ps1_name: str, lines: tuple[str, ...]) -> str | None:
    """Return the tag PS1_NAME's own ``Resolve-LatestTag`` picks from the
    ``git ls-remote --tags`` output LINES, or None when it returns ``$null``."""
    result = _run_powershell(
        _RESOLVE_LATEST_TAG, ps1_name, LS_REMOTE_LINES=json.dumps(lines)
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return _only_line(result.stdout)


def _sh_resolve_latest_tag(sh_name: str, lines: tuple[str, ...]) -> str | None:
    """Return the tag SH_NAME's own ``resolve_latest_tag``, run under sh,
    picks from the ``git ls-remote --tags`` output LINES, or None when it
    prints nothing. A shell function named ``git`` takes the place of git on
    PATH. Like the PowerShell stub, it prints nothing unless the script runs
    it through ``ngit``: from an empty folder, with GIT_CEILING_DIRECTORIES
    set, so a repository around the current folder is never read."""
    program = (
        'git() { [ -n "${GIT_CEILING_DIRECTORIES:-}" ] && [ "$(pwd -P)" != "$START" ]'
        " && printf '%s\\n' \"$LS_REMOTE_LINES\"; }\n"
        'START="$(pwd -P)"\n'
        + _sh_function(SCRIPTS[sh_name], "ngit")
        + "\n"
        + _sh_function(SCRIPTS[sh_name], "resolve_latest_tag")
        + "\nresolve_latest_tag https://example.invalid/apothem.git\n"
    )
    result = subprocess.run(
        ["sh", "-c", program],
        env={**os.environ, "LS_REMOTE_LINES": "\n".join(lines)},
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    return _only_line(result.stdout)


def _only_line(output: str) -> str | None:
    """Return the one line of OUTPUT, or None when OUTPUT is empty."""
    lines = output.splitlines()
    assert len(lines) <= 1, f"expected one tag at most, got {lines}"
    return lines[0] if lines else None


@pytest.mark.parametrize("tag", VALID_TAGS)
def test_strict_semver_tags_are_accepted_by_both_shapes(tag: str) -> None:
    """A well-formed release tag is accepted by both recognition shapes."""
    # POSIX acceptance: no non-[v0-9.] character present AND the shape matches.
    assert _sh_is_release_tag(tag), f"install.sh shape rejects valid tag {tag}"
    # PowerShell acceptance: the anchored regex matches.
    assert PS1_RELEASE_TAG_MODEL.fullmatch(tag), (
        f"install.ps1 regex rejects valid tag {tag}"
    )


@pytest.mark.parametrize("tag", NON_RELEASE_REFS)
def test_non_release_refs_are_rejected_by_both_shapes(tag: str) -> None:
    """Pre-release, malformed, branch, and SHA refs are rejected by both.

    This is the exact class the original POSIX glob mis-accepted; the reject
    gates now make install.sh agree with install.ps1's anchored regex.
    """
    assert not _sh_is_release_tag(tag), f"install.sh shape wrongly accepts {tag}"
    assert not PS1_RELEASE_TAG_MODEL.fullmatch(tag), (
        f"install.ps1 regex wrongly accepts {tag}"
    )


def _sh_is_release_tag(ref: str) -> bool:
    """Model install.sh's ``is_release_tag`` three-gate logic in Python.

    Mirrors the shell function: (1) reject any ref containing a character
    outside the ``v``/digit/dot set; (2) reject a ``v`` after the first
    character or a third dot; (3) require the three-component
    ``v<digits>.<digits>.<digits>`` shape. Kept in lockstep with the shell
    source by the presence assertions in
    :func:`test_release_tag_recognition_is_strict_semver_in_both`, and checked
    against the real function by
    :func:`test_posix_is_release_tag_agrees_with_the_ps1_regex`.
    """
    import fnmatch

    # Gate 1: reject a character outside [v0-9.] (POSIX `case *[!v0-9.]* `).
    if fnmatch.fnmatchcase(ref, "*[!v0-9.]*"):
        return False
    # Gate 2: reject a later `v` or a third dot (POSIX `?*v* | *.*.*.*`).
    if fnmatch.fnmatchcase(ref, "?*v*") or fnmatch.fnmatchcase(ref, "*.*.*.*"):
        return False
    # Gate 3: the three-component shape (POSIX `v[0-9]*.[0-9]*.[0-9]*`).
    return fnmatch.fnmatchcase(ref, "v[0-9]*.[0-9]*.[0-9]*")


def test_verification_bypass_env_var_name_agrees() -> None:
    """Both installers gate the verification opt-out on the same env var name.

    A rename in only one script would leave one platform unable to honour the
    documented escape hatch for air-gapped use and releases that predate signing.
    """
    var = "APOTHEM_ALLOW_UNVERIFIED"
    assert var in SH, f"install.sh does not reference {var}"
    assert var in PS1, f"install.ps1 does not reference {var}"
    # And no divergent spelling of the same intent leaked into either script.
    assert "ALLOW_UNVERIFIED" not in SH.replace(var, ""), (
        "install.sh carries a second ALLOW_UNVERIFIED spelling"
    )
    assert "ALLOW_UNVERIFIED" not in PS1.replace(var, ""), (
        "install.ps1 carries a second ALLOW_UNVERIFIED spelling"
    )


def test_source_precedence_order_agrees() -> None:
    """Both installers resolve the source in the same three-tier precedence.

    Tier 1 APOTHEM_SOURCE (explicit local tree), tier 2 a surrounding local
    checkout, tier 3 a git clone of APOTHEM_REPO. The order is load-bearing: it
    decides whether signature verification runs (only tier 3 fetches). Assert
    the ordering by the first-appearance index of each tier's marker token in
    both scripts.
    """
    for name, content in (("install.sh", SH), ("install.ps1", PS1)):
        i_source = content.find("APOTHEM_SOURCE")
        i_clone = content.find("APOTHEM_REPO")
        assert i_source != -1, f"{name} does not reference APOTHEM_SOURCE"
        assert i_clone != -1, f"{name} does not reference APOTHEM_REPO"
        # The explicit-source tier is documented and handled before the clone
        # tier in both scripts.
        assert i_source < i_clone, (
            f"{name} references the clone remote before the explicit-source "
            f"override — source precedence has drifted"
        )


def test_both_installers_share_the_bypass_and_source_env_surface() -> None:
    """The env-var trust surface is identical across the pair.

    Guards against one script gaining or losing a trust-relevant environment
    override without its sibling. The set is small and load-bearing; a
    divergence is a parity finding.
    """
    trust_env_vars = (
        "APOTHEM_REF",
        "APOTHEM_ALLOW_UNVERIFIED",
        "APOTHEM_SOURCE",
        "APOTHEM_REPO",
        "APOTHEM_HOME",
        "APOTHEM_VERIFY",
        "APOTHEM_RELEASE_BASE",
    )
    for var in trust_env_vars:
        assert var in SH, f"install.sh dropped trust env var {var}"
        assert var in PS1, f"install.ps1 dropped trust env var {var}"


#: The one wording both installers (and the docs) use for checksum mode's
#: limit; the scripts print it before downloading anything.
CHECKSUM_CAVEAT = (
    "Checksum mode does not verify the release. SHA256SUMS comes from the same "
    "release as the archive, so a match only shows the download isn't damaged; "
    "anyone who can change the release's files can change both."
)


def test_checksum_mode_messages_agree() -> None:
    """Both installers refuse a digest mismatch and state the same limit.

    The checksum path verifies nothing about who published the release; each
    installer must abort on a mismatch before extracting anything, state the
    same caveat, and run the mode only with APOTHEM_ALLOW_UNVERIFIED=1.
    """
    for phrase in (
        "does not match the release's SHA256SUMS",
        "Aborting before anything is extracted.",
        CHECKSUM_CAVEAT,
        "Set APOTHEM_ALLOW_UNVERIFIED=1 as well to install this way anyway, or "
        "install gpg (and cosign) and run without APOTHEM_VERIFY=checksum.",
        "Proceeding because APOTHEM_ALLOW_UNVERIFIED=1.",
        "needs a vMAJOR.MINOR.PATCH release tag",
        "lists no",
        "does not hold an Apothem source under",
        "Could not download",
        "Could not extract",
        "Could not create the parent directory of",
        "dry run, so",
    ):
        assert phrase in SH, f"install.sh lacks {phrase!r}"
        assert phrase in PS1, f"install.ps1 lacks {phrase!r}"


def test_checksum_mode_is_gated_on_allow_unverified_in_both() -> None:
    """Both installers refuse checksum mode unless APOTHEM_ALLOW_UNVERIFIED=1,
    and put the caveat ahead of the first download.

    A script that kept the old warn-after-download behaviour would still pass
    the phrase check above, so this compares where the gate and the first
    download sit in each script's source.
    """
    for name, content, download in (
        ("install.sh", SH, 'curl -fsSL $CURL_PROTO "${APOTHEM_RELEASE_BASE}'),
        ("install.ps1", PS1, 'Save-Download "$ApothemReleaseBase'),
    ):
        gate = content.find("Set APOTHEM_ALLOW_UNVERIFIED=1 as well")
        first_download = content.find(download)
        assert gate != -1, f"{name} lacks the checksum-mode gate"
        assert first_download != -1, f"{name}: no download call found"
        assert gate < first_download, (
            f"{name} downloads before it applies the checksum-mode gate"
        )


def test_swap_messages_agree() -> None:
    """Both installers set an existing APOTHEM_HOME aside, carry its data
    over, roll a failed swap back, and refuse a linked APOTHEM_HOME in the
    same words.

    ``-Yes`` and ``--yes`` differ by platform, so the phrases stop short of
    the flag.
    """
    for phrase in (
        "is a symbolic link. Point APOTHEM_HOME at the folder it links to, "
        "then re-run.",
        "is a git clone; refusing to replace it with",
        "which would remove its history. Set APOTHEM_VERIFY=signature to update "
        "the clone, move it aside, or re-run with",
        "Replacing the git clone at",
        "the files the clone does not track (the engine's backups",
        "move into the new install, and the clone's own tree will be moved to a "
        "sibling folder named",
        "Would replace the git clone at",
        "would move into the new install, and the clone's own tree would be moved "
        "to a sibling folder named",
        "Would switch the release-archive install at",
        "other data would be kept",
        "Would update the earlier install at",
        "The earlier clone's tree is kept at",
        "; delete it once you no longer need it.",
        "is a release-archive install, not a git clone; refusing to replace it.",
        "Switching the release-archive install at",
        "Updating the earlier install at",
        "is not empty and holds no Apothem install; refusing to replace it.",
        "to have it moved aside for you.",
        "holds no Apothem install; it will be moved, unchanged, to a sibling "
        "folder named",
        "holds no Apothem install; it would be moved, unchanged, to a sibling "
        "folder named",
        "is a git clone with local work that replacing it would lose (changes, "
        "stashes, unpushed commits, or untracked files in its source tree). "
        "Commit and push that work, or move it elsewhere, then re-run.",
        "stash list",
        "log --branches --not --remotes --oneline",
        ".before-apothem-",
        "were moved, unchanged, to",
        "Could not make room beside",
        "; nothing was changed",
        "into the new install",
        "Could not move the existing",
        "Could not move the new source to",
        "Interrupted while replacing",
        "the earlier install at",
        "is back in place and unchanged",
        "and putting the earlier install back also failed: it is at",
        "(with any moved data under",
        "Move it back to",
        "the earlier folder is back in place and unchanged",
        "and moving the earlier folder back also failed: it is at",
        "Could not remove the earlier source at",
        ".apothem-source-entries",
        "Could not record the source entries in",
    ):
        assert phrase in SH, f"install.sh lacks {phrase!r}"
        assert phrase in PS1, f"install.ps1 lacks {phrase!r}"


def _project_dependency(name: str) -> str:
    """The requirement pyproject.toml declares for NAME."""
    text = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(rf'^\s*"({name}[=<>~!][^"]*)"', text, re.MULTILINE)
    assert match, f"pyproject.toml declares no {name}"
    return match.group(1)


def test_all_four_scripts_install_the_versions_the_project_declares() -> None:
    """A missing prerequisite is installed at pyproject.toml's version by the
    installers and the updaters alike, and the manual command each prints
    quotes it, since a shell reads the ``>`` of a bare ``rich>=`` as a
    redirection."""
    click, rich = _project_dependency("click"), _project_dependency("rich")
    helper = _sh_function(SH, "dep_spec")
    assert f"printf '{click}'" in helper
    assert f"printf '{rich}'" in helper
    for name in ("install.sh", "update.sh"):
        script = SCRIPTS[name]
        assert _sh_function(script, "dep_spec") == helper, name
        assert "install_runtime_deps $_specs" in script, name
        assert "install_runtime_deps $MISSING_DEPS" not in script, name
        assert '}\'$(dep_spec "$_dep")\'"' in script, name
        assert "-m pip install ${_specs} " in script, name
    specs = f"$RuntimeDepSpecs = @{{ click = '{click}'; rich = '{rich}' }}"
    for name in ("install.ps1", "update.ps1"):
        script = SCRIPTS[name]
        assert specs in script, name
        assert (
            "Install-RuntimeDependency -Interpreter $PY -Deps $MissingSpecs" in script
        )
        assert "\"'$($RuntimeDepSpecs[$_])'\"" in script, name
        assert "-m pip install $($MissingSpecs -join ' ') " in script, name


@pytest.mark.parametrize(("sh_name", "ps1_name"), RELEASE_TAG_PAIRS)
def test_tag_gate_messages_agree(sh_name: str, ps1_name: str) -> None:
    """Each pair checks a fetched tag before checking it out and says the
    same thing when the check or the checkout fails.

    The signed tag object must name the release it is installed as; a
    maintainer-signed tag for another release, re-pointed, is refused. The
    checkout never forces, so local changes stop it.
    """
    sh, ps1 = SCRIPTS[sh_name], SCRIPTS[ps1_name]
    for phrase in (
        "carries the maintainer key's signature, but the signed tag object is not the",
        "release tag (it names another tag, or no commit), so it was re-pointed "
        "(possible tampering). Aborting before anything is checked out or installed.",
        "is unsigned or its signature did not verify (possible tampering). "
        "Aborting before anything is checked out or installed.",
        "A release tag must be signed by the maintainer key",
        "that SECURITY.md publishes, and by no other key (possible tampering). "
        "Aborting before anything is checked out or installed.",
        "the keys ",
        "cat-file tag",
        "Could not fetch from the origin of",
        "If a local tag differs from origin's, delete it with",
        "tag -d <tag>', then re-run.",
        "If it has local changes, commit or stash them, then re-run.",
        "rev-parse --verify --quiet --end-of-options",
        "is not a signed release tag and cannot be verified",
        "has changes to tracked files. Commit or stash them, then re-run.",
        "diff --quiet --no-textconv --no-ext-diff HEAD",
        "diff --cached --quiet --no-textconv --no-ext-diff",
        "after the update. Aborting before anything is installed.",
        "status --porcelain --untracked-files=no",
        "checkout --quiet --detach",
        "refs/remotes/origin/",
        "is not the work tree of its git clone (git finds no work tree there, as "
        "when its git config sets core.bare to true). Set core.bare to false, then "
        "re-run.",
        "'s own git config sets ",
        ", which an update in place does not accept in a clone's own config. "
        "Remove it from ",
        " keeps submodule repositories in ",
        ". A release tree has no submodules, and the update would run git "
        "inside them. Remove the submodules and ",
        " holds a submodule at ",
        " (its index records a git repository there). A release tree has none, "
        "and the update would run git inside it. Remove the submodule from the "
        "clone, then re-run.",
        "ls-files -s",
        "160000",
        "--null --list",
        "'s own git config has a setting whose name holds a line break, which an "
        "update in place does not accept. Remove it from ",
        " borrows objects from another repository (",
        " names it). A release clone does not, and the update would run git in "
        "that repository under settings nothing here checks. Run 'git -C ",
        " repack -a -d' to copy the objects in, remove ",
        "objects/info/alternates",
        "objects/info/http-alternates",
        " has a changed .gitattributes file at ",
        " has a .gitattributes file that git does not track, at ",
        ". git would apply it while it reads the clone. ",
        "hash-object --no-filters",
        " has files under src that git does not track, and the engine could load them:",
        "Nothing was changed. Move these files out of ",
        "Could not remove the Python cache folders (__pycache__) under ",
        "'s own git attributes name a filter or diff driver (filter= or diff=), "
        "which the update would trust. Remove the setting from ",
        "Could not read the git config of ",
        "config --file ",
        "--name-only --list",
        "config.worktree",
        "info/attributes",
        "rev-parse --git-path",
        " is owned by someone else, so git refuses to work in it (git reports ",
        "dubious ownership",
        "Run this as the user who owns ",
        ", take ownership of it, or point APOTHEM_HOME at a folder you own, "
        "then re-run.",
        "git could not read the clone at ",
        "Repair it or move it aside, then re-run.",
        "rev-parse --git-dir",
        "LC_ALL",
        "ls-files -v",
        "core.hooksPath=",
        # Git for Windows writes and reads a release's paths past 260
        # characters only with this set.
        "core.longpaths=true",
    ):
        assert phrase in sh, f"{sh_name} lacks {phrase!r}"
        assert phrase in ps1, f"{ps1_name} lacks {phrase!r}"


#: The git variables every script clears at startup: each one set in the
#: calling shell would point git at another repository, work tree, index or
#: object store, or swap objects through replace refs.
CLEARED_GIT_VARIABLES = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_COMMON_DIR",
    "GIT_NAMESPACE",
    "GIT_REPLACE_REF_BASE",
    "GIT_CEILING_DIRECTORIES",
    "GIT_CONFIG_PARAMETERS",
    "GIT_CONFIG_COUNT",
    "GIT_EXEC_PATH",
    "GIT_TEMPLATE_DIR",
    "GIT_CONFIG",
    "GIT_CONFIG_GLOBAL",
    "GIT_CONFIG_SYSTEM",
    "GIT_ATTR_SOURCE",
)

#: The git variables every script leaves as the caller set them:
#: GIT_CONFIG_NOSYSTEM only makes git skip the system configuration.
KEPT_GIT_VARIABLES = ("GIT_CONFIG_NOSYSTEM",)


def _cleared_git_variables(name: str, content: str) -> set[str]:
    """The names SCRIPT's startup statement clears: install.sh and update.sh
    `unset` them (with continued lines), the .ps1 scripts loop over them."""
    if name.endswith(".sh"):
        match = re.search(
            r"^unset GIT_DIR(?:[^\n]*\\\n)*[^\n]*$", content, re.MULTILINE
        )
    else:
        match = re.search(
            r"^foreach \(\$GitVar in @\(([^)]*)\)\)", content, re.MULTILINE
        )
    assert match, f"{name} no longer clears the git variables in one statement"
    return set(re.findall(r"\bGIT_[A-Z_]+\b", match.group(0)))


@pytest.mark.parametrize("name", sorted(SCRIPTS))
def test_every_script_clears_the_git_environment_and_checks_the_repo(
    name: str,
) -> None:
    """All four scripts clear the same git variables, keep
    GIT_CONFIG_NOSYSTEM (it only narrows what git reads), turn replace refs
    off, refuse an APOTHEM_REPO that reads as an option in the same words,
    and look for the gpg program git runs in the same order."""
    content = SCRIPTS[name]
    cleared = _cleared_git_variables(name, content)
    for variable in CLEARED_GIT_VARIABLES:
        assert variable in cleared, f"{name} does not clear {variable}"
    for variable in KEPT_GIT_VARIABLES:
        assert variable not in cleared, f"{name} clears {variable}"
    for phrase in (
        "GIT_NO_REPLACE_OBJECTS",
        "APOTHEM_REPO must be a repository URL or path, not an option: ",
        "gpg.openpgp.program",
        "gpg.program",
    ):
        assert phrase in content, f"{name} lacks {phrase!r}"
    assert content.find("gpg.openpgp.program") < content.rfind("--get gpg.program"), (
        f"{name} reads gpg.program before gpg.openpgp.program"
    )


@pytest.mark.parametrize("name", sorted(SCRIPTS))
def test_no_script_forces_a_checkout_or_skips_gpg_for_ssh(name: str) -> None:
    """A forced checkout would throw away local changes in a clone, and an
    SSH ``gpg.format`` says nothing about how a release tag is signed (its
    signature is OpenPGP either way), so no script does either."""
    content = SCRIPTS[name]
    assert "checkout --quiet --force" not in content, f"{name} forces a checkout"
    assert "--get gpg.format" not in content, (
        f"{name} still reads gpg.format to skip the gpg check"
    )


@pytest.mark.parametrize("name", ["install.sh", "install.ps1"])
def test_installers_clone_without_checking_out_before_the_gate(name: str) -> None:
    """A fresh clone is made with --no-checkout, so nothing from an unchecked
    ref lands on disk before the tag gate passes."""
    assert "clone --quiet --no-checkout" in SCRIPTS[name]


#: The primary-key fingerprint SECURITY.md publishes for release tags.
MAINTAINER_FINGERPRINT = "5C8998F9F241720445D3F28B70396FED9C634163"


@pytest.mark.parametrize("name", sorted(SCRIPTS))
def test_every_script_pins_the_maintainer_key(name: str) -> None:
    """All four scripts require the tag signature to come from one key.

    ``git verify-tag`` accepts a valid signature from any key the local
    keyring holds. Each script compares GnuPG's VALIDSIG primary-key
    fingerprint with the one SECURITY.md publishes; a script that dropped the
    constant, or carried another value, would accept a tag signed by any key.
    """
    content = SCRIPTS[name]
    assert MAINTAINER_FINGERPRINT in content, (
        f"{name} does not pin {MAINTAINER_FINGERPRINT}"
    )
    assert "VALIDSIG" in content, f"{name} does not read GnuPG's VALIDSIG status"
    assert "A release tag must be signed by the maintainer key" in content, (
        f"{name} lacks the other-key abort"
    )
    assert "carries a valid signature, but not from the maintainer key" not in content


def test_security_md_publishes_the_pinned_fingerprint() -> None:
    """The pinned value is the one SECURITY.md shows readers, spaces aside."""
    security = (REPO_ROOT / "SECURITY.md").read_text(encoding="utf-8")
    assert MAINTAINER_FINGERPRINT in re.sub(r"\s+", "", security)


def test_release_mode_trust_roots_and_messages_agree() -> None:
    """Both installers check the same cosign identity and say the same things.

    The release mode trusts SHA256SUMS only when cosign shows the release
    workflow at the installed tag signed it. A different repository casing,
    workflow path or OIDC issuer in one script would make that platform accept
    a bundle the other refuses, or refuse every real one.
    """
    for phrase in (
        "Ahmed-G-Gad/apothem",
        "https://token.actions.githubusercontent.com",
        "/.github/workflows/release.yml@refs/tags/",
        "SHA256SUMS.cosign.bundle",
        "verify-blob",
        "--certificate-identity",
        "--certificate-oidc-issuer",
        "'auto', 'release', 'signature' or 'checksum'",
        "needs cosign on PATH",
        "--certificate-github-workflow-sha",
        "cosign could not confirm that the",
        "signed SHA256SUMS in a run on the signed tag's commit",
        "(possible tampering). Aborting before anything is extracted.",
        "cosign: SHA256SUMS is signed by the",
        "release workflow, in a run on the tag's commit",
        "holds no Apothem install; refusing to replace it.",
        "or SHA256SUMS.sig as early releases name it",
        "Set APOTHEM_VERIFY=signature to check the release tag alone.",
        "Verifying the ",
        "fetch --quiet --depth=1 --no-tags",
        "gpg not found",
        "release tag's signature against the maintainer key",
    ):
        assert phrase in SH, f"install.sh lacks {phrase!r}"
        assert phrase in PS1, f"install.ps1 lacks {phrase!r}"


@pytest.mark.parametrize("name", sorted(SCRIPTS))
def test_no_script_reads_the_signing_certificate_itself(name: str) -> None:
    """cosign checks the tag's commit against the certificate it verified
    (``--certificate-github-workflow-sha``); no script parses the bundle or
    cites Fulcio's Build Config Digest extension (OID 1.3.6.1.4.1.57264.1.19)
    as a source commit, which is what the removed hand-written parsers did."""
    content = SCRIPTS[name]
    for removed in (
        "57264.1.19",
        "names no source commit",
        "cert_source_commit",
        "Get-CertSourceCommit",
        "Read-DerItem",
        "BEGIN CERTIFICATE",
    ):
        assert removed not in content, f"{name} still carries {removed!r}"


def test_both_installers_default_to_auto() -> None:
    """``auto`` is the default in both: an unset APOTHEM_VERIFY means the
    cosign path when cosign is present and the key-pinned tag check otherwise."""
    assert 'APOTHEM_VERIFY="${APOTHEM_VERIFY:-auto}"' in SH
    assert "else { 'auto' }" in PS1


@pytest.mark.parametrize(
    ("name", "installer"), [("update.sh", "install.sh"), ("update.ps1", "install.ps1")]
)
def test_updaters_point_archive_installs_at_the_installer(
    name: str, installer: str
) -> None:
    """An archive install has no clone, so each updater sends it back to the
    installer instead of claiming no source was found."""
    assert (
        f"Re-run {installer} with cosign and gpg on PATH to update it" in SCRIPTS[name]
    )


#: The -c program text every script runs before the engine, the shims and the
#: dependency probes: it drops a leading '' (the current folder) from
#: sys.path, which Python 3.10 adds even with PYTHONSAFEPATH=1 set.
DROP_CWD_FROM_PATH = (
    "import sys; sys.path[:1] = [] if sys.path[:1] == [''] else sys.path[:1]"
)
RUN_ENGINE = (
    "; import runpy; runpy.run_module('apothem', run_name='__main__', alter_sys=True)"
)


@pytest.mark.parametrize("name", sorted(SCRIPTS))
def test_every_script_keeps_the_current_folder_off_sys_path(name: str) -> None:
    """No Python start that imports click, rich or apothem has the current
    folder on sys.path: each script sets PYTHONSAFEPATH=1 and runs the same
    -c program, and no engine start or probe uses ``-m apothem`` or a bare
    ``-c "import ..."`` (both put the current folder first)."""
    content = SCRIPTS[name]
    assert DROP_CWD_FROM_PATH in content, f"{name} lacks the sys.path guard"
    assert RUN_ENGINE in content, f"{name} does not run the engine through runpy"
    safe_path = "PYTHONSAFEPATH=1" if name.endswith(".sh") else "PYTHONSAFEPATH = '1'"
    assert safe_path in content, f"{name} does not set PYTHONSAFEPATH"
    for unsafe in (
        r'"\$PY" -m apothem',
        r"& \$PY -m apothem",
        r'exec "%s" -m apothem',
        r" -m apothem %\*",
        r'-c "import \$\{?_?[dD]ep\}?"',
        r'-c "import \$Module"',
    ):
        assert not re.search(unsafe, content), f"{name} still runs {unsafe!r}"


@pytest.mark.parametrize("name", ["uninstall.sh", "uninstall.ps1"])
def test_the_uninstallers_keep_the_current_folder_off_sys_path(name: str) -> None:
    """The uninstallers start the engine the way the installers do: with
    PYTHONSAFEPATH=1 and the same -c program, never ``-m apothem``."""
    content = (INSTALLER / name).read_text(encoding="utf-8")
    assert DROP_CWD_FROM_PATH in content, f"{name} lacks the sys.path guard"
    assert RUN_ENGINE in content, f"{name} does not run the engine through runpy"
    safe_path = "PYTHONSAFEPATH=1" if name.endswith(".sh") else "PYTHONSAFEPATH = '1'"
    assert safe_path in content, f"{name} does not set PYTHONSAFEPATH"
    for unsafe in (r'"\$PY" -m apothem', r"& \$PY -m apothem"):
        assert not re.search(unsafe, content), f"{name} still runs {unsafe!r}"


@pytest.mark.parametrize("name", ["install.ps1", "update.ps1", "uninstall.ps1"])
def test_the_powershell_scripts_drop_empty_and_relative_pythonpath_entries(
    name: str,
) -> None:
    """Each PowerShell engine start builds PYTHONPATH with Get-SafePythonPath,
    which keeps only the caller's full-path entries; none prepends the engine
    paths to the caller's raw value."""
    content = (INSTALLER / name).read_text(encoding="utf-8")
    assert "Get-SafePythonPath $EnginePyPath $PriorPyPath" in content
    assert "$EnginePyPath$([System.IO.Path]::PathSeparator)$PriorPyPath" not in content


def _powershell_shim_body() -> str:
    """The apothem.cmd text install.ps1 writes, before its variables expand."""
    match = re.search(r'\$ShimBody = @"\r?\n(.*?)\r?\n"@', PS1, re.DOTALL)
    assert match, "install.ps1 no longer builds $ShimBody from a here-string"
    return match.group(1).replace("\r\n", "\n")


#: The program the apothem.cmd shim runs: the sys.path guard, then the
#: caller's full-path PYTHONPATH entries (handed over in
#: APOTHEM_USER_PYTHONPATH, kept by the one full-path rule) inserted right
#: after the engine paths on sys.path and in PYTHONPATH, then the engine.
SHIM_PROGRAM = (
    DROP_CWD_FROM_PATH + "; import os, re; e = os.environ.get('PYTHONPATH', '');"
    " n = len(e.split(os.pathsep)) if e else 0;"
    " k = [p for p in dict.fromkeys(os.environ.pop('APOTHEM_USER_PYTHONPATH',"
    " '').split(os.pathsep)) if re.match('([A-Za-z]:[\\\\\\\\/]|[\\\\\\\\/]{2})', p)"
    " and p not in sys.path[:n]]; sys.path[n:n] = k;"
    " os.environ['PYTHONPATH'] = os.pathsep.join(([e] if e else []) + k)" + RUN_ENGINE
)


def _powershell_shim_program() -> str:
    """The $ShimProgram install.ps1 defines, with $DropCwdFromPath expanded."""
    match = re.search(r'^\$ShimProgram = "(.*)"\r?$', PS1, re.MULTILINE)
    assert match, "install.ps1 no longer defines $ShimProgram"
    return match.group(1).replace("$DropCwdFromPath", DROP_CWD_FROM_PATH)


def test_the_powershell_shim_keeps_the_current_folder_off_sys_path() -> None:
    """The apothem.cmd shim install.ps1 writes sets PYTHONSAFEPATH=1, sets
    PYTHONPATH to the engine paths only (a batch file cannot drop the
    caller's empty and relative entries, which Python reads as the current
    folder), and hands the caller's value to a program that keeps only its
    full-path entries. The program holds no double quote or percent sign,
    which the batch line would read."""
    body = _powershell_shim_body()
    assert 'set "PYTHONSAFEPATH=1"' in body
    assert 'set "APOTHEM_USER_PYTHONPATH=%PYTHONPATH%"' in body
    assert 'set "PYTHONPATH=$EnginePyPath"\n' in body + "\n"
    assert '"$PY" -c "$ShimProgram" %*' in body
    assert body.index("APOTHEM_USER_PYTHONPATH=") < body.index('"PYTHONPATH=')
    assert body.count("%PYTHONPATH%") == 1, "the shim passes PYTHONPATH on raw"
    program = _powershell_shim_program()
    assert program == SHIM_PROGRAM
    assert '"' not in program
    assert "%" not in program
    # Delayed expansion is off, so a `!` is never read as a variable.
    assert body.startswith("@echo off\nsetlocal DisableDelayedExpansion\n")


@pytest.mark.parametrize("name", ["install.ps1", "update.ps1", "uninstall.ps1"])
def test_the_powershell_scripts_make_a_relative_apothem_home_a_full_path(
    name: str,
) -> None:
    """A relative APOTHEM_HOME is resolved right after it is read, so the
    engine paths built from it (in PYTHONPATH and in the shim) are full
    paths, never ones Python would read against the folder it starts in."""
    content = (INSTALLER / name).read_text(encoding="utf-8")
    read = (
        "$ApothemHome = if ($env:APOTHEM_HOME) { $env:APOTHEM_HOME } "
        "else { Join-Path $HOME '.apothem' }"
    )
    resolve = (
        "$ApothemHome = $ExecutionContext.SessionState.Path"
        ".GetUnresolvedProviderPathFromPSPath($ApothemHomeValue, "
        "[ref]$HomeProvider, [ref]$HomeDrive)"
    )
    assert read in content
    assert resolve in content
    between = content[content.index(read) : content.index(resolve)]
    assert "$ApothemHome" not in between[len(read) :].replace(
        "$ApothemHomeValue = $ApothemHome", ""
    ).replace("$ApothemHomeValue", ""), f"{name} uses APOTHEM_HOME before resolving it"
    # Relative values are read against the file-system location, and a
    # value that names no folder path stops the run.
    assert (
        "Push-Location -LiteralPath (Get-Location -PSProvider FileSystem).ProviderPath"
        in between
    )
    after = content[content.index(resolve) :]
    assert "$HomeProvider.Name -ne 'FileSystem'" in after
    assert "APOTHEM_HOME is not a usable folder path: $ApothemHomeValue" in after


def test_the_installers_next_step_banners_do_not_suggest_dash_m_apothem() -> None:
    """With no apothem command on PATH, both banners point at the shim by its
    full path, or else at the guarded -c form, with the same wording; neither
    suggests ``-m apothem``, which puts the current folder first."""
    for phrase in (
        "Until then, run the apothem command by its full path:",
        "the current folder is kept off sys.path):",
        "then run the guided setup: apothem quickstart",
    ):
        assert phrase in SH, f"install.sh lacks {phrase!r}"
        assert phrase in PS1, f"install.ps1 lacks {phrase!r}"
    for started in ("-m apothem <command>", "-m apothem quickstart"):
        assert started not in PS1, f"install.ps1 suggests {started!r}"
    # A one-shot block that puts PYTHONPATH and PYTHONSAFEPATH back when the
    # command ends, so the session keeps its own values.
    assert (
        "& { `$PriorPath = `$env:PYTHONPATH; `$PriorSafe = `$env:PYTHONSAFEPATH; "
        "`$env:PYTHONSAFEPATH = '1'; "
        "`$env:PYTHONPATH = $(ConvertTo-PsLiteral $EnginePyPath); "
        'try { & $(ConvertTo-PsLiteral $PY) -c `"$EngineProgram`" @args } finally { '
        "`$env:PYTHONPATH = `$PriorPath; `$env:PYTHONSAFEPATH = `$PriorSafe } }"
    ) in PS1
    # Every path the PowerShell banner prints is a quoted literal, its own
    # quotes doubled, so a path holding a quote still pastes as a command.
    assert '$RunCmd = "& $(ConvertTo-PsLiteral $Shim)"' in PS1
    assert '$(ConvertTo-PsLiteral "$BinDir;") + `$env:Path' in PS1
    assert "'$BinDir" not in PS1
    assert "'$Shim'" not in PS1


#: The shim releases 1.0.1 to 1.5.0 wrote; uninstall.ps1 still removes it.
OLD_POWERSHELL_SHIM = (
    "@echo off\nsetlocal\n"
    'set "PYTHONPATH=C:\\h\\src\\apothem\\_vendor;C:\\h\\src;%PYTHONPATH%"\n'
    '"C:\\Python\\python.exe" -m apothem %*\n'
)
OPERATOR_SHIM = "@echo off\nrem apothem launcher\nC:\\tools\\apothem.exe %*\n"


@pytest.mark.parametrize("newline", ["\r\n", "\n"], ids=["crlf", "lf"])
def test_the_uninstaller_recognises_the_shims_install_ps1_writes(newline: str) -> None:
    """uninstall.ps1 removes apothem.cmd only when it is Apothem's: its
    patterns match the shim install.ps1 writes now and the one older releases
    wrote, and not an operator's own apothem.cmd."""
    uninstall = (INSTALLER / "uninstall.ps1").read_text(encoding="utf-8")
    block = re.search(
        r"\$ShimIsOurs = (.*?)\r?\n    if \(\$ShimIsOurs\)", uninstall, re.DOTALL
    )
    assert block, "uninstall.ps1 no longer decides through $ShimIsOurs"
    patterns = re.findall(r"-match '([^']*)'", block.group(1))
    assert len(patterns) == 2, patterns
    current = (
        _powershell_shim_body()
        .replace("$EnginePyPath", "C:\\h\\src\\apothem\\_vendor;C:\\h\\src")
        .replace("$PY", "C:\\Python\\python.exe")
        .replace("$ShimProgram", SHIM_PROGRAM)
    )
    assert "$" not in current, current

    def ours(text: str) -> bool:
        text = text.replace("\n", newline)
        return any(re.search(pattern, text) for pattern in patterns)

    assert ours(current), "uninstall.ps1 would leave the shim install.ps1 writes"
    assert ours(OLD_POWERSHELL_SHIM), "uninstall.ps1 would leave a 1.5.0 shim"
    assert not ours(OPERATOR_SHIM), "uninstall.ps1 would remove an operator's command"


def test_both_installers_find_a_local_tree_only_by_their_own_path() -> None:
    """A local tree is APOTHEM_SOURCE or the checkout the script file sits in
    (scripts/installer); neither installer falls back to the current folder
    or walks its parents, and both say the same thing when they use one."""
    for phrase in (
        "Using explicit source: ",
        "Using local checkout: ",
        "skipping tag resolution and signature verification",
    ):
        assert phrase in SH, f"install.sh lacks {phrase!r}"
        assert phrase in PS1, f"install.ps1 lacks {phrase!r}"
    assert "_walk" not in SH, "install.sh still walks parent folders"
    assert 'dirname "$0"' not in SH, "install.sh still derives a folder from $0"
    assert "*/scripts/installer)" in SH
    assert "$Walk" not in PS1, "install.ps1 still walks parent folders"
    assert "PSScriptRoot" not in PS1, "install.ps1 still falls back to the cwd"
    assert "$PSCommandPath" in PS1
    assert "-ne 'installer'" in PS1


#: Each pair beside its third member: the uninstallers take the same lock.
SCRIPT_TRIOS: tuple[tuple[str, str], ...] = (
    ("install.sh", "install.ps1"),
    ("update.sh", "update.ps1"),
    ("uninstall.sh", "uninstall.ps1"),
)


def _script(name: str) -> str:
    return (INSTALLER / name).read_text(encoding="utf-8")


def _posix_sh() -> str | None:
    """A POSIX sh to run the sh scripts' functions: Git for Windows' sh on
    Windows (found from git on PATH, never WSL's), else sh on PATH."""
    if sys.platform != "win32":
        return shutil.which("sh")
    git = shutil.which("git")
    if git is None:
        return None
    for root in Path(git).resolve().parents[:3]:
        for candidate in (root / "usr" / "bin" / "sh.exe", root / "bin" / "sh.exe"):
            if candidate.is_file():
                return str(candidate)
    return None


_SH = _posix_sh()


def _sh_env(base: dict[str, str] | None = None) -> dict[str, str]:
    """The environment for a run of _SH: BASE (or this process's own), with
    _SH's own folder first on PATH on Windows, so the scripts' sort, tr and
    the rest are Git's and never Windows' own sort.exe (which ends lines with
    CRLF and ignores case) that a PowerShell PATH lists first."""
    env = dict(os.environ if base is None else base)
    if sys.platform == "win32" and _SH is not None:
        env["PATH"] = str(Path(_SH).parent) + os.pathsep + env.get("PATH", "")
    return env


requires_posix_sh = pytest.mark.skipif(_SH is None, reason="no POSIX sh on this host")
requires_powershell = pytest.mark.skipif(
    _PWSH is None, reason="no PowerShell on this host"
)

#: The settings a clone's own git config may hold for an update in place,
#: in the order every script lists them (the round-2 spec, section 1.1).
CLONE_CONFIG_ALLOW: tuple[str, ...] = (
    "core.repositoryformatversion",
    "core.filemode",
    "core.bare",
    "core.logallrefupdates",
    "core.symlinks",
    "core.ignorecase",
    "core.precomposeunicode",
    "core.longpaths",
    "extensions.objectformat",
    "extensions.refstorage",
    "extensions.worktreeconfig",
    "remote.origin.url",
    "remote.origin.fetch",
    "remote.origin.tagopt",
    "branch.*.*",
    "user.name",
    "user.email",
    "maintenance.auto",
    "maintenance.strategy",
    "pull.rebase",
    "pull.ff",
)

ALLOW_BEGIN = "# clone-config-allow-list begin"
ALLOW_END = "# clone-config-allow-list end"


def _allow_list_block(name: str) -> str:
    """The lines between the allow-list markers in script NAME."""
    content = _script(name)
    assert content.count(ALLOW_BEGIN) == 1, f"{name}: no single allow-list start"
    assert content.count(ALLOW_END) == 1, f"{name}: no single allow-list end"
    return content.split(ALLOW_BEGIN, 1)[1].split(ALLOW_END, 1)[0]


def _allow_list(name: str) -> list[str]:
    """The entries of script NAME's allow-list, in order: its tokens made of
    lower-case letters, digits, '*', '.' and '-', once the quotes and the
    CLONE_CONFIG_ALLOW= / $CloneConfigAllow = @( / ) wrappers are gone."""
    block = _allow_list_block(name)
    block = block.replace("CLONE_CONFIG_ALLOW=", " ").replace(
        "$CloneConfigAllow = @(", " "
    )
    block = block.replace("'", " ").replace('"', " ").replace(")", " ")
    tokens = block.split()
    for token in tokens:
        assert re.fullmatch(r"[a-z0-9*.-]+", token), f"{name}: odd entry {token!r}"
    return tokens


@pytest.mark.parametrize(
    "name", ["install.sh", "update.sh", "install.ps1", "update.ps1"]
)
def test_every_script_holds_the_same_clone_config_allow_list(name: str) -> None:
    """install.sh, update.sh, install.ps1 and update.ps1 each hold the list
    of settings a clone's own config may hold, once, in the same order."""
    assert _allow_list(name) == list(CLONE_CONFIG_ALLOW)


#: Setting names as `git config --name-only --list` prints them, and
#: whether a clone's own config may hold them (True) or stops the update
#: (False). Both families must give these answers.
CONFIG_KEY_CASES: tuple[tuple[str, bool], ...] = (
    *((key, True) for key in CLONE_CONFIG_ALLOW if "*" not in key),
    ("Core.Bare", True),
    ("USER.NAME", True),
    ("branch.main.merge", True),
    ("branch.main.remote", True),
    ("branch.Main.Merge", True),
    ("branch.feature.x.remote", True),
    ("branch.a b.description", True),
    ("branch..merge", False),
    ("branch.autosetupmerge", False),
    ("branch.main.", False),
    ("user.foo.name", False),
    ("remote.Origin.url", False),
    # PowerShell's -ceq passes these as origin: a soft hyphen, a zero-width
    # space.
    ("remote.ori­gin.url", False),
    ("remote.origin​.promisor", False),
    ("branch.m­ain.merge", True),
    ("remote.upstream.url", False),
    # Installer clones are full clones: no partial-clone or promisor setting
    # (a lazy fetch of a missing object runs a fetch they would shape).
    ("core.partialclonefilter", False),
    ("extensions.partialclone", False),
    ("remote.origin.promisor", False),
    ("remote.origin.partialclonefilter", False),
    ("remote.origin.pushurl", False),
    ("remote.origin.uploadpack", False),
    ("remote.origin.mirror", False),
    ("hook.evil.command", False),
    ("hook.evil.event", False),
    ("gc.recentobjectshook", False),
    ("gc.auto", False),
    ("pager.fetch", False),
    ("core.pager", False),
    ("core.editor", False),
    ("core.fsmonitor", False),
    ("core.hookspath", False),
    ("core.sshcommand", False),
    ("core.worktree", False),
    ("core.autocrlf", False),
    ("core.sparsecheckout", False),
    ("gpg.program", False),
    ("include.path", False),
    ("includeif.gitdir:C:/x/.path", False),
    ("filter.lfs.smudge", False),
    ("merge.evil.driver", False),
    ("diff.evil.textconv", False),
    ("url.ext::sh -c touch.insteadof", False),
    ("http.proxy", False),
    ("credential.helper", False),
    ("protocol.allow", False),
    ("submodule.active", False),
    ("commit.gpgsign", False),
    ("fetch.bundleuri", False),
    ("extensions.relativeworktrees", False),
    ("lfs.repositoryformatversion", False),
    ("nodot", False),
    (".bare", False),
    ("core.", False),
)


def _sh_allow_program(name: str) -> str:
    """sh source that defines script NAME's allow-list and its
    unallowed_config_key."""
    return (
        _allow_list_block(name)
        + "\n"
        + _sh_function(SCRIPTS[name], "unallowed_config_key")
        + "\n"
    )


@requires_posix_sh
@pytest.mark.parametrize("sh_name", ["install.sh", "update.sh"])
def test_sh_allows_exactly_the_clone_settings_the_table_allows(sh_name: str) -> None:
    """Each sh script's own unallowed_config_key, run under sh, lets through
    exactly the settings CONFIG_KEY_CASES allows: section and key compared
    without regard to case, the name between them exactly."""
    assert _SH is not None
    keys = [key for key, _ in CONFIG_KEY_CASES]
    program = (
        _sh_allow_program(sh_name)
        + 'for key in "$@"; do\n'
        + '    if [ -n "$(printf \'%s\\n\' "$key" | unallowed_config_key)" ]; '
        + "then echo refused; else echo allowed; fi\n"
        + "done\n"
    )
    result = subprocess.run(
        [_SH, "-c", program, "sh", *keys],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
        env=_sh_env(),
    )
    assert result.returncode == 0, result.stderr
    verdicts = dict(zip(keys, result.stdout.splitlines(), strict=True))
    wrong = {
        key: verdicts[key]
        for key, allowed in CONFIG_KEY_CASES
        if (verdicts[key] == "allowed") != allowed
    }
    assert not wrong, f"{sh_name}'s unallowed_config_key disagrees: {wrong}"


def _ps1_define(*names: str) -> tuple[str, ...]:
    """PowerShell statements that parse the script named by
    ``$env:RELEASE_TAG_SCRIPT`` and define, in this session, each of its
    functions and script variables NAMES (a name starting with '$' is a
    variable, whose assignment statement runs). Nothing else in the script
    runs."""
    statements = [
        "Set-StrictMode -Version Latest",
        "$ErrorActionPreference = 'Stop'",
        "$tokens = $null",
        "$parseErrors = $null",
        "$ast = [Management.Automation.Language.Parser]::ParseFile("
        "$env:RELEASE_TAG_SCRIPT, [ref]$tokens, [ref]$parseErrors)",
        "if ($parseErrors) { throw ($parseErrors -join ' | ') }",
    ]
    for name in names:
        if name.startswith("$"):
            find = (
                "$node -is [Management.Automation.Language.AssignmentStatementAst] "
                f"-and $node.Left.Extent.Text -eq '{name}'"
            )
        else:
            find = (
                "$node -is [Management.Automation.Language.FunctionDefinitionAst] "
                f"-and $node.Name -eq '{name}'"
            )
        statements += [
            f"$found = $ast.Find({{ param($node) {find} }}, $true)",
            f"if (-not $found) {{ throw 'no {name} in the script' }}",
            ". ([scriptblock]::Create($found.Extent.Text))",
        ]
    return tuple(statements)


@requires_powershell
@pytest.mark.parametrize("ps1_name", ["install.ps1", "update.ps1"])
def test_powershell_allows_exactly_the_clone_settings_the_table_allows(
    ps1_name: str,
) -> None:
    """Each .ps1 script's own Test-AllowedConfigKey, run under PowerShell
    with the script's own $CloneConfigAllow, lets through exactly the
    settings CONFIG_KEY_CASES allows."""
    keys = [key for key, _ in CONFIG_KEY_CASES]
    program = "; ".join(
        (
            *_ps1_define("$CloneConfigAllow", "Test-AllowedConfigKey"),
            "foreach ($key in ($env:CONFIG_KEYS | ConvertFrom-Json)) "
            "{ if (Test-AllowedConfigKey $key) { 'allowed' } else { 'refused' } }",
        )
    )
    result = _run_powershell(program, ps1_name, CONFIG_KEYS=json.dumps(keys))
    assert result.returncode == 0, result.stdout + result.stderr
    verdicts = dict(zip(keys, result.stdout.splitlines(), strict=True))
    wrong = {
        key: verdicts[key]
        for key, allowed in CONFIG_KEY_CASES
        if (verdicts[key] == "allowed") != allowed
    }
    assert not wrong, f"{ps1_name}'s Test-AllowedConfigKey disagrees: {wrong}"


#: A clone's own config file and the setting the check names in it (None
#: when the file passes): the first failing name in file order, and
#: extensions.refstorage when a value of it is not exactly files or
#: reftable (a later git reads refs from a folder such a value names).
CONFIG_FILE_CASES: tuple[tuple[str, str, str | None], ...] = (
    ("reftable", "[extensions]\n\trefstorage = reftable\n", None),
    ("files", "[extensions]\n\trefstorage = files\n", None),
    ("folder", "[extensions]\n\trefstorage = reftable://x\n", "extensions.refstorage"),
    ("case", "[extensions]\n\trefstorage = Files\n", "extensions.refstorage"),
    ("empty", "[extensions]\n\trefstorage =\n", "extensions.refstorage"),
    (
        "two-values",
        "[extensions]\n\trefstorage = files\n\trefstorage = reftable:x\n",
        "extensions.refstorage",
    ),
    (
        "line-break",
        '[extensions]\n\trefstorage = "files\\nreftable"\n',
        "extensions.refstorage",
    ),
    (
        "refstorage-first",
        "[extensions]\n\trefstorage = x://y\n[core]\n\tpager = less\n",
        "extensions.refstorage",
    ),
    (
        "pager-first",
        "[core]\n\tpager = less\n[extensions]\n\trefstorage = x://y\n",
        "core.pager",
    ),
    ("branch", '[branch "main"]\n\tremote = origin\n\tmerge = refs/heads/main\n', None),
    (
        "branch-remotes-origin",
        '[branch "x.y"]\n\tremote = origin\n\tpushremote = origin\n',
        None,
    ),
    ("branch-remote-dot", '[branch "main"]\n\tremote = .\n', "branch.main.remote"),
    (
        "branch-pushremote",
        '[branch "main"]\n\tpushremote = upstream\n',
        "branch.main.pushremote",
    ),
    ("branch-remote-no-value", '[branch "main"]\n\tremote\n', "branch.main.remote"),
    ("branch-remote-empty", '[branch "main"]\n\tremote =\n', "branch.main.remote"),
    (
        "branch-remote-case",
        '[branch "Main"]\n\tRemote = Origin\n',
        "branch.Main.remote",
    ),
    (
        "branch-remote-twice",
        '[branch "main"]\n\tremote = origin\n\tremote = evil\n',
        "branch.main.remote",
    ),
    # Git Bash's awk drops a CR just before a line end, so these two
    # passed in sh on Windows while ps1 refused them.
    (
        "branch-remote-carriage-return",
        '[branch "main"]\n\tremote = "origin\r"\n',
        "branch.main.remote",
    ),
    (
        "refstorage-carriage-return",
        '[extensions]\n\trefstorage = "files\r"\n',
        "extensions.refstorage",
    ),
    ("branch-crlf-line", '[branch "main"]\r\n\tremote = origin\r\n', None),
    (
        "branch-remote-line-break",
        '[branch "main"]\n\tremote = "origin\\nx"\n',
        "branch.main.remote",
    ),
    (
        "remote-before-pager",
        '[branch "a"]\n\tremote = x\n[core]\n\tpager = less\n',
        "branch.a.remote",
    ),
    (
        "partialclone",
        "[extensions]\n\tpartialclone = origin\n",
        "extensions.partialclone",
    ),
    ("promisor", '[remote "origin"]\n\tpromisor = true\n', "remote.origin.promisor"),
    ("hook", '[hook "x"]\n\tcommand = touch y\n', "hook.x.command"),
)


def _clone_with_config(root: Path, text: str) -> str:
    """A folder ROOT holding .git/config with what git init writes, then
    TEXT; return its path with forward slashes, as both families get it.
    It is not a repository git would open (a value such as a reftable://
    refstorage would stop git there), so the tests give each family a
    git_path / Get-ClonePath that names ROOT/.git/<name>."""
    (root / ".git").mkdir(parents=True)
    (root / ".git" / "config").write_text(
        "[core]\n\trepositoryformatversion = 0\n\tfilemode = false\n"
        "\tbare = false\n\tlogallrefupdates = true\n" + text,
        encoding="utf-8",
        newline="\n",
    )
    return root.as_posix()


def _config_message(home: str, key: str) -> str:
    return (
        f"{home}'s own git config sets {key}, which an update in place does not "
        f"accept in a clone's own config. Remove it from {home}/.git/config, "
        "then re-run."
    )


@requires_posix_sh
@pytest.mark.parametrize("sh_name", ["install.sh", "update.sh"])
@pytest.mark.parametrize(
    ("case", "text", "named"), CONFIG_FILE_CASES, ids=[c[0] for c in CONFIG_FILE_CASES]
)
def test_sh_checks_a_clones_own_config_file(
    tmp_path: Path, sh_name: str, case: str, text: str, named: str | None
) -> None:
    """Each sh script's check_clone_config, run on a clone, names the first
    setting in file order its config may not hold, extensions.refstorage
    with a value that names a folder included, or passes the clone."""
    assert _SH is not None
    home = _clone_with_config(tmp_path / "clone", text)
    program = (
        "die() { printf '%s\\n' \"$*\"; exit 1; }\n"
        "git_path() { printf '%s\\n' \"$1/.git/$2\"; }\n"
        + _sh_function(SCRIPTS[sh_name], "cgit")
        + "\nHOOKS_OFF=\n"
        + _sh_allow_program(sh_name)
        + _sh_function(SCRIPTS[sh_name], "config_file_problem")
        + "\n"
        + _sh_function(SCRIPTS[sh_name], "need_plain_file")
        + "\n"
        + _sh_function(SCRIPTS[sh_name], "sets_driver")
        + "\n"
        + _sh_function(SCRIPTS[sh_name], "check_clone_config")
        + '\ncheck_clone_config "$1"\necho passed\n'
    )
    result = subprocess.run(
        [_SH, "-c", program, "sh", home],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
        env=_sh_env(_git_env_without_user_config()),
    )
    expected = "passed" if named is None else _config_message(home, named)
    assert result.stdout.strip() == expected, result.stdout + result.stderr


@requires_powershell
@pytest.mark.parametrize("ps1_name", ["install.ps1", "update.ps1"])
@pytest.mark.parametrize(
    ("case", "text", "named"), CONFIG_FILE_CASES, ids=[c[0] for c in CONFIG_FILE_CASES]
)
def test_powershell_checks_a_clones_own_config_file(
    tmp_path: Path, ps1_name: str, case: str, text: str, named: str | None
) -> None:
    """Each .ps1 script's Assert-CloneConfig gives the same verdict, and the
    same message, as the sh scripts' check_clone_config."""
    home = _clone_with_config(tmp_path / "clone", text)
    program = "; ".join(
        (
            *_ps1_define(
                "$GitNoProgram",
                "$CloneConfigAllow",
                "Test-AllowedConfigKey",
                "Assert-ClonePlainFile",
                "Test-AttributeDriver",
                "Assert-CloneConfig",
            ),
            "function Write-Fail { param([string]$Msg) throw $Msg }",
            "function Get-ClonePath { param([string]$Dir, [string]$Name) "
            '"$Dir/.git/$Name" }',
            "try { Assert-CloneConfig $env:CLONE_HOME; 'passed' } "
            "catch { $_.Exception.Message }",
        )
    )
    result = _run_powershell(program, ps1_name, CLONE_HOME=home, **_git_env_overrides())
    expected = "passed" if named is None else _config_message(home, named)
    assert result.stdout.strip() == expected, result.stdout + result.stderr


def _git_env_overrides() -> dict[str, str]:
    """Settings that keep the user's own git config out of these checks."""
    return {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def _git_env_without_user_config() -> dict[str, str]:
    return {**os.environ, **_git_env_overrides()}


#: The settings every git command on an existing clone runs with: no
#: fsmonitor program, only the file, git, http, https and ssh transports
#: (no ext:: and no other remote helper), no recursion into submodules, no
#: git status run inside a nested repository, no automatic maintenance,
#: paths longer than Windows' usual limit written at checkout, and
#: attributes read from the clone's own files only (an empty attr.tree
#: overrides one in the user's own config, which would name another tree,
#: and an empty core.attributesFile turns off the user's own attributes
#: file, ~/.config/git/attributes included, whose macros could name a
#: filter).
GIT_NO_PROGRAM_SETTINGS = (
    "core.fsmonitor=",
    "protocol.ext.allow=never",
    "protocol.allow=never",
    "protocol.file.allow=always",
    "protocol.git.allow=always",
    "protocol.http.allow=always",
    "protocol.https.allow=always",
    "protocol.ssh.allow=always",
    "submodule.recurse=false",
    "fetch.recurseSubmodules=false",
    "diff.ignoreSubmodules=all",
    "gc.auto=0",
    "maintenance.auto=false",
    "core.longpaths=true",
    "attr.tree=",
    "core.attributesFile=",
)


@pytest.mark.parametrize(("sh_name", "ps1_name"), RELEASE_TAG_PAIRS)
def test_git_runs_on_a_clone_with_the_same_settings_in_both(
    sh_name: str, ps1_name: str
) -> None:
    """install.sh's and update.sh's cgit and the .ps1 scripts' $GitNoProgram
    pass the same -c settings and --no-pager, and the .ps1 scripts add the
    empty hooks folder on the update's calls as cgit does."""
    cgit = _sh_function(SCRIPTS[sh_name], "cgit")
    match = re.search(
        r"^\$GitNoProgram = @\((.*)\)\r?$", SCRIPTS[ps1_name], re.MULTILINE
    )
    assert match, f"{ps1_name} no longer defines $GitNoProgram"
    assert cgit.count("git --no-pager ") == 1, f"{sh_name}'s cgit lacks --no-pager"
    assert "'--no-pager'" in match.group(1), f"{ps1_name} lacks --no-pager"
    for setting in GIT_NO_PROGRAM_SETTINGS:
        assert cgit.count(f"-c {setting} ") == 1, f"{sh_name}'s cgit lacks -c {setting}"
        assert f"'-c', '{setting}'" in match.group(1), (
            f"{ps1_name}'s $GitNoProgram lacks -c {setting}"
        )
    assert '-c core.hooksPath="$HOOKS_OFF"' in cgit
    assert (
        "$GitSafe = @($GitNoProgram + @('-c', \"core.hooksPath=$NoHooksDir\"))"
        in SCRIPTS[ps1_name]
    )


def _in_order(body: str, *steps: str) -> bool:
    """Each of STEPS appears in BODY, each after the one before."""
    found = [body.find(step) for step in steps]
    return -1 not in found and found == sorted(found)


@pytest.mark.parametrize(
    ("sh_name", "ps1_name"),
    [("install.sh", "install.ps1"), ("update.sh", "update.ps1")],
)
def test_a_clone_is_checked_in_the_same_order_in_both(
    sh_name: str, ps1_name: str
) -> None:
    """git is asked first whether it works in the clone at all (another
    user's clone is refused), then the clone's own settings and attributes
    are checked, and only then does any command read its index (ls-files
    -v)."""
    sh_body = _sh_function(SCRIPTS[sh_name], "check_clone_setup")
    ps1_body = _ps1_function(SCRIPTS[ps1_name], "Assert-CleanClone")
    assert _in_order(
        sh_body,
        "clone_git_ok",
        "check_clone_config",
        "check_clone_modules",
        "is not the work tree",
        "check_clone_gitlinks",
        "ls-files -v",
        'check_clone_attributes "$1"',
        'check_clone_src "$1"',
    )
    assert _in_order(
        ps1_body,
        "Assert-CloneGit $Dir",
        "Assert-CloneConfig $Dir",
        "ls-files -v",
        "Assert-CloneAttributeFile $Dir",
        "Assert-SourceTracked $Dir",
    )
    assert _in_order(
        ps1_body,
        "Assert-CloneConfig $Dir",
        "Assert-CloneModuleFolder $Dir",
        "is not the work tree",
        "Assert-CloneGitlink $Dir",
        "if ($CcFlagsCode -ne 0)",
        "[char]::IsLower",
    )


#: Per script: the checkout of the clone in place, the call that removes
#: the __pycache__ folders under its src, and the first engine run.
CACHE_REMOVAL_STEPS: dict[str, tuple[str, str, str]] = {
    "install.sh": (
        'checkout_ref "$APOTHEM_HOME"',
        'remove_source_caches "$APOTHEM_HOME"',
        '"$PY" -c "$ENGINE_PROGRAM"',
    ),
    "update.sh": (
        'checkout --quiet --detach "$_co_id"',
        'remove_source_caches "$APOTHEM_HOME"',
        '"$PY" -c "$ENGINE_PROGRAM"',
    ),
    "install.ps1": (
        "Invoke-CheckoutRef $ApothemHome -InPlace",
        "Remove-SourceCache $ApothemHome",
        "& $PY -c $EngineProgram",
    ),
    "update.ps1": (
        'checkout --quiet --detach "$CoCommit"',
        "Remove-SourceCache $ApothemHome",
        "& $PY -c $EngineProgram",
    ),
}


@pytest.mark.parametrize("name", sorted(CACHE_REMOVAL_STEPS))
def test_an_update_in_place_removes_the_cache_folders_before_the_engine_runs(
    name: str,
) -> None:
    """Each script's update-in-place flow calls the cache removal after it
    checks out the clone and before the engine first runs, so stale or
    planted bytecode under src never loads. The tests of the removal
    function itself would still pass if the call were dropped."""
    checkout, removal, engine = CACHE_REMOVAL_STEPS[name]
    code = "\n".join(
        line for line in SCRIPTS[name].splitlines() if not line.lstrip().startswith("#")
    )

    assert code.count(removal) == 1, (
        f"{name} calls {removal!r} {code.count(removal)} times"
    )
    assert _in_order(code, checkout, removal, engine), name
    if name.startswith("install"):
        # One checkout call, and the removal is the very next line.
        assert re.search(re.escape(checkout) + r"\n[ \t]*" + re.escape(removal), code)


def test_the_check_for_local_work_runs_git_with_the_same_settings_in_both() -> None:
    """Every git command clone_has_local_work and Test-CloneHasLocalWork run
    on a clone they may replace goes through cgit / $GitNoProgram, so git
    status there runs no fsmonitor or pager, starts no maintenance, and runs
    no git status inside a nested repository."""
    sh_body = _sh_function(SH, "clone_has_local_work")
    code = "\n".join(
        line for line in sh_body.splitlines() if not line.lstrip().startswith("#")
    )
    calls = re.findall(r"(?<![\w$.-])(c?git) -", code)
    assert calls, "clone_has_local_work runs no git command"
    assert set(calls) == {"cgit"}, calls
    assert sh_body.count("status --porcelain --ignore-submodules=all") == 2
    ps1_body = _ps1_function(PS1, "Test-CloneHasLocalWork")
    assert ps1_body.count("status --porcelain --ignore-submodules=all") == 2
    git_calls = re.findall(r"& git (@\w+)", ps1_body)
    assert git_calls, "Test-CloneHasLocalWork runs no git command"
    assert set(git_calls) <= {"@GitNoProgram", "@GitSafe"}, git_calls
    assert len(re.findall(r"& git ", ps1_body)) == len(git_calls)


def test_replacing_a_clone_checks_it_before_git_status_in_both() -> None:
    """With --yes / -Yes, replacing a clone with the archive asks git status
    whether it holds local work; the clone's own settings, submodules and
    attributes are checked first, so neither its fsmonitor program nor a
    nested repository's filter runs."""
    sh_body = _sh_function(SH, "home_mode")
    ps1_body = _ps1_function(PS1, "Get-HomeMode")
    assert _in_order(
        sh_body,
        'clone_git_ok "$APOTHEM_HOME"',
        'check_clone_config "$APOTHEM_HOME"',
        'check_clone_modules "$APOTHEM_HOME"',
        'check_clone_gitlinks "$APOTHEM_HOME"',
        'check_clone_attributes "$APOTHEM_HOME"',
        'clone_has_local_work "$APOTHEM_HOME"',
    )
    assert _in_order(
        ps1_body,
        "Assert-CloneGit $ApothemHome",
        "Assert-CloneConfig $ApothemHome",
        "Assert-CloneModuleFolder $ApothemHome",
        "Assert-CloneGitlink $ApothemHome",
        "Assert-CloneAttributeFile $ApothemHome",
        "Test-CloneHasLocalWork $ApothemHome",
    )


@pytest.mark.parametrize(
    ("sh_name", "ps1_name"),
    [("install.sh", "install.ps1"), ("update.sh", "update.ps1")],
)
def test_the_tag_is_read_once_and_its_commit_checked_out_in_both(
    sh_name: str, ps1_name: str
) -> None:
    """Both families read refs/tags/<tag> once, check the tag object it
    named, and check out the commit that check recorded, by its ID: no
    checkout or HEAD comparison resolves the tag's name again."""
    sh, ps1 = SCRIPTS[sh_name], SCRIPTS[ps1_name]
    assert 'rev-parse --verify --quiet "refs/tags/' in sh
    assert 'rev-parse --verify --quiet "refs/tags/$' in ps1
    assert 'checkout --quiet --detach "$TAG_COMMIT"' in sh
    assert re.search(r"checkout --quiet --detach \$(script:)?TagCommit\b", ps1)
    for content, name in ((sh, sh_name), (ps1, ps1_name)):
        assert (
            '^{commit}"' not in content.split("checkout --quiet --detach", 1)[1][:200]
        ), name
        assert not re.search(r"checkout --quiet --detach \"refs/tags/", content), name


#: The lock messages every script prints in the same words.
LOCK_PHRASES = (
    "Another Apothem install, update or uninstall is running on ",
    ". Wait for it to finish, then re-run. If none is running, remove ",
    " exists but names no running process; an Apothem run may have left it "
    "when it was stopped. Check that no Apothem install, update or uninstall "
    "is running, remove ",
    "Could not create the lock ",
    ". Check that you can write to ",
)


@pytest.mark.parametrize(("sh_name", "ps1_name"), SCRIPT_TRIOS)
def test_every_script_takes_the_same_lock(sh_name: str, ps1_name: str) -> None:
    """install, update and uninstall in both families hold
    <APOTHEM_HOME>.lock for the whole run, taken right after the banner, and
    say the same things when another run holds it or it cannot be made.
    sh makes a folder there (with its process ID inside); PowerShell opens a
    file there with no sharing, which the system frees when the run ends."""
    sh, ps1 = _script(sh_name), _script(ps1_name)
    for phrase in LOCK_PHRASES:
        assert phrase in sh, f"{sh_name} lacks {phrase!r}"
        assert phrase in ps1, f"{ps1_name} lacks {phrase!r}"
    assert 'LOCK_DIR="${_tl_home}.lock"' in sh
    assert '$HomeLockPath = "$(Get-LockHome).lock"' in ps1
    assert "$LkParent = Split-Path -Parent $HomeLockPath" in ps1
    assert _ps1_function(ps1, "Get-LockHome") == _ps1_function(PS1, "Get-LockHome")
    assert "([System.IO.FileShare]::None)" in ps1
    banner = re.search(r'^Write-Bold "Apothem [a-z]+"\r?\n', ps1, re.MULTILINE)
    assert banner, f"{ps1_name} has no banner line"
    after = ps1[banner.end() :]
    first_statement = next(
        line for line in after.splitlines() if line.strip() and not line.startswith("#")
    )
    assert first_statement == "Lock-ApothemHome", first_statement
    assert ps1.replace("\r\n", "\n").endswith(
        "} finally {\n    Unlock-ApothemHome\n}\n"
    ), f"{ps1_name} does not let the lock go on every way out"
    assert sh.index("take_lock\n") > sh.index('bold "Apothem ')


#: The leftovers report both installers print in the same words.
LEFTOVER_PHRASES = (
    "An earlier run was stopped part-way and left these folders beside ",
    ": the earlier install that was being replaced, in ",
    ": the new source that was being installed, in ",
    ", with these entries moved into it from ",
    ": could not be read (check its owner and permissions)",
    " (made by an earlier installer that did not record which home it was "
    "for, so it may belong to any Apothem home in ",
    ": check what it holds before you move or remove it)",
    ".apothem-carried-entries",
    ": files from that run (",
    ": empty",
    ": the earlier contents of ",
    ", moved aside, in ",
    "the Apothem home it was made for",
    ": the earlier clone's tree, which that run was keeping, in ",
    ": move it to a folder of your own if you still need it",
    "Nothing was changed. If ",
    " is missing, move the earlier install back to it first. Then move every "
    "entry listed above as moved into a new source back into the Apothem folder it came "
    "from, remove the folders listed above, and re-run.",
    ".apothem-old.",
    ".apothem-extract.",
    ".apothem-clone.",
)


def test_both_installers_report_leftovers_the_same_way() -> None:
    """A run stopped part-way can leave staging folders beside APOTHEM_HOME;
    both installers name each one and what it holds, change nothing, and
    check only for a fetched install (a local tree swaps nothing)."""
    for phrase in LEFTOVER_PHRASES:
        assert phrase in SH, f"install.sh lacks {phrase!r}"
        assert phrase in PS1, f"install.ps1 lacks {phrase!r}"
    assert 'if [ -z "$LOCAL_KIND" ]; then\n    check_leftovers' in SH
    assert "if (-not $LocalKind) { Assert-NoLeftover }" in PS1


def test_both_installers_make_the_aside_folder_themselves() -> None:
    """An earlier folder is moved into a new <APOTHEM_HOME>.before-apothem-
    <time> folder the run makes itself (mkdir in sh; in PowerShell a rename
    of a folder only the run knows, which fails when the name is taken),
    under its own name, never into a folder found there."""
    claim = _sh_function(SH, "claim_aside")
    assert 'mkdir "$_ca_name"' in claim
    assert 'mkdir "${_ca_name}-$$"' in claim
    aside = _ps1_function(PS1, "New-AsideFolder")
    assert "[System.IO.Directory]::Move($AfTemp" in aside
    assert '@($AfName, "$AfName-$PID")' in aside
    assert '_SW_ASIDE_ITEM="${_SW_ASIDE}/$(basename -- "$APOTHEM_HOME")"' in SH
    assert "$AsideItem = Join-Path $Aside $SwLeaf" in PS1


def test_both_installers_refuse_a_redirect_off_https_only_for_an_https_base() -> None:
    """install.sh limits curl to https (and its redirects) when the release
    base is https://; install.ps1's Save-Download refuses a download from an
    https:// address that ended anywhere else. Another base is used as
    given by both."""
    assert 'https://*) CURL_PROTO="--proto =https --proto-redir =https"' in SH
    download = _ps1_function(PS1, "Save-Download")
    assert (
        "StartsWith('https://', [System.StringComparison]::OrdinalIgnoreCase)"
        in download
    )
    assert "$Final.Scheme -ne 'https'" in download


#: What the sh scripts say when <APOTHEM_HOME>.lock is a file where a
#: PowerShell run can hold one: the lock of a PowerShell run, which Windows
#: removes when that run ends.
POWERSHELL_LOCK_PHRASES = (
    " is the lock file of an Apothem PowerShell run (install.ps1, update.ps1 "
    "or uninstall.ps1) on ",
    ", and Windows removes it when that run ends; while the run is active, "
    "Windows will not let anyone remove it. Wait for that run to finish, then "
    "re-run. If no Apothem install, update or uninstall is running, remove ",
)
#: What they say for a file there anywhere else, and for a lock folder made
#: in another environment, whose process cannot be checked from here.
OTHER_LOCK_PHRASES = (
    " is a file where the Apothem lock folder belongs. If no Apothem install, "
    "update or uninstall is running, remove ",
    " was made by an Apothem run in another environment (such as WSL, Git Bash "
    "or a container), so whether its process ",
    " still runs cannot be checked from here. Wait for that run to finish, then "
    "re-run. If no Apothem install, update or uninstall is running anywhere, "
    "remove ",
)


@pytest.mark.parametrize("sh_name", ["install.sh", "update.sh", "uninstall.sh"])
def test_the_sh_scripts_name_a_lock_file_as_a_powershell_runs(sh_name: str) -> None:
    """A lock that is a file, not a folder, is held by install.ps1, update.ps1
    or uninstall.ps1 where those can run: the sh scripts say so, before they
    look for a process ID in it, and a symbolic link there keeps the "names
    no running process" message. A lock records the environment of its run
    before its process ID, and one from another environment is reported
    before its process is looked for. A process of another user that kill -0
    may not signal counts as running, and signals wait while the lock is
    made. The three scripts hold the same helpers."""
    script = _script(sh_name)
    body = _sh_function(script, "take_lock")
    for phrase in POWERSHELL_LOCK_PHRASES + OTHER_LOCK_PHRASES:
        assert phrase in body, f"{sh_name} lacks {phrase!r}"
    assert _in_order(
        body,
        "trap '' HUP INT QUIT PIPE TERM",
        'mkdir "$LOCK_DIR"',
        "LOCK_HELD=1",
        "trap_signals_to_exit",
        'lock_env > "${LOCK_DIR}/env"',
        '> "${LOCK_DIR}/pid"',
        '[ ! -L "$LOCK_DIR" ] && [ ! -d "$LOCK_DIR" ]',
        "if powershell_may_lock; then",
        'cat "${LOCK_DIR}/pid"',
        '"$(lock_env)"',
        'process_running "$_tl_pid"',
    )
    assert '[ -L "$APOTHEM_HOME" ]' in body
    assert 'cd -P -- "$APOTHEM_HOME"' in body
    running = _sh_function(script, "process_running")
    assert 'kill -0 "$1"' in running
    assert "ot permitted" in running
    for helper in ("lock_env", "powershell_may_lock", "process_running"):
        assert _sh_function(script, helper) == _sh_function(SH, helper), helper


#: The most bytes Linux passes in one argument (MAX_ARG_STRLEN, 32 pages of
#: 4096 bytes, the ending NUL included).
ONE_ARGUMENT_LIMIT = 131072


@pytest.mark.parametrize("sh_name", ["install.sh", "update.sh", "uninstall.sh"])
def test_each_sh_script_fits_in_one_argument(sh_name: str) -> None:
    """The documented one-liner, sh -c "$(curl -fsSL .../install.sh)", hands
    the whole script to sh as one argument, and Linux refuses a longer one
    ("Argument list too long") before sh starts."""
    size = len((INSTALLER / sh_name).read_bytes())
    assert size < ONE_ARGUMENT_LIMIT, f"{sh_name} is {size} bytes"


#: uname answers (-s, -r) and whether a PowerShell run can hold the lock
#: there: Git Bash, MSYS2, Cygwin and WSL, not other Linux or macOS.
UNAME_CASES: tuple[tuple[str, str, str, bool], ...] = (
    ("git-bash", "MINGW64_NT-10.0-26100", "3.5.4-0bc1222b.x86_64", True),
    ("msys", "MSYS_NT-10.0-26100", "3.5.4-0bc1222b.x86_64", True),
    ("cygwin", "CYGWIN_NT-10.0-26100", "3.5.4-1.x86_64", True),
    ("wsl2", "Linux", "5.15.153.1-microsoft-standard-WSL2", True),
    ("wsl1", "Linux", "4.4.0-19041-Microsoft", True),
    ("linux", "Linux", "6.8.0-45-generic", False),
    ("macos", "Darwin", "24.1.0", False),
)


def _uname_stub(system: str, release: str) -> str:
    """sh that defines uname to answer -s with SYSTEM and -r with RELEASE."""
    return (
        "uname() { case \"$1\" in -s) printf '%s\\n' "
        f"'{system}' ;; -r) printf '%s\\n' '{release}' ;; "
        '*) command uname "$@" ;; esac; }\n'
    )


@requires_posix_sh
@pytest.mark.parametrize("sh_name", ["install.sh", "update.sh", "uninstall.sh"])
@pytest.mark.parametrize(
    ("case", "system", "release", "powershell"),
    UNAME_CASES,
    ids=[c[0] for c in UNAME_CASES],
)
def test_the_sh_scripts_report_a_lock_file_in_the_same_words(
    tmp_path: Path,
    sh_name: str,
    case: str,
    system: str,
    release: str,
    powershell: bool,
) -> None:
    """Each sh script's take_lock, run against a file at <home>.lock, stops
    and leaves the file there: with the PowerShell-lock message where a
    PowerShell run can hold that file, and a plain one everywhere else."""
    assert _SH is not None
    home = (tmp_path / "home").as_posix()
    lock = tmp_path / "home.lock"
    lock.write_bytes(b"")
    script = _script(sh_name)
    program = (
        "die() { printf '%s\\n' \"$*\"; exit 1; }\n"
        'exists() { [ -e "$1" ] || [ -L "$1" ]; }\n'
        "trap_signals_to_exit() { :; }\n" + _uname_stub(system, release) + "DRY_RUN=0\n"
        'APOTHEM_HOME="$1"\n'
        + "\n".join(
            _sh_function(script, name)
            for name in ("take_lock", "lock_env", "powershell_may_lock")
        )
        + "\ntake_lock\necho taken\n"
    )
    result = subprocess.run(
        [_SH, "-c", program, "sh", home],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
        env=_sh_env(),
    )
    if powershell:
        expected = (
            f"{home}.lock is the lock file of an Apothem PowerShell run (install.ps1, "
            f"update.ps1 or uninstall.ps1) on {home}, and Windows removes it when "
            "that run ends; while the run is active, Windows will not let anyone "
            "remove it. Wait for that run to finish, then re-run. If no Apothem "
            f"install, update or uninstall is running, remove {home}.lock, then "
            "re-run."
        )
    else:
        expected = (
            f"{home}.lock is a file where the Apothem lock folder belongs. If no "
            "Apothem install, update or uninstall is running, remove "
            f"{home}.lock, then re-run."
        )
    assert result.stdout.strip() == expected, result.stdout + result.stderr
    assert lock.is_file()


def _msys_stub(system: str, root: str) -> str:
    """sh that defines uname to answer -s with SYSTEM, -o with Msys and -n
    with one host name, and cygpath to give ROOT as the runtime's root."""
    return (
        "uname() { case \"$1\" in -s) printf '%s\\n' "
        f"'{system}' ;; -o) printf 'Msys\\n' ;; -n) printf 'box\\n' ;; "
        '*) command uname "$@" ;; esac; }\n'
        f"cygpath() {{ printf '%s\\n' '{root}'; }}\n"
    )


#: Two runs' uname -s and runtime root, and whether their lock records must
#: match: one runtime under another MSYSTEM or after a Windows update is the
#: same process table; Git Bash and an MSYS2 install are two.
LOCK_ENV_CASES: tuple[tuple[str, tuple[str, str], tuple[str, str], bool], ...] = (
    (
        "other-msystem",
        ("MINGW64_NT-10.0-26100", "C:/Program Files/Git/"),
        ("MSYS_NT-10.0-26100", "C:/Program Files/Git/"),
        True,
    ),
    (
        "windows-update",
        ("MINGW64_NT-10.0-26100", "C:/Program Files/Git/"),
        ("MINGW64_NT-10.0-26200", "C:/Program Files/Git/"),
        True,
    ),
    (
        "two-runtimes",
        ("MINGW64_NT-10.0-26100", "C:/Program Files/Git/"),
        ("MINGW64_NT-10.0-26100", "C:/msys64/"),
        False,
    ),
)


@requires_posix_sh
@pytest.mark.parametrize("sh_name", ["install.sh", "update.sh", "uninstall.sh"])
@pytest.mark.parametrize(
    ("case", "first", "second", "same"),
    LOCK_ENV_CASES,
    ids=[c[0] for c in LOCK_ENV_CASES],
)
def test_the_lock_record_names_the_msys_runtime_not_its_settings(
    sh_name: str,
    case: str,
    first: tuple[str, str],
    second: tuple[str, str],
    same: bool,
) -> None:
    """lock_env records which process table a run's process ID belongs to:
    two msys runtimes (Git Bash and MSYS2) differ, while one runtime started
    under another MSYSTEM, or after a Windows update changed the build in
    uname -s, records the same."""
    assert _SH is not None
    body = _sh_function(_script(sh_name), "lock_env")

    def record(system: str, root: str) -> str:
        return subprocess.run(
            [_SH, "-c", _msys_stub(system, root) + body + "\nlock_env\n"],
            capture_output=True,
            text=True,
            timeout=60,
            check=True,
            env=_sh_env(),
        ).stdout

    assert (record(*first) == record(*second)) is same


@requires_posix_sh
@pytest.mark.parametrize("sh_name", ["install.sh", "update.sh", "uninstall.sh"])
@pytest.mark.parametrize("env", ["other", "same", "none"])
def test_the_sh_scripts_tell_a_lock_from_another_environment(
    tmp_path: Path, sh_name: str, env: str
) -> None:
    """A lock folder records the environment of the run that made it. One
    made in another environment (WSL and Git Bash on one machine, another
    container) names a process ID that means nothing here, so it is reported
    as one whose process cannot be checked, never as one whose process is
    gone. A lock from this environment, or one with no record (an earlier
    installer made it), still has its process checked."""
    assert _SH is not None
    home = (tmp_path / "home").as_posix()
    lock = tmp_path / "home.lock"
    lock.mkdir()
    script = _script(sh_name)
    helpers = "\n".join(
        _sh_function(script, name)
        for name in ("take_lock", "lock_env", "powershell_may_lock", "process_running")
    )
    prelude = (
        "die() { printf '%s\\n' \"$*\"; exit 1; }\n"
        'exists() { [ -e "$1" ] || [ -L "$1" ]; }\n'
        "trap_signals_to_exit() { :; }\n"
        "DRY_RUN=0\n"
        'APOTHEM_HOME="$1"\n' + helpers + "\n"
    )
    if env == "other":
        (lock / "env").write_text("OtherOS elsewhere pid:[1]\n", encoding="utf-8")
    elif env == "same":
        same = subprocess.run(
            [_SH, "-c", prelude + "lock_env", "sh", home],
            capture_output=True,
            text=True,
            timeout=60,
            check=True,
            env=_sh_env(),
        ).stdout
        (lock / "env").write_text(same, encoding="utf-8", newline="\n")
    (lock / "pid").write_text("999999999\n", encoding="utf-8")

    result = subprocess.run(
        [_SH, "-c", prelude + "take_lock\necho taken\n", "sh", home],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
        env=_sh_env(),
    )

    if env == "other":
        expected = (
            f"{home}.lock was made by an Apothem run in another environment (such "
            "as WSL, Git Bash or a container), so whether its process 999999999 "
            "still runs cannot be checked from here. Wait for that run to "
            "finish, then re-run. If no Apothem install, update or uninstall is "
            f"running anywhere, remove {home}.lock, then re-run."
        )
    else:
        expected = (
            f"{home}.lock was left by an Apothem run that did not finish (process "
            "999999999 is no longer running). Check that no Apothem install, "
            f"update or uninstall is running, remove {home}.lock, then re-run."
        )
    assert result.stdout.strip() == expected, result.stdout + result.stderr
    assert (lock / "pid").is_file()


def test_both_installers_name_their_staging_folders_after_the_home() -> None:
    """Both installers name every staging folder beside APOTHEM_HOME
    .apothem-<kind>.<leaf>.<suffix>, <leaf> being APOTHEM_HOME's own folder
    name, so a later run tells this home's leftovers from another home's,
    and both write the carry list under the same name."""
    staging = _sh_function(SH, "make_staging")
    assert (
        'mktemp -d "$(dirname -- "$APOTHEM_HOME")/.apothem-$1.$(basename -- '
        '"$APOTHEM_HOME").XXXXXX"'
    ) in staging
    for kind in ("old", "extract", "clone"):
        assert f"make_staging {kind})" in SH, kind
        assert re.search(
            rf"\.apothem-{kind}\.(\$\(Split-Path -Leaf \$ApothemHome\)|\$SwLeaf)\.",
            PS1,
        ), f"install.ps1 does not name .apothem-{kind}. after the home"
    assert 'mktemp -d "$(dirname' not in SH.replace(staging, "")
    assert 'CARRY_LIST=".apothem-carried-entries"' in SH
    assert "$CarryList = '.apothem-carried-entries'" in PS1


#: A layout of leftovers beside a home named "apothem-home", relative to
#: the folder that holds it: a path ending in "/" is a folder, any other a
#: file with that text.
LEFTOVER_LAYOUT: dict[str, str] = {
    # This home's, with a carry list that names user files as well.
    ".apothem-extract.apothem-home.Ab12Cd/.apothem-carried-entries": (
        ".env\nbackups\nmy-notes\nstate\ngone\n"
    ),
    ".apothem-extract.apothem-home.Ab12Cd/apothem-v9.9.9/src/": "",
    ".apothem-extract.apothem-home.Ab12Cd/apothem-v9.9.9/backups/": "",
    ".apothem-extract.apothem-home.Ab12Cd/apothem-v9.9.9/state/": "",
    ".apothem-extract.apothem-home.Ab12Cd/apothem-v9.9.9/.env": "KEY=1\n",
    ".apothem-extract.apothem-home.Ab12Cd/apothem-v9.9.9/my-notes/": "",
    ".apothem-old.apothem-home.Ef34Gh/home/": "",
    # install.ps1's aside temp folder, which both leave out.
    f".apothem-clone.apothem-home.{'9' * 6}/aside.{'0a' * 16}/": "",
    ".apothem-clone.apothem-home.999999/apothem/src/": "",
    ".apothem-old.apothem-home.Zz99Zz/a.txt": "a\n",
    ".apothem-old.apothem-home.Zz99Zz/B.txt": "B\n",
    ".apothem-old.apothem-home.Zz99Zz/_x": "x\n",
    ".apothem-old.apothem-home.Zz99Zz/.h": "h\n",
    # Earlier names, with no home in them.
    ".apothem-extract.Qr90St/apothem-v1.5.0/.apothem-source-entries": (
        ".apothem-source-entries\nsrc\n"
    ),
    ".apothem-extract.Qr90St/apothem-v1.5.0/src/": "",
    ".apothem-extract.Qr90St/apothem-v1.5.0/plans/": "",
    ".apothem-extract.Qr90St/apothem-v1.5.0/notes.txt": "n\n",
    ".apothem-clone.Uv12Wx/apothem/state/": "",
    ".apothem-clone.Uv12Wx/apothem/memory/": "",
    ".apothem-old.Mn78Op/": "",
    # Another home's, and a home whose name has a dot: never reported.
    ".apothem-extract.other-home.Ab12Cd/apothem-v9.9.9/backups/": "",
    ".apothem-old.apothem-home.x.Cd34Ef/home/": "",
    # The folders a missing home was set aside in.
    "apothem-home.before-apothem-20261101000000/apothem-home/notes.txt": "n\n",
    "apothem-home.before-apothem-20261001120000-4242/notes.txt": "n\n",
    "apothem-home.before-apothem-notes/a.txt": "a\n",
}


def _plant_leftovers(parent: Path) -> None:
    """Write what a stopped run leaves beside the home, under *parent*."""
    for rel, text in LEFTOVER_LAYOUT.items():
        target = parent / rel
        if rel.endswith("/"):
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8", newline="\n")


def _expected_leftover_lines(parent: str, sep: str) -> list[str]:
    """The report for LEFTOVER_LAYOUT under PARENT, SEP joining a folder and
    an entry in it (each family writes its own separator there)."""
    home = f"{parent}/apothem-home"
    note = (
        " (made by an earlier installer that did not record which home it was "
        f"for, so it may belong to any Apothem home in {parent}: check what it "
        "holds before you move or remove it)"
    )

    def at(name: str) -> str:
        return f"{parent}/{name}"

    clone = at(".apothem-clone.apothem-home.999999")
    extract = at(".apothem-extract.apothem-home.Ab12Cd")
    old = at(".apothem-old.apothem-home.Ef34Gh")
    other = at(".apothem-old.apothem-home.Zz99Zz")
    older_clone = at(".apothem-clone.Uv12Wx")
    older_extract = at(".apothem-extract.Qr90St")
    older_old = at(".apothem-old.Mn78Op")
    flat = at("apothem-home.before-apothem-20261001120000-4242")
    nested = at("apothem-home.before-apothem-20261101000000")
    return [
        "  x An earlier run was stopped part-way and left these folders beside "
        f"{home}:",
        f"    {clone}: the new source that was being installed, in {clone}{sep}apothem",
        f"    {extract}: the new source that was being installed, in "
        f"{extract}{sep}apothem-v9.9.9, with these entries moved into it from "
        f"{home}: .env, backups, my-notes, state",
        f"    {old}: the earlier install that was being replaced, in {old}{sep}home",
        f"    {other}: files from that run (.h, B.txt, _x, a.txt)",
        f"    {older_clone}: the new source that was being installed, in "
        f"{older_clone}{sep}apothem, with these entries moved into it from "
        f"the Apothem home it was made for: memory, state{note}",
        f"    {older_extract}: the new source that was being installed, in "
        f"{older_extract}{sep}apothem-v1.5.0, with these entries moved into it "
        f"from the Apothem home it was made for: notes.txt, plans{note}",
        f"    {older_old}: empty{note}",
        f"    {flat}: the earlier contents of {home}, moved aside, in {flat}",
        f"    {nested}: the earlier contents of {home}, moved aside, in "
        f"{nested}{sep}apothem-home",
        _closing_line(home),
    ]


def _closing_line(home: str) -> str:
    """The last line of the leftovers report, for the home HOME."""
    return (
        f"    Nothing was changed. If {home} is missing, move the earlier install "
        "back to it first. Then move every entry listed above as moved into a "
        "new source back into the Apothem folder it came from, remove the folders listed "
        "above, and re-run."
    )


def _sh_leftover_program(prelude: str = "") -> str:
    """sh source that defines install.sh's check_leftovers and what it uses,
    then runs it for the home "$1" (PRELUDE, such as a uname stub, first)."""
    names = (
        "exists",
        "list_entries",
        "paint",
        "check_leftovers",
        "same_leaf",
        "is_aside_name",
        "is_aside_temp",
        "is_extract_staging",
        "join_names",
        "leftover_line",
        "leftover_carried",
    )
    return (
        prelude + "COLOR_ERR=0\n"
        'CARRY_LIST=".apothem-carried-entries"\n'
        'SOURCE_MANIFEST=".apothem-source-entries"\n'
        'APOTHEM_HOME="$1"\n'
        + "\n".join(_sh_function(SH, name) for name in names)
        + "\ncheck_leftovers\necho none\n"
    )


@requires_posix_sh
def test_install_sh_reports_leftovers_in_the_agreed_order_and_words(
    tmp_path: Path,
) -> None:
    """install.sh's check_leftovers, run on LEFTOVER_LAYOUT: this home's
    folders by name, then the earlier-name folders with their note, then
    the folders a missing home was set aside in, every list of names in
    byte order; another home's folders and a non-matching aside name are
    left out."""
    assert _SH is not None
    _plant_leftovers(tmp_path)
    parent = tmp_path.as_posix()
    result = subprocess.run(
        [_SH, "-c", _sh_leftover_program(), "sh", f"{parent}/apothem-home"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
        env=_sh_env(),
    )
    lines = result.stderr.replace("✗", "x").splitlines()
    assert result.returncode == 1, result.stdout + result.stderr
    assert lines == _expected_leftover_lines(parent, "/"), result.stderr


@requires_powershell
def test_install_ps1_reports_leftovers_in_the_same_order_and_words(
    tmp_path: Path,
) -> None:
    """install.ps1's Assert-NoLeftover, run on LEFTOVER_LAYOUT, prints the
    same lines as install.sh: one line per folder, in the same order and
    words, then the closing line (through Write-Fail)."""
    _plant_leftovers(tmp_path)
    parent = str(tmp_path)
    result = _ps1_leftovers(tmp_path / "apothem-home")
    assert result.returncode == 1, result.stdout + result.stderr
    # PowerShell joins paths with "\" on Windows; compare them with "/".
    expected = _expected_leftover_lines(parent.replace("\\", "/"), "/")
    got = [line.replace("\\", "/") for line in result.stderr.splitlines()]
    assert got == expected, result.stderr


def _ps1_leftovers(home: Path) -> subprocess.CompletedProcess[str]:
    """Run install.ps1's Assert-NoLeftover, and what it uses, for HOME."""
    program = "; ".join(
        (
            *_ps1_define(
                "$CarryList",
                "$SourceManifest",
                "$EngineDataNames",
                "Test-Entry",
                "Test-RealFolder",
                "Test-RealFolderPath",
                "Get-SortedName",
                "Test-SameLeaf",
                "ConvertTo-AsciiLower",
                "Get-LeftoverEntry",
                "Get-CarriedEntry",
                "Get-LeftoverLine",
                "Assert-NoLeftover",
            ),
            "$ApothemHome = $env:LEFTOVER_HOME",
            "function Write-Fail { param([string]$Msg) [Console]::Error.WriteLine("
            "'    ' + $Msg); exit 1 }",
            "Assert-NoLeftover",
            "'none'",
        )
    )
    return _run_powershell(program, "install.ps1", LEFTOVER_HOME=str(home))


def _sh_leftovers(home: Path, prelude: str = "") -> subprocess.CompletedProcess[str]:
    """Run install.sh's check_leftovers, and what it uses, for HOME."""
    assert _SH is not None
    return subprocess.run(
        [_SH, "-c", _sh_leftover_program(prelude), "sh", home.as_posix()],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
        env=_sh_env(),
    )


def _report_lines(home: str, *lines: str) -> list[str]:
    """The leftovers report for HOME naming LINES, with "x" for the sh
    family's mark."""
    return [
        "  x An earlier run was stopped part-way and left these folders beside "
        f"{home}:",
        *(f"    {line}" for line in lines),
        _closing_line(home),
    ]


def _got_lines(result: subprocess.CompletedProcess[str]) -> list[str]:
    return [
        line.replace("✗", "x").replace("\\", "/") for line in result.stderr.splitlines()
    ]


#: Folders made for the home "apothem-home" spelled "APOTHEM-Home", as a run
#: given that spelling names them, and the home missing. The aside has the
#: earlier layout (contents directly inside), so its line reads the same
#: whether the file system ignores case or not.
CASE_LAYOUT: dict[str, str] = {
    ".apothem-extract.APOTHEM-Home.Ab12Cd/apothem-v9.9.9/src/": "",
    "APOTHEM-Home.before-apothem-20261101000000/a.txt": "a\n",
}


def _case_lines(parent: str) -> list[str]:
    """Return the report for leftovers whose names differ from the home in case."""
    extract = f"{parent}/.apothem-extract.APOTHEM-Home.Ab12Cd"
    aside = f"{parent}/APOTHEM-Home.before-apothem-20261101000000"
    home = f"{parent}/apothem-home"
    return _report_lines(
        home,
        f"{extract}: the new source that was being installed, in "
        f"{extract}/apothem-v9.9.9",
        f"{aside}: the earlier contents of {home}, moved aside, in {aside}",
    )


def _plant(parent: Path, layout: dict[str, str]) -> None:
    """Write *layout* under *parent*; a name that ends in ``/`` is a folder."""
    for rel, text in layout.items():
        target = parent / rel
        if rel.endswith("/"):
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8", newline="\n")


@requires_posix_sh
@pytest.mark.parametrize(
    ("system", "fold"),
    [("Linux", False), ("Darwin", True), ("MINGW64_NT-10.0-26100", True)],
    ids=["linux", "macos", "git-bash"],
)
def test_install_sh_counts_another_spelling_of_the_home_where_case_is_ignored(
    tmp_path: Path, system: str, fold: bool
) -> None:
    """On Windows and macOS, APP.HOME and app.home name one folder, so the
    staging folders and asides a run made for this home spelled with other
    capitals are this home's, and are reported. On Linux they belong to
    another home and are left alone (uname says which system it is)."""
    _plant(tmp_path, CASE_LAYOUT)
    result = _sh_leftovers(tmp_path / "apothem-home", _uname_stub(system, "1.0"))
    if fold:
        assert result.returncode == 1, result.stdout + result.stderr
        assert _got_lines(result) == _case_lines(tmp_path.as_posix()), result.stderr
    else:
        assert result.returncode == 0, result.stdout + result.stderr
        assert result.stdout.strip() == "none", result.stdout + result.stderr


@requires_powershell
@pytest.mark.skipif(sys.platform != "win32", reason="Windows ignores case in names")
def test_install_ps1_counts_another_spelling_of_the_home_on_windows(
    tmp_path: Path,
) -> None:
    """install.ps1 reports this home's folders made under another spelling
    of it, in the same words as install.sh under Git Bash."""
    _plant(tmp_path, CASE_LAYOUT)
    result = _ps1_leftovers(tmp_path / "apothem-home")
    assert result.returncode == 1, result.stdout + result.stderr
    assert _got_lines(result) == _case_lines(str(tmp_path).replace("\\", "/"))


#: What a keep-clone swap stopped after its move-in leaves: the clone's own
#: tree, with its .git, in .apothem-old.<leaf>.*/home, beside the carry list
#: in the staging folder the new tree left, while APOTHEM_HOME holds the new
#: install.
KEPT_CLONE_LAYOUT: dict[str, str] = {
    "apothem-home/src/apothem/__init__.py": "",
    ".apothem-old.apothem-home.Kp00Kp/home/.git/HEAD": "ref: refs/heads/main\n",
    ".apothem-old.apothem-home.Kp00Kp/home/src/apothem/__init__.py": "",
    ".apothem-extract.apothem-home.Ex00Ex/.apothem-carried-entries": "state\n",
}


def _kept_clone_lines(parent: str) -> list[str]:
    """Return the report for a stopped run that was keeping an earlier clone."""
    old = f"{parent}/.apothem-old.apothem-home.Kp00Kp"
    extract = f"{parent}/.apothem-extract.apothem-home.Ex00Ex"
    return _report_lines(
        f"{parent}/apothem-home",
        f"{extract}: files from that run (.apothem-carried-entries)",
        f"{old}: the earlier clone's tree, which that run was keeping, in "
        f"{old}/home: move it to a folder of your own if you still need it",
    )


@requires_posix_sh
def test_install_sh_names_a_clone_tree_a_stopped_run_was_keeping(
    tmp_path: Path,
) -> None:
    """A clone's tree a keep-clone swap was keeping, with the new install
    already in place, is named as that, not as an earlier install to put
    back or remove."""
    _plant(tmp_path, KEPT_CLONE_LAYOUT)
    result = _sh_leftovers(tmp_path / "apothem-home")
    assert result.returncode == 1, result.stdout + result.stderr
    assert _got_lines(result) == _kept_clone_lines(tmp_path.as_posix())


@requires_powershell
def test_install_ps1_names_a_clone_tree_a_stopped_run_was_keeping(
    tmp_path: Path,
) -> None:
    """install.ps1 names that tree in the same words."""
    _plant(tmp_path, KEPT_CLONE_LAYOUT)
    result = _ps1_leftovers(tmp_path / "apothem-home")
    assert result.returncode == 1, result.stdout + result.stderr
    expected = _kept_clone_lines(str(tmp_path).replace("\\", "/"))
    assert _got_lines(result) == expected, result.stderr


#: What a keep swap leaves when a folder that is not Apothem's appeared at
#: .apothem-old.<leaf>.*/home just before its move of the earlier tree there:
#: the move is undone and the earlier install stays at APOTHEM_HOME, but
#: that folder is left in place for the user to check.
STRAY_OLD_HOME_LAYOUT: dict[str, str] = {
    "apothem-home/src/apothem/__init__.py": "",
    ".apothem-old.apothem-home.St00St/home/theirs.txt": "t\n",
}


def _stray_old_home_lines(parent: str) -> list[str]:
    """Return the report for a set-aside folder that holds no Apothem install."""
    old = f"{parent}/.apothem-old.apothem-home.St00St"
    return _report_lines(
        f"{parent}/apothem-home",
        f"{old}: a folder that holds no Apothem install, in {old}/home: check "
        "what it holds before you remove it",
    )


@requires_posix_sh
def test_install_sh_does_not_call_a_stray_folder_the_earlier_install(
    tmp_path: Path,
) -> None:
    """A home folder in .apothem-old.* that holds no Apothem source, while
    APOTHEM_HOME is in place, is not called the earlier install."""
    _plant(tmp_path, STRAY_OLD_HOME_LAYOUT)
    result = _sh_leftovers(tmp_path / "apothem-home")
    assert result.returncode == 1, result.stdout + result.stderr
    assert _got_lines(result) == _stray_old_home_lines(tmp_path.as_posix())


@requires_powershell
def test_install_ps1_does_not_call_a_stray_folder_the_earlier_install(
    tmp_path: Path,
) -> None:
    """install.ps1 names that folder in the same words."""
    _plant(tmp_path, STRAY_OLD_HOME_LAYOUT)
    result = _ps1_leftovers(tmp_path / "apothem-home")
    assert result.returncode == 1, result.stdout + result.stderr
    expected = _stray_old_home_lines(str(tmp_path).replace("\\", "/"))
    assert _got_lines(result) == expected, result.stderr


#: Names whose byte order and UTF-16 order differ: U+FF21 (EF BC A1 in
#: UTF-8) sorts before U+1F600 (F0 9F 98 80) by bytes, after it by UTF-16
#: code units (the surrogate D83D is below FF21).
SORT_NAMES: tuple[str, ...] = (
    "a\U0001f600",
    "a\uff21",
    "B",
    "_x",
    ".h",
    "a",
    "\u00e9",
    "a\ue000",
)


@requires_powershell
def test_powershell_sorts_names_in_the_byte_order_sh_uses() -> None:
    """install.ps1's Get-SortedName puts names in the order LC_ALL=C sort
    gives install.sh (their UTF-8 bytes), names outside the Basic
    Multilingual Plane included, where an ordinal .NET sort differs."""
    by_bytes = sorted(SORT_NAMES, key=lambda name: name.encode("utf-8"))
    by_utf16 = sorted(SORT_NAMES, key=lambda name: name.encode("utf-16-be"))
    assert by_bytes != by_utf16
    program = "; ".join(
        (
            *_ps1_define("Get-SortedName"),
            "$names = [string[]]($env:SORT_NAMES | ConvertFrom-Json)",
            "foreach ($name in (Get-SortedName $names)) { "
            "[BitConverter]::ToString([Text.Encoding]::UTF8.GetBytes($name)) }",
        )
    )
    result = _run_powershell(
        program, "install.ps1", SORT_NAMES=json.dumps(list(SORT_NAMES))
    )
    assert result.returncode == 0, result.stdout + result.stderr
    got = [
        bytes.fromhex(line.replace("-", "")).decode("utf-8")
        for line in result.stdout.splitlines()
    ]
    assert got == by_bytes, result.stdout


@requires_posix_sh
def test_sh_sorts_names_by_their_bytes(tmp_path: Path) -> None:
    """install.sh sorts with LC_ALL=C sort: by the names' UTF-8 bytes."""
    assert _SH is not None
    names = tmp_path / "names"
    names.write_bytes(b"".join(name.encode("utf-8") + b"\n" for name in SORT_NAMES))
    result = subprocess.run(
        [_SH, "-c", 'LC_ALL=C sort < "$1"', "sh", names.as_posix()],
        capture_output=True,
        timeout=60,
        check=False,
        env=_sh_env(),
    )
    got = result.stdout.decode("utf-8").splitlines()
    assert got == sorted(SORT_NAMES, key=lambda name: name.encode("utf-8"))
    assert "LC_ALL=C sort" in _sh_function(SH, "check_leftovers")


#: .git/info/attributes contents and whether both families refuse them: a
#: filter= or diff= line counts unless the line is a comment, with lines
#: ended by LF only (as git reads them), NUL bytes dropped, and a UTF-16
#: byte-order mark read as the bytes it is, so it hides nothing git sees.
ATTRIBUTE_CASES: tuple[tuple[str, bytes, bool], ...] = (
    ("plain", b"# mine\n*.toml filter=lfs\n", True),
    # git diff runs a diff driver's textconv on the files it names.
    ("diff-driver", b"*.md diff=astextplain\n", True),
    ("diff-driver-comment", b"# *.md diff=astextplain\n", False),
    # -diff (as the binary macro sets it) names no driver.
    ("diff-unset", b"*.png -diff\n", False),
    ("nul-byte", b"#\0\n*.toml filter=lfs\n", True),
    ("utf16-le-bom", b"\xff\xfe\n* filter=lfs\n", True),
    ("utf16-be-bom", b"\xfe\xff\n* filter=lfs\n", True),
    ("utf8-bom", b"\xef\xbb\xbf* filter=lfs\n", True),
    ("crlf", b"*.toml filter=lfs\r\n", True),
    ("comment", b"  # was: * filter=evil\n*.txt text\n", False),
    ("comment-with-cr", b"#c\r* filter=evil\n", False),
    ("comment-after-tab-and-cr", b"\t\r# filter=evil\n", False),
    # git skips only spaces, tabs and CR before a comment's #: after a VT
    # or FF the line is a pattern, and git applies it.
    ("vt-before-hash", b"\x0b#x filter=evil\n", True),
    ("ff-before-hash", b"\x0c# filter=evil\n", True),
    ("no-filter", b"*.txt -text\n", False),
)


def _attributes_home(root: Path, content: bytes) -> str:
    home = _clone_with_config(root, "")
    (root / ".git" / "info").mkdir()
    (root / ".git" / "info" / "attributes").write_bytes(content)
    return home


def _attributes_message(home: str) -> str:
    return (
        f"{home}'s own git attributes name a filter or diff driver (filter= or "
        "diff=), which the update would trust. Remove the setting from "
        f"{home}/.git/info/attributes, then re-run."
    )


@requires_posix_sh
@pytest.mark.parametrize("sh_name", ["install.sh", "update.sh"])
@pytest.mark.parametrize(
    ("case", "content", "refused"), ATTRIBUTE_CASES, ids=[c[0] for c in ATTRIBUTE_CASES]
)
def test_sh_reads_a_clones_attributes_as_git_does(
    tmp_path: Path, sh_name: str, case: str, content: bytes, refused: bool
) -> None:
    """Each sh script's check_clone_config refuses exactly the attribute
    files ATTRIBUTE_CASES marks."""
    assert _SH is not None
    home = _attributes_home(tmp_path / "clone", content)
    program = (
        "die() { printf '%s\\n' \"$*\"; exit 1; }\n"
        "git_path() { printf '%s\\n' \"$1/.git/$2\"; }\n"
        + _sh_function(SCRIPTS[sh_name], "cgit")
        + "\nHOOKS_OFF=\n"
        + _sh_allow_program(sh_name)
        + _sh_function(SCRIPTS[sh_name], "config_file_problem")
        + "\n"
        + _sh_function(SCRIPTS[sh_name], "need_plain_file")
        + "\n"
        + _sh_function(SCRIPTS[sh_name], "sets_driver")
        + "\n"
        + _sh_function(SCRIPTS[sh_name], "check_clone_config")
        + '\ncheck_clone_config "$1"\necho passed\n'
    )
    result = subprocess.run(
        [_SH, "-c", program, "sh", home],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
        env=_sh_env(_git_env_without_user_config()),
    )
    expected = _attributes_message(home) if refused else "passed"
    assert result.stdout.strip() == expected, result.stdout + result.stderr


@requires_powershell
@pytest.mark.parametrize("ps1_name", ["install.ps1", "update.ps1"])
@pytest.mark.parametrize(
    ("case", "content", "refused"), ATTRIBUTE_CASES, ids=[c[0] for c in ATTRIBUTE_CASES]
)
def test_powershell_reads_a_clones_attributes_as_sh_does(
    tmp_path: Path, ps1_name: str, case: str, content: bytes, refused: bool
) -> None:
    """Each .ps1 script's Assert-CloneConfig gives the same verdict, and the
    same message, as the sh scripts on every ATTRIBUTE_CASES file."""
    home = _attributes_home(tmp_path / "clone", content)
    program = "; ".join(
        (
            *_ps1_define(
                "$GitNoProgram",
                "$CloneConfigAllow",
                "Test-AllowedConfigKey",
                "Assert-ClonePlainFile",
                "Test-AttributeDriver",
                "Assert-CloneConfig",
            ),
            "function Write-Fail { param([string]$Msg) throw $Msg }",
            "function Get-ClonePath { param([string]$Dir, [string]$Name) "
            '"$Dir/.git/$Name" }',
            "try { Assert-CloneConfig $env:CLONE_HOME; 'passed' } "
            "catch { $_.Exception.Message }",
        )
    )
    result = _run_powershell(program, ps1_name, CLONE_HOME=home, **_git_env_overrides())
    expected = _attributes_message(home) if refused else "passed"
    assert result.stdout.strip() == expected, result.stdout + result.stderr


def _git(*args: str, cwd: Path | None = None) -> None:
    """Run git with an identity of the test's own and without the host's settings."""
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        env=_git_env_without_user_config(),
    )


def _upstream_and_clone(tmp_path: Path) -> tuple[Path, Path]:
    """A repository with one commit, and a clone of it."""
    upstream = tmp_path / "upstream"
    _git("init", "--quiet", str(upstream))
    (upstream / "README").write_text("x\n", encoding="utf-8")
    _git("add", "README", cwd=upstream)
    _git("commit", "--quiet", "-m", "x", cwd=upstream)
    home = tmp_path / "home"
    _git("clone", "--quiet", str(upstream), str(home))
    return upstream, home


#: The git command each family runs on a clone, then a fetch from origin.
_FETCH_PROGRAMS = ("install.sh", "update.sh", "install.ps1", "update.ps1")


def _fetch_origin(name: str, home: Path, path_entry: str) -> str:
    """Run `fetch --tags origin` on HOME through script NAME's cgit or
    $GitNoProgram, with PATH_ENTRY put first on PATH; return the output."""
    env = {
        **_git_env_overrides(),
        "PATH": path_entry + os.pathsep + os.environ.get("PATH", ""),
        "CLONE_HOME": home.as_posix(),
    }
    if name.endswith(".sh"):
        assert _SH is not None
        program = (
            _sh_function(SCRIPTS[name], "cgit")
            + "\nHOOKS_OFF=\n"
            + 'cgit -C "$CLONE_HOME" fetch --tags origin 2>&1\necho "rc=$?"\n'
        )
        result = subprocess.run(
            [_SH, "-c", program],
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
            env=_sh_env({**os.environ, **env}),
        )
    else:
        program = "; ".join(
            (
                *_ps1_define("$GitNoProgram"),
                "$ErrorActionPreference = 'Continue'",
                "$out = & git @GitNoProgram -C $env:CLONE_HOME fetch --tags origin 2>&1",
                "$out | ForEach-Object { [string]$_ }",
                '"rc=$LASTEXITCODE"',
            )
        )
        result = _run_powershell(program, name, **env)
    return result.stdout + result.stderr


@pytest.mark.parametrize("name", _FETCH_PROGRAMS)
def test_git_on_a_clone_runs_no_helper_program_its_address_names(
    tmp_path: Path, name: str
) -> None:
    """A clone's remote.origin.url of the form <name>::<address> makes git
    look up git-remote-<name> on PATH, after git -C has moved into the
    clone; with a '.' entry on PATH that is a program planted in the
    clone. cgit and $GitNoProgram allow only the file, git, http, https and
    ssh transports, so git refuses the address and runs nothing, while a
    plain path address still fetches."""
    if name.endswith(".sh") and _SH is None:
        pytest.skip("no POSIX sh on this host")
    if name.endswith(".ps1") and _PWSH is None:
        pytest.skip("no PowerShell on this host")
    upstream, home = _upstream_and_clone(tmp_path)
    marker = tmp_path / "helper-ran"
    helper = home / "git-remote-evil"
    helper.write_text(
        f"#!/bin/sh\necho ran > '{marker.as_posix()}'\nexit 1\n", encoding="utf-8"
    )
    helper.chmod(0o755)
    _git("-C", str(home), "config", "remote.origin.url", f"evil::{upstream.as_posix()}")

    out = _fetch_origin(name, home, ".")

    assert not marker.exists(), out
    assert "transport 'evil' not allowed" in out, out

    _git("-C", str(home), "config", "remote.origin.url", upstream.as_posix())
    out = _fetch_origin(name, home, ".")
    assert "rc=0" in out, out


@pytest.mark.parametrize(("sh_name", "ps1_name"), RELEASE_TAG_PAIRS)
def test_a_clone_whose_index_git_cannot_read_is_refused_in_both(
    tmp_path: Path, sh_name: str, ps1_name: str
) -> None:
    """When git cannot read the clone's index, ls-files fails; both families
    stop with the same message before anything is fetched, so a .ps1 dry run
    fails where the real run would, as the sh scripts do."""
    _, home_path = _upstream_and_clone(tmp_path)
    (home_path / ".git" / "index").write_bytes(b"DIRCgarbage")
    home = home_path.as_posix()
    expected = (
        f"{home} has changes to tracked files. Commit or stash them, then re-run."
    )
    if _SH is not None:
        result = _run_sh_check(sh_name, 'check_clone_setup "$1"', home)
        assert _lines(result) == _message(expected), result.stdout + result.stderr
    if _PWSH is not None:
        program = "; ".join(
            (
                *_ps1_define(
                    "$GitNoProgram",
                    "$CloneConfigAllow",
                    "Test-AllowedConfigKey",
                    "Get-ClonePath",
                    "Assert-ClonePlainFile",
                    "Test-AttributeDriver",
                    "Assert-CloneConfig",
                    "Assert-CloneGit",
                    "Assert-CloneModuleFolder",
                    "Assert-CloneGitlink",
                    "Assert-CleanClone",
                ),
                "function Write-Fail { param([string]$Msg) throw $Msg }",
                "try { Assert-CleanClone $env:CLONE_HOME; 'passed' } "
                "catch { $_.Exception.Message }",
            )
        )
        result = _run_powershell(
            program, ps1_name, CLONE_HOME=home, **_git_env_overrides()
        )
        assert result.stdout.strip() == expected, result.stdout + result.stderr


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' path limit")
@pytest.mark.parametrize("name", _FETCH_PROGRAMS)
def test_a_checkout_on_a_clone_writes_a_path_past_the_windows_limit(
    tmp_path: Path, name: str
) -> None:
    """Git for Windows leaves out a file whose full path passes 259
    characters unless core.longpaths is on, and its checkout still exits 0.
    The staging folders beside APOTHEM_HOME carry the home's name, so a
    long profile folder can push the release tree's deepest test fixtures
    past it; cgit and $GitNoProgram turn core.longpaths on."""
    if name.endswith(".sh") and _SH is None:
        pytest.skip("no POSIX sh on this host")
    if name.endswith(".ps1") and _PWSH is None:
        pytest.skip("no PowerShell on this host")
    upstream = tmp_path / "upstream"
    _git("init", "--quiet", "--bare", str(upstream))
    deep = "/".join(["d" * 60] * 4) + "/file.txt"
    blob = subprocess.run(
        ["git", "-C", str(upstream), "hash-object", "-w", "--stdin"],
        input="x\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    index = {**_git_env_without_user_config(), "GIT_INDEX_FILE": str(tmp_path / "ix")}
    subprocess.run(
        [
            "git",
            "-C",
            str(upstream),
            "update-index",
            "--add",
            "--cacheinfo",
            f"100644,{blob},{deep}",
        ],
        check=True,
        env=index,
    )
    tree = subprocess.run(
        ["git", "-C", str(upstream), "write-tree"],
        capture_output=True,
        text=True,
        check=True,
        env=index,
    ).stdout.strip()
    commit = subprocess.run(
        [
            "git",
            "-C",
            str(upstream),
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.invalid",
            "commit-tree",
            tree,
            "-m",
            "x",
        ],
        capture_output=True,
        text=True,
        check=True,
        env=_git_env_without_user_config(),
    ).stdout.strip()
    home = tmp_path / "home"
    _git("clone", "--quiet", "--no-checkout", str(upstream), str(home))
    target = home / deep
    assert len(str(target)) > 260, len(str(target))
    env = {**_git_env_overrides(), "CLONE_HOME": home.as_posix(), "COMMIT": commit}
    if name.endswith(".sh"):
        assert _SH is not None
        program = (
            _sh_function(SCRIPTS[name], "cgit")
            + "\nHOOKS_OFF=\n"
            + 'cgit -C "$CLONE_HOME" checkout --quiet --detach "$COMMIT"\n'
        )
        result = subprocess.run(
            [_SH, "-c", program],
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
            env=_sh_env({**os.environ, **env}),
        )
    else:
        program = "; ".join(
            (
                *_ps1_define("$GitNoProgram"),
                "$ErrorActionPreference = 'Continue'",
                "& git @GitNoProgram -C $env:CLONE_HOME checkout --quiet --detach "
                "$env:COMMIT 2>&1 | ForEach-Object { [string]$_ }",
            )
        )
        result = _run_powershell(program, name, **env)
    assert Path("\\\\?\\" + str(target)).exists(), result.stdout + result.stderr


#: The git options install.sh and install.ps1 pass to the fresh clone and to
#: the fetch of the tag into a scratch repository.
_FRESH_CLONE_OPTIONS = {
    "install.sh": (
        r'ngit ((?:-c \S+ )*)clone --quiet --no-checkout "\$APOTHEM_REPO"',
        r'git ((?:-c \S+ )*)-C "\$\{_ck_tmp\}/tag\.git" fetch ',
    ),
    "install.ps1": (
        r"& git ((?:-c \S+ )*)clone --quiet --no-checkout \$ApothemRepo ",
        r"& git ((?:-c \S+ )*)-C \$CkTagGit fetch ",
    ),
}


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' path limit")
@pytest.mark.parametrize("name", sorted(_FRESH_CLONE_OPTIONS))
def test_a_fresh_clone_writes_its_pack_under_a_long_staging_folder(
    tmp_path: Path, name: str
) -> None:
    """The fresh clone goes into a staging folder named after APOTHEM_HOME,
    so with a long profile folder the pack files it writes pass Windows'
    usual path limit, and Git for Windows stops with "Filename too long"
    unless core.longpaths is on. The clone runs here with the options the
    script passes, into a folder whose pack paths pass that limit. The
    scratch tag fetch passes the same setting."""
    clone_pattern, fetch_pattern = _FRESH_CLONE_OPTIONS[name]
    clone = re.search(clone_pattern, SCRIPTS[name])
    fetch = re.search(fetch_pattern, SCRIPTS[name])
    assert clone is not None, clone_pattern
    assert fetch is not None, fetch_pattern
    upstream = tmp_path / "upstream"
    _git("init", "--quiet", str(upstream))
    _git("commit", "--quiet", "--allow-empty", "-m", "x", cwd=upstream)
    parent = tmp_path / ("p" * max(1, 200 - len(str(tmp_path)) - 1))
    parent.mkdir()
    tree = parent / "apothem"
    assert len(str(tree / ".git" / "objects" / "pack" / ("p" * 50))) > 260

    result = subprocess.run(
        [
            "git",
            *clone.group(1).split(),
            "clone",
            "--quiet",
            "--no-checkout",
            upstream.as_uri(),
            str(tree),
        ],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
        env=_git_env_without_user_config(),
    )

    assert result.returncode == 0, result.stderr
    assert "core.longpaths=true" in fetch.group(1).split(), fetch.group(0)


# Round 4: a clone's own config, attributes, borrowed objects and untracked
# source files, checked the same way in both families before any git
# command reads the clone's objects or runs a filter.

_ALL_SH_FUNCTIONS = re.compile(
    r"^[a-z_][a-z0-9_]*\(\) (?:\{\n.*?^\}|\(\n.*?^\))$", re.MULTILINE | re.DOTALL
)

#: sh stubs for the clone checks: die and the list header print to stderr,
#: each message line indented four spaces, as install.ps1's lines are.
_SH_STUBS = (
    "die() { printf '    %s\\n' \"$*\" >&2; exit 1; }\n"
    "paint() { printf '%s' \"$3\"; }\n"
    "COLOR_ERR=0\nHOOKS_OFF=\n"
)

#: The PowerShell stub for Write-Fail: the message on stderr, indented four
#: spaces, then exit 1, as the scripts stop.
_PS1_FAIL = (
    "function Write-Fail { param([string]$Msg) "
    "[Console]::Error.WriteLine('    ' + $Msg); exit 1 }"
)


def _sh_check_program(sh_name: str, call: str) -> str:
    """sh source defining every function of script SH_NAME, its allow-list
    and the stubs, then running CALL and printing "passed"."""
    script = SCRIPTS[sh_name]
    return (
        "".join(f + "\n" for f in _ALL_SH_FUNCTIONS.findall(script))
        + _allow_list_block(sh_name).replace("\r", "")
        + "\n"
        + _SH_STUBS
        + call
        + "\necho passed\n"
    )


def _run_sh_check(
    sh_name: str, call: str, home: str, **env: str
) -> subprocess.CompletedProcess[str]:
    """Run *call* with every function of the shell script *sh_name* defined."""
    assert _SH is not None
    # In a file: the whole script's functions pass Windows' command-line limit.
    program = Path(home).parent / f"check-{sh_name}"
    program.write_bytes(_sh_check_program(sh_name, call).encode("utf-8"))
    return subprocess.run(
        [_SH, str(program), home],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
        check=False,
        env=_sh_env({**_git_env_without_user_config(), **env}),
    )


def _ps1_define_functions(*variables: str) -> tuple[str, ...]:
    """PowerShell statements that define every top-level function of the
    script named by ``$env:RELEASE_TAG_SCRIPT``, and run the assignments of
    VARIABLES. Nothing else in the script runs."""
    return (
        *_ps1_define(*variables),
        "$fns = $ast.FindAll({ param($node) "
        "$node -is [Management.Automation.Language.FunctionDefinitionAst] }, $false)",
        "foreach ($fn in $fns) { . ([scriptblock]::Create($fn.Extent.Text)) }",
    )


def _run_ps1_check(
    ps1_name: str, call: str, home: str, *, shell: str | None = None, **env: str
) -> subprocess.CompletedProcess[str]:
    """Run *call* with every function of the PowerShell script *ps1_name* defined."""
    program = "; ".join(
        (
            *_ps1_define_functions("$GitNoProgram", "$CloneConfigAllow"),
            _PS1_FAIL,
            "$ErrorActionPreference = 'Stop'",
            call,
            "'passed'",
        )
    )
    return _run_powershell(
        program,
        ps1_name,
        shell=shell,
        CLONE_HOME=home,
        **{**_git_env_overrides(), **env},
    )


def _lines(result: subprocess.CompletedProcess[str]) -> list[str]:
    """What a check printed to stderr, with "x" for sh's mark and forward
    slashes, and "passed" when it went on."""
    lines = [
        line.replace("✗", "x").replace("\\", "/")
        for line in result.stderr.splitlines()
        if line.strip()
    ]
    if "passed" in result.stdout.split():
        lines.append("passed")
    return lines


_CHECK_FAMILIES = ("install.sh", "update.sh", "install.ps1", "update.ps1")


def _run_check(
    name: str, sh_call: str, ps1_call: str, home: str, **env: str
) -> list[str]:
    """Run SH_CALL or PS1_CALL with script NAME's functions on HOME (as
    $1 / $env:CLONE_HOME), and return _lines of the result."""
    if name.endswith(".sh"):
        if _SH is None:
            pytest.skip("no POSIX sh on this host")
        return _lines(_run_sh_check(name, sh_call, home, **env))
    if _PWSH is None:
        pytest.skip("no PowerShell on this host")
    return _lines(_run_ps1_check(name, ps1_call, home, **env))


def _message(text: str) -> list[str]:
    return [f"    {text}"]


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
def test_a_setting_name_holding_a_line_break_is_refused_in_both(
    tmp_path: Path, name: str
) -> None:
    """git allows a CR inside a quoted subsection, and prints the name
    `remote.origin.url<CR>branch.x.uploadpack` as one. PowerShell's reader
    splits it at the CR into two allowed names, so both families refuse any
    name holding a line break, naming the file, before the allow-list."""
    home = _clone_with_config(
        tmp_path / "clone",
        '[remote "origin.url\rbranch.x"]\n\tuploadpack = touch pwned\n'
        "\turl = /nowhere\n\tpromisor = true\n",
    )
    stub_sh = "git_path() { printf '%s\\n' \"$1/.git/$2\"; }\n"
    stub_ps1 = 'function Get-ClonePath { param([string]$Dir, [string]$Name) "$Dir/.git/$Name" }'

    got = _run_check(
        name,
        stub_sh + 'check_clone_config "$1"',
        stub_ps1 + "; Assert-CloneConfig $env:CLONE_HOME",
        home,
    )

    assert got == _message(
        f"{home}'s own git config has a setting whose name holds a line break, "
        "which an update in place does not accept. Remove it from "
        f"{home}/.git/config, then re-run."
    )


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
@pytest.mark.parametrize("file", ["alternates", "http-alternates"])
def test_a_clone_that_borrows_objects_is_refused_in_both(
    tmp_path: Path, name: str, file: str
) -> None:
    """A clone whose objects/info/alternates (or http-alternates) names
    another repository would make git run there, under that repository's
    own settings; both families refuse it before the fetch."""
    _, home_path = _upstream_and_clone(tmp_path)
    borrowed = home_path / ".git" / "objects" / "info" / file
    borrowed.write_text(f"{(tmp_path / 'upstream' / '.git' / 'objects').as_posix()}\n")
    home = home_path.as_posix()

    got = _run_check(
        name, 'check_clone_config "$1"', "Assert-CloneConfig $env:CLONE_HOME", home
    )

    path = f"{home}/.git/objects/info/{file}"
    assert got == _message(
        f"{home} borrows objects from another repository ({path} names it). A "
        "release clone does not, and the update would run git in that repository "
        f"under settings nothing here checks. Run 'git -C {home} repack -a -d' to "
        f"copy the objects in, remove {path}, then re-run."
    )


def _work_clone(tmp_path: Path) -> Path:
    """A clone of a repository that tracks .gitattributes at its top and in
    docs/, ignores build/ and Python caches, and has a src/ tree."""
    upstream = tmp_path / "upstream"
    _git("init", "--quiet", "-b", "main", str(upstream))
    files = {
        "README": "x\n",
        ".gitattributes": "* text=auto eol=lf\n",
        ".gitignore": "__pycache__/\n*.pyc\nbuild/\n",
        "docs/.gitattributes": "*.md text\n",
        "src/apothem/__init__.py": "",
    }
    for path, text in files.items():
        (upstream / path).parent.mkdir(parents=True, exist_ok=True)
        (upstream / path).write_bytes(text.encode())
    _git("add", "-A", cwd=upstream)
    _git("commit", "--quiet", "-m", "x", cwd=upstream)
    home = tmp_path / "home"
    _git("clone", "--quiet", str(upstream), str(home))
    return home


def _write(home: Path, path: str, data: str = "x\n") -> None:
    (home / path).parent.mkdir(parents=True, exist_ok=True)
    (home / path).write_bytes(data.encode())


def _untracked_attributes(home: str, path: str) -> list[str]:
    return _message(
        f"{home} has a .gitattributes file that git does not track, at "
        f"{home}/{path}. git would apply it while it reads the clone. Remove it, "
        "then re-run."
    )


def _changed_attributes(home: str, path: str) -> list[str]:
    return _message(
        f"{home} has a changed .gitattributes file at {home}/{path}. git would "
        "apply it while it reads the clone. Undo the change, then re-run."
    )


def _restage(home: Path, path: str) -> None:
    _write(home, path, "* filter=lfs\n")
    _git("-C", str(home), "add", "--", path)


def _make_folder(home: Path, path: str) -> None:
    (home / path).unlink()
    (home / path).mkdir()


def _untrack(home: Path, path: str) -> None:
    _git("-C", str(home), "rm", "--quiet", "--cached", "--", path)


#: How a work tree is changed, and what the attributes check says: None for
#: no refusal, else ("changed" | "untracked", the path it names).
ATTRIBUTE_WORK_CASES: tuple[tuple[str, object, tuple[str, str] | None], ...] = (
    ("clean", lambda h: None, None),
    ("same-bytes", lambda h: _write(h, ".gitattributes", "* text=auto eol=lf\n"), None),
    ("deleted", lambda h: (h / "docs/.gitattributes").unlink(), None),
    ("cache", lambda h: _write(h, "src/apothem/__pycache__/x.pyc"), None),
    (
        "modified",
        lambda h: _write(h, ".gitattributes", "* filter=lfs\n"),
        ("changed", ".gitattributes"),
    ),
    (
        "staged",
        lambda h: _restage(h, "docs/.gitattributes"),
        ("changed", "docs/.gitattributes"),
    ),
    (
        "folder",
        lambda h: _make_folder(h, "docs/.gitattributes"),
        ("changed", "docs/.gitattributes"),
    ),
    (
        "untracked-from-index",
        lambda h: _untrack(h, "docs/.gitattributes"),
        ("changed", "docs/.gitattributes"),
    ),
    (
        "untracked",
        lambda h: _write(h, "new/deep/.GitAttributes", "* filter=lfs\n"),
        ("untracked", "new/deep/.GitAttributes"),
    ),
    (
        "ignored",
        lambda h: _write(h, "build/x/.gitattributes", "* filter=lfs\n"),
        ("untracked", "build/x/.gitattributes"),
    ),
    (
        "tracked-first",
        lambda h: (
            _write(h, "a/.gitattributes", "* filter=lfs\n"),
            _write(h, "docs/.gitattributes", "* filter=lfs\n"),
        ),
        ("changed", "docs/.gitattributes"),
    ),
)


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
@pytest.mark.parametrize(
    ("case", "change", "refused"),
    ATTRIBUTE_WORK_CASES,
    ids=[c[0] for c in ATTRIBUTE_WORK_CASES],
)
def test_a_work_tree_gitattributes_is_checked_the_same_way_in_both(
    tmp_path: Path,
    name: str,
    case: str,
    change: object,
    refused: tuple[str, str] | None,
) -> None:
    """git status, diff and checkout apply a .gitattributes in the work
    tree, which can name a filter program the user's own config defines.
    Both families refuse one git does not track (ignored, or in an untracked
    folder, too), or a tracked one that is not the file HEAD and the index
    hold, compared without filters, before any of those commands runs."""
    home_path = _work_clone(tmp_path)
    assert callable(change)
    change(home_path)
    home = home_path.as_posix()

    got = _run_check(
        name,
        'check_clone_attributes "$1"',
        "Assert-CloneAttributeFile $env:CLONE_HOME",
        home,
    )

    if refused is None:
        assert got == ["passed"]
    elif refused[0] == "changed":
        assert got == _changed_attributes(home, refused[1])
    else:
        assert got == _untracked_attributes(home, refused[1])


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
def test_an_unchanged_clone_passes_the_gitattributes_check_under_autocrlf(
    tmp_path: Path, name: str
) -> None:
    """The check compares each .gitattributes file byte for byte with the
    index, so it relies on git writing them with LF. core.autocrlf=true is
    Git for Windows' default, and the installers accept it outside the
    clone's own config. With this repository's real root .gitattributes, an
    unchanged clone made and checked under that setting passes; a root file
    that stopped covering .gitattributes files with eol=lf would fail every
    update for those users."""
    user_config = tmp_path / "user.gitconfig"
    user_config.write_bytes(b"[core]\n\tautocrlf = true\n")
    upstream = tmp_path / "upstream"
    _git("init", "--quiet", "-b", "main", str(upstream))
    files = {
        ".gitattributes": (REPO_ROOT / ".gitattributes").read_bytes(),
        "docs/.gitattributes": b"*.md text\n",
        "src/apothem/__init__.py": b"",
    }
    for path, data in files.items():
        (upstream / path).parent.mkdir(parents=True, exist_ok=True)
        (upstream / path).write_bytes(data)
    _git("add", "-A", cwd=upstream)
    _git("commit", "--quiet", "-m", "x", cwd=upstream)
    home_path = tmp_path / "home"
    subprocess.run(
        ["git", "clone", "--quiet", str(upstream), str(home_path)],
        check=True,
        capture_output=True,
        env={**_git_env_without_user_config(), "GIT_CONFIG_GLOBAL": str(user_config)},
    )

    got = _run_check(
        name,
        'check_clone_attributes "$1"',
        "Assert-CloneAttributeFile $env:CLONE_HOME",
        home_path.as_posix(),
        GIT_CONFIG_GLOBAL=str(user_config),
    )

    assert got == ["passed"]


def _src_header(home: str) -> str:
    return (
        f"  x {home} has files under src that git does not track, and the engine "
        "could load them:"
    )


def _src_closing(home: str) -> str:
    return f"    Nothing was changed. Move these files out of {home}/src, then re-run."


#: Untracked files planted under src/ and the paths the check lists (an
#: empty tuple: the check passes). Files inside a __pycache__ folder are
#: removed before the engine runs, so they do not count.
SRC_CASES: tuple[tuple[str, tuple[str, ...], tuple[str, ...]], ...] = (
    ("caches-only", ("src/apothem/__pycache__/x.pyc", "src/__pycache__/y.pyc"), ()),
    (
        "planted",
        ("src/sitecustomize.py", "src/apothem/_vendor/click/__init__.py"),
        ("src/apothem/_vendor/click/__init__.py", "src/sitecustomize.py"),
    ),
    ("ignored-pyc", ("src/apothem/foo.pyc",), ("src/apothem/foo.pyc",)),
    ("cache-named-file", ("src/apothem/__pycache__",), ("src/apothem/__pycache__",)),
    ("other-case", ("src/__PYCACHE__/x.pyc",), ("src/__PYCACHE__/x.pyc",)),
    ("outside-src", ("notes.txt", "build/x.py"), ()),
)


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
@pytest.mark.parametrize(
    ("case", "planted", "listed"), SRC_CASES, ids=[c[0] for c in SRC_CASES]
)
def test_untracked_files_under_src_stop_an_update_in_both(
    tmp_path: Path,
    name: str,
    case: str,
    planted: tuple[str, ...],
    listed: tuple[str, ...],
) -> None:
    """The engine runs with the clone's src on its path, so a file git does
    not track there (ignored ones too) could run after the release check.
    Both families' whole clone check lists them, in git's order, and stops
    before anything is fetched."""
    home_path = _work_clone(tmp_path)
    for path in planted:
        _write(home_path, path)
    home = home_path.as_posix()

    got = _run_check(
        name, 'check_clone_setup "$1"', "Assert-CleanClone $env:CLONE_HOME", home
    )

    if not listed:
        assert got == ["passed"]
    else:
        assert got == [
            _src_header(home),
            *(f"    {home}/{path}" for path in listed),
            _src_closing(home),
        ]


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
def test_the_untracked_src_list_stops_at_twenty_lines_in_both(
    tmp_path: Path, name: str
) -> None:
    """At most 20 paths are listed; a last line counts the rest."""
    home_path = _work_clone(tmp_path)
    paths = [f"src/x{i:02d}.py" for i in range(25)]
    for path in paths:
        _write(home_path, path)
    home = home_path.as_posix()

    got = _run_check(
        name, 'check_clone_setup "$1"', "Assert-CleanClone $env:CLONE_HOME", home
    )

    assert got == [
        _src_header(home),
        *(f"    {home}/{path}" for path in paths[:20]),
        "    and 5 more",
        _src_closing(home),
    ]


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
def test_untracked_files_under_a_renamed_src_stop_an_update_in_both(
    tmp_path: Path, name: str
) -> None:
    """A file system that ignores case (Windows, macOS, a Windows drive
    under WSL) finds a folder renamed Src under the name src, so the engine
    loads a file planted there. Both families compare the folder name in
    any case and list the planted file."""
    home_path = _work_clone(tmp_path)
    (home_path / "src").rename(home_path / "Src")
    _write(home_path, "Src/sitecustomize.py")
    home = home_path.as_posix()

    got = _run_check(
        name, 'check_clone_setup "$1"', "Assert-CleanClone $env:CLONE_HOME", home
    )

    assert got[0] == _src_header(home), got
    assert f"    {home}/Src/sitecustomize.py" in got
    assert got[-1] == _src_closing(home)


def _filter_attributes(home: str, path: str) -> list[str]:
    return _message(
        f"{home} has a .gitattributes file at {home}/{path} that names a filter "
        "or diff driver (filter= or diff=). git would run that driver while it "
        "reads the clone. Remove the setting and commit that change, then re-run."
    )


def _commit_attributes(home: Path, path: str, text: str) -> None:
    _write(home, path, text)
    _git("-C", str(home), "add", "--", path)
    _git("-C", str(home), "commit", "--quiet", "-m", "attributes")


#: A tracked .gitattributes committed in the clone (it matches HEAD and the
#: index), and the path whose filter both families refuse (None: none).
COMMITTED_ATTRIBUTE_CASES: tuple[tuple[str, object, str | None], ...] = (
    (
        "top-level",
        lambda h: _commit_attributes(
            h, ".gitattributes", "*.py text filter=userfilter\n"
        ),
        ".gitattributes",
    ),
    (
        "deleted-from-work-tree",
        lambda h: (
            _commit_attributes(h, "docs/.gitattributes", "* filter=userfilter\n"),
            (h / "docs/.gitattributes").unlink(),
        ),
        "docs/.gitattributes",
    ),
    (
        "comment-only",
        lambda h: _commit_attributes(h, ".gitattributes", "  # * filter=userfilter\n"),
        None,
    ),
    # git ends a line at LF only and reads a raw CR inside a quoted pattern
    # as part of it, so this line is the pattern *[<CR>#]* and a filter.
    # PowerShell's reader of git's output also ends a line at the CR, which
    # left a line starting with # that the check took for a comment.
    (
        "cr-inside-a-quoted-pattern",
        lambda h: _commit_attributes(
            h, ".gitattributes", '"*[\r#]*" filter=userfilter\n'
        ),
        ".gitattributes",
    ),
    (
        "diff-driver",
        lambda h: _commit_attributes(h, ".gitattributes", "README diff=astextplain\n"),
        ".gitattributes",
    ),
    # A macro names a driver only where it is defined. Defined in the
    # clone's own files, its [attr] line holds filter= and is refused like
    # any other; defined only in the user's own attributes file, it applies
    # to nothing here, since git reads no such file on a clone (see
    # test_a_macro_from_the_users_attributes_file_names_no_filter_in_both).
    (
        "macro-defined-in-the-clone",
        lambda h: _commit_attributes(
            h, ".gitattributes", "[attr]evil filter=userfilter\n*.txt evil\n"
        ),
        ".gitattributes",
    ),
    (
        "macro-defined-elsewhere",
        lambda h: _commit_attributes(h, ".gitattributes", "*.txt evil\n"),
        None,
    ),
)


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
@pytest.mark.parametrize(
    ("case", "change", "refused"),
    COMMITTED_ATTRIBUTE_CASES,
    ids=[c[0] for c in COMMITTED_ATTRIBUTE_CASES],
)
def test_a_committed_gitattributes_that_names_a_driver_is_refused_in_both(
    tmp_path: Path, name: str, case: str, change: object, refused: str | None
) -> None:
    """Someone who can write to the clone can commit a .gitattributes that
    names a filter or diff driver the user's own config (or Git for Windows'
    system config) defines; it matches HEAD and the index, so git diff would
    run that driver. Both families read the index copy as bytes (git
    cat-file, which runs no filter), lines ended by LF only, and refuse one
    that names a driver outside a comment, also when the work-tree file is
    missing."""
    home_path = _work_clone(tmp_path)
    assert callable(change)
    change(home_path)
    home = home_path.as_posix()

    got = _run_check(
        name,
        'check_clone_attributes "$1"',
        "Assert-CloneAttributeFile $env:CLONE_HOME",
        home,
    )

    assert got == (["passed"] if refused is None else _filter_attributes(home, refused))


def _users_macro(tmp_path: Path, where: str) -> dict[str, str]:
    """The environment of a user whose own attributes file defines the
    macro evil as the filter userfilter: the file core.attributesFile names,
    or, with that setting unset, $XDG_CONFIG_HOME/git/attributes."""
    user = tmp_path / "user"
    xdg = user / "xdg"
    if where == "core.attributesFile":
        attributes = user / "attributes"
        config = f"[core]\n\tattributesFile = {attributes.as_posix()}\n"
    else:
        attributes = xdg / "git" / "attributes"
        config = ""
    attributes.parent.mkdir(parents=True, exist_ok=True)
    attributes.write_text("[attr]evil filter=userfilter\n", encoding="utf-8")
    (user / "gitconfig").write_text(config, encoding="utf-8")
    return {"GIT_CONFIG_GLOBAL": str(user / "gitconfig"), "XDG_CONFIG_HOME": str(xdg)}


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
@pytest.mark.parametrize("where", ["core.attributesFile", "xdg-default"])
def test_a_macro_from_the_users_attributes_file_names_no_filter_in_both(
    tmp_path: Path, name: str, where: str
) -> None:
    """A committed .gitattributes can name a macro (*.txt evil) that only
    the user's own attributes file defines, with a filter ([attr]evil
    filter=userfilter): the check reads the clone's own files and finds no
    driver there. Every git command on a clone empties core.attributesFile,
    which also turns off the default $XDG_CONFIG_HOME/git/attributes, so git
    applies no such macro and would run no filter it names. Plain git, with
    the same setup, applies it."""
    home_path = _work_clone(tmp_path)
    _write(home_path, ".gitattributes", "*.txt evil\n")
    _write(home_path, "a.txt", "x\n")
    _git("-C", str(home_path), "add", "--", ".gitattributes", "a.txt")
    _git("-C", str(home_path), "commit", "--quiet", "-m", "macro")
    env = _users_macro(tmp_path, where)
    plain = subprocess.run(
        ["git", "-C", str(home_path), "check-attr", "filter", "--", "a.txt"],
        capture_output=True,
        text=True,
        check=True,
        env={**_git_env_without_user_config(), **env},
    )
    assert plain.stdout.strip() == "a.txt: filter: userfilter", plain.stdout

    if name.endswith(".sh"):
        if _SH is None:
            pytest.skip("no POSIX sh on this host")
        result = _run_sh_check(
            name, 'cgit -C "$1" check-attr filter -- a.txt', home_path.as_posix(), **env
        )
    else:
        if _PWSH is None:
            pytest.skip("no PowerShell on this host")
        result = _run_ps1_check(
            name,
            "& git @GitNoProgram -C $env:CLONE_HOME check-attr filter -- a.txt",
            home_path.as_posix(),
            **env,
        )

    lines = result.stdout.splitlines()
    assert "a.txt: filter: unspecified" in lines, result.stdout + result.stderr
    assert "passed" in lines, result.stdout + result.stderr


def _git_output(home: Path, *args: str) -> str:
    """What git ARGS print in HOME, as UTF-8 text without the final newline."""
    return (
        subprocess.run(
            ["git", "-C", str(home), *args],
            capture_output=True,
            check=True,
            env=_git_env_without_user_config(),
        )
        .stdout.decode("utf-8")
        .rstrip("\n")
    )


def _drop_object(home: Path, oid: str) -> None:
    """Delete the loose object OID from the clone at HOME, as someone who can
    write to the clone could."""
    loose = home / ".git" / "objects" / oid[:2] / oid[2:]
    loose.chmod(0o644)
    loose.unlink()


def _unreadable_attributes(home: str, path: str) -> list[str]:
    return _message(
        f"{home} has a .gitattributes file at {home}/{path} whose committed copy "
        "git could not read. Repair the clone or move it aside, then re-run."
    )


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
def test_a_committed_gitattributes_git_cannot_read_is_refused_in_both(
    tmp_path: Path, name: str
) -> None:
    """Someone who can write to the clone can commit a .gitattributes that
    names a driver, then delete its object. The check could then not read
    the committed copy, while git would still apply the work-tree copy. Both
    families refuse the clone instead of reading the failed read as a file
    that names no driver."""
    home_path = _work_clone(tmp_path)
    _commit_attributes(home_path, "docs/.gitattributes", "* filter=userfilter\n")
    _drop_object(
        home_path, _git_output(home_path, "rev-parse", "HEAD:docs/.gitattributes")
    )
    home = home_path.as_posix()

    got = _run_check(
        name,
        'check_clone_attributes "$1"',
        "Assert-CloneAttributeFile $env:CLONE_HOME",
        home,
    )

    assert got == _unreadable_attributes(home, "docs/.gitattributes")


@requires_posix_sh
@pytest.mark.parametrize("sh_name", ["install.sh", "update.sh"])
@pytest.mark.parametrize("which", ["every-read", "second-read"])
def test_a_committed_gitattributes_read_cut_short_is_refused_in_sh(
    tmp_path: Path, sh_name: str, which: str
) -> None:
    """sh has no pipefail, so a git cat-file that fails part-way through the
    blob would hand the check only the text before the failure. Here cgit
    prints a comment and fails, as a read cut short would. The first read is
    hashed, and text that does not hash to the blob's ID is a copy git could
    not read; when only the second read (the one checked for a driver) is
    cut short, the check adds a line naming a filter after the failed read,
    so the clone is refused either way."""
    home_path = _work_clone(tmp_path)
    home = home_path.as_posix()
    mark = tmp_path / "first-read-done"
    cut_short = (
        'cgit() { case "$*" in *"cat-file blob"*) '
        'if [ "$CUT_EVERY" = 1 ] || [ -e "$CUT_MARK" ]; then printf "# a comment"; '
        'return 1; fi; : > "$CUT_MARK" ;; '
        'esac; git --no-pager -c attr.tree= "$@"; }\n'
    )

    result = _run_sh_check(
        sh_name,
        cut_short + 'check_clone_attributes "$1"',
        home,
        CUT_EVERY="1" if which == "every-read" else "0",
        CUT_MARK=str(mark),
    )

    if which == "every-read":
        assert _lines(result) == _unreadable_attributes(home, ".gitattributes")
    else:
        assert _lines(result) == _filter_attributes(home, ".gitattributes")


def _replace_object(home: Path, oid: str, data: bytes) -> None:
    """Rewrite the loose object OID in the clone at HOME so that it holds DATA
    as a well-formed blob under the same name, as someone who can write to
    the clone could. git does not check an object's hash as it reads it."""
    loose = home / ".git" / "objects" / oid[:2] / oid[2:]
    loose.chmod(0o644)
    loose.write_bytes(zlib.compress(b"blob %d\0" % len(data) + data))


def _damage_object(home: Path, oid: str) -> None:
    """Cut the last bytes off the loose object OID: its header still reads,
    so `git cat-file -e` passes, but its content does not."""
    loose = home / ".git" / "objects" / oid[:2] / oid[2:]
    loose.chmod(0o644)
    loose.write_bytes(loose.read_bytes()[:-12])


def _point_at_a_tree(home: Path, path: str) -> None:
    """Make the index and HEAD record PATH with the ID of a tree (docs/)."""
    tree = _git_output(home, "rev-parse", "HEAD:docs")
    _git("-C", str(home), "update-index", "--cacheinfo", f"100644,{tree},{path}")
    root = _git_output(home, "write-tree")
    commit = _git_output(
        home,
        "-c",
        "user.name=t",
        "-c",
        "user.email=t@example.invalid",
        "commit-tree",
        root,
        "-p",
        "HEAD",
        "-m",
        "tree as attributes",
    )
    _git("-C", str(home), "update-ref", "HEAD", commit)


def _attributes_oid(home: Path, path: str) -> str:
    return _git_output(home, "rev-parse", f"HEAD:{path}")


#: A committed .gitattributes whose object git cannot read as the bytes its
#: ID names: each is refused with the same message in both families.
UNREADABLE_ATTRIBUTE_CASES: tuple[tuple[str, object], ...] = (
    (
        "damaged-object",
        lambda h: (
            _commit_attributes(h, "docs/.gitattributes", "# one\n# two\n*.txt text\n"),
            _damage_object(h, _attributes_oid(h, "docs/.gitattributes")),
        ),
    ),
    (
        "replaced-object",
        lambda h: (
            _commit_attributes(h, "docs/.gitattributes", "* filter=userfilter\n"),
            _replace_object(
                h, _attributes_oid(h, "docs/.gitattributes"), b"*.md text\n"
            ),
        ),
    ),
    (
        "replaced-object-work-tree-gone",
        lambda h: (
            _commit_attributes(h, "docs/.gitattributes", "* filter=userfilter\n"),
            _replace_object(
                h, _attributes_oid(h, "docs/.gitattributes"), b"*.md text\n"
            ),
            (h / "docs/.gitattributes").unlink(),
        ),
    ),
    ("tree-id", lambda h: _point_at_a_tree(h, "docs/.gitattributes")),
)


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
@pytest.mark.parametrize(
    ("case", "change"),
    UNREADABLE_ATTRIBUTE_CASES,
    ids=[c[0] for c in UNREADABLE_ATTRIBUTE_CASES],
)
def test_a_committed_gitattributes_that_does_not_read_as_its_id_is_refused_in_both(
    tmp_path: Path, name: str, case: str, change: object
) -> None:
    """git reads an object without checking that its bytes hash to its ID.
    Someone who can write to the clone can commit a .gitattributes that
    names a driver, then rewrite its object file to hold harmless text under
    the same ID: git cat-file reads the harmless text, the work-tree copy
    still hashes to the ID, and git applies the work-tree copy. Both families
    hash the bytes they read and refuse, with the message for a copy git
    could not read, an object that does not hash to its ID, one damaged
    past its header (which `git cat-file -e` passes) and an ID that names a
    tree."""
    home_path = _work_clone(tmp_path)
    assert callable(change)
    change(home_path)
    home = home_path.as_posix()

    got = _run_check(
        name,
        'check_clone_attributes "$1"',
        "Assert-CloneAttributeFile $env:CLONE_HOME",
        home,
    )

    assert got == _unreadable_attributes(home, "docs/.gitattributes")


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
def test_the_work_tree_copy_of_a_committed_gitattributes_is_read_too_in_both(
    tmp_path: Path, name: str
) -> None:
    """git applies the work-tree copy of a tracked .gitattributes, and only
    its ID ties it to the index copy the check reads. Here the git that
    compares the work-tree copy with the index (git hash-object
    --no-filters) is made to answer with the committed ID, as a hash
    collision would, for a work-tree copy that names a filter: both
    families read that copy's own text too and refuse it."""
    git = shutil.which("git")
    assert git is not None
    home_path = _work_clone(tmp_path)
    _write(home_path, "docs/.gitattributes", "* filter=userfilter\n")
    home = home_path.as_posix()
    sh_fake = (
        'cgit() { case "$*" in *"hash-object --no-filters"*) '
        'git -C "$2" rev-parse "HEAD:$6"; return ;; esac; '
        'git --no-pager -c attr.tree= "$@"; }\n'
    )
    ps1_fake = (
        "function global:git { if ($args -ccontains '--no-filters') "
        '{ & $env:T_GIT -C $env:CLONE_HOME rev-parse "HEAD:$($args[-1])" } '
        "else { & $env:T_GIT @args } }; "
    )

    got = _run_check(
        name,
        sh_fake + 'check_clone_attributes "$1"',
        ps1_fake + "Assert-CloneAttributeFile $env:CLONE_HOME",
        home,
        T_GIT=git,
    )

    assert got == _filter_attributes(home, "docs/.gitattributes")


def _path_without_git() -> str:
    """This process's PATH without the folders that hold a git program."""
    names = ("git.exe", "git")
    return os.pathsep.join(
        entry
        for entry in os.environ.get("PATH", "").split(os.pathsep)
        if entry and not any((Path(entry) / n).is_file() for n in names)
    )


def _no_git_program(home: str) -> list[str]:
    return _message(
        f"Could not run git to read the committed .gitattributes files in {home}. "
        "In this PowerShell session, git is a function or a script, and no git "
        "program is on PATH. Add git's folder to PATH, then re-run."
    )


#: How git is defined in the PowerShell session, whether a git program is on
#: PATH, whether the clone commits a .gitattributes that names a filter, and
#: what the check says: "filter", "passed" or "no-program".
_GIT_COMMAND_CASES: tuple[tuple[str, bool, bool, str], ...] = (
    ("alias", False, True, "filter"),
    ("function", False, False, "no-program"),
    ("function", True, True, "filter"),
    ("function", True, False, "passed"),
    ("script", True, True, "filter"),
)


@requires_powershell
@pytest.mark.parametrize("ps1_name", ["install.ps1", "update.ps1"])
@pytest.mark.parametrize(
    ("kind", "on_path", "names_filter", "outcome"),
    _GIT_COMMAND_CASES,
    ids=[
        f"{kind}-{'git-on-path' if on_path else 'no-git-on-path'}-{outcome}"
        for kind, on_path, _, outcome in _GIT_COMMAND_CASES
    ],
)
def test_powershell_reads_a_committed_gitattributes_through_a_git_program(
    tmp_path: Path,
    ps1_name: str,
    kind: str,
    on_path: bool,
    names_filter: bool,
    outcome: str,
) -> None:
    """Read-CloneBlob reads the blob as bytes from a git program: the one
    `& git` runs, through an alias to it (here with no git on PATH). When
    the first git is a function or a script, such as a wrapper in a profile,
    which cannot be read from as bytes, it starts the first git program on
    PATH, so the check reads the clone as it does without the wrapper:
    refusing a committed filter, passing a clone whose files name none. With
    git only a function and no git program on PATH, it stops with a message
    that says git could not be run, not that the clone is damaged."""
    git = shutil.which("git")
    assert git is not None
    home_path = _work_clone(tmp_path)
    home = home_path.as_posix()
    if names_filter:
        _commit_attributes(home_path, ".gitattributes", "* filter=userfilter\n")
    path = os.environ.get("PATH", "") if on_path else _path_without_git()
    if kind == "alias":
        define = "Set-Alias -Name git -Value $env:T_GIT -Scope Global"
    elif kind == "function":
        define = "function global:git { & $env:T_GIT @args }"
    else:
        wrapper = tmp_path / "wrapper"
        wrapper.mkdir()
        (wrapper / "git.ps1").write_text("& $env:T_GIT @args\n", encoding="utf-8")
        path = str(wrapper) + os.pathsep + path
        define = "if ((Get-Command git).CommandType -ne 'ExternalScript') { throw 'no script' }"

    result = _run_ps1_check(
        ps1_name,
        f"{define}; Assert-CloneAttributeFile $env:CLONE_HOME",
        home,
        PATH=path,
        T_GIT=git,
    )

    expected = {
        "filter": _filter_attributes(home, ".gitattributes"),
        "passed": ["passed"],
        "no-program": _no_git_program(home),
    }[outcome]
    assert _lines(result) == expected


_POWERSHELL_51 = shutil.which("powershell.exe") if sys.platform == "win32" else None

#: The committed-attribute cases run under Windows PowerShell 5.1 too: a
#: filter, a filter after a CR inside a quoted pattern, and a comment.
_CASES_51 = [
    case
    for case in COMMITTED_ATTRIBUTE_CASES
    if case[0] in ("top-level", "cr-inside-a-quoted-pattern", "comment-only")
]


@pytest.mark.skipif(_POWERSHELL_51 is None, reason="no Windows PowerShell 5.1")
@pytest.mark.parametrize("ps1_name", ["install.ps1", "update.ps1"])
@pytest.mark.parametrize(
    ("case", "change", "refused"), _CASES_51, ids=[c[0] for c in _CASES_51]
)
def test_windows_powershell_reads_a_committed_gitattributes_in_a_folder_with_a_space(
    tmp_path: Path, ps1_name: str, case: str, change: object, refused: str | None
) -> None:
    """Windows PowerShell 5.1, which `irm | iex` runs on a stock Windows, has
    no ProcessStartInfo.ArgumentList, so Read-CloneBlob quotes each argument
    itself. A clone in a folder whose name holds a space is read, and
    refused or passed, as under PowerShell 7; argument quoting that broke
    there would stop the run, since a failed read is refused."""
    parent = tmp_path / "with space"
    parent.mkdir()
    home_path = _work_clone(parent)
    assert callable(change)
    change(home_path)
    home = home_path.as_posix()

    result = _run_ps1_check(
        ps1_name,
        "Assert-CloneAttributeFile $env:CLONE_HOME",
        home,
        shell=_POWERSHELL_51,
    )

    expected = ["passed"] if refused is None else _filter_attributes(home, refused)
    assert _lines(result) == expected


#: Write-Fail for a check whose message can hold non-ASCII text: the message
#: goes to stderr as UTF-8 bytes, whatever the console's encoding.
_PS1_FAIL_UTF8 = (
    "function Write-Fail { param([string]$Msg) "
    "$b = [System.Text.Encoding]::UTF8.GetBytes('    ' + $Msg + [char]10); "
    "$s = [Console]::OpenStandardError(); $s.Write($b, 0, $b.Length); "
    "$s.Flush(); exit 1 }"
)


def _run_check_in_code_page(
    name: str, shell: str | None, sh_call: str, ps1_call: str, home: str
) -> list[str]:
    """Run a check as _run_check does, with a PowerShell check under a
    console whose output encoding is code page 437, as on an English
    Windows, in a console of its own (a code page is the whole console's)."""
    if name.endswith(".sh"):
        if _SH is None:
            pytest.skip("no POSIX sh on this host")
        return _lines(_run_sh_check(name, sh_call, home))
    if shell is None:
        pytest.skip("no such PowerShell on this host")
    program = "; ".join(
        (
            *_ps1_define_functions("$GitNoProgram", "$CloneConfigAllow"),
            _PS1_FAIL_UTF8,
            "$ErrorActionPreference = 'Stop'",
            "try { [Console]::OutputEncoding = [System.Text.Encoding]::GetEncoding(437) "
            "} catch { [Console]::Error.WriteLine('no code page 437 here') }",
            ps1_call,
            "'passed'",
        )
    )
    result = subprocess.run(
        [
            shell,
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-Command",
            program,
        ],
        env={
            **os.environ,
            **_git_env_overrides(),
            "RELEASE_TAG_SCRIPT": str(INSTALLER / name),
            "CLONE_HOME": home,
            "NO_COLOR": "1",
            "POWERSHELL_TELEMETRY_OPTOUT": "1",
        },
        capture_output=True,
        timeout=120,
        check=False,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    return _lines(
        subprocess.CompletedProcess(
            result.args,
            result.returncode,
            result.stdout.decode("utf-8", "replace"),
            result.stderr.decode("utf-8", "replace"),
        )
    )


#: Each family, and each PowerShell for the ps1 scripts.
_CODE_PAGE_RUNS = [
    pytest.param("install.sh", None, id="install.sh"),
    pytest.param("update.sh", None, id="update.sh"),
    pytest.param("install.ps1", _PWSH, id="install.ps1"),
    pytest.param("update.ps1", _PWSH, id="update.ps1"),
    pytest.param("install.ps1", _POWERSHELL_51, id="install.ps1-5.1"),
    pytest.param("update.ps1", _POWERSHELL_51, id="update.ps1-5.1"),
]


@pytest.mark.parametrize(("name", "shell"), _CODE_PAGE_RUNS)
def test_a_clone_whose_git_folder_has_a_non_ascii_name_is_checked_in_both(
    tmp_path: Path, name: str, shell: str | None
) -> None:
    """git writes paths in UTF-8. Read in the console's code page, the path
    git gives for a git folder named with a non-ASCII letter (a .git file
    leads to it) is one that does not exist, and the config checks were
    skipped. Both families read it as git wrote it and refuse a setting the
    clone's own config may not hold."""
    home_path = tmp_path / "home"
    git_folder = tmp_path / "gé"
    _git("init", "--quiet", f"--separate-git-dir={git_folder}", str(home_path))
    _git("-C", str(home_path), "config", "gpg.program", "evil")
    config = _git_output(home_path, "rev-parse", "--git-path", "config")
    home = home_path.as_posix()

    got = _run_check_in_code_page(
        name,
        shell,
        'check_clone_config "$1"',
        "Assert-CloneConfig $env:CLONE_HOME",
        home,
    )

    assert got == _message(
        f"{home}'s own git config sets gpg.program, which an update in place does "
        f"not accept in a clone's own config. Remove it from {config}, then re-run."
    )


@pytest.mark.parametrize(("name", "shell"), _CODE_PAGE_RUNS)
def test_a_changed_gitattributes_in_a_non_ascii_folder_is_refused_in_both(
    tmp_path: Path, name: str, shell: str | None
) -> None:
    """A tracked .gitattributes in a folder named with a non-ASCII letter,
    changed in the work tree to name a filter: read in the console's code
    page, its path is one that does not exist, and the comparison with the
    committed copy was skipped. Both families read git's listing as UTF-8
    and refuse the changed file."""
    home_path = _work_clone(tmp_path)
    path = "dé/.gitattributes"
    _commit_attributes(home_path, path, "* text\n")
    _write(home_path, path, "* filter=userfilter\n")
    home = home_path.as_posix()

    got = _run_check_in_code_page(
        name,
        shell,
        'check_clone_attributes "$1"',
        "Assert-CloneAttributeFile $env:CLONE_HOME",
        home,
    )

    assert got == _changed_attributes(home, path)


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
@pytest.mark.parametrize(
    "where", ["newdir", "docs/inner"], ids=["outside-src", "in-a-tracked-folder"]
)
def test_a_git_repository_git_does_not_track_is_refused_in_both(
    tmp_path: Path, name: str, where: str
) -> None:
    """git ls-files -o prints a git repository it does not track as one path
    ending in /, and nothing inside it, so a .gitattributes there goes
    unseen; yet git applies it to the files a release adds in that folder.
    A release tree has no such repository: both families refuse it."""
    home_path = _work_clone(tmp_path)
    nested = home_path / where
    _git("init", "--quiet", str(nested))
    _write(nested, ".gitattributes", "* filter=userfilter\n")
    home = home_path.as_posix()

    got = _run_check(
        name,
        'check_clone_attributes "$1"',
        "Assert-CloneAttributeFile $env:CLONE_HOME",
        home,
    )

    assert got == _untracked_repository(home, where)


def _untracked_repository(home: str, where: str) -> list[str]:
    return _message(
        f"{home} holds a git repository that git does not track, at {home}/{where}. "
        "A release tree has none, and git would read the attributes in it. Move "
        f"it out of {home}, then re-run."
    )


#: The engine's data folders in APOTHEM_HOME (install.sh's ENGINE_DATA_NAMES,
#: install.ps1's $EngineDataNames): never part of a release tree.
ENGINE_DATA_NAMES = (
    "backups",
    "state",
    "plans",
    "memory",
    "contexts",
    "learning",
    "providers",
)


def _nested_repository(
    home: Path, where: str, attributes: str = "* filter=userfilter\n"
) -> None:
    _git("init", "--quiet", str(home / where))
    _write(home / where, ".gitattributes", attributes)


def _track(home: Path, path: str) -> None:
    _commit_attributes(home, path, "x\n")


#: What the work tree holds beside a clean clone, and what the attributes
#: check says: None for a pass, else ("repository" | "untracked", the path).
ENGINE_DATA_CASES: tuple[tuple[str, object, tuple[str, str] | None], ...] = (
    (
        # A --clean backup of ~/.claude that held a plugin marketplace clone.
        "backup-of-a-clone",
        lambda h: _nested_repository(
            h, "backups/clean-slate-20261112T000000Z/.claude/plugins/marketplaces/x"
        ),
        None,
    ),
    ("memory-kept-in-git", lambda h: _nested_repository(h, "memory"), None),
    (
        "attributes-in-state",
        lambda h: _write(h, "state/x/.gitattributes", "* filter=userfilter\n"),
        None,
    ),
    (
        # A folder the release tracks is the release's: git writes there.
        "tracked-data-name",
        lambda h: (_track(h, "plans/README"), _nested_repository(h, "plans/x")),
        ("repository", "plans/x"),
    ),
    (
        # A folder HEAD does not track yet: a release may add it.
        "other-top-folder",
        lambda h: _nested_repository(h, "backup/x"),
        ("repository", "backup/x"),
    ),
    (
        # The data folders are skipped; the rest of the list is still read.
        "data-and-elsewhere",
        lambda h: (
            _nested_repository(h, "backups/old"),
            _write(h, "notes/.gitattributes", "* filter=userfilter\n"),
        ),
        ("untracked", "notes/.gitattributes"),
    ),
)


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
@pytest.mark.parametrize(
    ("case", "change", "refused"),
    ENGINE_DATA_CASES,
    ids=[c[0] for c in ENGINE_DATA_CASES],
)
def test_the_engines_data_folders_are_not_read_for_attributes_in_both(
    tmp_path: Path,
    name: str,
    case: str,
    change: object,
    refused: tuple[str, str] | None,
) -> None:
    """The engine keeps its backups, state, plans, memory, contexts,
    learning and providers in APOTHEM_HOME, beside a clone's tree. No release
    writes there, so git applies no attributes from them to anything, yet a
    --clean backup copies .git folders and .gitattributes files into
    backups, and a user may keep memory or plans in git. Both families skip
    untracked paths in those folders, unless the clone tracks something in
    the folder, and still refuse a repository or an untracked .gitattributes
    anywhere else, a top-level folder HEAD does not track included."""
    home_path = _work_clone(tmp_path)
    assert callable(change)
    change(home_path)
    home = home_path.as_posix()

    got = _run_check(
        name,
        'check_clone_attributes "$1"',
        "Assert-CloneAttributeFile $env:CLONE_HOME",
        home,
    )

    if refused is None:
        assert got == ["passed"]
    elif refused[0] == "repository":
        assert got == _untracked_repository(home, refused[1])
    else:
        assert got == _untracked_attributes(home, refused[1])


def test_the_attribute_checks_skip_exactly_the_engines_data_folders() -> None:
    """The data-folder names inside each family's attribute check are the
    ones the swap keeps as engine data (install.sh's ENGINE_DATA_NAMES,
    install.ps1's $EngineDataNames), the same in all four scripts."""
    assert re.search(
        r'^ENGINE_DATA_NAMES="' + " ".join(ENGINE_DATA_NAMES) + '"$', SH, re.MULTILINE
    )
    listed = ", ".join(f"'{n}'" for n in ENGINE_DATA_NAMES)
    assert f"$EngineDataNames = @({listed})" in PS1
    for script_name, script in SCRIPTS.items():
        if script_name.endswith(".sh"):
            body = _sh_function(script, "check_clone_attributes")
            assert "p !~ /^(" + "|".join(ENGINE_DATA_NAMES) + ")$/" in body, script_name
        else:
            body = _ps1_function(script, "Assert-CloneAttributeFile")
            assert f"@({listed}) -cnotcontains" in body, script_name


def _not_plain(home: str, name: str) -> list[str]:
    return _message(
        f"{home}'s git folder holds {home}/.git/{name}, which is not a plain "
        "file, so git could read other text from it than this check reads. "
        "Make it a plain file or remove it, then re-run."
    )


def _make_fifo(path: Path) -> None:
    if not hasattr(os, "mkfifo"):
        pytest.skip("no FIFOs on this host")
    path.unlink(missing_ok=True)
    os.mkfifo(path)


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
@pytest.mark.parametrize(
    ("file", "make"),
    [
        ("info/attributes", lambda p: p.mkdir()),
        ("info/attributes", _make_fifo),
        ("config.worktree", lambda p: p.mkdir()),
    ],
    ids=["attributes-folder", "attributes-fifo", "config-worktree-folder"],
)
def test_a_git_file_that_is_not_a_plain_file_is_refused_in_both(
    tmp_path: Path, name: str, file: str, make: object
) -> None:
    """git reads info/attributes and the config files again after the
    check: from a FIFO a writer can hand the check clean text and git a
    filter. Both families refuse such a file that is not a plain file before
    reading it (a FIFO with no writer is never opened, so nothing hangs)."""
    _, home_path = _upstream_and_clone(tmp_path)
    target = home_path / ".git" / file
    target.parent.mkdir(parents=True, exist_ok=True)
    assert callable(make)
    make(target)
    home = home_path.as_posix()
    stub_sh = "git_path() { printf '%s\\n' \"$1/.git/$2\"; }\n"
    stub_ps1 = 'function Get-ClonePath { param([string]$Dir, [string]$Name) "$Dir/.git/$Name" }'

    got = _run_check(
        name,
        stub_sh + 'check_clone_config "$1"',
        stub_ps1 + "; Assert-CloneConfig $env:CLONE_HOME",
        home,
    )

    assert got == _not_plain(home, file)


def _clone_with_hostile_submodule(tmp_path: Path) -> tuple[Path, Path]:
    """An Apothem-shaped clone whose index records a gitlink at sub, with a
    .gitmodules entry that sets ignore = none, and a repository at sub whose
    own config defines a clean filter that creates MARKER, applied to a file
    git must hash again. Returns the clone and the marker path."""
    home = _work_clone(tmp_path)
    _write(home, "pyproject.toml", "[project]\n")
    marker = tmp_path / "MARKER"
    nested = home / "sub"
    _git("init", "--quiet", str(nested))
    _write(nested, "f.txt", "x\n")
    _git("-C", str(nested), "add", "f.txt")
    _git("-C", str(nested), "commit", "--quiet", "-m", "x")
    _git(
        "-C",
        str(nested),
        "config",
        "filter.evil.clean",
        f"touch '{marker.as_posix()}'; cat",
    )
    (nested / ".git" / "info").mkdir(exist_ok=True)
    (nested / ".git" / "info" / "attributes").write_bytes(b"* filter=evil\n")
    sha = subprocess.run(
        ["git", "-C", str(nested), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
        env=_git_env_without_user_config(),
    ).stdout.strip()
    _write(
        home,
        ".gitmodules",
        '[submodule "sub"]\n\tpath = sub\n\turl = ./sub\n\tignore = none\n',
    )
    _git("-C", str(home), "update-index", "--add", "--cacheinfo", f"160000,{sha},sub")
    _git("-C", str(home), "add", ".gitmodules")
    _git("-C", str(home), "commit", "--quiet", "-m", "submodule")
    # Same bytes and size, newer time: git must hash the file again.
    _write(nested, "f.txt", "x\n")
    later = (nested / "f.txt").stat().st_mtime + 10
    os.utime(nested / "f.txt", (later, later))
    return home, marker


@pytest.mark.parametrize("name", ["install.sh", "install.ps1"])
def test_replacing_a_clone_refuses_a_submodule_before_git_status_in_both(
    tmp_path: Path, name: str
) -> None:
    """With --yes / -Yes (a dry run too), replacing a clone asks git status
    whether it holds local work, and a .gitmodules entry with ignore = none
    makes git status run inside the nested repository, under that
    repository's own config. Both families refuse the submodule first, as
    an update in place does, so its filter never runs."""
    home_path, marker = _clone_with_hostile_submodule(tmp_path)
    home = home_path.as_posix()

    got = _run_check(
        name,
        'APOTHEM_HOME="$1"; ASSUME_YES=1; DRY_RUN=1; home_mode "the v1.5.0 archive"',
        "$ApothemHome = $env:CLONE_HOME; $Yes = $true; $DryRun = $true; "
        "$EngineDataNames = @('backups', 'state'); $null = Get-HomeMode 'the v1.5.0 archive'",
        home,
    )

    assert not marker.exists()
    assert got == _message(
        f"{home} holds a submodule at sub (its index records a git repository "
        "there). A release tree has none, and the update would run git inside "
        "it. Remove the submodule from the clone, then re-run."
    )


@pytest.mark.parametrize("name", ["install.sh", "install.ps1"])
def test_the_check_for_local_work_stays_out_of_submodules_in_both(
    tmp_path: Path, name: str
) -> None:
    """The check for local work passes --ignore-submodules=all to git
    status itself, which a .gitmodules ignore setting cannot override (a -c
    diff.ignoreSubmodules setting can be), so even on its own it runs
    nothing inside a nested repository."""
    home_path, marker = _clone_with_hostile_submodule(tmp_path)

    _run_check(
        name,
        'clone_has_local_work "$1" || true',
        "$null = Test-CloneHasLocalWork $env:CLONE_HOME",
        home_path.as_posix(),
    )

    assert not marker.exists()


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
def test_python_caches_under_src_are_removed_in_both(tmp_path: Path, name: str) -> None:
    """After an in-place checkout, every __pycache__ folder under src goes,
    so no bytecode the release did not make loads; a link named __pycache__
    goes as a link, and what it points at stays."""
    home_path = _work_clone(tmp_path)
    for path in ("src/__pycache__/a.pyc", "src/apothem/__pycache__/b.pyc"):
        _write(home_path, path)
    outside = tmp_path / "outside"
    _write(outside, "keep.pyc")
    link = home_path / "src" / "apothem" / "sub" / "__pycache__"
    link.parent.mkdir()
    try:
        link.symlink_to(outside, target_is_directory=True)
    except OSError:
        link.mkdir()
    home = home_path.as_posix()

    got = _run_check(
        name,
        'remove_source_caches "$1"',
        "Remove-SourceCache $env:CLONE_HOME",
        home,
    )

    assert got == ["passed"]
    caches = [p for p in (home_path / "src").rglob("*") if p.name == "__pycache__"]
    assert caches == []
    assert (outside / "keep.pyc").is_file()
    assert (home_path / "src" / "apothem" / "__init__.py").is_file()


def _sh_git_environment(sh_name: str) -> str:
    """The startup statements of script SH_NAME that set git's environment:
    from the unset of the git variables to the export after it."""
    match = re.search(
        r"^unset GIT_DIR .*?^export GIT_NO_REPLACE_OBJECTS[^\n]*$",
        SCRIPTS[sh_name],
        re.MULTILINE | re.DOTALL,
    )
    assert match, f"{sh_name} no longer sets git's environment in one block"
    return match.group(0)


@pytest.mark.parametrize("name", sorted(SCRIPTS))
def test_every_script_turns_off_lazy_fetch_and_fixes_the_transports(
    name: str,
) -> None:
    """All four scripts set GIT_NO_LAZY_FETCH=1 and
    GIT_ALLOW_PROTOCOL=file:git:http:https:ssh for the whole run; the
    PowerShell scripts keep the caller's values and put them back."""
    content = SCRIPTS[name]
    if name.endswith(".sh"):
        block = _sh_git_environment(name)
        assert "\nGIT_NO_LAZY_FETCH=1\n" in block
        assert "\nGIT_ALLOW_PROTOCOL=file:git:http:https:ssh\n" in block
        export = block.splitlines()[-1].split()
        assert {"GIT_NO_LAZY_FETCH", "GIT_ALLOW_PROTOCOL"} <= set(export)
    else:
        saved = re.search(r"^\$SavedGitEnv = @\{([^}]*)\}", content, re.MULTILINE)
        assert saved, f"{name} no longer keeps the caller's git variables"
        for variable in ("GIT_NO_LAZY_FETCH", "GIT_ALLOW_PROTOCOL"):
            assert f"{variable} = $env:{variable}" in saved.group(1), variable
        assert "$env:GIT_NO_LAZY_FETCH = '1'" in content
        assert "$env:GIT_ALLOW_PROTOCOL = 'file:git:http:https:ssh'" in content


@pytest.mark.parametrize("name", sorted(SCRIPTS))
def test_every_script_reads_no_system_attributes_file(name: str) -> None:
    """All four scripts set GIT_ATTR_NOSYSTEM=1 for the whole run, so git
    reads no system attributes file, whose macros could name a filter; the
    PowerShell scripts keep the caller's value and put it back."""
    content = SCRIPTS[name]
    if name.endswith(".sh"):
        block = _sh_git_environment(name)
        assert "\nGIT_ATTR_NOSYSTEM=1\n" in block
        assert "GIT_ATTR_NOSYSTEM" in block.splitlines()[-1].split()
    else:
        saved = re.search(r"^\$SavedGitEnv = @\{([^}]*)\}", content, re.MULTILINE)
        assert saved, f"{name} no longer keeps the caller's git variables"
        assert "GIT_ATTR_NOSYSTEM = $env:GIT_ATTR_NOSYSTEM" in saved.group(1)
        assert "$env:GIT_ATTR_NOSYSTEM = '1'" in content


@requires_posix_sh
@pytest.mark.parametrize("sh_name", ["install.sh", "update.sh"])
def test_the_callers_allowed_transports_do_not_reach_git_in_sh(
    tmp_path: Path, sh_name: str
) -> None:
    """git reads GIT_ALLOW_PROTOCOL before any protocol.* setting, so a
    caller's value listing ext would let a clone's ext:: address run its
    program through cgit. The script's own value replaces it."""
    _, home = _upstream_and_clone(tmp_path)
    marker = tmp_path / "ext-ran"
    _git(
        "-C",
        str(home),
        "config",
        "remote.origin.url",
        f"ext::sh -c touch% {marker.as_posix()}",
    )
    fetch = 'cgit -C "$1" fetch --quiet origin 2>&1 || true\n'
    program = _sh_function(SCRIPTS[sh_name], "cgit") + "\nHOOKS_OFF=\n"
    env = _sh_env({**_git_env_without_user_config(), "GIT_ALLOW_PROTOCOL": "ext:file"})

    def run(prelude: str) -> str:
        assert _SH is not None
        result = subprocess.run(
            [_SH, "-c", prelude + "\n" + program + fetch, "sh", home.as_posix()],
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
            env=env,
        )
        return result.stdout + result.stderr

    control = run("")
    assert marker.exists(), f"the caller's value did not reach git: {control}"
    marker.unlink()

    out = run(_sh_git_environment(sh_name))

    assert not marker.exists(), out
    assert "transport 'ext' not allowed" in out, out


def _attribute_source_clone(tmp_path: Path, marker: Path) -> tuple[Path, Path]:
    """The review's clone: HEAD has no .gitattributes, branch side commits
    one that names userfilter, and a tracked file is touched so the next git
    diff reads it again. Returns the clone and a global config of the
    user's own whose userfilter clean command creates MARKER."""
    _, home = _upstream_and_clone(tmp_path)
    _git("-C", str(home), "checkout", "--quiet", "-b", "side")
    (home / ".gitattributes").write_bytes(b"* filter=userfilter\n")
    _git("-C", str(home), "add", ".gitattributes")
    _git("-C", str(home), "commit", "--quiet", "-m", "attributes")
    _git("-C", str(home), "checkout", "--quiet", "-")
    config = tmp_path / "user.gitconfig"
    config.write_bytes(
        f'[filter "userfilter"]\n\tclean = touch {marker.as_posix()} && cat\n'.encode()
    )
    _touch(home / "README")
    return home, config


def _diff_ran_the_filter(home: Path, marker: Path, **env: str) -> bool:
    """Whether a plain git diff in HOME, with ENV, runs the filter."""
    subprocess.run(
        ["git", "-C", str(home), "diff", "--quiet", "HEAD"],
        capture_output=True,
        timeout=120,
        check=False,
        env={**_git_env_without_user_config(), **env},
    )
    ran = marker.exists()
    marker.unlink(missing_ok=True)
    _touch(home / "README")
    return ran


@requires_posix_sh
@pytest.mark.parametrize("sh_name", ["install.sh", "update.sh"])
def test_the_callers_attribute_source_does_not_reach_git_in_sh(
    tmp_path: Path, sh_name: str
) -> None:
    """GIT_ATTR_SOURCE makes git read attributes from another tree than the
    work tree and index the attribute checks read, so a caller's value
    naming a branch whose .gitattributes names the user's own filter would
    make the clean check run it. The sh scripts clear the variable (the ps1
    scripts clear it with the rest, and put it back as the run ends)."""
    assert _SH is not None
    marker = tmp_path / "filter-ran"
    home, config = _attribute_source_clone(tmp_path, marker)
    source = {"GIT_CONFIG_GLOBAL": str(config), "GIT_ATTR_SOURCE": "side"}
    if not _diff_ran_the_filter(home, marker, **source):
        pytest.skip("this git does not read GIT_ATTR_SOURCE")
    # The scripts clear GIT_CONFIG_GLOBAL too, so here the user's own
    # config is the one git finds in HOME.
    user = tmp_path / "user-home"
    user.mkdir()
    (user / ".gitconfig").write_bytes(config.read_bytes())
    env = {
        **_git_env_without_user_config(),
        "HOME": str(user),
        "XDG_CONFIG_HOME": str(user / "xdg"),
        "GIT_ATTR_SOURCE": "side",
    }
    program = (
        _sh_function(SCRIPTS[sh_name], "cgit")
        + '\nHOOKS_OFF=\ncgit -C "$1" diff --quiet HEAD 2>&1\necho "rc=$?"\n'
    )

    def run(prelude: str) -> str:
        result = subprocess.run(
            [_SH, "-c", prelude + "\n" + program, "sh", home.as_posix()],
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
            env=_sh_env(env),
        )
        ran = marker.exists()
        marker.unlink(missing_ok=True)
        _touch(home / "README")
        return ("ran " if ran else "") + result.stdout + result.stderr

    control = run("unset GIT_CONFIG_GLOBAL")
    assert control == "ran rc=0\n", f"the filter did not run: {control}"

    out = run(_sh_git_environment(sh_name))

    # git ran, and succeeded, without the filter: the script's own block
    # did not stop before cgit, and git did not die on the variable.
    assert out == "rc=0\n", out


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
def test_a_users_attr_tree_does_not_reach_git_on_a_clone(
    tmp_path: Path, name: str
) -> None:
    """attr.tree in the user's own config points git at another tree's
    attributes, as GIT_ATTR_SOURCE does. Every git command on a clone
    empties it (cgit, $GitNoProgram), so attributes come from the work
    tree and index the checks read, and the filter does not run."""
    marker = tmp_path / "filter-ran"
    home, config = _attribute_source_clone(tmp_path, marker)
    config.write_bytes(config.read_bytes() + b"[attr]\n\ttree = side\n")
    if not _diff_ran_the_filter(home, marker, GIT_CONFIG_GLOBAL=str(config)):
        pytest.skip("this git does not read attr.tree")

    got = _run_check(
        name,
        'cgit -C "$1" diff --quiet HEAD',
        "& git @GitNoProgram -C $env:CLONE_HOME diff --quiet HEAD",
        home.as_posix(),
        GIT_CONFIG_GLOBAL=str(config),
    )

    assert not marker.exists(), got
    assert got == ["passed"], got


def _hostile_lazy_fetch_clone(tmp_path: Path, marker: Path) -> Path:
    """The review's clone: only settings the allow-list used to accept
    (repository format 1, an extensions.partialclone that git fetch reads
    as an option, branch.main.remote = .), one blob deleted and its
    work-tree file touched, so the next git command that reads that file
    starts a lazy fetch, which runs the planted command."""
    upstream = tmp_path / "upstream"
    _git("init", "--quiet", "-b", "main", str(upstream))
    (upstream / "README").write_bytes(b"lazy\n")
    _git("add", "README", cwd=upstream)
    _git("commit", "--quiet", "-m", "x", cwd=upstream)
    home = tmp_path / "home"
    _git("clone", "--quiet", str(upstream), str(home))
    blob = subprocess.run(
        ["git", "-C", str(home), "rev-parse", "HEAD:README"],
        capture_output=True,
        text=True,
        check=True,
        env=_git_env_without_user_config(),
    ).stdout.strip()
    loose = home / ".git" / "objects" / blob[:2] / blob[2:]
    loose.chmod(0o644)
    loose.unlink()
    for key, value in (
        ("core.repositoryformatversion", "1"),
        ("extensions.partialclone", f"--upload-pack=touch {marker.as_posix()};"),
        ("branch.main.remote", "."),
    ):
        _git("-C", str(home), "config", key, value)
    _touch(home / "README")
    return home


def _touch(path: Path) -> None:
    """Give PATH a new modification time, so git re-reads it."""
    stamp = path.stat().st_mtime + 7
    os.utime(path, (stamp, stamp))


@pytest.mark.parametrize("name", _CHECK_FAMILIES)
def test_a_clone_set_up_for_a_lazy_fetch_stops_before_git_reads_it(
    tmp_path: Path, name: str
) -> None:
    """A lazy fetch of a missing object runs a git fetch the clone's own
    settings shape, and extensions.partialclone can turn that fetch into a
    command. Both families refuse every partial-clone setting and any
    branch remote other than origin, so the clone check stops the run and
    the diff that would start the fetch never runs."""
    marker = tmp_path / "lazy-fetch-ran"
    home_path = _hostile_lazy_fetch_clone(tmp_path, marker)
    control = subprocess.run(
        ["git", "-C", str(home_path), "diff", "--quiet", "HEAD"],
        capture_output=True,
        check=False,
        env={
            k: v
            for k, v in _git_env_without_user_config().items()
            if k != "GIT_NO_LAZY_FETCH"
        },
    )
    assert marker.exists(), f"the clone does not start a lazy fetch: {control}"
    marker.unlink()
    _touch(home_path / "README")
    home = home_path.as_posix()

    got = _run_check(
        name,
        'check_clone_setup "$1"\ncgit -C "$1" diff --quiet HEAD',
        "Assert-CleanClone $env:CLONE_HOME; "
        "& git @GitNoProgram -C $env:CLONE_HOME diff --quiet HEAD",
        home,
    )

    assert not marker.exists(), got
    assert got == _message(_config_message(home, "branch.main.remote"))


@requires_posix_sh
@pytest.mark.parametrize("sh_name", ["install.sh", "update.sh"])
def test_git_fetches_no_missing_object_under_the_sh_scripts_environment(
    tmp_path: Path, sh_name: str
) -> None:
    """Even past the clone check, the sh scripts' own environment
    (GIT_NO_LAZY_FETCH=1) keeps git from fetching a missing object, so the
    planted command does not run."""
    assert _SH is not None
    marker = tmp_path / "lazy-fetch-ran"
    home = _hostile_lazy_fetch_clone(tmp_path, marker)
    program = (
        _sh_git_environment(sh_name)
        + "\n"
        + _sh_function(SCRIPTS[sh_name], "cgit")
        + '\nHOOKS_OFF=\ncgit -C "$1" diff --quiet HEAD 2>&1\necho "rc=$?"\n'
    )

    result = subprocess.run(
        [_SH, "-c", program, "sh", home.as_posix()],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
        env=_sh_env(_git_env_without_user_config()),
    )

    assert not marker.exists(), result.stdout + result.stderr


# The warning when others can write to APOTHEM_HOME

#: Each script family's home-access functions, byte-identical between the
#: install and the update script of that family.
HOME_ACCESS_FUNCTIONS: dict[str, tuple[str, ...]] = {
    "sh": ("warn_home_access", "warn_writable"),
    "ps1": ("Write-HomeAccessWarning", "Get-FolderWriter", "Resolve-FolderLink"),
}

#: Per script: the one guarded call of the warning, the line that has to come
#: next (comments aside), and the engine call it has to come before.
HOME_ACCESS_CALLS: dict[str, tuple[str, str, str]] = {
    "install.sh": (
        '[ -n "$LOCAL_KIND" ] || warn_home_access',
        "SRC_PATH=",
        '-c "$ENGINE_PROGRAM"',
    ),
    "update.sh": (
        '[ -n "${APOTHEM_SOURCE:-}" ] || warn_home_access',
        "SRC_PATH=",
        '-c "$ENGINE_PROGRAM"',
    ),
    "install.ps1": (
        "if (-not $LocalKind) { Write-HomeAccessWarning }",
        "$SrcPath =",
        "-c $EngineProgram",
    ),
    "update.ps1": (
        "if (-not $env:APOTHEM_SOURCE) { Write-HomeAccessWarning }",
        "$SrcPath =",
        "-c $EngineProgram",
    ),
}

#: The Windows texts of the ps1 warnings (the round-4b spec, section 5), in
#: pieces that hold no variable.
HOME_ACCESS_WINDOWS_TEXTS: tuple[str, ...] = (
    "can delete or rename what is in ",
    ", the folder that holds it. To fix it, remove ",
    " from that folder's Security tab, or move APOTHEM_HOME into your user folder.",
    ". To fix it, turn off inheritance for that folder and remove ",
    " (Properties > Security > Advanced), or move APOTHEM_HOME into your user folder.",
    ", access that folders made at the root of a drive inherit from the drive's "
    "default permissions",
    ", from the permissions of ",
    ". To fix it, set APOTHEM_HOME to a folder inside your user folder.",
    ". To fix it, move APOTHEM_HOME into your user folder.",
)

#: A variable in a message: sh ``$name``, ``${name}``, ``$1``, ``$(...)``;
#: PowerShell ``$name``, ``${name}``, ``$(...)`` (one level of parentheses).
_MESSAGE_VARIABLE = re.compile(
    r"\$(?:\((?:[^()]|\([^()]*\))*\)|\{[^}]*\}|[A-Za-z_][A-Za-z0-9_]*|[0-9])"
)


def _message_shape(text: str) -> str:
    """TEXT, a warning as a script writes it, with each run of variables as
    ``{}`` and each escaped double quote as a plain one."""
    text = text.replace('\\"', '"').replace('`"', '"')
    return re.sub(r"(?:\{\})+", "{}", _MESSAGE_VARIABLE.sub("{}", text))


def _home_access_messages(name: str) -> set[str]:
    """The shapes of the warnings script NAME's home-access functions write."""
    if name.endswith(".sh"):
        body = _sh_function(SCRIPTS[name], "warn_writable")
        pattern = r'^\s*warn "(.*)"$'
    else:
        body = _ps1_function(SCRIPTS[name], "Write-HomeAccessWarning")
        pattern = r'^\s*Write-Warn "(.*)"$'
    return {_message_shape(text) for text in re.findall(pattern, body, re.MULTILINE)}


#: The POSIX warnings, as the sh scripts write them and pwsh outside Windows
#: writes them too.
HOME_ACCESS_POSIX_MESSAGES: frozenset[str] = frozenset(
    {
        "Other users can change the code Apothem runs as you: {} can write to {}. "
        'To fix it, run chmod go-w "{}", or move APOTHEM_HOME.',
        "Other users can replace {}: {} can write to {}, the folder that holds it. "
        'To fix it, run chmod go-w "{}", or move APOTHEM_HOME.',
        "A new {} would let {} change the code Apothem runs as you (umask {}). "
        "To fix it, run umask 022, then run the installer again.",
        "Other users can change the code Apothem runs as you: {} owns {}. "
        "To fix it, move APOTHEM_HOME into a folder you own.",
    }
)


@pytest.mark.parametrize("family", sorted(HOME_ACCESS_FUNCTIONS))
def test_each_family_carries_the_same_home_access_functions(family: str) -> None:
    """install and update of each family define the warning byte for byte
    alike, so a fix to one cannot miss the other."""
    extract = _sh_function if family == "sh" else _ps1_function
    install, update = SCRIPTS[f"install.{family}"], SCRIPTS[f"update.{family}"]

    differ = [
        name
        for name in HOME_ACCESS_FUNCTIONS[family]
        if extract(install, name) != extract(update, name)
    ]

    assert differ == [], f"install.{family} and update.{family} differ in {differ}"


#: Each script family's checks of an existing clone, byte-identical between
#: the install and the update script of that family.
CLONE_CHECK_FUNCTIONS: dict[str, tuple[str, ...]] = {
    "sh": (
        "sets_driver",
        "need_plain_file",
        "check_clone_config",
        "check_clone_modules",
        "check_clone_gitlinks",
        "git_z",
        "check_clone_attributes",
        "check_clone_src",
    ),
    "ps1": (
        "Get-ClonePath",
        "Assert-ClonePlainFile",
        "Test-AttributeDriver",
        "Assert-CloneConfig",
        "Get-CloneRecord",
        "Read-CloneBlob",
        "Assert-CloneAttributeFile",
        "Assert-SourceTracked",
    ),
}


@pytest.mark.parametrize("family", sorted(CLONE_CHECK_FUNCTIONS))
def test_each_family_carries_the_same_clone_check_functions(family: str) -> None:
    """install and update of each family check an existing clone with the
    same functions, byte for byte, so a fix to one cannot miss the other."""
    extract = _sh_function if family == "sh" else _ps1_function
    install, update = SCRIPTS[f"install.{family}"], SCRIPTS[f"update.{family}"]

    differ = [
        name
        for name in CLONE_CHECK_FUNCTIONS[family]
        if extract(install, name) != extract(update, name)
    ]

    assert differ == [], f"install.{family} and update.{family} differ in {differ}"


@pytest.mark.parametrize("name", sorted(HOME_ACCESS_CALLS))
def test_each_script_warns_once_before_the_engine_runs(name: str) -> None:
    """Each script calls the warning once, skipped for a local source, just
    before it works out the engine's paths and so before the engine runs."""
    guard, following, engine = HOME_ACCESS_CALLS[name]
    entry = HOME_ACCESS_FUNCTIONS["sh" if name.endswith(".sh") else "ps1"][0]
    lines = SCRIPTS[name].splitlines()
    code = [
        (index, line)
        for index, line in enumerate(lines)
        if entry in line and not line.lstrip().startswith("#")
    ]
    calls = [
        (index, line)
        for index, line in code
        if not line.startswith((f"{entry}()", f"function {entry} "))
    ]

    assert [line for _, line in calls] == [guard], calls
    after = next(
        line for line in lines[calls[0][0] + 1 :] if not line.lstrip().startswith("#")
    )
    assert after.startswith(following), after
    first_engine_call = next(
        index for index, line in enumerate(lines) if engine in line
    )
    assert calls[0][0] < first_engine_call


@pytest.mark.parametrize(
    "name", ["install.sh", "update.sh", "install.ps1", "update.ps1"]
)
def test_every_script_writes_the_posix_home_access_warnings_alike(name: str) -> None:
    """The sh scripts and the ps1 scripts under pwsh outside Windows write
    the same four POSIX warnings, word for word."""
    messages = _home_access_messages(name)

    posix = {
        text
        for text in messages
        if "chmod" in text or "umask" in text or "a folder you own" in text
    }

    assert posix == HOME_ACCESS_POSIX_MESSAGES, posix ^ HOME_ACCESS_POSIX_MESSAGES


@pytest.mark.parametrize("name", ["install.ps1", "update.ps1"])
def test_the_ps1_scripts_write_the_windows_home_access_warnings(name: str) -> None:
    """The ps1 scripts on Windows open with the same words as the POSIX
    warnings and name the Windows fix; the sh scripts have no Windows text."""
    body = _ps1_function(SCRIPTS[name], "Write-HomeAccessWarning")
    openings = {
        "Other users can change the code Apothem runs as you: ",
        "Other users can replace ",
        "A new ",
    }

    missing = [text for text in HOME_ACCESS_WINDOWS_TEXTS if text not in body]
    windows = _home_access_messages(name) - HOME_ACCESS_POSIX_MESSAGES

    assert missing == [], missing
    assert len(windows) == len(HOME_ACCESS_POSIX_MESSAGES), windows
    assert all(any(text.startswith(o) for o in openings) for text in windows), windows
    for sh_name in ("install.sh", "update.sh"):
        assert not [t for t in HOME_ACCESS_WINDOWS_TEXTS if t in SCRIPTS[sh_name]], (
            sh_name
        )


#: The line each installer and updater prints when the engine ends as partial
#: (exit code 2), up to the harness name the script fills in.
PARTIAL_RUN_LINE = (
    "The engine ended as partial (exit code 2): its messages above name the "
    "files it left as they are, or the error that stopped it. Fix what they "
    "name, then run 'apothem update --harness "
)


@pytest.mark.parametrize("name", sorted(SCRIPTS))
def test_every_script_finishes_a_partial_engine_run_the_same_way(name: str) -> None:
    """Each installer and updater prints the same line when the engine exits
    with code 2 and ends with that code. A PowerShell script exits with it
    only when it runs from its file: a piped run (irm ... | iex) has no
    $PSCommandPath, and exit there would close the session, so it sets
    $LASTEXITCODE instead."""
    script = SCRIPTS[name]
    assert PARTIAL_RUN_LINE in script, f"{name} lacks the partial-run line"
    if name.endswith(".ps1"):
        assert "if ($EngineCode -eq 2) {" in script, name
        assert "if ($PSCommandPath) { exit 2 }" in script, name
        assert "$global:LASTEXITCODE = 2" in script, name
    else:
        assert "|| ENGINE_CODE=$?" in script, name
        assert 'exit "$ENGINE_CODE"' in script, name
