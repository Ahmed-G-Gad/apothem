"""Save the user's standing instructions, and say which tools hold them.

``apothem profile instructions`` saves the text and prints the report; install
and update use the notice about text a file holds twice.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Final, Literal

import yaml
from rich.console import Console
from rich.markup import escape

from apothem.cli._helpers import _CliUserError, _write_profile_text_safely
from apothem.cli._json_formatter import emit_json
from apothem.harnesses._shared.install_driver_types import MaterializationRun
from apothem.harnesses._shared.install_driver_verify import _profile_anchor_targets
from apothem.harnesses._shared.user_file import still_installed
from apothem.lib import install_ledger
from apothem.lib.harness_instruction_files import INSTRUCTION_FILES
from apothem.lib.harness_materializer import (
    APOTHEM_BLOCK_BEGIN,
    APOTHEM_BLOCK_END,
    extract_managed_block,
    remove_managed_block,
)
from apothem.lib.harness_registry import get_harness_entry
from apothem.lib.profile import token_shaped, validate_profile
from apothem.lib.user_instructions import (
    CUT_MARK,
    DEFAULT_FILE,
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
    "text_notes",
    "tool_reports",
]

#: ``current``: the file holds this version. ``old``: another version, or none
#: yet. ``pointer``: the project's file names the user's own. ``none``: no
#: section is for this tool. ``not-installed``: Apothem is not installed for it.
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

    def to_dict(self) -> dict[str, object]:
        """Return the row for JSON output."""
        return {**asdict(self), "files": list(self.files)}


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def _files(harness_id: str) -> list[Path]:
    """Return the files that carry the text for *harness_id*, as installed."""
    entry = INSTRUCTION_FILES[harness_id]
    if entry.carrier == "copy":
        return [entry.file()]
    package_key = get_harness_entry(harness_id).package_key
    records = install_ledger.read_records(package_key)
    return _profile_anchor_targets(
        package_key, harness_root=Path(records[-1].root), project_root=None
    )


def _report(harness_id: str, config: InstructionsConfig) -> ToolReport:
    registered = get_harness_entry(harness_id)
    name = registered.display_name
    try:
        installed = bool(install_ledger.read_records(registered.package_key))
        installed = installed and still_installed(registered.package_key)
        if not installed:
            return ToolReport(harness_id, name, "not-installed")
        entry = INSTRUCTION_FILES[harness_id]
        if entry.carrier != "anchor" and not entry.takes_copy():
            return ToolReport(harness_id, name, "pointer")
        if not for_harness(config, harness_id):
            return ToolReport(harness_id, name, "none")
        files = _files(harness_id)
    except (OSError, install_ledger.LedgerError):
        return ToolReport(harness_id, name, "old")
    texts = [_read(path) for path in files]
    blocks = [extract_managed_block(text) or "" for text in texts]
    wanted = digest(config.text)
    current = bool(blocks) and all(digest_in(block) == wanted for block in blocks)
    return ToolReport(
        harness_id,
        name,
        "current" if current else "old",
        tuple(str(path) for path in files),
        cut=current and any(CUT_MARK in block for block in blocks),
    )


def tool_reports(config: InstructionsConfig) -> list[ToolReport]:
    """Return one row per tool that reads instructions, in registry order.

    Args:
        config: The profile's instructions, with their text.

    Returns:
        The rows.
    """
    return [_report(harness_id, config) for harness_id in INSTRUCTION_FILES]


def text_notes(config: InstructionsConfig) -> list[str]:
    """Return what the user should know about the text itself."""
    notes = [
        f'instructions.only_for names "{title}", but the text has no such section.'
        for title in unknown_titles(config)
    ]
    if token_shaped(config.text):
        notes.append(
            "The text seems to hold an access token. Every tool gets this text, so"
            " take the token out and keep it in your secret store."
        )
    return notes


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
        profile_path: The profile, which may name the file; it need not exist.

    Returns:
        The file written.

    Raises:
        _CliUserError: The text cannot be used, or the file cannot be written.
        ProfileValidationError: The profile is not valid.
    """
    config = InstructionsConfig()
    if profile_path.exists():
        document = yaml.safe_load(profile_path.read_text(encoding="utf-8")) or {}
        config = validate_profile(document, profile_path=profile_path).instructions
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
    path = locate(config.file, profile_path)
    _write_profile_text_safely(path, f"{text}\n", operation="profile_instructions")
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
    "pointer": "Read your file, which the project's file names",
    "none": "Get none of it, as only_for says",
    "not-installed": "Not installed",
}


def show_instructions(
    con: Console,
    fmt: str,
    profile_path: Path,
    config: InstructionsConfig,
    saved: Path | None,
) -> None:
    """Print where the text is and which tools have it.

    Args:
        con: The console for plain output.
        fmt: ``plain`` or ``json``.
        profile_path: The profile the text belongs to.
        config: The profile's instructions, with their text.
        saved: The file this run wrote, or ``None``.
    """
    reports = tool_reports(config) if config.text else []
    notes = text_notes(config)
    if fmt == "json":
        emit_json(
            {
                "action": "saved" if saved else "report",
                "profile_path": str(profile_path),
                "path": config.path or None,
                "characters": len(config.text),
                "digest": digest(config.text) if config.text else None,
                "tools": [report.to_dict() for report in reports],
                "warnings": notes,
            }
        )
        return
    if not config.text:
        con.print(
            "You have no standing instructions yet. Save the text you want every"
            " assistant to follow with: apothem profile instructions --from FILE"
        )
        return
    verb = "[green]✓[/] Saved" if saved else "Your standing instructions:"
    con.print(
        f"{verb} [cyan]{escape(config.path)}[/] ({len(config.text):,} characters)"
    )
    for note in notes:
        con.print(f"[yellow]Note:[/] {escape(note)}")
    for state, text in _STATE_TEXT.items():
        names = [
            f"{report.name} (cut to its size limit)" if report.cut else report.name
            for report in reports
            if report.state == state
        ]
        if names and state != "not-installed":
            con.print(f"  {text}: {', '.join(names)}")
    states = {report.state for report in reports}
    if "old" in states:
        con.print(
            "Next: apothem update --harness all, with --project PATH for tools"
            " installed in a project."
        )
    elif states == {"not-installed"}:
        con.print("Next: apothem install --harness NAME")
