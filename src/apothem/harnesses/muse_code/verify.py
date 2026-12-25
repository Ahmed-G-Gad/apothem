"""Verify logic for the muse-code harness adapter."""

from __future__ import annotations

from apothem.harnesses._shared.wrapper_factories import make_verify_project

_HARNESS_NAME: str = "muse_code"

verify = make_verify_project(_HARNESS_NAME)
