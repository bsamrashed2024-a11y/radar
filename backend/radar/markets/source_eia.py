"""EIA v2 adapter. Requires an EIA API key and explicit series query mapping."""
from __future__ import annotations

import math
import os
import time
from datetime import datetime, timezone
from typing import Any

import httpx


class SourceUnavailable(RuntimeError):
    pass


class EiaSource:
    SOURCE_ID = "eia"
    BASE_URL = "https://api.eia.gov/v2"

    # EIA v2 routes and facets are explicit so a series is never guessed from
    # a ticker symbol. Extend this map only after validating the official schema.
    SERIES = {
        "PET.WCESTUS1.W": {
            "route": "seriesid/PET.WCESTUS1.W",
            "params": {},
        },
        "PET.WGTSTUS1.W": {
            "route": "seriesid/PET.WGTSTUS1.W",
            "params": {},
        },
        "PET.WDISTUS1.W": {
            "route": "seriesid/PET.WDISTUS1.W",
            "params": {},
        },
        "PET.WCRFPUS2.W": {
            "route": "seriesid/PET.WCRFPUS2.W",
            "params": {},
        },
        "NG.NW2_EPG0_SWO_R48_BCF.W": {
            "route": "seriesid/NG.NW2_EPG0_SWO_R48_BCF.W",
            "params": {},
        },
        "PET.RWTC.D": {
            "route": "seriesid/PET.RWTC.D",
            "params": {},
        },
        "PET.RBRTE.D": {
            "route": "seriesid/PET.RBRTE.D",
            "params": {},
        },
        "NG.RNGWHHD.D": {
            "route": "seriesid/NG.RNGWHHD.D",
            "params": {},
        },
    }

    # EIA v2 returns compact unit codes for these series. Keep aliases
    # series-specific and normalize only to the registry's canonical units.
    EXPECTED_UNITS = {
        "PET.WCESTUS1.W": ("thousand barrels", {"thousand barrels", "mbbl"}),
        "PET.WGTSTUS1.W": ("thousand barrels", {"thousand barrels", "mbbl"}),
        "PET.WDISTUS1.W": ("thousand barrels", {"thousand barrels", "mbbl"}),
        "PET.WCRFPUS2.W": ("thousand barrels per day", {"thousand barrels per day", "mbbl/d"}),
        "NG.NW2_EPG0_SWO_R48_BCF.W": ("billion cubic feet", {"billion cubic feet", "bcf"}),
        "PET.RWTC.D": ("USD/barrel", {"dollars per barrel", "usd per barrel", "$/bbl"}),
        "PET.RBRTE.D": ("USD/barrel", {"dollars per barrel", "usd per barrel", "$/bbl"}),
        "NG.RNGWHHD.D": ("USD/MMBtu", {"dollars per million btu", "usd per mmbtu", "$/mmbtu"}),
    }

    def __init__(self, api_key: str | None = None, client: httpx.Client | None = None, timeout: float = 12.0):
        self.api_key = api_key if api_key is not None else os.getenv("EIA_API_KEY")
        self.client = client or httpx.Client(timeout=timeout)
        self._owns_client = client is None

    def close(self) -> None:
        if self._owns_client:
            self.client.close()

    def fetch_series(self, series_id: str) -> dict[str, Any]:
        if not self.api_key:
            raise SourceUnavailable("eia_api_key_missing")
        mapping = self.SERIES.get(series_id)
        if mapping is None:
            raise SourceUnavailable(f"eia_series_mapping_required:{series_id}")
        params = dict(mapping["params"])
        params["api_key"] = self.api_key
        started = time.perf_counter()
        try:
            response = self.client.get(f"{self.BASE_URL}/{mapping['route']}", params=params)
            latency_ms = (time.perf_counter() - started) * 1000
            if response.status_code == 429:
                raise SourceUnavailable("eia_rate_limited")
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            # HTTPX exceptions retain the full request URL, including api_key.
            raise SourceUnavailable(f"eia_request_failed:http_status_{status}") from None
        except (httpx.HTTPError, ValueError) as exc:
            raise SourceUnavailable(f"eia_request_failed:{type(exc).__name__}") from None
        if not isinstance(payload, dict) or "error" in payload:
            raise SourceUnavailable("eia_invalid_response:payload")
        response_data = payload.get("response")
        if not isinstance(response_data, dict):
            raise SourceUnavailable("eia_invalid_response:response")
        rows = response_data.get("data")
        if not isinstance(rows, list):
            raise SourceUnavailable("eia_invalid_response:data")
        observations = []
        for row in rows:
            if not isinstance(row, dict):
                continue
            try:
                value = float(row["value"])
            except (KeyError, TypeError, ValueError):
                continue
            if not math.isfinite(value):
                continue
            period = row.get("period")
            try:
                observation_date = datetime.strptime(period, "%Y-%m-%d").date().isoformat()
            except (TypeError, ValueError):
                raise SourceUnavailable("eia_invalid_observation_period") from None
            if observation_date != period:
                raise SourceUnavailable("eia_invalid_observation_period")
            canonical_unit, accepted_units = self.EXPECTED_UNITS[series_id]
            provider_unit = row.get("units")
            normalized_unit = " ".join(str(provider_unit or "").strip().casefold().split())
            if normalized_unit not in accepted_units:
                # Report the provider's observed unit for diagnosis without exposing
                # request URLs, credentials, or arbitrary control characters.
                diagnostic_unit = " ".join(str(provider_unit or "<missing>").split())[:80]
                raise SourceUnavailable(
                    f"eia_unit_mismatch:{series_id}:provider_unit={diagnostic_unit!r}"
                )
            observations.append({
                "observation_date": observation_date,
                "value": value,
                "unit": canonical_unit,
            })
        received_at = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
        for observation in observations:
            observation["received_at"] = received_at
        return {
            "source_id": self.SOURCE_ID, "series_id": series_id,
            "received_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
            "fetch_latency_ms": round(latency_ms, 3), "observations": observations,
        }
