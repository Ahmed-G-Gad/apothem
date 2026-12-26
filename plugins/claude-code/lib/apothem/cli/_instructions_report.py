"""Save the user's standing instructions, and say which tools hold them.

``apothem profile instructions`` saves the text and prints the report; install
and update use the notice about text a file holds twice.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Final, Literal

from rich.console import Console
from rich.markup import escape

from apothem.cli._helpers import _CliUserError, _write_profile_text_safely
from apothem.cli._json_formatter import emit_json
from apothem.harnesses._shared.install_driver_types import MaterializationRun
from apothem.harnesses._shared.install_driver_verify import profile_anchor_targets
from apothem.harnesses._shared.user_file import install_roots
from apothem.harnesses._shared.user_instructions_copy import check_user_instructions
from apothem.lib import install_ledger
from apothem.lib.harness_instruction_files import INSTRUCTION_FILES
from apothem.lib.harness_materializer import (
    APOTHEM_BLOCK_BEGIN,
    APOTHEM_BLOCK_END,
    extract_managed_block,
    remove_managed_block,
)
from apothem.lib.harness_registry import HarnessRegistryEntry, get_harness_entry
from apothem.lib.next_command import inline_command
from apothem.lib.profile import (
    coerce_profile,
    load_profile_file,
    resolve_profile_path,
    token_shaped,
)
from apothem.lib.profile_projection import project
from apothem.lib.user_instructions import (
    CUT_MARK,
    DEFAULT_FILE,
    HEADING,
    InstructionsConfig,
    InstructionsFileError,
    decode,
    digest,
    digest_in,
    for_harness,
    locate,
    repeated_paragraphs,
    unknown_titles,
)

__all__ = [
    "ToolReport",
    "repeated_text_advisories",
    "save_instructions",
    "show_instructions",
    "text_advisories",
    "tool_reports",
]

#: ``current``: the file holds this version. ``old``: another version, or none
#: yet. ``pointer``: the project's file says where the user's own is. ``none``:
#: the text has nothing for this tool. ``not-installed``: Apothem is not
#: installed for it.
State = Literal["current", "old", "pointer", "none", "not-installed"]


@dataclass(frozen=True)
class ToolReport:
    """One tool's copy of the instructions."""

    harness: str
    name: str
    state: State
    files: tuple[str, ...] = ()
    #: The tool's size limit left part of the text out.
    cut: bool = False
    #: The commands that bring an ``old`` tool up to date.
    update: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, object]:
        """Return the row for JSON output."""
        lists = {"files": list(self.files), "update": list(self.update)}
        return {**asdict(self), **lists}


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def _block(path: Path) -> str:
    """Return Apothem's block at *path* with LF line ends, or an empty string."""
    return (extract_managed_block(_read(path)) or "").replace("\r\n", "\n")


@dataclass(frozen=True)
class _Tool:
    """An installed tool, and what the profile holds for it."""

    entry: HarnessRegistryEntry
    profile: dict[str, object]
    #: Where Apothem is installed for it; the last one installed or updated last.
    roots: tuple[Path, ...]
    #: The profile file, when it is not the default one.
    profile_path: Path | None

    @property
    def for_tool(self) -> dict[str, object]:
        """Return the profile with this tool's own overrides."""
        return coerce_profile(self.profile).for_harness(self.entry.public_id)

    def report(
        self,
        state: State,
        files: list[Path] | None = None,
        *,
        old: list[Path] | None = None,
    ) -> ToolReport:
        """Return the row; *old* names the roots that need an update."""
        in_project = INSTRUCTION_FILES[self.entry.public_id].carrier != "anchor"
        commands = [
            inline_command(
                "update",
                harness=self.entry.public_id,
                project=root if in_project else None,
                profile=self.profile_path,
            )
            for root in old or ()
        ]
        return ToolReport(
            self.entry.public_id,
            self.entry.display_name,
            state,
            tuple(str(path) for path in files or ()),
            cut=state == "current"
            and any(CUT_MARK in _block(path) for path in files or ()),
            update=tuple(commands),
        )


def _home_report(tool: _Tool) -> ToolReport:
    """Return the row of a tool whose own instruction file carries the text."""
    root = tool.roots[-1]
    files = profile_anchor_targets(
        tool.entry.package_key, harness_root=root, project_root=None
    )
    blocks = [_block(path) for path in files]
    config = coerce_profile(tool.for_tool).instructions
    holds_text = any(HEADING in block for block in blocks)
    if not for_harness(config, tool.entry.public_id):
        if holds_text:
            return tool.report("old", files, old=[root])
        return tool.report("none")
    wanted = project(tool.for_tool, tool.entry.public_id).standing_instructions
    if blocks and all(wanted in block for block in blocks):
        return tool.report("current", files)
    return tool.report("old", files, old=[root])


def _project_report(tool: _Tool) -> ToolReport:
    """Return the row of a tool that is installed per project."""
    copies = check_user_instructions(tool.entry.package_key, tool.profile)
    if copies:
        files = [Path(copy.target) for copy in copies]
        if all(copy.status == "faithful" for copy in copies):
            return tool.report("current", files)
        return tool.report("old", files, old=[tool.roots[-1]])
    config = coerce_profile(tool.for_tool).instructions
    if not for_harness(config, tool.entry.public_id):
        return tool.report("none")
    names: list[Path] = []
    silent: list[Path] = []
    for root in tool.roots:
        files = profile_anchor_targets(
            tool.entry.package_key, harness_root=None, project_root=root
        )
        named = bool(files) and all(HEADING in _block(path) for path in files)
        names.extend(files)
        silent.extend([] if named else [root])
    return tool.report("old" if silent else "pointer", names, old=silent)


def _report(
    harness_id: str, profile: dict[str, object], profile_path: Path | None
) -> ToolReport:
    entry = get_harness_entry(harness_id)
    roots = tuple(install_roots(entry.package_key))
    if not roots:
        return ToolReport(harness_id, entry.display_name, "not-installed")
    tool = _Tool(entry, profile, roots, profile_path)
    try:
        if INSTRUCTION_FILES[harness_id].carrier == "anchor":
            return _home_report(tool)
        return _project_report(tool)
    except (OSError, install_ledger.LedgerError):
        return tool.report("old", old=[roots[-1]])


def tool_reports(
    profile: dict[str, object], profile_path: Path | None = None
) -> list[ToolReport]:
    """Return one row per tool that reads instructions, in registry order.

    Args:
        profile: The loaded profile, with the instructions' text.
        profile_path: The profile's file, to name in the commands; ``None`` for
            the default one.

    Returns:
        The rows.
    """
    return [_report(harness, profile, profile_path) for harness in INSTRUCTION_FILES]


def _text_notes(config: InstructionsConfig) -> list[str]:
    """Return what the user should know about the text itself."""
    notes = [
        f'instructions.only_for names "{title}", but the text has no such section, so'
        " every tool gets all of it. A section starts with a # heading or a <tag>"
        " alone on its line."
        for title in unknown_titles(config)
    ]
    if token_shaped(config.text):
        notes.append(
            "Your standing instructions seem to hold an access token. Every tool gets"
            " this text, so take the token out and keep it in your secret store."
        )
    return notes


def text_advisories(config: InstructionsConfig) -> list[dict[str, object]]:
    """Return the notes about the text for an install's or update's warnings.

    Args:
        config: The profile's instructions, with their text.

    Returns:
        Advisory entries; none for a text with nothing to point out.
    """
    if not config.text:
        return []
    return [
        {
            "outcome": "advisory",
            "operation": "instructions_text",
            "path": config.path,
            "message": note,
        }
        for note in _text_notes(config)
    ]


_REPEATED: Final[str] = "repeated_instructions"
#: The operations that write a managed block into an instruction file.
_BLOCK_WRITES: Final[frozenset[str]] = frozenset(
    {"sentinel_merge", "user_instructions"}
)


def repeated_text_advisories(
    public_id: str, config: InstructionsConfig, run: MaterializationRun
) -> list[dict[str, object]]:
    """Return a note per file that holds the text outside Apothem's block too.

    Args:
        public_id: The harness the files are for.
        config: The profile's instructions, with their text.
        run: The install or update, whose instruction files are read.

    Returns:
        Advisory entries for the ``warnings`` list.
    """
    if not config.text:
        return []
    notes: list[dict[str, object]] = []
    for item in run.results:
        if item.operation not in _BLOCK_WRITES:
            continue
        path = Path(item.path)
        text = _read(path)
        if digest_in(extract_managed_block(text) or "") is None:
            continue
        count = repeated_paragraphs(config.text, remove_managed_block(text))
        if count:
            what = "a paragraph" if count == 1 else f"{count} paragraphs"
            notes.append(
                {
                    "harness": public_id,
                    "outcome": "advisory",
                    "operation": _REPEATED,
                    "path": str(path),
                    "message": f"{path} holds {what} of your standing instructions"
                    " outside Apothem's block as well. Delete that older copy, so"
                    " the tool reads the text once.",
                }
            )
    return notes


def save_instructions(raw: bytes, profile_path: Path) -> Path:
    """Save *raw* as the user's standing instructions and return the file.

    Args:
        raw: The text, as UTF-8.
        profile_path: The profile, which may name the file.

    Returns:
        The file written.

    Raises:
        _CliUserError: The text cannot be used, or the file cannot be written.
        ProfileValidationError: The profile is missing or not valid; nothing was
            saved.
    """
    config = load_profile_file(profile_path, instructions=False).instructions
    if config.file is None:
        raise _refused(
            "instructions.file is null in the profile, which turns them off",
            f"Run: apothem profile set instructions.file {DEFAULT_FILE}",
        )
    try:
        text = decode(raw)
    except InstructionsFileError as exc:
        raise _refused(exc.reason, exc.fix) from exc
    if not text:
        raise _refused("the text is empty", "Give a file with text in it.")
    if APOTHEM_BLOCK_BEGIN in text or APOTHEM_BLOCK_END in text:
        raise _refused(
            "the text holds an Apothem marker line",
            "Give your own text, not a file Apothem wrote.",
        )
    try:
        path = locate(config.file, profile_path)
    except InstructionsFileError as exc:
        raise _refused(exc.reason, exc.fix) from exc
    try:
        _write_profile_text_safely(path, f"{text}\n", operation="profile_instructions")
    except _CliUserError as exc:
        raise _refused(
            exc.reason,
            f"Check that you can write to {path} and that no link leads it out of your"
            " home folder, or name another file with: apothem profile set"
            " instructions.file PATH",
        ) from exc
    return path


def _refused(reason: str, fix: str) -> _CliUserError:
    return _CliUserError(
        code="instructions.not_saved",
        message="Your standing instructions were not saved.",
        field="instructions",
        reason=reason,
        fix=fix,
    )


_STATE_TEXT: Final[dict[State, str]] = {
    "current": "Have this version",
    "old": "Need an update",
    "pointer": "Read your file, as the project's file asks",
    "none": "Get none of it, as only_for says",
    "not-installed": "Not installed",
}


def show_instructions(
    con: Console,
    fmt: str,
    profile_path: Path,
    profile: dict[str, object],
    saved: Path | None,
) -> None:
    """Print where the text is and which tools have it.

    Args:
        con: The console for plain output.
        fmt: ``plain`` or ``json``.
        profile_path: The profile the text belongs to.
        profile: That profile, loaded, with the instructions' text.
        saved: The file this run wrote, or ``None``.
    """
    config = coerce_profile(profile).instructions
    own_profile = profile_path != resolve_profile_path(None)
    reports = tool_reports(profile, profile_path if own_profile else None)
    notes = _text_notes(config) if config.text else []
    if fmt == "json":
        emit_json(
            {
                "action": "saved" if saved else "report",
                "profile_path": str(profile_path),
                "path": config.path if config.text else None,
                "characters": len(config.text),
                "digest": digest(config.text) if config.text else None,
                "tools": [report.to_dict() for report in reports],
                "warnings": notes,
            }
        )
        return
    if config.text:
        verb = "[green]✓[/] Saved" if saved else "Your standing instructions:"
        con.print(
            f"{verb} [cyan]{escape(config.path)}[/] ({len(config.text):,} characters)"
        )
    else:
        con.print(
            "You have no standing instructions yet. Save the text you want every"
            " assistant to follow with: apothem profile instructions --from FILE"
        )
    for note in notes:
        con.print(f"[yellow]Note:[/] {escape(note)}")
    _print_tools(con, reports, has_text=bool(config.text))


def _print_tools(con: Console, reports: list[ToolReport], *, has_text: bool) -> None:
    """Print the tools by state, then the commands the old ones need."""
    for state, label in _STATE_TEXT.items():
        names = [
            f"{report.name} (cut to its size limit)" if report.cut else report.name
            for report in reports
            if report.state == state
        ]
        if state == "old" and not has_text:
            label = "Still hold an earlier text"
        if names and state != "not-installed" and (has_text or state == "old"):
            con.print(f"  {label}: {', '.join(names)}")
    commands = [command for report in reports for command in report.update]
    if commands:
        con.print("Next:")
        for command in commands:
            con.print(f"  {escape(command)}", soft_wrap=True)
    elif has_text and {report.state for report in reports} == {"not-installed"}:
        con.print("Next: apothem install --harness NAME")
