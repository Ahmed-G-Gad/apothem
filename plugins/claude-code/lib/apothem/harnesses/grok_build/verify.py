"""Verify logic for the Grok Build harness adapter."""

from __future__ import annotations

from apothem.harnesses._shared.wrapper_factories import make_verify_project

_HARNESS_NAME: str = "grok_build"

verify = make_verify_project(_HARNESS_NAME)
