"""Update logic for the Grok Build harness adapter."""

from __future__ import annotations

from apothem.harnesses._shared.wrapper_factories import make_update_project
from apothem.harnesses.grok_build.install import install

update = make_update_project(install)
