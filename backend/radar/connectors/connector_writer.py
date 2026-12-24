"""ConnectorWriter — بوابة الكتابة الموحدة لبيانات السوق.

كل كتابة إلى الجداول الثمانية تمر هنا:
    1. ohlcv
    2. tickers
    3. trades
    4. orderbook_snapshots
    5. funding_rates
    6. open_interest
    7. liquidations
    8. long_short

الضمانات:
- DataGate (origin) إلزامي.
- state check (LIVE/DELAYED/PARTIAL مسموح، MOCK/... محجوب).
- Sanitizer (اختياري، opt-in).
- BEGIN IMMEDIATE (ذرّي).
- ticker → data_quality (ربط موثوق، منع التكرار).
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from functools import wraps
from datetime import datetime, timezone
from uuid import uuid4

from radar.connectors.data_states import DataState, StateViolation, validate_state
from radar.quality.origin import DataGate
from radar.quality.repositories.data_quality_repo import DataQualityRepo


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def _atomic_write(method):
    """Wrap a single writer operation in an atomic transaction/savepoint."""
    @wraps(method)
    def wrapped(self, *args, **kwargs):
        is_trade_write = method.__name__ == "write_trades"
        if is_trade_write:
            self.last_trade_stats = {
                "attempted": 0, "inserted": 0, "duplicates": 0,
            }
        nested = self.conn.in_transaction
        savepoint = f"connector_write_{uuid4().hex}"
        if nested:
            self.conn.execute(f"SAVEPOINT {savepoint}")
        else:
            self.conn.execute("BEGIN IMMEDIATE")
        try:
            result = method(self, *args, **kwargs)
            if nested:
                self.conn.execute(f"RELEASE SAVEPOINT {savepoint}")
            else:
                self.conn.execute("COMMIT")
            return result
        except Exception:
            if nested:
                self.conn.execute(f"ROLLBACK TO SAVEPOINT {savepoint}")
                self.conn.execute(f"RELEASE SAVEPOINT {savepoint}")
            else:
                self.conn.execute("ROLLBACK")
            if is_trade_write:
                self.last_trade_stats = {
                    "attempted": self.last_trade_stats["attempted"],
                    "inserted": 0,
                    "duplicates": self.last_trade_stats["duplicates"],
                }
            raise
    return wrapped


class ConnectorWriter:
    """بوابة الكتابة الموحدة.

    - data_gate: DataGate (إلزامي).
    - sanitizer: Sanitizer (اختياري).
    """

    def __init__(
        self,
        conn: sqlite3.Connection,
        data_gate: DataGate,
        sanitizer=None,
    ):
        self.conn = conn
        self.data_gate = data_gate
        self.sanitizer = sanitizer
        self.last_trade_stats = {
            "attempted": 0, "inserted": 0, "duplicates": 0,
        }

    # ── helpers ───────────────────────────────────

    def _check_state(self, state: str) -> str:
        """يتحقق من الحالة (يرفع StateViolation إذا محجوبة)."""
        return validate_state(state)

    def _record_state_warning(self, state: str, source_id: str,
                              metric: str = "state_warning") -> None:
        """يُسجّل تحذيرًا عند DELAYED/PARTIAL."""
        if state in (DataState.DELAYED.value, DataState.PARTIAL.value):
            dq = DataQualityRepo(self.conn)
            dq.write(
                source_id=source_id,
                metric=metric,
                value=1.0,
                notes=json.dumps({"state": state}),
            )

    def _maybe_sanitize(self, *, source_id, trust_score, source_status,
                        wash_score) -> None:
        """يستدعي Sanitizer إذا كان مفعّلًا."""
        if self.sanitizer is not None and self.sanitizer.enabled:
            self.sanitizer.validate(
                trust_score=trust_score,
                source_status=source_status,
                wash_score=wash_score,
                conn=self.conn,
                source_id=source_id,
            )

    # ── writes ────────────────────────────────────

    def write_ohlcv(self, *, source_id: str, origin: str, state: str,
                    market_id: str, timeframe: str, rows: list[dict],
                    trust_score=None, source_status=None, wash_score=None) -> int:
        """يكتب صفوف OHLCV."""
        self.data_gate.validate_origin(origin, source_id, self.conn)
        self._check_state(state)
        self._maybe_sanitize(source_id=source_id, trust_score=trust_score,
                             source_status=source_status, wash_score=wash_score)

        n = 0
        self.conn.execute("BEGIN IMMEDIATE;")
        try:
            for r in rows:
                cursor = self.conn.execute(
                    """INSERT OR IGNORE INTO ohlcv
                       (market_id, timeframe, ts_utc, open, high, low, close, volume, source)
                       VALUES (?,?,?,?,?,?,?,?,?)""",
                    (market_id, timeframe, r["ts_utc"],
                     r["open"], r["high"], r["low"], r["close"], r["volume"],
                     source_id),
                )
                # Count rows actually inserted, not duplicate rows ignored.
                n += max(cursor.rowcount, 0)
            self._record_state_warning(state, source_id, "ohlcv_state_warning")
            self.conn.execute("COMMIT;")
        except Exception:
            self.conn.execute("ROLLBACK;")
            raise
        return n

    def write_ticker_in_transaction(
        self, *, source_id: str, origin: str, state: str, market_id: str,
        row: dict, trust_score=None, source_status=None, wash_score=None,
    ) -> dict:
        """Write a ticker and its snapshot evidence inside the caller's transaction."""
        if not self.conn.in_transaction:
            raise RuntimeError("write_ticker_in_transaction_requires_active_transaction")
        self.data_gate.validate_origin(origin, source_id, self.conn)
        self._check_state(state)
        self._maybe_sanitize(source_id=source_id, trust_score=trust_score,
                             source_status=source_status, wash_score=wash_score)

        dup = self.conn.execute(
            """SELECT id FROM data_quality
               WHERE source_id = ? AND ts_utc = ?
                 AND metric = 'ticker_snapshot'
                 AND json_extract(notes, '$.market_id') = ?
               ORDER BY ts_utc DESC, rowid DESC LIMIT 1""",
            (source_id, row["ts_utc"], market_id),
        ).fetchone()
        if dup is not None:
            DataQualityRepo(self.conn).write(
                source_id=source_id,
                metric="ticker_snapshot_duplicate",
                value=1.0,
                notes=json.dumps({"market_id": market_id,
                                  "ts_utc": row["ts_utc"],
                                  "existing_dq_id": dup["id"]}),
            )
            return {"status": "duplicate", "dq_id": dup["id"]}

        self.conn.execute(
            """INSERT INTO tickers
               (market_id, ts_utc, bid, ask, last, volume_24h, change_24h_pct)
               VALUES (?,?,?,?,?,?,?)""",
            (market_id, row["ts_utc"], row.get("bid"), row.get("ask"),
             row.get("last"), row.get("volume_24h"),
             row.get("change_24h_pct")),
        )
        dq_id = DataQualityRepo(self.conn).write(
            source_id=source_id,
            metric="ticker_snapshot",
            value=1.0,
            ts_utc=row["ts_utc"],
            notes=json.dumps({
                "market_id": market_id,
                "ticker_ts_utc": row["ts_utc"],
                "source_ts": row.get("source_ts"),
                "origin": origin,
                "state": state,
            }),
        )
        self._record_state_warning(state, source_id, "ticker_state_warning")
        return {"status": "inserted", "dq_id": dq_id}

    @_atomic_write
    def write_ticker(self, *, source_id: str, origin: str, state: str,
                     market_id: str, row: dict,
                     trust_score=None, source_status=None, wash_score=None) -> dict:
        """Write a ticker atomically while retaining the standalone API."""
        return self.write_ticker_in_transaction(
            source_id=source_id, origin=origin, state=state,
            market_id=market_id, row=row, trust_score=trust_score,
            source_status=source_status, wash_score=wash_score,
        )

    @_atomic_write
    def write_trades(self, *, source_id, origin, state, market_id, rows,
                     trust_score=None, source_status=None, wash_score=None) -> int:
        self.data_gate.validate_origin(origin, source_id, self.conn)
        self._check_state(state)
        self._maybe_sanitize(source_id=source_id, trust_score=trust_score,
                             source_status=source_status, wash_score=wash_score)
        attempted = inserted = 0
        duplicates = 0
        self.last_trade_stats = {
            "attempted": attempted, "inserted": inserted,
            "duplicates": duplicates,
        }
        for r in rows:
            attempted += 1
            self.last_trade_stats["attempted"] = attempted
            trade_id = r.get("id")
            if trade_id is None or trade_id == "":
                fingerprint = json.dumps(
                    [source_id, market_id, r],
                    ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                    default=str,
                )
                trade_id = "generated:" + hashlib.sha256(
                    fingerprint.encode("utf-8")
                ).hexdigest()
            cursor = self.conn.execute(
                """INSERT INTO trades
                   (id, market_id, ts_utc, price, size, side, source)
                   VALUES (?,?,?,?,?,?,?)
                   ON CONFLICT(id) DO NOTHING""",
                (trade_id, market_id, r["ts_utc"], r["price"], r["size"],
                 r.get("side"), source_id),
            )
            if cursor.rowcount > 0:
                inserted += cursor.rowcount
            else:
                duplicates += 1
            self.last_trade_stats = {
                "attempted": attempted, "inserted": inserted,
                "duplicates": duplicates,
            }
        return inserted

    @_atomic_write
    def write_orderbook(self, *, source_id, origin, state, market_id, row,
                        trust_score=None, source_status=None, wash_score=None) -> None:
        self.data_gate.validate_origin(origin, source_id, self.conn)
        self._check_state(state)
        self._maybe_sanitize(source_id=source_id, trust_score=trust_score,
                             source_status=source_status, wash_score=wash_score)
        self.conn.execute(
            """INSERT OR REPLACE INTO orderbook_snapshots
               (market_id, ts_utc, bid_depth, ask_depth, imbalance,
                top_bid, top_ask, spread_pct)
               VALUES (?,?,?,?,?,?,?,?)""",
            (market_id, row["ts_utc"], row.get("bid_depth"), row.get("ask_depth"),
             row.get("imbalance"), row.get("top_bid"), row.get("top_ask"),
             row.get("spread_pct")),
        )

    @_atomic_write
    def write_funding(self, *, source_id, origin, state, market_id, row,
                      trust_score=None, source_status=None, wash_score=None) -> None:
        self.data_gate.validate_origin(origin, source_id, self.conn)
        self._check_state(state)
        self._maybe_sanitize(source_id=source_id, trust_score=trust_score,
                             source_status=source_status, wash_score=wash_score)
        self.conn.execute(
            """INSERT OR REPLACE INTO funding_rates
               (market_id, ts_utc, rate, next_funding_ts)
               VALUES (?,?,?,?)""",
            (market_id, row["ts_utc"], row["rate"], row.get("next_funding_ts")),
        )

    @_atomic_write
    def write_open_interest(self, *, source_id, origin, state, market_id, row,
                            trust_score=None, source_status=None, wash_score=None) -> None:
        self.data_gate.validate_origin(origin, source_id, self.conn)
        self._check_state(state)
        self._maybe_sanitize(source_id=source_id, trust_score=trust_score,
                             source_status=source_status, wash_score=wash_score)
        self.conn.execute(
            """INSERT OR REPLACE INTO open_interest
               (market_id, ts_utc, oi_contracts, oi_usd)
               VALUES (?,?,?,?)""",
            (market_id, row["ts_utc"], row.get("oi_contracts"), row.get("oi_usd")),
        )

    @_atomic_write
    def write_liquidations(self, *, source_id, origin, state, market_id, rows,
                           trust_score=None, source_status=None, wash_score=None) -> int:
        self.data_gate.validate_origin(origin, source_id, self.conn)
        self._check_state(state)
        self._maybe_sanitize(source_id=source_id, trust_score=trust_score,
                             source_status=source_status, wash_score=wash_score)
        n = 0
        for r in rows:
            self.conn.execute(
                """INSERT INTO liquidations
                   (id, market_id, ts_utc, side, amount_usd, price)
                   VALUES (?,?,?,?,?,?)""",
                (str(uuid4()), market_id, r["ts_utc"], r["side"],
                 r["amount_usd"], r.get("price")),
            )
            n += 1
        return n

    @_atomic_write
    def write_long_short(self, *, source_id, origin, state, market_id, row,
                         trust_score=None, source_status=None, wash_score=None) -> None:
        self.data_gate.validate_origin(origin, source_id, self.conn)
        self._check_state(state)
        self._maybe_sanitize(source_id=source_id, trust_score=trust_score,
                             source_status=source_status, wash_score=wash_score)
        self.conn.execute(
            """INSERT OR REPLACE INTO long_short
               (market_id, ts_utc, long_pct, short_pct, ratio)
               VALUES (?,?,?,?,?)""",
            (market_id, row["ts_utc"], row["long_pct"],
             row["short_pct"], row.get("ratio")),
        )
