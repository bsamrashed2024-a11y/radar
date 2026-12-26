"""Independent provenance and quality gate for Unit 06 external-market quotes.

This contract is separate from quality.origin.DataGate. Invoke it at every
external_quotes read boundary before exposing data to a UI or downstream consumer.
"""
from __future__ import annotations

import math
import sqlite3
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from radar.markets.market_normalizer import parse_utc


class ExternalOrigin(str, Enum):
    LIVE = "LIVE"
    MOCK = "MOCK"
    TEST_FIXTURE = "TEST_FIXTURE"
    ADAPTER_REQUIRED = "ADAPTER_REQUIRED"


class ExternalDataViolation(ValueError):
    """Raised when external-market quote provenance or quality is insufficient."""


class ExternalDataGate:
    """Fail-closed external quote contract; does not modify the crypto DataGate."""

    def validate_quote(
        self,
        conn: sqlite3.Connection,
        *,
        instrument_id: str,
        source_id: str,
        origin: ExternalOrigin | str,
        source_ts: str,
        received_at: str,
        price: float,
        max_age_seconds: float | None,
        now: datetime | str | None = None,
        source_reliability: float | None = None,
        bid: float | None = None,
        ask: float | None = None,
    ) -> dict[str, Any]:
        if isinstance(origin, str):
            try:
                origin = ExternalOrigin(origin)
            except ValueError as exc:
                raise ExternalDataViolation(f"external_unknown_origin:{origin}") from exc
        if origin is not ExternalOrigin.LIVE:
            raise ExternalDataViolation(f"external_non_live_origin:{origin.value}")

        instrument = conn.execute(
            """SELECT coverage_status,is_active FROM external_instruments
               WHERE id=? LIMIT 1""",
            (instrument_id,),
        ).fetchone()
        if instrument is None:
            raise ExternalDataViolation("external_instrument_unknown")
        if not instrument["is_active"]:
            raise ExternalDataViolation("external_instrument_inactive")
        if instrument["coverage_status"] not in {"AVAILABLE", "PARTIAL"}:
            raise ExternalDataViolation("external_instrument_not_enabled")

        mapping = conn.execute(
            """SELECT 1 FROM external_symbol_mappings
               WHERE instrument_id=? AND source_id=? LIMIT 1""",
            (instrument_id, source_id),
        ).fetchone()
        if mapping is None:
            raise ExternalDataViolation("external_source_mapping_missing")

        status = conn.execute(
            "SELECT status,checked_at FROM market_source_status WHERE source_id=? LIMIT 1",
            (source_id,),
        ).fetchone()
        if status is None:
            raise ExternalDataViolation("external_source_status_missing")
        if status["status"] != "ok":
            raise ExternalDataViolation(f"external_source_not_ok:{status['status']}")

        try:
            source_time = parse_utc(source_ts)
            received_time = parse_utc(received_at)
            now_time = parse_utc(now or datetime.now(timezone.utc))
        except (TypeError, ValueError) as exc:
            raise ExternalDataViolation("external_timestamp_invalid") from exc

        age_at_receipt = (received_time - source_time).total_seconds()
        if age_at_receipt < -5.0:
            raise ExternalDataViolation("external_source_clock_skew")
        if max_age_seconds is None:
            raise ExternalDataViolation("external_freshness_limit_missing")
        try:
            max_age = float(max_age_seconds)
        except (TypeError, ValueError) as exc:
            raise ExternalDataViolation("external_freshness_limit_invalid") from exc
        if not math.isfinite(max_age) or max_age <= 0:
            raise ExternalDataViolation("external_freshness_limit_invalid")
        try:
            status_checked_at = parse_utc(status["checked_at"])
        except (TypeError, ValueError) as exc:
            raise ExternalDataViolation("external_source_status_timestamp_invalid") from exc
        status_age = (now_time - status_checked_at).total_seconds()
        if status_age < -5.0:
            raise ExternalDataViolation("external_source_status_timestamp_in_future")
        if status_age > max_age:
            raise ExternalDataViolation("external_source_status_stale")
        current_age = (now_time - source_time).total_seconds()
        if current_age < -5.0:
            raise ExternalDataViolation("external_source_timestamp_in_future")
        if current_age > max_age:
            raise ExternalDataViolation("external_quote_stale")

        try:
            numeric_price = float(price)
        except (TypeError, ValueError) as exc:
            raise ExternalDataViolation("external_quote_price_invalid") from exc
        if not math.isfinite(numeric_price) or numeric_price <= 0:
            raise ExternalDataViolation("external_quote_price_invalid")

        reliability = None
        if source_reliability is not None:
            try:
                reliability = float(source_reliability)
            except (TypeError, ValueError) as exc:
                raise ExternalDataViolation("external_source_reliability_invalid") from exc
            if not math.isfinite(reliability) or not 0.0 <= reliability <= 1.0:
                raise ExternalDataViolation("external_source_reliability_invalid")

        normalized_bid = self._optional_nonnegative(bid, "bid")
        normalized_ask = self._optional_nonnegative(ask, "ask")
        if normalized_bid is not None and normalized_ask is not None and normalized_bid > normalized_ask:
            raise ExternalDataViolation("external_quote_crossed_market")

        return {
            "instrument_id": instrument_id,
            "source_id": source_id,
            "origin": ExternalOrigin.LIVE.value,
            "source_ts": source_time.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "received_at": received_time.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "data_age_seconds": max(0.0, age_at_receipt),
            "current_age_seconds": max(0.0, current_age),
            "source_status_age_seconds": max(0.0, status_age),
            "max_age_seconds": max_age,
            "freshness": "FRESH",
            "price": numeric_price,
            "source_reliability": reliability,
            "bid": normalized_bid,
            "ask": normalized_ask,
        }

    @staticmethod
    def _optional_nonnegative(value: float | None, field: str) -> float | None:
        if value is None:
            return None
        try:
            number = float(value)
        except (TypeError, ValueError) as exc:
            raise ExternalDataViolation(f"external_quote_{field}_invalid") from exc
        if not math.isfinite(number) or number < 0:
            raise ExternalDataViolation(f"external_quote_{field}_invalid")
        return number
