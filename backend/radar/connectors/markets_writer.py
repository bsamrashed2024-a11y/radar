"""MarketsWriter — حفظ الأسواق والعملات والمعرّفات.

- لا يعدّل DataGate (لأنه بيانات وصفية، ليس بيانات سوق).
- يحفظ markets + coins + coin_identifiers.
- يضمن سياسة coins.symbol UNIQUE (بلا دمج تلقائي).
- 4 حالات CoinIdentifierOutcome مُصدرة في الوحدة 4:
    CREATED, ALREADY_EXISTS, CONFLICT, UNVERIFIED
- IDENTIFIER_ADDED مؤجلة (لا تُصدر — تحتاج مصدر هوية عالمي).
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4


def resolve_exchange_id(conn: sqlite3.Connection, exchange_ref: str) -> str | None:
    """Resolve a platform reference, preferring its canonical ccxt_id."""
    if not isinstance(exchange_ref, str) or not exchange_ref:
        return None
    row = conn.execute(
        "SELECT id FROM exchanges WHERE ccxt_id = ? LIMIT 1",
        (exchange_ref,),
    ).fetchone()
    if row is not None:
        return row[0]
    row = conn.execute(
        "SELECT id FROM exchanges WHERE id = ? LIMIT 1",
        (exchange_ref,),
    ).fetchone()
    return row[0] if row is not None else None


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


class CoinIdentifierOutcome(str, Enum):
    CREATED = "created"
    IDENTIFIER_ADDED = "identifier_added"   # مؤجلة — لا تُصدر في الوحدة 4
    ALREADY_EXISTS = "already_exists"
    CONFLICT = "conflict"
    UNVERIFIED = "unverified"


class MarketsWriter:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    # ── coins ─────────────────────────────────────

    def _create_coin(self, symbol: str) -> str:
        coin_id = str(uuid4())
        now = _now_utc()
        self.conn.execute(
            """INSERT INTO coins
               (id, symbol, name, slug, is_wrapped, wrapped_of_coin_id,
                categories_json, created_at, updated_at)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (coin_id, symbol, symbol, None, 0, None, None, now, now),
        )
        return coin_id

    # ── coin_identifiers ──────────────────────────

    def save_coin_identifier(
        self, *, exchange_id: str, symbol: str, external_id: str,
        platform: str | None = None, network: str | None = None,
    ) -> tuple[str, CoinIdentifierOutcome]:
        """يحفظ معرّفًا. يُعيد (coin_identifier_id, outcome).

        - ضمن BEGIN IMMEDIATE.
        - 4 حالات مُصدرة: CREATED, ALREADY_EXISTS, CONFLICT, UNVERIFIED.
        - IDENTIFIER_ADDED لا تُصدر (مؤجلة).
        """
        platform_n = platform or ""
        network_n = network or ""
        self.conn.execute("BEGIN IMMEDIATE;")
        try:
            # 1. المعرّف موجود مسبقًا؟
            existing_id = self.conn.execute(
                """SELECT id, coin_id FROM coin_identifiers
                   WHERE source = ? AND external_id = ?
                     AND platform = ? AND network = ?
                   LIMIT 1""",
                (exchange_id, external_id, platform_n, network_n),
            ).fetchone()

            if existing_id is not None:
                if existing_id["coin_id"] is None:
                    self.conn.execute("COMMIT;")
                    return existing_id["id"], CoinIdentifierOutcome.UNVERIFIED
                existing_coin = self.conn.execute(
                    "SELECT id FROM coins WHERE symbol = ? LIMIT 1", (symbol,)
                ).fetchone()
                if existing_coin is not None and existing_id["coin_id"] == existing_coin["id"]:
                    self.conn.execute("COMMIT;")
                    return existing_id["id"], CoinIdentifierOutcome.ALREADY_EXISTS
                # تعارض مؤكد
                self.conn.execute("COMMIT;")
                self._dq("coin_identifier_conflict", 1.0, {
                    "symbol": symbol, "exchange": exchange_id,
                    "external_id": external_id,
                    "existing_coin_id": existing_id["coin_id"],
                    "target_coin_id": existing_coin["id"] if existing_coin else None,
                })
                return existing_id["id"], CoinIdentifierOutcome.CONFLICT

            # 2. المعرّف جديد
            existing_coin = self.conn.execute(
                "SELECT id FROM coins WHERE symbol = ? LIMIT 1", (symbol,)
            ).fetchone()

            if existing_coin is None:
                coin_id = self._create_coin(symbol)
                outcome = CoinIdentifierOutcome.CREATED
            else:
                # Symbol equality alone is not identity proof. Preserve the
                # exchange identifier, but leave coin_id NULL until verified.
                coin_id = None
                outcome = CoinIdentifierOutcome.UNVERIFIED

            ident_id = str(uuid4())
            self.conn.execute(
                """INSERT INTO coin_identifiers
                   (id, coin_id, source, platform, external_id, network,
                    is_primary, created_at)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (ident_id, coin_id, exchange_id, platform_n, external_id,
                 network_n, 0, _now_utc()),
            )
            self.conn.execute("COMMIT;")
            if outcome == CoinIdentifierOutcome.UNVERIFIED:
                self._dq("unverified_coin_symbol", 1.0, {
                    "symbol": symbol, "exchange": exchange_id,
                    "external_id": external_id,
                })
            return ident_id, outcome
        except Exception:
            self.conn.execute("ROLLBACK;")
            raise

    # ── markets ───────────────────────────────────

    def save_market(
        self, *, exchange_id: str, symbol: str,
        base_coin_id: str, quote_coin_id: str,
        market_type: str = "spot", active: int = 1,
    ) -> str:
        """يحفظ/يحدّث سوقًا."""
        self.conn.execute(
            "INSERT OR IGNORE INTO exchanges(id, ccxt_id, display_name, created_at) "
            "VALUES (?,?,?,?)",
            (exchange_id, exchange_id, exchange_id.title(), _now_utc()),
        )
        existing = self.conn.execute(
            """SELECT id, active FROM markets
               WHERE exchange_id = ? AND symbol = ?
                 AND market_type = ?
               LIMIT 1""",
            (exchange_id, symbol, market_type),
        ).fetchone()
        if existing is not None:
            if existing["active"] != active:
                self.conn.execute(
                    "UPDATE markets SET active = ? WHERE id = ?",
                    (active, existing["id"]),
                )
                if active == 0:
                    self._dq("market_deactivated", 1.0, {
                        "exchange": exchange_id, "symbol": symbol,
                        "market_type": market_type,
                    })
            return existing["id"]

        market_id = str(uuid4())
        self.conn.execute(
            """INSERT INTO markets
               (id, exchange_id, base_coin_id, quote_coin_id, symbol,
                market_type, active, created_at)
               VALUES (?,?,?,?,?,?,?,?)""",
            (market_id, exchange_id, base_coin_id, quote_coin_id,
             symbol, market_type, active, _now_utc()),
        )
        self._dq("market_created", 1.0, {
            "exchange": exchange_id, "symbol": symbol,
            "market_type": market_type,
        })
        return market_id

    # ── helpers ───────────────────────────────────

    def _dq(self, metric: str, value: float, notes: dict) -> None:
        from radar.quality.repositories.data_quality_repo import DataQualityRepo
        dq = DataQualityRepo(self.conn)
        # source_id: نجلب من notes إن وُجد، وإلا "market_writer"
        source_id = notes.get("exchange") or notes.get("exchange_id") or "market_writer"
        dq.write(
            source_id=source_id,
            metric=metric,
            value=value,
            notes=json.dumps(notes, ensure_ascii=False),
        )
