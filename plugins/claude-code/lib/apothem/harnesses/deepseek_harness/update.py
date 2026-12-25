"""Update logic for the DeepSeek Harness adapter."""

from __future__ import annotations

from apothem.harnesses._shared.wrapper_factories import make_update
from apothem.harnesses.deepseek_harness.install import install

update = make_update(install)
