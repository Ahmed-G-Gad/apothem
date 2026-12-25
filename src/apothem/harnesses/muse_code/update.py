"""Update logic for the muse-code harness adapter."""

from __future__ import annotations

from apothem.harnesses._shared.wrapper_factories import make_update_project
from apothem.harnesses.muse_code.install import install

update = make_update_project(install)
