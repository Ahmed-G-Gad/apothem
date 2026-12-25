"""The ``.gitattributes`` contract: what the file must hold and must not set.

Each test writes its own ``.gitattributes`` into a temporary folder. A fixture
file of that name would itself count as one of the repository's, and git would
apply it.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from apothem.conformity import gitattributes_presence_grep as grep

_REPO_ROOT = Path(__file__).resolve().parents[3]
_CONFORMANT = """\
# No export-ignore line, no filter=lfs line.
* text=auto eol=lf

*.png  binary
*.jpeg binary
*.svg  text
*.ps1  text eol=crlf

filter/** -text
*.py linguist-detectable=true
"""


def _check(tmp_path: Path, content: str) -> list[tuple[str, str]]:
    (tmp_path / ".gitattributes").write_text(content, encoding="utf-8")
    result = grep.check(tmp_path)
    assert result.passed is not bool(result.findings)
    return [(finding.drift_class, finding.detail) for finding in result.findings]


def test_a_conformant_file_passes(tmp_path: Path) -> None:
    assert _check(tmp_path, _CONFORMANT) == []


def test_this_repository_passes() -> None:
    assert grep.check(_REPO_ROOT).findings == []


def test_an_absent_file_is_a_finding(tmp_path: Path) -> None:
    findings = grep.check(tmp_path).findings
    assert [finding.drift_class for finding in findings] == [grep.DRIFT_FILE_ABSENT]


@pytest.mark.parametrize(
    ("line", "drift"),
    [
        ("* text=auto eol=lf\n", grep.DRIFT_MISSING_TEXT_EOL_BASELINE),
        ("*.png  binary\n", grep.DRIFT_MISSING_BINARY_DECLARATION),
        ("*.jpeg binary\n", grep.DRIFT_MISSING_BINARY_DECLARATION),
        ("*.svg  text\n", grep.DRIFT_MISSING_BINARY_DECLARATION),
    ],
)
def test_each_missing_element_is_a_finding(
    tmp_path: Path, line: str, drift: str
) -> None:
    assert line in _CONFORMANT
    findings = _check(tmp_path, _CONFORMANT.replace(line, ""))
    assert [found for found, _ in findings] == [drift]


@pytest.mark.parametrize(
    ("line", "name"),
    [
        ("/tests/ export-ignore", "export-ignore"),
        (".github/dependabot.yml -export-ignore", "export-ignore"),
        ("VERSION text export-subst", "export-subst"),
        ("*.psd filter=lfs diff=lfs merge=lfs -text", "filter"),
        ("*.c ident", "ident"),
        ("*.txt text working-tree-encoding=UTF-16", "working-tree-encoding"),
    ],
)
def test_each_refused_attribute_is_a_finding(
    tmp_path: Path, line: str, name: str
) -> None:
    findings = _check(tmp_path, f"{_CONFORMANT}{line}\n")
    assert [drift for drift, _ in findings] == [grep.DRIFT_REFUSED_ATTRIBUTE]
    number = _CONFORMANT.count("\n") + 1
    assert findings[0][1].startswith(f"line {number} sets `{name}`")


def test_the_command_exits_by_the_verdict(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _check(tmp_path, _CONFORMANT)
    assert grep._main(["grep", str(tmp_path)]) == grep.EXIT_PASS
    _check(tmp_path, f"{_CONFORMANT}/tests/ export-ignore\n")
    assert grep._main(["grep", str(tmp_path)]) == grep.EXIT_FAIL
    capsys.readouterr()
