"""Verify logic for the DeepSeek Harness adapter."""

from __future__ import annotations

from apothem.harnesses._shared.wrapper_factories import make_verify_harness_root

_HARNESS_NAME: str = "deepseek_harness"

verify = make_verify_harness_root(_HARNESS_NAME)
