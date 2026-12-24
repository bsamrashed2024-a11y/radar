"""FRED and ALFRED adapter; requires a user-supplied free API key."""
from __future__ import annotations

import os
import time
from datetime import datetime, timezone
from typing import Any

import httpx


class SourceUnavailable(RuntimeError):
    pass


class FredSource:
    SOURCE_ID = "fred"
    BASE_URL = "https://api.stlouisfed.org/fred"

    def __init__(self, api_key: str | None = None, client: httpx.Client | None = None, timeout: float = 12.0):
        self.api_key = api_key or os.getenv("FRED_API_KEY")
        self.client = client or httpx.Client(timeout=timeout)
        self._owns_client = client is None

    def close(self) -> None:
        if self._owns_client:
            self.client.close()

    def fetch_observations(
        self, series_id: str, *, observation_start: str | None = None,
        observation_end: str | None = None, vintage_date: str | None = None,
    ) -> dict[str, Any]:
        if not self.api_key:
            raise SourceUnavailable("fred_api_key_missing")
        params: dict[str, str] = {
            "series_id": series_id, "api_key": self.api_key,
            "file_type": "json", "sort_order": "asc",
        }
        if observation_start:
            params["observation_start"] = observation_start
        if observation_end:
            params["observation_end"] = observation_end
        if vintage_date:
            # ALFRED vintage selection prevents use of revisions unavailable at the
            # historical decision date. FRED returns real-time metadata per row.
            params["realtime_start"] = vintage_date
            params["realtime_end"] = vintage_date
        started = time.perf_counter()
        try:
            response = self.client.get(f"{self.BASE_URL}/series/observations", params=params)
            latency_ms = (time.perf_counter() - started) * 1000
            if response.status_code == 429:
                raise SourceUnavailable("fred_rate_limited")
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            raise SourceUnavailable(f"fred_request_failed:http_status_{status}") from exc
        except (httpx.HTTPError, ValueError) as exc:
            raise SourceUnavailable(f"fred_request_failed:{type(exc).__name__}") from exc
        observations = []
        for row in payload.get("observations", []):
            raw = row.get("value")
            try:
                value = float(raw)
            except (TypeError, ValueError):
                continue
            observations.append({
                "observation_date": row.get("date"),
                "value": value,
                "realtime_start": row.get("realtime_start"),
                "realtime_end": row.get("realtime_end"),
                "is_revised": False,  # revision history is represented by ALFRED vintage boundaries, not inferred from release lag
            })
        return {
            "source_id": self.SOURCE_ID, "series_id": series_id,
            "received_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
            "fetch_latency_ms": round(latency_ms, 3),
            "observations": observations,
        }
