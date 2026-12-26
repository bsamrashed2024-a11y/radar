"""SQLite persistence for external markets. Does not modify legacy crypto tables."""
from __future__ import annotations

import json
import math
import sqlite3
from datetime import date, datetime, timedelta, timezone
from uuid import uuid4

from radar.markets.instrument_registry import InstrumentRegistry, MARKET_TYPES
from radar.markets.market_normalizer import normalize_observation, normalize_ohlcv_row, utc_iso


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


class MarketDataRepo:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def sync_registry(self, registry: InstrumentRegistry) -> None:
        now = now_utc()
        # Keep all six market families visible, while crypto observations remain
        # owned by the pre-existing crypto tables and are never duplicated here.
        for market_type in MARKET_TYPES:
            self.conn.execute(
                """INSERT INTO external_markets(id, market_type, name, created_at, updated_at)
                   VALUES(?,?,?,?,?) ON CONFLICT(market_type,name) DO NOTHING""",
                (market_type, market_type, market_type.title(), now, now),
            )
        for instrument in registry.all():
            self.conn.execute(
                """INSERT INTO external_instruments
                (id, market_id, symbol, name, instrument_type, price_type, quote_currency,
                 unit, expected_delay_seconds, coverage_status, reliability, trading_hours,
                 source_reference, created_at, updated_at)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(id) DO UPDATE SET
                  symbol=excluded.symbol, name=excluded.name, instrument_type=excluded.instrument_type,
                  price_type=excluded.price_type, quote_currency=excluded.quote_currency,
                  unit=excluded.unit, expected_delay_seconds=excluded.expected_delay_seconds,
                  coverage_status=excluded.coverage_status, reliability=excluded.reliability,
                  trading_hours=excluded.trading_hours, source_reference=excluded.source_reference,
                  updated_at=excluded.updated_at""",
                (instrument.id, instrument.market_type, instrument.symbol, instrument.name,
                 instrument.instrument_type, instrument.price_type, instrument.quote_currency,
                 instrument.unit, instrument.expected_delay_seconds, instrument.coverage_status,
                 instrument.reliability, instrument.trading_hours, instrument.source_reference, now, now),
            )
            self.conn.execute(
                """INSERT INTO external_symbol_mappings
                (id, instrument_id, source_id, source_symbol, mapping_notes, is_primary, created_at)
                VALUES(?,?,?,?,?,?,?)
                ON CONFLICT(instrument_id,source_id) DO UPDATE SET
                  source_symbol=excluded.source_symbol, mapping_notes=excluded.mapping_notes,
                  is_primary=excluded.is_primary""",
                (str(uuid4()), instrument.id, instrument.source_id, instrument.source_symbol,
                 instrument.source_reference, 1, now),
            )

    def save_quote(self, instrument_id: str, observation: dict, *, source_id: str | None = None,
                   origin: str = "ADAPTER_REQUIRED") -> None:
        row = normalize_observation(observation)
        source = source_id or row["source_id"]
        try:
            price = float(row["price"])
        except (TypeError, ValueError) as exc:
            raise ValueError("quote_non_numeric_price") from exc
        if not math.isfinite(price) or price <= 0:
            raise ValueError("quote_invalid_price")
        optional_values = {}
        for field in ("bid", "ask", "volume", "fetch_latency_ms"):
            value = row.get(field)
            if value is None:
                optional_values[field] = None
                continue
            try:
                number = float(value)
            except (TypeError, ValueError) as exc:
                raise ValueError(f"quote_non_numeric_{field}") from exc
            if not math.isfinite(number) or number < 0:
                raise ValueError(f"quote_invalid_{field}")
            optional_values[field] = number
        self.conn.execute(
            """INSERT INTO external_quotes
            (id,instrument_id,source_id,source_ts,received_at,price,bid,ask,volume,
             data_age_seconds,fetch_latency_ms,is_realtime,is_revised,is_derived,
             clock_skew_suspected,source_reliability,conflicting_sources,origin)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            ON CONFLICT(instrument_id,source_id,source_ts) DO UPDATE SET
              received_at=excluded.received_at, price=excluded.price, bid=excluded.bid,
              ask=excluded.ask, volume=excluded.volume, data_age_seconds=excluded.data_age_seconds,
              fetch_latency_ms=excluded.fetch_latency_ms, is_realtime=excluded.is_realtime,
              is_revised=excluded.is_revised, is_derived=excluded.is_derived,
              clock_skew_suspected=excluded.clock_skew_suspected,
              source_reliability=excluded.source_reliability,
              conflicting_sources=excluded.conflicting_sources,
              origin=excluded.origin""",
            (str(uuid4()), instrument_id, source, row["source_ts"], row["received_at"],
             price, optional_values["bid"], optional_values["ask"], optional_values["volume"],
             row.get("data_age_seconds"), optional_values["fetch_latency_ms"],
             int(bool(row.get("is_realtime", False))), int(bool(row.get("is_revised", False))),
             int(bool(row.get("is_derived", False))), int(row["clock_skew_suspected"]),
             row.get("source_reliability"),
             json.dumps(row.get("conflicting_sources"), ensure_ascii=False, sort_keys=True)
             if row.get("conflicting_sources") is not None else None,
             origin),
        )

    def latest_quote(self, instrument_id: str) -> dict | None:
        """Return the newest stored quote; caller must validate before exposure."""
        row = self.conn.execute(
            """SELECT q.*, i.symbol, i.name, i.unit, i.quote_currency,
                      i.coverage_status, i.is_active
               FROM external_quotes AS q
               JOIN external_instruments AS i ON i.id=q.instrument_id
               WHERE q.instrument_id=?
               ORDER BY q.source_ts DESC, q.received_at DESC
               LIMIT 1""",
            (instrument_id,),
        ).fetchone()
        return dict(row) if row is not None else None

    def save_ohlcv(self, instrument_id: str, source_id: str, timeframe: str, candle: dict,
                   *, received_at: str | None = None, fetch_latency_ms: float | None = None,
                   source_reliability: float | None = None) -> None:
        row = normalize_ohlcv_row(candle)
        if not row.get("source_ts"):
            raise ValueError("ohlcv_source_timestamp_missing")
        if fetch_latency_ms is not None and (
            not math.isfinite(float(fetch_latency_ms)) or float(fetch_latency_ms) < 0
        ):
            raise ValueError("ohlcv_invalid_fetch_latency")
        enriched = normalize_observation(
            {"source_ts": row["source_ts"], "source_id": source_id},
            received_at=received_at,
        )
        self.conn.execute(
            """INSERT INTO external_ohlcv
            (instrument_id,source_id,timeframe,source_ts,received_at,open,high,low,close,volume,
             data_age_seconds,fetch_latency_ms,is_realtime,is_revised,is_derived,
             clock_skew_suspected,source_reliability,conflicting_sources)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            ON CONFLICT(instrument_id,source_id,timeframe,source_ts) DO UPDATE SET
              received_at=excluded.received_at,open=excluded.open,high=excluded.high,
              low=excluded.low,close=excluded.close,volume=excluded.volume,
              data_age_seconds=excluded.data_age_seconds,fetch_latency_ms=excluded.fetch_latency_ms,
              clock_skew_suspected=excluded.clock_skew_suspected,
              source_reliability=excluded.source_reliability""",
            (instrument_id, source_id, timeframe, enriched["source_ts"], enriched["received_at"],
             row["open"], row["high"], row["low"], row["close"], row.get("volume"),
             enriched["data_age_seconds"], fetch_latency_ms, 0, 0, 0,
             int(enriched["clock_skew_suspected"]), source_reliability, None),
        )

    def latest_macro_vintage(self, instrument_id: str, source_id: str) -> str | None:
        row = self.conn.execute(
            """SELECT MAX(realtime_start) AS latest FROM macro_data
               WHERE instrument_id=? AND source_id=? AND realtime_start IS NOT NULL
                 AND realtime_start != '0001-01-01'""",
            (instrument_id, source_id),
        ).fetchone()
        return row["latest"] if row and row["latest"] else None

    def macro_observations_as_of(self, instrument_id: str, source_id: str,
                                 as_of_date: str) -> list[dict]:
        """Return only FRED vintages that were available on the requested date."""
        try:
            cutoff = date.fromisoformat(as_of_date).isoformat()
        except (TypeError, ValueError) as exc:
            raise ValueError("macro_as_of_date_invalid") from exc
        rows = self.conn.execute(
            """SELECT current.* FROM macro_data AS current
               WHERE current.instrument_id=? AND current.source_id=?
                 AND current.realtime_start IS NOT NULL
                 AND current.realtime_start != '0001-01-01'
                 AND current.realtime_start <= ? AND current.realtime_end >= ?
                 AND current.realtime_start = (
                   SELECT MAX(candidate.realtime_start) FROM macro_data AS candidate
                   WHERE candidate.instrument_id=current.instrument_id
                     AND candidate.source_id=current.source_id
                     AND candidate.observation_date=current.observation_date
                     AND candidate.realtime_start <= ? AND candidate.realtime_end >= ?
                     AND candidate.realtime_start != '0001-01-01'
                 )
               ORDER BY current.observation_date""",
            (instrument_id, source_id, cutoff, cutoff, cutoff, cutoff),
        ).fetchall()
        return [dict(row) for row in rows]

    def save_macro_observation(self, instrument_id: str, source_id: str, category: str,
                               observation: dict, *, unit: str | None = None,
                               source_reliability: float | None = None) -> None:
        received = observation.get("received_at") or now_utc()
        source_ts = observation.get("source_ts")
        try:
            macro_value = float(observation["value"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("macro_non_numeric_value") from exc
        if not math.isfinite(macro_value):
            raise ValueError("macro_non_finite_value")
        normalized = normalize_observation({"source_ts": source_ts}, received_at=received)
        # SQLite UNIQUE keys treat NULL values as distinct. Use an explicit
        # non-vintage sentinel so repeated EIA observations upsert, not duplicate.
        realtime_start = observation.get("realtime_start") or "0001-01-01"
        savepoint = f"macro_vintage_{uuid4().hex}"
        self.conn.execute(f"SAVEPOINT {savepoint}")
        try:
            prior = self.conn.execute(
                """SELECT value,realtime_start FROM macro_data
                   WHERE instrument_id=? AND source_id=? AND observation_date=?
                     AND realtime_start < ? AND realtime_start != '0001-01-01'
                   ORDER BY realtime_start DESC LIMIT 1""",
                (instrument_id, source_id, observation["observation_date"], realtime_start),
            ).fetchone()
            # is_revised describes this vintage only; it must not leak forward from
            # an older revised vintage or be cleared by an idempotent re-ingestion.
            if realtime_start == "0001-01-01":
                # EIA's API does not provide ALFRED-style vintages; revision state
                # is unknown unless a provider explicitly supplies it.
                revised = observation.get("is_revised")
            else:
                revised = bool(
                    prior is not None and float(prior["value"]) != float(observation["value"])
                ) or bool(observation.get("is_revised", False))
            if prior is not None and realtime_start != "0001-01-01":
                previous_end = (date.fromisoformat(realtime_start) - timedelta(days=1)).isoformat()
                self.conn.execute(
                    """UPDATE macro_data SET realtime_end=?
                       WHERE instrument_id=? AND source_id=? AND observation_date=?
                         AND realtime_start=?""",
                    (previous_end, instrument_id, source_id, observation["observation_date"],
                     prior["realtime_start"]),
                )
            self.conn.execute(
                """INSERT INTO macro_data
                (id,instrument_id,source_id,data_category,observation_date,value,unit,source_ts,
                 received_at,realtime_start,realtime_end,is_realtime,is_revised,is_derived,
                 conflicting_sources,clock_skew_suspected,source_reliability,notes)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(instrument_id,source_id,observation_date,realtime_start) DO UPDATE SET
                  value=excluded.value,unit=excluded.unit,source_ts=excluded.source_ts,
                  received_at=excluded.received_at,realtime_end=excluded.realtime_end,
                  is_realtime=excluded.is_realtime,is_revised=excluded.is_revised,
                  is_derived=excluded.is_derived,conflicting_sources=excluded.conflicting_sources,
                  clock_skew_suspected=excluded.clock_skew_suspected,
                  source_reliability=excluded.source_reliability,notes=excluded.notes""",
                (str(uuid4()), instrument_id, source_id, category, observation["observation_date"],
                 macro_value, unit or observation.get("unit"), normalized["source_ts"],
                 normalized["received_at"], realtime_start, observation.get("realtime_end"),
                 int(bool(observation.get("is_realtime", False))), int(revised) if revised is not None else None,
                 int(bool(observation.get("is_derived", False))),
                 json.dumps(observation.get("conflicting_sources"), ensure_ascii=False, sort_keys=True)
                 if observation.get("conflicting_sources") is not None else None,
                 int(normalized["clock_skew_suspected"]), source_reliability, observation.get("notes")),
            )
            self.conn.execute(f"RELEASE SAVEPOINT {savepoint}")
        except Exception:
            self.conn.execute(f"ROLLBACK TO SAVEPOINT {savepoint}")
            self.conn.execute(f"RELEASE SAVEPOINT {savepoint}")
            raise

    def log_ingestion(self, *, source_id: str, operation: str, status: str,
                      started_at: str, instrument_id: str | None = None,
                      records_received: int = 0, records_written: int = 0,
                      error_code: str | None = None, error_message: str | None = None,
                      details: dict | None = None) -> str:
        log_id = str(uuid4())
        self.conn.execute(
            """INSERT INTO market_ingestion_log
            (id,source_id,instrument_id,operation,status,started_at,finished_at,
             records_received,records_written,error_code,error_message,details_json)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
            (log_id, source_id, instrument_id, operation, status, started_at, now_utc(),
             records_received, records_written, error_code, error_message,
             json.dumps(details or {}, ensure_ascii=False, sort_keys=True)),
        )
        return log_id

    def set_source_status(self, source_id: str, status: str, *, error: str | None = None) -> None:
        now = now_utc()
        success = now if status == "ok" else None
        self.conn.execute(
            """INSERT INTO market_source_status
            (source_id,status,last_success_at,last_error_at,last_error,checked_at)
            VALUES(?,?,?,?,?,?)
            ON CONFLICT(source_id) DO UPDATE SET
              status=excluded.status,
              last_success_at=COALESCE(excluded.last_success_at,market_source_status.last_success_at),
              last_error_at=CASE WHEN excluded.last_error IS NULL THEN market_source_status.last_error_at ELSE excluded.last_error_at END,
              last_error=COALESCE(excluded.last_error,market_source_status.last_error),
              checked_at=excluded.checked_at""",
            (source_id, status, success, now if error else None, error, now),
        )
