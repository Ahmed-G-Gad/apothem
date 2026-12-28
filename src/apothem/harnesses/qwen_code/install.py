"""Install logic for the qwen-code harness adapter."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from apothem.harnesses._shared.install_driver_ownership import current_target
from apothem.harnesses._shared.wrapper_factories import make_native_config_install
from apothem.harnesses.qwen_code.materializer import (
    CO_AUTHOR_PATH,
    CO_AUTHOR_SWITCHES,
    drop_co_author_switches,
    materialize_native_config,
)
from apothem.lib import lenient_json

_HARNESS_NAME: str = "qwen_code"
_HARNESS_ID: str = "qwen-code"


def _read_settings(config_path: Path) -> dict[str, Any]:
    """Return the settings at *config_path*, empty when there are none.

    A file that cannot be read or parsed also reads as empty: the merge that
    follows refuses it and reports why.
    """
    try:
        text = config_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return {}
    parsed: object
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        try:
            parsed = lenient_json.loads(text)
        except lenient_json.LenientJSONError:
            return {}
    return parsed if isinstance(parsed, dict) else {}


def _operator_switches(config_path: Path) -> tuple[str, ...]:
    """Return the co-author switches the user set in *config_path*.

    A value there is the user's unless the install record shows Apothem
    wrote that same value. The older form, one boolean for both switches, is
    the user's setting for each of them. A null holds no setting.
    """
    section, key = CO_AUTHOR_PATH
    general = _read_settings(config_path).get(section)
    held = general.get(key) if isinstance(general, dict) else None
    if held is None:
        return ()
    if not isinstance(held, dict):
        return CO_AUTHOR_SWITCHES
    recorded = current_target(_HARNESS_NAME, config_path.parent, config_path)
    owned = {
        entry.path: entry.value
        for entry in (recorded.owned if recorded is not None else None) or ()
        if entry.kind == "key"
    }
    return tuple(
        name
        for name in CO_AUTHOR_SWITCHES
        if held.get(name) is not None
        and owned.get((*CO_AUTHOR_PATH, name)) != held[name]
    )


def render_config(config_path: Path, profile: dict[str, Any]) -> str:
    """Render the ``settings.json`` that an install writes.

    A co-author switch that the user set is left out. The merge then neither
    changes it nor records it as Apothem's, and an uninstall leaves it.

    Args:
        config_path: The user's ``settings.json``, which may not exist.
        profile: The shared profile.

    Returns:
        The JSON text, ending with a newline.
    """
    config: dict[str, Any] = json.loads(materialize_native_config(profile))
    drop_co_author_switches(config, _operator_switches(config_path))
    return json.dumps(config, indent=2, ensure_ascii=False) + "\n"


install = make_native_config_install(
    _HARNESS_NAME,
    materialize_native_config,
    harness_id=_HARNESS_ID,
    render_tokens=True,
    support_profile=True,
    materialize_at=render_config,
)
