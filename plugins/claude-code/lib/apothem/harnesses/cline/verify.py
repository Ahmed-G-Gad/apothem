"""Verify logic for the cline harness adapter."""

from __future__ import annotations

from apothem.harnesses._shared.wrapper_factories import make_verify_harness_root
from apothem.harnesses.cline.install import harness_root

_HARNESS_NAME: str = "cline"

verify = make_verify_harness_root(_HARNESS_NAME, root_of=harness_root)
