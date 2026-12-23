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

    def write_ticker(self, *, source_id: str, origin: str, state: str,
                     market_id: str, row: dict,
                     trust_score=None, source_status=None, wash_score=None) -> dict:
        """يكتب لقطة سعر + سجل data_quality (ذرّي، لا تكرار)."""
        self.data_gate.validate_origin(origin, source_id, self.conn)
        self._check_state(state)
        self._maybe_sanitize(source_id=source_id, trust_score=trust_score,
                             source_status=source_status, wash_score=wash_score)

        self.conn.execute("BEGIN IMMEDIATE;")
        try:
            # تحقق من التكرار (ticker_snapshot + نفس source_id + ts_utc + market_id)
            dup = self.conn.execute(
                """SELECT id FROM data_quality
                   WHERE source_id = ?
                     AND ts_utc = ?
                     AND metric = 'ticker_snapshot'
                     AND json_extract(notes, '$.market_id') = ?
                   LIMIT 1""",
                (source_id, row["ts_utc"], market_id),
            ).fetchone()

            if dup is not None:
                self.conn.execute("ROLLBACK;")
                dq = DataQualityRepo(self.conn)
                dq.write(source_id=source_id,
                         metric="ticker_snapshot_duplicate",
                         value=1.0,
                         notes=json.dumps({"market_id": market_id,
                                           "ts_utc": row["ts_utc"],
                                           "existing_dq_id": dup["id"]}))
                return {"status": "duplicate", "dq_id": dup["id"]}

            # INSERT tickers
            self.conn.execute(
                """INSERT INTO tickers
                   (market_id, ts_utc, bid, ask, last, volume_24h, change_24h_pct)
                   VALUES (?,?,?,?,?,?,?)""",
                (market_id, row["ts_utc"], row.get("bid"), row.get("ask"),
                 row.get("last"), row.get("volume_24h"),
                 row.get("change_24h_pct")),
            )

            # INSERT data_quality
            dq_id = str(uuid4())
            self.conn.execute(
                """INSERT INTO data_quality
                   (id, source_id, ts_utc, metric, value, notes)
                   VALUES (?,?,?,?,?,?)""",
                (dq_id, source_id, row["ts_utc"], "ticker_snapshot", 1.0,
                 json.dumps({
                     "market_id": market_id,
                     "ticker_ts_utc": row["ts_utc"],
                     "source_ts": row.get("source_ts"),
                     "origin": origin,
                     "state": state,
                 })),
            )
            self._record_state_warning(state, source_id, "ticker_state_warning")
            self.conn.execute("COMMIT;")
            return {"status": "inserted", "dq_id": dq_id}
        except Exception:
            self.conn.execute("ROLLBACK;")
            raise

    def write_trades(self, *, source_id, origin, state, market_id, rows,
                     trust_score=None, source_status=None, wash_score=None) -> int:
        self.data_gate.validate_origin(origin, source_id, self.conn)
        self._check_state(state)
        self._maybe_sanitize(source_id=source_id, trust_score=trust_score,
                             source_status=source_status, wash_score=wash_score)
        n = 0
        self.conn.execute("BEGIN IMMEDIATE;")
        try:
            for r in rows:
                self.conn.execute(
                    """INSERT INTO trades
                       (id, market_id, ts_utc, price, size, side, source)
                       VALUES (?,?,?,?,?,?,?)""",
                    (str(uuid4()), market_id, r["ts_utc"],
                     r["price"], r["size"], r.get("side"), source_id),
                )
                n += 1
            self.conn.execute("COMMIT;")
        except Exception:
            self.conn.execute("ROLLBACK;")
            raise
        return n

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
