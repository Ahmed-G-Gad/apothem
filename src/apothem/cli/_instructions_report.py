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
from apothem.cli._ledger_state import ledger_problem
from apothem.harnesses._shared.install_driver_types import MaterializationRun
from apothem.harnesses._shared.install_driver_verify import (
    block_carries,
    profile_anchor_targets,
)
from apothem.harnesses._shared.user_file import still_installed
from apothem.harnesses._shared.user_instructions_copy import (
    check_user_instructions,
    leftover_copy,
)
from apothem.lib import install_ledger
from apothem.lib.harness_instruction_files import INSTRUCTION_FILES
from apothem.lib.harness_materializer import (
    APOTHEM_BLOCK_BEGIN,
    APOTHEM_BLOCK_END,
    extract_managed_block,
    remove_managed_block,
)
from apothem.lib.harness_registry import HarnessRegistryEntry, get_harness_entry
from apothem.lib.next_command import command_parts, inline_command
from apothem.lib.private_folder import active_roots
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
#: the text has nothing for this tool. ``unread``: no file the tool loads could
#: be written, as for OpenClaw without a workspace. ``leftover``: Apothem is not installed for
#: it, but a private copy is still there. ``not-installed``: neither is.
State = Literal[
    "current", "old", "pointer", "none", "unread", "leftover", "not-installed"
]


@dataclass(frozen=True)
class ToolReport:
    """One tool's copy of the instructions."""

    harness: str
    name: str
    state: State
    files: tuple[str, ...] = ()
    #: The tool's size limit left part of the text out.
    cut: bool = False
    #: The commands that bring an ``old`` or ``unread`` tool up to date, or take a ``leftover``
    #: copy out.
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
        return ToolReport(
            self.entry.public_id,
            self.entry.display_name,
            state,
            tuple(str(path) for path in files or ()),
            cut=state == "current"
            and any(CUT_MARK in _block(path) for path in files or ()),
            update=tuple(self._update(root) for root in old or ()),
        )

    def _update(self, root: Path) -> str:
        """Return the command that updates the install in *root*."""
        file = INSTRUCTION_FILES[self.entry.public_id]
        in_home = file.carrier == "anchor"
        command, words = command_parts(
            "update",
            harness=self.entry.public_id,
            project=None if in_home else root,
            profile=self.profile_path,
        )
        extra = [words] if words else []
        if in_home and file.root_variable and file.moved(root):
            extra.append(f"{file.root_variable} set to {root}")
        return f"{command} with {' and '.join(extra)}" if extra else command


def _home_report(tool: _Tool) -> ToolReport:
    """Return the row of a tool whose own instruction file carries the text."""
    key, harness_id = tool.entry.package_key, tool.entry.public_id
    config = coerce_profile(tool.for_tool).instructions
    nothing = not for_harness(config, harness_id)
    files: list[Path] = []
    old: list[Path] = []
    named = False
    for root in tool.roots:
        anchors = profile_anchor_targets(key, harness_root=root, project_root=None)
        files.extend(anchors)
        blocks = [_block(path) for path in anchors]
        wanted = project(tool.for_tool, harness_id, root).standing_instructions.strip()
        if nothing:
            held = not any(HEADING in block for block in blocks)
        else:
            held = bool(blocks) and all(
                block_carries(key, block, wanted) for block in blocks
            )
        old.extend([] if held else [root])
        named = named or digest_in(wanted) is None
    if old:
        return tool.report("old", files, old=old)
    if nothing:
        return tool.report("none")
    loaded = INSTRUCTION_FILES[harness_id].file().name
    if loaded not in {path.name for path in files}:
        return tool.report("unread", files, old=[tool.roots[-1]])
    return tool.report("pointer" if named else "current", files)


def _project_report(tool: _Tool) -> ToolReport:
    """Return the row of a tool that is installed per project.

    Its private copy counts, and so does the line in each project's file.
    """
    key = tool.entry.package_key
    config = coerce_profile(tool.for_tool).instructions
    wanted = bool(for_harness(config, tool.entry.public_id))
    copies = check_user_instructions(key, tool.profile)
    held = [Path(copy.target) for copy in copies]
    named: list[Path] = []
    old: list[Path] = []
    for root in tool.roots:
        files = profile_anchor_targets(key, harness_root=None, project_root=root)
        says = [HEADING in _block(path) for path in files]
        if files and (all(says) if wanted else not any(says)):
            named.extend(files)
        else:
            old.append(root)
            held.extend(files)
    if not old and any(copy.status != "faithful" for copy in copies):
        old = [tool.roots[-1]]
    if old:
        return tool.report("old", held, old=old)
    if not wanted:
        return tool.report("none")
    return tool.report("current", held) if copies else tool.report("pointer", named)


def _report(
    harness_id: str, profile: dict[str, object], profile_path: Path | None
) -> ToolReport:
    entry = get_harness_entry(harness_id)
    roots = tuple(active_roots(entry.package_key))
    if not roots:
        left = leftover_copy(entry.package_key)
        # True here means that the install record cannot be read (_record_notes).
        if left is None or still_installed(entry.package_key):
            return ToolReport(harness_id, entry.display_name, "not-installed")
        take_out = inline_command("uninstall", harness=harness_id, project=Path())
        return ToolReport(
            harness_id, entry.display_name, "leftover", (str(left),), update=(take_out,)
        )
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


def _record_notes() -> list[str]:
    """Return a note for each tool whose install record cannot be read."""
    problems = (
        (harness, ledger_problem(harness, writing=False))
        for harness in INSTRUCTION_FILES
    )
    return [
        f"Apothem cannot tell whether {get_harness_entry(harness).display_name} has"
        f" your text. {problem.reason} {problem.fix}"
        for harness, problem in problems
        if problem is not None
    ]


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
    written = [item.path for item in run.results if item.operation in _BLOCK_WRITES]
    for path in map(Path, dict.fromkeys(written)):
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
            f"Check that you can write to {path} and that it is a file, not a link. To"
            " keep the text elsewhere, name that file with: apothem profile set"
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
    "unread": "Load none of it yet, as no workspace has Apothem's rules file",
    "leftover": "Not installed any more, but a copy is still there",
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
    notes = (_text_notes(config) if config.text else []) + _record_notes()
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
    elif config.file is None:
        con.print(
            "Your standing instructions are off: instructions.file is null in the"
            " profile. To use them, run: apothem profile set instructions.file"
            f" {DEFAULT_FILE}"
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
        shown = state in {"old", "leftover"} or (has_text and state != "not-installed")
        if names and shown:
            con.print(f"  {label}: {', '.join(names)}")
    commands = [command for report in reports for command in report.update]
    if commands:
        con.print("Next:")
        for command in commands:
            con.print(f"  {escape(command)}", soft_wrap=True)
    elif has_text and {report.state for report in reports} == {"not-installed"}:
        con.print("Next: apothem install --harness NAME")
