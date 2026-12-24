"""Persistent per-(source, instrument) health metrics."""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone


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
            """SELECT data_age_seconds, fetch_latency_ms, received_at FROM (
                 SELECT data_age_seconds, fetch_latency_ms, received_at
                 FROM external_quotes WHERE source_id=? AND instrument_id=?
                 UNION ALL
                 SELECT data_age_seconds, fetch_latency_ms, received_at
                 FROM external_ohlcv WHERE source_id=? AND instrument_id=?
               )
               ORDER BY received_at DESC LIMIT ?""",
            (source_id, instrument_id, source_id, instrument_id, self.sample_limit),
        ).fetchall()
        ages = [float(row["data_age_seconds"]) for row in rows if row["data_age_seconds"] is not None]
        latencies = [float(row["fetch_latency_ms"]) for row in rows if row["fetch_latency_ms"] is not None]
        last_sample = max((row["received_at"] for row in rows if row["received_at"]), default=None)
        result = {
            "source_id": source_id,
            "instrument_id": instrument_id,
            "avg_data_age_seconds": sum(ages) / len(ages) if ages else None,
            "avg_fetch_latency_ms": sum(latencies) / len(latencies) if latencies else None,
            # sample_count counts selected rows, even when an individual metric is NULL.
            "sample_count": len(rows),
            "last_sample_at": last_sample,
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
               ) ORDER BY source_id,instrument_id"""
        ).fetchall()
        return [self.update_metrics(row["source_id"], row["instrument_id"]) for row in pairs]
