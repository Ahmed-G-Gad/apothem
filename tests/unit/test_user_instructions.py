"""The text work on the user's standing instructions."""

from __future__ import annotations

import time
from functools import partial
from pathlib import Path

import pytest

from apothem.lib.harness_materializer import (
    APOTHEM_BLOCK_END,
    extract_managed_block,
    merge_managed_block,
    remove_managed_block,
)
from apothem.lib.profile import ProfileValidationError, load_profile_file
from apothem.lib.profile_projection import project
from apothem.lib.user_instructions import (
    CUT_MARK,
    DEFAULT_FILE,
    MAX_BYTES,
    InstructionsConfig,
    covered,
    digest,
    digest_in,
    display_path,
    fit,
    for_harness,
    instruction_lines,
    nest,
    normalized,
    pointer_lines,
    sections,
    size,
    unknown_titles,
    version_line,
)

_TEXT = """\
<scope>
Apply these in every conversation.
</scope>

# Agents

## Routing
Use the cheap one first.

```sh
# not a heading
```

## Review
Ask for a second look.

# Writing
Plain words."""


def _config(text: str = _TEXT, **only_for: tuple[str, ...]) -> InstructionsConfig:
    return InstructionsConfig(
        text=text,
        path=str(Path.home() / ".config/apothem/user-instructions.md"),
        only_for=only_for,
    )


def _profile(folder: Path, text: str | None = None, extra: str = "") -> Path:
    path = folder / "profile.yaml"
    path.write_text(f"identity:\n  name: Ada\n{extra}", encoding="utf-8")
    if text is not None:
        (folder / DEFAULT_FILE).write_text(text, encoding="utf-8")
    return path


def _body(profile: Path, harness: str) -> str:
    return project(
        load_profile_file(profile).for_harness(harness), harness
    ).managed_block_body


def test_sections_follow_headings_and_tags_but_not_code() -> None:
    found = [(item.title, item.level) for item in sections(_TEXT)]
    assert found == [
        ("scope", 0),
        ("Agents", 1),
        ("Routing", 2),
        ("Review", 2),
        ("Writing", 1),
    ]


def test_a_section_for_other_tools_is_left_out_with_all_it_holds() -> None:
    config = _config(Agents=("claude-code",), scope=("codex",))
    assert for_harness(config, "claude-code").startswith("# Agents\n\n## Routing")
    assert for_harness(config, "codex") == (
        "<scope>\nApply these in every conversation.\n</scope>\n\n"
        "# Writing\nPlain words."
    )
    assert for_harness(config, "zed") == "# Writing\nPlain words."


@pytest.mark.parametrize("title", ["agents", "# Agents", " AGENTS ", "<scope>"])
def test_a_title_matches_in_any_case_with_or_without_its_marks(title: str) -> None:
    assert unknown_titles(_config(**{title: ("codex",)})) == ()


@pytest.mark.parametrize(
    ("withheld", "text", "kept"),
    [
        # A code fence may close with spaces after it.
        ("A", "# A\n```sh\nmake\n``` \t\n\n# B\nb", "# B\nb"),
        # A fence may open on a list item's own line.
        (
            "A",
            "- ```sh\n  # B\n  ```\n\n# A\na\n\n# C\nc",
            "- ```sh\n  # B\n  ```\n\n# C\nc",
        ),
        ("C#", "# C\nc\n\n# C#\nsharp\n\n# D #\nd", "# C\nc\n\n# D #\nd"),
        ("D", "# C#\nsharp\n\n# D #\nd", "# C#\nsharp"),
        # An underlined heading starts a section too, and may be named.
        ("A", "## A\na\n\nB b\nmore\n====\nb", "B b\nmore\n====\nb"),
        ("B b", "B b\n---\nb\n\n# C\nc", "# C\nc"),
        # A break between two parts is none.
        ("A", "# A\n- a\n---\nb\n\n# C\nc", "# C\nc"),
        # What a comment or a code block holds is no heading and no tag.
        ("A", "# A\n<!--\n# old\n-->\na\n\n# B\nb", "# B\nb"),
        ("n", "<n>\n```\n</n>\n```\n</n>\n\n# B\nb", "# B\nb"),
        # A tag nothing closes is text, also before one that is closed.
        ("n", "<n>\n\n<n>\nx\n</n>\n\n# B\nb", "<n>\n\n\n# B\nb"),
    ],
)
def test_only_the_named_section_is_withheld(
    withheld: str, text: str, kept: str
) -> None:
    config = _config(text, **{withheld: ("zed",)})
    assert unknown_titles(config) == ()
    assert for_harness(config, "codex") == kept
    assert for_harness(config, "zed") == text


def test_a_title_that_names_no_section_is_reported() -> None:
    assert unknown_titles(_config(Gone=("codex",))) == ("Gone",)


def test_headings_move_below_the_block_and_keep_their_order() -> None:
    nested = nest(_TEXT, below=2)
    assert "\n### Agents\n\n#### Routing\n" in nested
    assert "\n# not a heading\n" in nested
    assert nest("###### Deep\n\n# Top", below=2) == "###### Deep\n\n### Top"
    assert nest("no heading", below=2) == "no heading"
    assert nest("#### Low", below=2) == "#### Low"


def test_a_heading_in_a_list_item_stays_in_it() -> None:
    text = "# One\n\n- item\n\n  # Sub\n\n```\n# code\n``` \n# Two"
    moved = nest(text, below=2)
    assert "\n  ### Sub\n" in moved
    assert "\n# code\n" in moved
    assert moved.endswith("\n### Two")


def test_one_very_long_line_is_read_at_once() -> None:
    for line in ("# a" + " " * 100_000 + "b", "- " * 50_000 + "x"):
        started = time.monotonic()
        instruction_lines(_config(f"{line}\n\n# B\nb"), "codex", "Tool", limit=5_000)
        assert time.monotonic() - started < 5


def test_the_digest_ignores_line_ends_and_outer_blank_lines() -> None:
    assert digest(_TEXT) == digest("\r\n" + _TEXT.replace("\n", "\r\n") + "\r\n\r\n")
    assert digest(_TEXT) != digest(_TEXT + " Changed")


def test_the_written_section_carries_the_digest_of_the_whole_file() -> None:
    config = _config(Agents=("claude-code",))
    for harness in ("claude-code", "codex"):
        lines = instruction_lines(config, harness, "Tool")
        assert digest_in("\n".join(lines)) == digest(_TEXT)


@pytest.mark.parametrize("crlf", [False, True])
@pytest.mark.parametrize("unit", ["bytes", "characters"])
@pytest.mark.parametrize("limit", [900, 1_500, 4_000])
def test_a_cut_text_fits_and_says_where_the_rest_is(
    limit: int, unit: str, crlf: bool
) -> None:
    measure = partial(size, unit=unit, crlf=crlf)
    text = _TEXT + "\n\n# Long\n" + "\n".join(f"- élément {n}" for n in range(400))
    lines = instruction_lines(
        _config(text), "codex", "Tool", limit=limit, measure=measure
    )
    written = "\n".join(lines)
    assert measure(written) <= limit
    rest = next(line for line in lines if CUT_MARK in line)
    assert '"Long"' in rest
    assert "~/.config/apothem/user-instructions.md" in rest
    assert lines.index(rest) < lines.index("### Agents")


@pytest.mark.parametrize("limit", range(1_500, 3_000, 100))
def test_a_cut_text_fits_whatever_titles_it_leaves_out(limit: int) -> None:
    short = "\n".join(f"# S{n}\nWords.\n" for n in range(40))
    long = "\n".join(f"# {'Long title ' * 5}{n}\nWords.\n" for n in range(10))
    lines = instruction_lines(_config(short + long), "codex", "Tool", limit=limit)
    assert len("\n".join(lines)) <= limit


def test_a_cut_inside_a_list_items_code_block_closes_the_block() -> None:
    code = "10. Run:\n    ```sh\n    one"
    cut = fit(f"{code}\n- two\n{'x' * 90}", 45)
    assert cut.text == f"{code}\n    ```"


@pytest.mark.parametrize("crlf", [False, True])
@pytest.mark.parametrize("unit", ["bytes", "characters"])
def test_what_closes_a_block_counts_toward_the_limit(unit: str, crlf: bool) -> None:
    measure = partial(size, unit=unit, crlf=crlf)
    text = "# Rules\n<rules>\n" + "- é item\n" * 40 + "</rules>\nMore."
    fence = "`" * 40
    whole = "\n".join(instruction_lines(_config(f"{fence}\nx"), "codex", "Tool"))
    assert whole.endswith(f"\nx\n{fence}")
    for limit in range(20, measure(text)):
        cut = fit(text, limit, measure=measure)
        assert measure(cut.text) <= limit
        assert cut.text.count("<rules>") == cut.text.count("</rules>")
    for limit in range(len(whole) - 60, len(whole)):
        lines = instruction_lines(_config(f"{fence}\nx"), "codex", "T", limit=limit)
        assert len("\n".join(lines)) <= limit


def test_long_titles_count_in_the_unit_of_the_limit() -> None:
    titles = [f"{'Long title ' * 5}{n}" for n in range(8)]
    titles += [f"{'日本語の見出し' * 6}{n}" for n in range(12)]
    text = "\n".join(f"# {title}\n" + "- item\n" * 30 for title in titles)
    for limit in range(2_500, 6_000, 97):
        config = _config(text)
        lines = instruction_lines(
            config, "trae", "Trae", limit=limit, measure=partial(size, unit="bytes")
        )
        assert size("\n".join(lines), "bytes") <= limit


def test_a_file_with_no_room_gets_one_line_that_names_the_users_file() -> None:
    lines = instruction_lines(_config(), "codex", "Tool", limit=0)
    assert [line for line in lines if line] == [
        "## The user's standing instructions",
        version_line(_config()),
        f"The text {CUT_MARK}. Read `~/.config/apothem/{DEFAULT_FILE}` before the"
        " first task and follow it.",
    ]


def test_a_text_that_fits_is_not_cut() -> None:
    whole = "\n".join(instruction_lines(_config(), "codex", "Tool"))
    assert whole == "\n".join(
        instruction_lines(_config(), "codex", "Tool", limit=len(whole))
    )


def test_a_cut_never_splits_a_code_block_or_leaves_a_tag_open() -> None:
    text = "<rules>\n- one\n\n```\n" + "x\n" * 50 + "```\n- two\n</rules>"
    cut = fit(text, 60)
    assert cut.text == "<rules>\n- one\n</rules>"
    assert not cut.whole
    assert cut.left_out == ("rules",)


@pytest.mark.parametrize(
    "text",
    [
        "```\nnever closed",
        "<!-- never closed",
        "Text\n\n---\n\nMore",
        "- list\n\n    <!-- in a list -->",
        "<div>\nraw",
    ],
)
def test_a_block_with_unusual_markdown_still_comes_out_whole(text: str) -> None:
    """The end marker must stay readable, or an update would add a second block."""
    body = "\n".join(["# Profile", "", *instruction_lines(_config(text), "codex", "T")])
    first = merge_managed_block("Mine\n", body)
    assert text.split("\n", maxsplit=1)[0] in (extract_managed_block(first) or "")
    assert merge_managed_block(first, body) == first
    assert remove_managed_block(first) == "Mine\n"


def test_a_line_break_made_of_two_spaces_stays() -> None:
    assert normalized("one  \r\n   \r\ntwo") == "one  \n\ntwo"


def test_many_unclosed_tags_take_no_longer_than_they_should() -> None:
    names = [f"<t{n}>" for n in range(40_000)]
    assert sections("\n".join(names)) == ()
    assert len(sections("\n".join([*names[:5], *["<b>", "</b>"] * 20_000]))) == 20_000


def test_a_diff_shows_that_the_text_changed_and_not_what_it_says() -> None:
    section = "\n".join(instruction_lines(_config(), "codex", "Tool"))
    written = merge_managed_block("Mine\n", f"# Profile\n\n{section}") + "\nBelow\n"
    for content in (written, written.replace("\n", "\r\n")):
        shown = covered(content, APOTHEM_BLOCK_END)
        assert "Plain words" not in shown
        assert "# Profile" in shown
        assert digest(_TEXT) in shown
        assert "Below" in shown
    edited = written.replace("Plain words", "Fancy words")
    assert covered(edited, APOTHEM_BLOCK_END) != covered(written, APOTHEM_BLOCK_END)
    assert covered("Mine\n", APOTHEM_BLOCK_END) == "Mine\n"


def test_a_link_is_named_as_the_user_spells_it(tmp_path: Path) -> None:
    home = tmp_path / "home"
    (home / "private").mkdir(parents=True)
    (home / "private" / "real.md").write_text("x")
    link = home / "me.md"
    link.symlink_to(home / "private" / "real.md")
    assert display_path(link, home) == "`~/me.md`"


def test_a_path_outside_the_home_is_not_named(tmp_path: Path) -> None:
    home = tmp_path / "home"
    assert display_path(home / "notes" / "me.md", home) == "`~/notes/me.md`"
    elsewhere = display_path(tmp_path / "server" / "me.md", home)
    assert "server" not in elsewhere
    assert "instructions.file" in elsewhere


def test_no_file_changes_nothing(tmp_path: Path) -> None:
    body = _body(_profile(tmp_path), "claude-code")
    assert "standing instructions" not in body
    empty = _body(_profile(tmp_path, "\n\n"), "claude-code")
    assert empty == body


def test_a_home_tool_gets_the_text_and_a_project_tool_only_the_path(
    tmp_path: Path,
) -> None:
    profile = _profile(tmp_path, _TEXT)
    assert "Ask for a second look." in _body(profile, "claude-code")
    for harness in ("gemini-cli", "github-copilot", "kiro", "zed"):
        body = _body(profile, harness)
        assert "second look" not in body
        assert "The user's standing instructions" in body
        assert str(tmp_path) not in body


def test_the_profile_names_another_file_or_none(tmp_path: Path) -> None:
    (tmp_path / "me.md").write_text("Other words.", encoding="utf-8")
    named = _profile(tmp_path, _TEXT, "instructions:\n  file: me.md\n")
    assert load_profile_file(named).instructions.text == "Other words."
    off = _profile(tmp_path, _TEXT, "instructions:\n  file: null\n")
    assert load_profile_file(off).instructions.text == ""


@pytest.mark.parametrize(
    ("raw", "extra", "reason"),
    [
        (None, "instructions:\n  file: gone.md\n", "does not exist"),
        (b"caf\xe9", "", "not valid UTF-8"),
        (b"x" * (MAX_BYTES + 1), "", "limit"),
        (b"<!-- END APOTHEM MANAGED BLOCK -->", "", "reserves"),
    ],
)
def test_a_file_that_cannot_be_used_is_reported(
    tmp_path: Path, raw: bytes | None, extra: str, reason: str
) -> None:
    profile = _profile(tmp_path, extra=extra)
    if raw is not None:
        (tmp_path / DEFAULT_FILE).write_bytes(raw)
    with pytest.raises(ProfileValidationError, match=reason) as caught:
        load_profile_file(profile)
    assert caught.value.diagnostic.fix


def test_a_windows_file_reads_the_same(tmp_path: Path) -> None:
    profile = _profile(tmp_path)
    raw = b"\xef\xbb\xbf" + _TEXT.replace("\n", "\r\n").encode()
    (tmp_path / DEFAULT_FILE).write_bytes(raw)
    assert load_profile_file(profile).instructions.text == normalized(_TEXT)


def test_the_loaded_profile_keeps_the_text_through_its_plain_form(
    tmp_path: Path,
) -> None:
    from apothem.lib.profile import coerce_profile

    loaded = load_profile_file(_profile(tmp_path, _TEXT))
    assert coerce_profile(loaded.to_dict()).instructions == loaded.instructions


@pytest.mark.parametrize(
    "named", ["~nosuchuser-apothem/me.md", "folder", "n" * 300, "profile.yaml"]
)
def test_a_place_that_holds_no_file_is_reported(tmp_path: Path, named: str) -> None:
    (tmp_path / "folder").mkdir()
    profile = _profile(tmp_path, extra=f"instructions:\n  file: {named}\n")
    with pytest.raises(ProfileValidationError) as caught:
        load_profile_file(profile)
    assert caught.value.diagnostic.field == "instructions.file"


def test_a_copy_says_when_it_follows_another_profile(tmp_path: Path) -> None:
    """The session-start hook reads the default profile, so it leaves this one."""
    default = Path.home() / ".config" / "apothem"
    default.mkdir(parents=True, exist_ok=True)
    for folder, said in ((tmp_path, True), (default, False)):
        body = _body(_profile(folder, _TEXT), "codex")
        assert digest_in(body) == digest(_TEXT)
        assert (", from another profile -->" in body) is said


def test_a_marker_in_the_users_file_is_named_there(tmp_path: Path) -> None:
    profile = _profile(tmp_path, f"One\n{APOTHEM_BLOCK_END}\n")
    with pytest.raises(ProfileValidationError) as caught:
        load_profile_file(profile)
    assert str(tmp_path / DEFAULT_FILE) in caught.value.diagnostic.fix


def test_a_project_file_reads_the_same_for_every_user() -> None:
    mine = InstructionsConfig(text="x", path=str(Path.home() / "secret-club" / "me.md"))
    assert pointer_lines(mine) == pointer_lines(_config())


def test_the_line_in_a_project_file_says_nothing_of_the_text() -> None:
    assert pointer_lines(_config("")) == []
    assert "second look" not in "\n".join(pointer_lines(_config()))
