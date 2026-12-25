"""The plain-language matcher covers the Kimi Code and GLM names.

Both are held to the same rule as the other tools: flagged in general prose,
cleared on the tool's own page, in the README, and on the few pages whose
subject needs the name.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from apothem.conformity import plain_language_grep as plg

_DOCS = Path("site") / "content" / "docs"


def _matches(root: Path, rel: Path, text: str) -> list[str]:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return [finding.match for finding in plg._scan_file(path, root)]


@pytest.mark.parametrize("name", ["kimi_code", "kimi-code", "glm", "GLM"])
def test_the_name_is_flagged_in_general_prose(tmp_path: Path, name: str) -> None:
    text = f"Install {name} first.\n"
    assert _matches(tmp_path, _DOCS / "install" / "install.mdx", text) == [name]


@pytest.mark.parametrize(
    ("page", "name"),
    [
        (_DOCS / "harnesses" / "kimi-code.mdx", "kimi-code"),
        (_DOCS / "harnesses" / "glm.mdx", "GLM"),
        (Path("README.md"), "glm"),
        (Path("README.md"), "kimi-code"),
        (_DOCS / "cli-reference" / "install.mdx", "glm"),
        (_DOCS / "ja" / "brand" / "harness-colors.mdx", "kimi-code"),
    ],
)
def test_the_name_clears_where_the_page_needs_it(
    tmp_path: Path, page: Path, name: str
) -> None:
    assert _matches(tmp_path, page, f"`{name}` is named here.\n") == []


def test_a_page_clears_only_its_listed_names(tmp_path: Path) -> None:
    page = _DOCS / "cli-reference" / "install.mdx"
    assert _matches(tmp_path, page, "`glm` and `kimi-code`.\n") == ["kimi-code"]


def test_every_page_with_its_own_names_exists() -> None:
    root = Path(__file__).resolve().parents[2]
    missing = [page for page in plg._PAGE_ALLOWED_BRANDS if not (root / page).is_file()]
    assert missing == []


@pytest.mark.parametrize(
    ("page", "text"),
    [
        (_DOCS / "fr" / "install" / "install.mdx", "Un sous-agent, des Sous-agents.\n"),
        (_DOCS / "de" / "install" / "install.mdx", "Das Claude-Code-Plugin.\n"),
        (
            _DOCS / "de" / "install" / "install.mdx",
            "Die [Kimi-Code](https://example.com)-Seite.\n",
        ),
    ],
)
def test_a_translation_may_spell_a_clean_english_word(
    tmp_path: Path, page: Path, text: str
) -> None:
    assert _matches(tmp_path, page, text) == []


@pytest.mark.parametrize(
    ("page", "text", "found"),
    [
        (
            _DOCS / "fr" / "install" / "install.mdx",
            "Un agent et un sous-agent.\n",
            "agent",
        ),
        (_DOCS / "de" / "install" / "install.mdx", "Mit claude-code.\n", "claude-code"),
        (_DOCS / "de" / "install" / "install.mdx", "Nur Claude-Code.\n", "Claude-Code"),
        (_DOCS / "install" / "install.mdx", "A sous-agent here.\n", "agent"),
        (
            _DOCS / "es" / "install" / "install.mdx",
            "El Claude-Code-Plugin.\n",
            "Claude-Code",
        ),
    ],
)
def test_the_spelling_rule_clears_nothing_else(
    tmp_path: Path, page: Path, text: str, found: str
) -> None:
    assert _matches(tmp_path, page, text) == [found]
