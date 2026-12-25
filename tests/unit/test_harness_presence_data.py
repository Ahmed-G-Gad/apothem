"""``harness-presence.yaml`` stays complete, pinned and free of shared folders.

The data decides which harness an install skips, so each entry must exist,
carry at least one probe, name only paths its harness's pin documents, and
never use a folder another tool or Apothem itself writes as a signal.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from apothem.lib.harness_registry import SUPPORTED_HARNESS_IDS, get_harness_entry
from apothem.lib.harness_registry_data import SHARED_ROOTS
from apothem.lib.tool_presence import PresenceSpec, presence_table

_HARNESSES = Path(__file__).resolve().parents[2] / "src" / "apothem" / "harnesses"

#: Folders no probe may use: shared between tools, or written by Apothem.
_FORBIDDEN = ("~/.gemini", "~/.agents", "~/.config/apothem")


def _paths(spec: PresenceSpec) -> list[str]:
    return [
        *(path for paths in spec.app_paths.values() for path in paths),
        *(home.default for home in spec.config_homes),
    ]


def _pin_text(harness_id: str) -> str:
    package = get_harness_entry(harness_id).package_key
    return (_HARNESSES / package / "STANDARD-CONVENTION-PIN.md").read_text(
        encoding="utf-8"
    )


def test_keys_equal_the_registry() -> None:
    assert list(presence_table()) == list(SUPPORTED_HARNESS_IDS)


@pytest.mark.parametrize("harness_id", SUPPORTED_HARNESS_IDS)
def test_every_entry_has_a_probe_or_is_not_applicable(harness_id: str) -> None:
    spec = presence_table()[harness_id]
    if spec.not_applicable:
        assert not spec.clarify, "rule 1 of the data file settles a not-applicable gate"
        assert not spec.executables
        assert not _paths(spec)
        return
    assert spec.executables or spec.config_homes or any(spec.app_paths.values())


@pytest.mark.parametrize("harness_id", SUPPORTED_HARNESS_IDS)
def test_no_entry_uses_a_shared_or_apothem_folder(harness_id: str) -> None:
    shared = {root.path.rstrip("/") for root in SHARED_ROOTS}
    for path in _paths(presence_table()[harness_id]):
        normalized = path.replace("\\", "/").rstrip("/")
        assert normalized not in _FORBIDDEN, f"{harness_id}: {path}"
        assert normalized not in shared, f"{harness_id}: {path} is a shared root"
        assert not normalized.startswith(("~/.agents/", "~/.config/apothem/"))


@pytest.mark.parametrize("harness_id", SUPPORTED_HARNESS_IDS)
def test_a_note_states_a_limit_the_pin_records(harness_id: str) -> None:
    spec = presence_table()[harness_id]
    if spec.clarify:
        assert spec.clarify.startswith("Limit: "), harness_id
        section = _pin_text(harness_id).partition("## Tool Presence Signals\n")[2]
        assert "\n- Limit: " in section.partition("\n## ")[0], harness_id
    elif not spec.executables:
        assert spec.not_applicable, harness_id


@pytest.mark.parametrize("harness_id", SUPPORTED_HARNESS_IDS)
def test_every_path_and_executable_appears_in_the_pin(harness_id: str) -> None:
    """Never an invented path: each one is written in the harness's pin."""
    spec = presence_table()[harness_id]
    pin = _pin_text(harness_id)
    for path in _paths(spec):
        assert path in pin, f"{harness_id}: {path} is not in its pin"
    for name in spec.executables:
        # The exact name as a command in code formatting: `name` or
        # `name <args>`, never a longer word such as `opencode.ai`.
        command = re.compile(rf"`{re.escape(name)}(?: [^`\n]*)?`")
        assert command.search(pin), f"{harness_id}: executable {name} is not in its pin"
    for home in spec.config_homes:
        if home.env:
            assert home.env in pin, f"{harness_id}: {home.env} is not in its pin"


def test_glm_is_never_gated() -> None:
    assert presence_table()["glm"].not_applicable
