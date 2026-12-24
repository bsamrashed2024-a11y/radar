"""Market-scoped evidence for ticker volume units and cached top-market ranking."""
from __future__ import annotations

import json
import math
import sqlite3
from datetime import datetime, timezone
from typing import Any

from radar.quality.repositories.data_quality_repo import DataQualityRepo
from radar.streams.market_stream import TickerNormalizer
from radar.streams.stale_data_detector import StaleDataDetector

VERIFICATION_METRIC = "volume_kind_verification"
STABLE_QUOTE_USD_APPROX = {
    # Peg conversion is an explicit ranking approximation, not an oracle price.
    "USD": 1.0, "USDT": 1.0, "USDC": 1.0, "DAI": 1.0,
}


def verify_stored_volume_kind(
    conn: sqlite3.Connection, *, source_id: str, ccxt_id: str,
    symbol: str, market_id: str, tolerance: float = 1e-9,
) -> dict[str, Any]:
    """Compare the stored ticker against the raw sample from that same write."""
    if tolerance < 0:
        raise ValueError("tolerance must be non-negative")
    sample = conn.execute(
        """SELECT ts_utc, notes FROM data_quality
           WHERE source_id = ? AND metric = 'ticker_raw_sample'
             AND json_extract(notes, '$.market_id') = ?
           ORDER BY ts_utc DESC, rowid DESC LIMIT 1""",
        (source_id, market_id),
    ).fetchone()
    result: dict[str, Any] = {
        "scope": "market", "ccxt_id": ccxt_id, "symbol": symbol,
        "verified": False, "conclusion": "raw_sample_missing",
    }
    sample_ts = None
    if sample is not None:
        sample_ts = sample["ts_utc"]
        details = json.loads(sample["notes"])
        raw = details.get("raw")
        ticker = conn.execute(
            """SELECT volume_24h FROM tickers
               WHERE market_id = ? AND ts_utc = ? LIMIT 1""",
            (market_id, sample_ts),
        ).fetchone()
        if ticker is None:
            result["conclusion"] = "ticker_missing"
        elif not isinstance(raw, dict) or not raw:
            result["conclusion"] = "raw_sample_invalid"
        else:
            normalized = TickerNormalizer().normalize(ccxt_id, symbol, raw)
            actual = ticker["volume_24h"]
            expected = normalized.volume_base
            result.update({
                "stored_volume_24h": actual,
                "raw_base_volume": expected,
                "raw_fields": list(normalized.raw_fields),
            })
            if expected is None or actual is None:
                result["conclusion"] = "volume_unavailable"
            else:
                try:
                    actual_value, expected_value = float(actual), float(expected)
                except (TypeError, ValueError, OverflowError):
                    result["conclusion"] = "volume_invalid"
                else:
                    if not math.isfinite(actual_value) or not math.isfinite(expected_value):
                        result["conclusion"] = "volume_invalid"
                    elif math.isclose(
                        actual_value, expected_value,
                        rel_tol=tolerance, abs_tol=tolerance,
                    ):
                        result.update(verified=True, conclusion="matched_base_volume")
                    else:
                        result["conclusion"] = "volume_mismatch"
    DataQualityRepo(conn).write(
        source_id=source_id, metric=VERIFICATION_METRIC,
        value=1.0 if result["verified"] else 0.0,
        ts_utc=sample_ts,
        notes=json.dumps(result, ensure_ascii=False, separators=(",", ":")),
    )
    return result


def load_volume_kind_status(
    conn: sqlite3.Connection,
) -> dict[tuple[str, str], dict[str, Any]]:
    """Load latest evidence per (ccxt_id, symbol); market evidence never spreads."""
    records = conn.execute(
        """SELECT notes FROM data_quality
           WHERE metric = ?
           ORDER BY ts_utc DESC, rowid DESC""",
        (VERIFICATION_METRIC,),
    ).fetchall()
    latest: dict[tuple[str, str], dict[str, Any]] = {}
    for row in records:
        evidence = json.loads(row["notes"])
        ccxt_id, symbol = evidence.get("ccxt_id"), evidence.get("symbol")
        scope = evidence.get("scope")
        if scope == "exchange" and evidence.get("exchange_level_verified") is not True:
            continue
        if scope not in {"market", "exchange"} or not ccxt_id or not symbol:
            continue
        key = (ccxt_id, symbol)
        latest.setdefault(key, evidence)
    return latest


def compute_top_20(
    conn: sqlite3.Connection, *, now: datetime | None = None,
    max_age_seconds: float = 120.0, limit: int = 20,
) -> dict[str, Any]:
    """Rank markets using saved tickers only; no request is made during verification.

    USD notional is estimated as base volume * last price * a documented
    1:1 stable-quote peg. Non-stable quote currencies are not guessed.
    """
    if limit <= 0:
        raise ValueError("limit must be positive")
    detector = StaleDataDetector(max_age_seconds)
    timestamp_now = now or datetime.now(timezone.utc)
    markets = conn.execute(
        """SELECT m.id AS market_id, m.symbol, m.base_coin_id, m.quote_coin_id,
                  m.active,
                  e.ccxt_id, base.symbol AS base_symbol, quote.symbol AS quote_symbol,
                  t.ts_utc, t.last, t.volume_24h
           FROM markets m
           JOIN exchanges e ON e.id = m.exchange_id
           JOIN coins base ON base.id = m.base_coin_id
           JOIN coins quote ON quote.id = m.quote_coin_id
           LEFT JOIN tickers t ON t.market_id = m.id
             AND t.ts_utc = (
                 SELECT latest.ts_utc FROM tickers latest
                 WHERE latest.market_id = m.id
                 ORDER BY latest.ts_utc DESC, latest.rowid DESC LIMIT 1
             )
           ORDER BY m.id""",
    ).fetchall()
    evidence = load_volume_kind_status(conn)
    accepted = []
    excluded = []
    for market in markets:
        mid, ccxt_id, symbol = market["market_id"], market["ccxt_id"], market["symbol"]
        reason = "inactive_market" if not market["active"] else None
        if reason is None and market["ts_utc"] is None:
            reason = "ticker_missing"
        elif reason is None:
            snapshot = conn.execute(
                """SELECT notes FROM data_quality
                   WHERE metric = 'ticker_snapshot'
                     AND json_extract(notes, '$.market_id') = ?
                     AND ts_utc = ?
                   ORDER BY ts_utc DESC, rowid DESC LIMIT 1""",
                (mid, market["ts_utc"]),
            ).fetchone()
            source_ts = json.loads(snapshot["notes"]).get("source_ts") if snapshot else None
            if detector.is_stale(source_ts, now=timestamp_now):
                reason = "stale"
        status = evidence.get((ccxt_id, symbol))
        if reason is None and (status is None or not status.get("verified")):
            reason = "volume_kind_unverified"
        volume = market["volume_24h"]
        last = market["last"]
        volume_value = last_value = None
        if reason is None:
            try:
                volume_value, last_value = float(volume), float(last)
            except (TypeError, ValueError, OverflowError):
                reason = "invalid_ticker"
            if reason is None and (
                not math.isfinite(volume_value) or not math.isfinite(last_value)
                or volume_value < 0 or last_value <= 0
            ):
                reason = "invalid_ticker"
        if reason is None and volume_value == 0:
            reason = "zero_volume"
        quote_symbol = market["quote_symbol"].upper()
        quote_usd = STABLE_QUOTE_USD_APPROX.get(quote_symbol)
        if reason is None and quote_usd is None:
            reason = "quote_conversion_unavailable"
        if reason is not None:
            excluded.append({"market_id": mid, "reason": reason})
            continue
        accepted.append({
            "market_id": mid, "ccxt_id": ccxt_id, "symbol": symbol,
            "base_coin_id": market["base_coin_id"],
            "base_symbol": market["base_symbol"],
            "quote_symbol": market["quote_symbol"],
            "volume_kind": "base", "volume_kind_scope": status["scope"],
            "volume_24h_base": volume_value,
            "volume_usd_approx": volume_value * last_value * quote_usd,
            "ts_utc": market["ts_utc"],
        })
    accepted.sort(key=lambda item: (-item["volume_usd_approx"], item["market_id"]))
    outside = accepted[limit:]
    accepted = accepted[:limit]
    excluded.extend({"market_id": item["market_id"], "reason": "outside_top_20"}
                    for item in outside)
    return {
        "accepted_markets": accepted,
        "unique_coins": sorted({item["base_coin_id"] for item in accepted}),
        "excluded_market_ids": excluded,
    }
