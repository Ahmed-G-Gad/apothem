#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

cat > 'pyproject.toml' <<'FIXTURE'
[project]
name = "weather-api"
version = "0.3.0"
description = "Client for the internal weather service."
requires-python = ">=3.10"
dependencies = ["httpx>=0.27"]

[project.optional-dependencies]
dev = ["pytest>=8"]

[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[tool.setuptools.packages.find]
where = ["src"]
FIXTURE

cat > 'README.md' <<'FIXTURE'
# weather-api

Python client for our weather service.

## Endpoints

| Method | Path                     | Returns                          |
|--------|--------------------------|----------------------------------|
| GET    | /v1/forecast?city=NAME   | 5-day forecast for a city (JSON) |
| GET    | /v1/alerts?region=CODE   | Active weather alerts (JSON)     |

The base URL is read from the `WEATHER_API_URL` environment variable.

## Usage

```python
from weather_api.client import WeatherClient

client = WeatherClient()
client.forecast("Lisbon")
client.alerts("EU-SW")
```
FIXTURE

mkdir -p 'src/weather_api'
cat > 'src/weather_api/__init__.py' <<'FIXTURE'
"""Client for the internal weather service."""

from weather_api.client import WeatherClient

__all__ = ["WeatherClient"]
FIXTURE

cat > 'src/weather_api/client.py' <<'FIXTURE'
"""Thin HTTP client over the weather service endpoints."""

from __future__ import annotations

import os
from typing import Any

import httpx

DEFAULT_BASE_URL = "http://localhost:8080"


class WeatherClient:
    def __init__(self, base_url: str | None = None, timeout: float = 10.0) -> None:
        self.base_url = base_url or os.environ.get("WEATHER_API_URL", DEFAULT_BASE_URL)
        self._http = httpx.Client(base_url=self.base_url, timeout=timeout)

    def forecast(self, city: str) -> dict[str, Any]:
        """Return the 5-day forecast for a city."""
        resp = self._http.get("/v1/forecast", params={"city": city})
        resp.raise_for_status()
        return resp.json()

    def alerts(self, region: str) -> list[dict[str, Any]]:
        """Return active weather alerts for a region code."""
        resp = self._http.get("/v1/alerts", params={"region": region})
        resp.raise_for_status()
        return resp.json()["alerts"]
FIXTURE

cat > 'src/weather_api/models.py' <<'FIXTURE'
"""Shapes returned by the weather service."""

from __future__ import annotations

from typing import TypedDict


class DailyForecast(TypedDict):
    date: str
    high_c: float
    low_c: float
    summary: str


class Forecast(TypedDict):
    city: str
    days: list[DailyForecast]


class Alert(TypedDict):
    id: str
    region: str
    severity: str
    headline: str
    expires: str
FIXTURE

mkdir -p 'tests'
cat > 'tests/test_client.py' <<'FIXTURE'
import httpx

from weather_api.client import WeatherClient


def _client(handler):
    client = WeatherClient(base_url="http://test")
    client._http = httpx.Client(base_url="http://test", transport=httpx.MockTransport(handler))
    return client


def test_forecast_passes_city():
    def handler(request):
        assert request.url.params["city"] == "Lisbon"
        return httpx.Response(200, json={"city": "Lisbon", "days": []})

    assert _client(handler).forecast("Lisbon")["city"] == "Lisbon"


def test_alerts_unwraps_list():
    def handler(request):
        return httpx.Response(200, json={"alerts": [{"id": "a1"}]})

    assert _client(handler).alerts("EU-SW") == [{"id": "a1"}]
FIXTURE
