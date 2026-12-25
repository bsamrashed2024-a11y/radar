"""FRED and ALFRED adapter; requires a user-supplied free API key."""
from __future__ import annotations

import math
import os
import re
import time
from datetime import date, datetime, timedelta, timezone
from typing import Any

import httpx


class SourceUnavailable(RuntimeError):
    pass


class FredSource:
    SOURCE_ID = "fred"
    BASE_URL = "https://api.stlouisfed.org/fred"
    VINTAGE_BATCH_SIZE = 500

    def __init__(self, api_key: str | None = None, client: httpx.Client | None = None, timeout: float = 12.0):
        self.api_key = api_key if api_key is not None else os.getenv("FRED_API_KEY")
        self.client = client or httpx.Client(timeout=timeout)
        self._owns_client = client is None

    def close(self) -> None:
        if self._owns_client:
            self.client.close()

    def _fetch_pages(self, endpoint: str, params: dict[str, str],
                     collection_key: str, limit: int) -> tuple[list, int]:
        items: list = []
        offset = 0
        total_count = None
        while True:
            query = {**params, "limit": str(limit), "offset": str(offset)}
            try:
                response = self.client.get(f"{self.BASE_URL}/{endpoint}", params=query)
                if response.status_code == 429:
                    raise SourceUnavailable("fred_rate_limited")
                response.raise_for_status()
                payload = response.json()
            except SourceUnavailable:
                raise
            except httpx.HTTPStatusError as exc:
                status = exc.response.status_code
                # HTTPX exceptions retain the full request URL, including api_key.
                raise SourceUnavailable(f"fred_request_failed:http_status_{status}") from None
            except (httpx.HTTPError, ValueError, TypeError) as exc:
                # Do not leak query parameters from chained request exceptions.
                raise SourceUnavailable(f"fred_request_failed:{type(exc).__name__}") from None

            if not isinstance(payload, dict) or "error_code" in payload or "error_message" in payload:
                raise SourceUnavailable("fred_invalid_response:payload")
            if collection_key not in payload or not isinstance(payload[collection_key], list):
                raise SourceUnavailable(f"fred_invalid_response:{collection_key}")
            page = payload[collection_key]
            if collection_key == "observations" and any(not isinstance(item, dict) for item in page):
                raise SourceUnavailable(f"fred_invalid_response:{collection_key}_row")
            items.extend(page)
            try:
                total_count = int(payload.get("count", len(items)))
            except (TypeError, ValueError) as exc:
                raise SourceUnavailable("fred_invalid_response:count") from exc
            if total_count < 0 or total_count < len(items):
                raise SourceUnavailable("fred_invalid_response:count")
            if not page:
                if len(items) < total_count:
                    raise SourceUnavailable("fred_incomplete_response")
                break
            if len(items) >= total_count:
                break
            offset += len(page)
        return items, total_count if total_count is not None else len(items)

    @staticmethod
    def _parse_numeric(value: Any) -> float | None:
        try:
            parsed = float(value)
        except (TypeError, ValueError):
            return None
        return parsed if math.isfinite(parsed) else None

    @classmethod
    def _expand_vintage_rows(cls, series_id: str, rows: list[dict],
                             received_at: str) -> list[dict]:
        """Expand ALFRED's dynamic SERIESID_YYYYMMDD JSON fields to one row per vintage."""
        prefixes = (f"{series_id}_", f"_{series_id}_")
        expanded: list[dict] = []
        for row in rows:
            observation_date = row.get("date") or row.get("observation_date")
            if not observation_date:
                continue
            vintage_values: list[tuple[str, float]] = []
            for key, raw_value in row.items():
                suffix = None
                for prefix in prefixes:
                    if key.startswith(prefix):
                        suffix = key[len(prefix):]
                        break
                if not suffix:
                    continue
                if re.fullmatch(r"\d{8}", suffix):
                    vintage_date = f"{suffix[:4]}-{suffix[4:6]}-{suffix[6:]}"
                elif re.fullmatch(r"\d{4}-\d{2}-\d{2}", suffix):
                    vintage_date = suffix
                else:
                    continue
                value = cls._parse_numeric(raw_value)
                if value is not None:
                    vintage_values.append((vintage_date, value))

            # Standard output_type=1 / point-in-time responses use a value field.
            if not vintage_values and row.get("value") is not None:
                value = cls._parse_numeric(row.get("value"))
                vintage_start = row.get("realtime_start")
                if value is not None and vintage_start:
                    vintage_values.append((vintage_start, value))

            vintage_values.sort(key=lambda item: item[0])
            for index, (vintage_start, value) in enumerate(vintage_values):
                if index + 1 < len(vintage_values):
                    next_date = date.fromisoformat(vintage_values[index + 1][0])
                    vintage_end = (next_date - timedelta(days=1)).isoformat()
                else:
                    # A vintage remains valid until a later revision for this
                    # observation arrives; the repository closes it then.
                    vintage_end = "9999-12-31"
                expanded.append({
                    "observation_date": observation_date,
                    "value": value,
                    "realtime_start": vintage_start,
                    "realtime_end": vintage_end,
                    "is_revised": False,
                    "received_at": received_at,
                })
        return expanded

    def fetch_observations(
        self, series_id: str, *, observation_start: str | None = None,
        observation_end: str | None = None, vintage_date: str | None = None,
        include_vintages: bool = False, vintage_start: str | None = None,
    ) -> dict[str, Any]:
        if not self.api_key:
            raise SourceUnavailable("fred_api_key_missing")

        started = time.perf_counter()

        if include_vintages and not vintage_date:
            # ALFRED's vintagedates endpoint provides the actual release dates.
            # output_type=3 plus vintage_dates returns dynamic SERIESID_YYYYMMDD
            # fields; parsing those fields avoids mistaking query-window dates
            # for actual release dates and prevents look-ahead bias.
            vintage_params = {
                "series_id": series_id,
                "api_key": self.api_key,
                "file_type": "json",
                "realtime_start": vintage_start or "1776-07-04",
                "realtime_end": "9999-12-31",
                "sort_order": "asc",
            }
            vintage_dates, _ = self._fetch_pages(
                "series/vintagedates", vintage_params, "vintage_dates", 10000
            )
            raw_vintage_rows: list[dict] = []
            for start in range(0, len(vintage_dates), self.VINTAGE_BATCH_SIZE):
                batch = [str(value) for value in vintage_dates[start:start + self.VINTAGE_BATCH_SIZE]]
                observation_params = {
                    "series_id": series_id,
                    "api_key": self.api_key,
                    "file_type": "json",
                    "sort_order": "asc",
                    "output_type": "3",
                    "vintage_dates": ",".join(batch),
                }
                if observation_start:
                    observation_params["observation_start"] = observation_start
                if observation_end:
                    observation_params["observation_end"] = observation_end
                rows, _ = self._fetch_pages(
                    "series/observations", observation_params, "observations", 100000
                )
                raw_vintage_rows.extend(rows)
            received_at = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
            observations = self._expand_vintage_rows(series_id, raw_vintage_rows, received_at)
            vintage_history = True
        else:
            params: dict[str, str] = {
                "series_id": series_id,
                "api_key": self.api_key,
                "file_type": "json",
                "sort_order": "asc",
            }
            if observation_start:
                params["observation_start"] = observation_start
            if observation_end:
                params["observation_end"] = observation_end
            if vintage_date:
                params["realtime_start"] = vintage_date
                params["realtime_end"] = vintage_date
            rows, _ = self._fetch_pages(
                "series/observations", params, "observations", 100000
            )
            received_at = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
            observations = []
            for row in rows:
                value = self._parse_numeric(row.get("value"))
                if value is None:
                    continue
                observations.append({
                    "observation_date": row.get("date"),
                    "value": value,
                    "realtime_start": row.get("realtime_start"),
                    "realtime_end": row.get("realtime_end"),
                    "is_revised": False,
                    "received_at": received_at,
                })
            vintage_history = False

        latency_ms = (time.perf_counter() - started) * 1000
        return {
            "source_id": self.SOURCE_ID,
            "series_id": series_id,
            "received_at": received_at,
            "fetch_latency_ms": round(latency_ms, 3),
            "observations": observations,
            "vintage_history": vintage_history,
            "records_available": len(observations),
        }
