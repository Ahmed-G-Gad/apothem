#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'src/shipyard/services' 'src/shipyard/cli' 'tests'

cat > 'pyproject.toml' <<'FIXTURE'
[project]
name = "shipyard"
version = "0.4.2"
description = "Small deployment helper for container services."
requires-python = ">=3.10"
dependencies = ["pyyaml>=6"]

[project.scripts]
shipyard = "shipyard.cli.main:run"
FIXTURE

cat > 'src/shipyard/__init__.py' <<'FIXTURE'
from shipyard.config import load_config

__all__ = ["load_config"]
FIXTURE

cat > 'src/shipyard/config.py' <<'FIXTURE'
from pathlib import Path

import yaml

DEFAULT_PATH = Path("shipyard.yaml")


def load_config(path: Path | None = None) -> dict:
    """Read the YAML config file and return it as a dict."""
    target = path or DEFAULT_PATH
    with target.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}
FIXTURE

cat > 'src/shipyard/services/__init__.py' <<'FIXTURE'
FIXTURE

cat > 'src/shipyard/services/deploy.py' <<'FIXTURE'
from shipyard.config import load_config
from shipyard.services.registry import image_ref


def deploy(service: str) -> str:
    cfg = load_config()
    region = cfg.get("region", "us-east-1")
    return f"deploying {image_ref(service)} to {region}"
FIXTURE

cat > 'src/shipyard/services/registry.py' <<'FIXTURE'
from shipyard import config


def image_ref(service: str) -> str:
    settings = config.load_config()
    host = settings.get("registry", "registry.local")
    return f"{host}/{service}:latest"
FIXTURE

cat > 'src/shipyard/services/health.py' <<'FIXTURE'
from shipyard.config import load_config as read_settings


def check(service: str) -> bool:
    timeout = read_settings().get("health_timeout", 5)
    return timeout > 0 and bool(service)
FIXTURE

cat > 'src/shipyard/cli/__init__.py' <<'FIXTURE'
FIXTURE

cat > 'src/shipyard/cli/main.py' <<'FIXTURE'
import sys
from pathlib import Path

from shipyard import load_config
from shipyard.services.deploy import deploy
from shipyard.services.health import check


def run() -> int:
    if len(sys.argv) > 2 and sys.argv[1] == "--config":
        load_config(Path(sys.argv[2]))
    service = sys.argv[-1]
    if not check(service):
        return 1
    print(deploy(service))
    return 0
FIXTURE

cat > 'src/shipyard/logging_setup.py' <<'FIXTURE'
import logging


def configure(level: str = "INFO") -> None:
    # Does not use load_config; level comes from the caller.
    logging.basicConfig(level=level)
FIXTURE

cat > 'tests/test_config.py' <<'FIXTURE'
from pathlib import Path

from shipyard.config import load_config


def test_load_config_reads_yaml(tmp_path: Path) -> None:
    cfg_file = tmp_path / "shipyard.yaml"
    cfg_file.write_text("region: eu-west-1\n", encoding="utf-8")
    assert load_config(cfg_file)["region"] == "eu-west-1"
FIXTURE

cat > 'tests/test_deploy.py' <<'FIXTURE'
from shipyard.services import deploy as deploy_mod


def test_deploy_uses_region(monkeypatch) -> None:
    monkeypatch.setattr(deploy_mod, "load_config", lambda: {"region": "ap-south-1"})
    monkeypatch.setattr(deploy_mod, "image_ref", lambda s: f"reg/{s}")
    assert "ap-south-1" in deploy_mod.deploy("web")
FIXTURE

cat > 'README.md' <<'FIXTURE'
# shipyard

Deploy helper. Settings live in `shipyard.yaml` and are read by
`shipyard.config.load_config`.
FIXTURE
