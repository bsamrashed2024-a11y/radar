"""Persistent per-(source, instrument) health metrics."""
from __future__ import annotations

import json
import math
import sqlite3
from datetime import date, datetime, timezone

from radar.markets.market_normalizer import normalize_observation


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


class MarketHealth:
    def __init__(self, conn: sqlite3.Connection, sample_limit: int = 100):
        if sample_limit < 1 or sample_limit > 1000:
            raise ValueError("sample_limit_out_of_range")
        self.conn = conn
        self.sample_limit = sample_limit

    def update_metrics(self, source_id: str, instrument_id: str) -> dict:
        rows = self.conn.execute(
            """SELECT data_age_seconds, fetch_latency_ms, received_at, source_ts,
                      observation_date, sample_type
               FROM (
                 SELECT data_age_seconds, fetch_latency_ms, received_at, NULL AS source_ts,
                        NULL AS observation_date, 'quote' AS sample_type
                 FROM external_quotes WHERE source_id=? AND instrument_id=?
                 UNION ALL
                 SELECT data_age_seconds, fetch_latency_ms, received_at, NULL AS source_ts,
                        NULL AS observation_date, 'ohlcv' AS sample_type
                 FROM external_ohlcv WHERE source_id=? AND instrument_id=?
                 UNION ALL
                 SELECT NULL AS data_age_seconds, NULL AS fetch_latency_ms, received_at,
                        source_ts, observation_date, 'macro' AS sample_type
                 FROM macro_data WHERE source_id=? AND instrument_id=?
               )
               ORDER BY received_at DESC LIMIT ?""",
            (source_id, instrument_id, source_id, instrument_id,
             source_id, instrument_id, self.sample_limit),
        ).fetchall()
        ages = []
        latencies = []
        for row in rows:
            if row["sample_type"] == "macro":
                source_ts = row["source_ts"]
                if not source_ts and row["observation_date"]:
                    # Providers often omit release timestamps. Use the period date
                    # at UTC midnight as period age, not as feed-freshness time.
                    try:
                        period_date = date.fromisoformat(row["observation_date"])
                        source_ts = datetime.combine(
                            period_date, datetime.min.time(), tzinfo=timezone.utc
                        ).isoformat(timespec="milliseconds").replace("+00:00", "Z")
                    except (TypeError, ValueError):
                        source_ts = None
                if source_ts:
                    age = normalize_observation(
                        {"source_ts": source_ts}, received_at=row["received_at"]
                    )["data_age_seconds"]
                    if age is not None:
                        ages.append(float(age))
            elif row["data_age_seconds"] is not None:
                ages.append(float(row["data_age_seconds"]))
            if row["fetch_latency_ms"] is not None:
                latencies.append(float(row["fetch_latency_ms"]))

        if any(row["sample_type"] == "macro" for row in rows):
            logs = self.conn.execute(
                """SELECT details_json FROM market_ingestion_log
                   WHERE source_id=? AND instrument_id=? AND status='success'
                   ORDER BY finished_at DESC LIMIT ?""",
                (source_id, instrument_id, self.sample_limit),
            ).fetchall()
            for log in logs:
                try:
                    details = json.loads(log["details_json"] or "{}")
                    if not isinstance(details, dict):
                        continue
                    latency = details.get("fetch_latency_ms")
                    latency = float(latency)
                except (TypeError, ValueError, json.JSONDecodeError):
                    continue
                if math.isfinite(latency) and latency >= 0:
                    latencies.append(latency)

        result = {
            "source_id": source_id,
            "instrument_id": instrument_id,
            "avg_data_age_seconds": sum(ages) / len(ages) if ages else None,
            "avg_fetch_latency_ms": sum(latencies) / len(latencies) if latencies else None,
            # sample_count counts observation rows, even when a metric is NULL.
            "sample_count": len(rows),
            "last_sample_at": max((row["received_at"] for row in rows if row["received_at"]), default=None),
            "updated_at": _now(),
        }
        self.conn.execute(
            """INSERT INTO market_instrument_source_metrics
            (source_id,instrument_id,avg_data_age_seconds,avg_fetch_latency_ms,
             sample_count,last_sample_at,updated_at)
            VALUES(?,?,?,?,?,?,?)
            ON CONFLICT(source_id,instrument_id) DO UPDATE SET
              avg_data_age_seconds=excluded.avg_data_age_seconds,
              avg_fetch_latency_ms=excluded.avg_fetch_latency_ms,
              sample_count=excluded.sample_count,
              last_sample_at=excluded.last_sample_at,
              updated_at=excluded.updated_at""",
            (source_id, instrument_id, result["avg_data_age_seconds"],
             result["avg_fetch_latency_ms"], result["sample_count"],
             result["last_sample_at"], result["updated_at"]),
        )
        return result

    def update_all(self) -> list[dict]:
        pairs = self.conn.execute(
            """SELECT source_id,instrument_id FROM (
                 SELECT source_id,instrument_id FROM external_quotes
                 UNION
                 SELECT source_id,instrument_id FROM external_ohlcv
                 UNION
                 SELECT source_id,instrument_id FROM macro_data
               ) ORDER BY source_id,instrument_id"""
        ).fetchall()
        return [self.update_metrics(row["source_id"], row["instrument_id"]) for row in pairs]
