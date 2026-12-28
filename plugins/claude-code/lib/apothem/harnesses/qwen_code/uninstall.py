"""Uninstall logic for the qwen-code harness adapter."""

from __future__ import annotations

import json
from typing import Any

from apothem.harnesses._shared.wrapper_factories import make_native_config_uninstall
from apothem.harnesses.qwen_code.materializer import (
    CO_AUTHOR_SWITCHES,
    drop_co_author_switches,
    materialize_native_config,
)

_HARNESS_NAME: str = "qwen_code"


def _config_without_record(profile: dict[str, Any]) -> str:
    """Render the values to take as Apothem's where no ownership is recorded.

    The co-author switches are left out: every install that writes them
    records it, so without that record they are the user's own, even when
    they equal Apothem's.
    """
    config: dict[str, Any] = json.loads(materialize_native_config(profile))
    drop_co_author_switches(config, CO_AUTHOR_SWITCHES)
    return json.dumps(config, indent=2, ensure_ascii=False) + "\n"


# The native ``settings.json`` is rendered by the materializer rather than the
# manifest, so it is cleaned surgically: only the entries the install ledger
# records as Apothem's (the co-author switches and MCP servers it wrote) and
# Apothem's hook handlers are stripped from the parsed user JSON — user
# keys, user MCP servers and non-Apothem hooks survive — and the file is
# deleted only when Apothem created it and nothing user-authored remains.
# The pre-mutation file is copied into the Apothem backup root; no whole-file
# ``.bak`` sibling is left beside the user's file. The manifest support
# subtree is then cleaned child-by-child by the shared driver.
uninstall = make_native_config_uninstall(_HARNESS_NAME, _config_without_record)
