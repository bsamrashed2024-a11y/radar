"""Internal read-only boundary for B01 observations.

This module deliberately does not expose a public HTTP route, aggregate
incomparable derivatives, or infer freshness from timestamps. Callers receive
the stored provenance and explicit eligibility flags and must apply separately
approved production policies before treating any observation as current.
"""
from __future__ import annotations

import sqlite3
from decimal import Decimal, InvalidOperation
from typing import Any


class B01ReadRejected(ValueError):
    """Raised when a read request cannot be safely resolved."""


class B01ReadService:
    CONTRACT_VERSION = "b01-read-v1"

    # (table, stream metric ID, optional sequence prefix). Open-interest
    # current/history are distinct evidence families in the collector and must
    # never be silently mixed by one generic read.
    _DERIVATIVE_TABLES = {
        "funding": ("funding_observations", "funding", None),
        "open_interest_current": ("open_interest_observations", "open_interest_current", "current:%"),
        "open_interest_history": ("open_interest_observations", "open_interest_history", "history:%"),
        "long_short": ("long_short_observations", "long_short_global_accounts", None),
        "leverage": ("leverage_observations", None, None),
    }

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    @staticmethod
    def _required_identity(market_id: str, source_id: str) -> None:
        if not isinstance(market_id, str) or not market_id.strip():
            raise B01ReadRejected("market_id_required")
        if not isinstance(source_id, str) or not source_id.strip():
            raise B01ReadRejected("source_id_required")

    def _validate_market(self, market_id: str, source_id: str, *, expected: str) -> None:
        row = self.conn.execute(
            "SELECT market_type, exchange_id FROM markets WHERE id=?", (market_id,)
        ).fetchone()
        if row is None:
            raise B01ReadRejected("unknown_market")
        if row["exchange_id"] != source_id:
            raise B01ReadRejected("market_source_exchange_mismatch")
        allowed = {"spot"} if expected == "spot" else {"swap", "futures"}
        if row["market_type"] not in allowed:
            raise B01ReadRejected("spot_market_required" if expected == "spot" else "derivatives_market_required")

    @staticmethod
    def _levels_match_observation(observation: dict[str, Any], levels: list[dict[str, Any]]) -> bool:
        """Validate persisted depth structure against its observation header.

        This is structural integrity only: it applies no depth/completeness
        threshold and does not establish freshness or production eligibility.
        """
        if not levels:
            return False
        grouped = {"BID": [], "ASK": []}
        try:
            for level in levels:
                side = level["side"]
                if side not in grouped:
                    return False
                grouped[side].append(level)
            if not grouped["BID"] or not grouped["ASK"]:
                return False

            parsed: dict[str, list[tuple[Decimal, Decimal]]] = {}
            for side, rows in grouped.items():
                rows.sort(key=lambda row: row["level_index"])
                if [row["level_index"] for row in rows] != list(range(len(rows))):
                    return False
                parsed[side] = []
                for row in rows:
                    price = Decimal(str(row["price_decimal"]))
                    quantity = Decimal(str(row["quantity_decimal"]))
                    if not price.is_finite() or not quantity.is_finite() or price <= 0 or quantity <= 0:
                        return False
                    parsed[side].append((price, quantity))

            bids, asks = parsed["BID"], parsed["ASK"]
            if any(bids[i][0] <= bids[i + 1][0] for i in range(len(bids) - 1)):
                return False
            if any(asks[i][0] >= asks[i + 1][0] for i in range(len(asks) - 1)):
                return False
            header = (
                Decimal(str(observation["top_bid_price"])),
                Decimal(str(observation["top_bid_quantity"])),
                Decimal(str(observation["top_ask_price"])),
                Decimal(str(observation["top_ask_quantity"])),
            )
            if not all(value.is_finite() and value > 0 for value in header):
                return False
            if bids[0] != header[:2] or asks[0] != header[2:]:
                return False
            return bids[0][0] < asks[0][0]
        except (KeyError, TypeError, ValueError, InvalidOperation):
            return False

    def historical_orderbook(
        self, *, observation_id: str, market_id: str, source_id: str
    ) -> dict[str, Any] | None:
        """Read one persisted book using its own historical integrity evidence.

        Deliberately does not join the mutable current stream-state row: a later
        gap or reconnect must not rewrite the recorded integrity of this
        historical observation. This never makes the observation production-
        eligible because freshness remains unassessed.
        """
        self._required_identity(market_id, source_id)
        if not isinstance(observation_id, str) or not observation_id.strip():
            raise B01ReadRejected("observation_id_required")
        self._validate_market(market_id, source_id, expected="spot")
        row = self.conn.execute(
            """SELECT * FROM orderbook_observations
               WHERE observation_id=? AND market_id=? AND source_id=?""",
            (observation_id, market_id, source_id),
        ).fetchone()
        if row is None:
            return None
        result = dict(row)
        eligible = (
            result["integrity_status"] == "SYNCED"
            and result["origin"] == "LIVE"
            and result["checksum_status"] in {"VERIFIED", "UNSUPPORTED"}
        )
        result["historical_integrity_status"] = result["integrity_status"]
        result["observation_integrity_eligible"] = eligible
        result["current_stream_state_applied"] = False
        result["origin_eligible"] = result["origin"] == "LIVE"
        result["production_eligible"] = False
        result["freshness"] = "UNASSESSED"
        result["read_contract_version"] = self.CONTRACT_VERSION
        levels = []
        if eligible:
            rows = self.conn.execute(
                """SELECT side, level_index, price_decimal, quantity_decimal
                   FROM orderbook_observation_levels
                   WHERE observation_id=?
                   ORDER BY side, level_index""",
                (observation_id,),
            ).fetchall()
            levels = [dict(level) for level in rows]
        levels_ok = eligible and self._levels_match_observation(result, levels)
        result["levels_integrity_eligible"] = levels_ok
        result["historical_integrity_eligible"] = eligible and levels_ok
        result["levels"] = levels if levels_ok else []
        return result

    def historical_derivative(
        self, *, metric: str, observation_id: str, market_id: str, source_id: str
    ) -> dict[str, Any] | None:
        """Read one raw derivative row without borrowing mutable stream state.

        The current schema does not persist per-observation continuity for
        REST-derived metrics. Report that absence explicitly rather than
        inferring historical integrity from the latest stream-state row.
        """
        self._required_identity(market_id, source_id)
        if not isinstance(observation_id, str) or not observation_id.strip():
            raise B01ReadRejected("observation_id_required")
        self._validate_market(market_id, source_id, expected="derivatives")
        if metric not in self._DERIVATIVE_TABLES:
            raise B01ReadRejected("unsupported_derivative_metric")
        table, _, sequence_prefix = self._DERIVATIVE_TABLES[metric]
        row = self.conn.execute(
            f"""SELECT * FROM {table}
                WHERE observation_id=? AND market_id=? AND source_id=?""",
            (observation_id, market_id, source_id),
        ).fetchone()
        if row is None:
            return None
        result = dict(row)
        if sequence_prefix is not None and not result["sequence_id"].startswith(sequence_prefix[:-1]):
            raise B01ReadRejected("historical_derivative_metric_identity_mismatch")
        result["historical_integrity_status"] = "NOT_STORED"
        result["continuity_verified"] = False
        result["current_stream_state_applied"] = False
        result["origin_eligible"] = result["origin"] == "LIVE"
        result["production_eligible"] = False
        result["freshness"] = "UNASSESSED"
        result["read_contract_version"] = self.CONTRACT_VERSION
        return result

    @staticmethod
    def _liquidation_event_structure_valid(event: dict[str, Any]) -> bool:
        """Check raw event fields before exposing event-level integrity eligibility."""
        if event.get("side") not in {"LONG", "SHORT"}:
            return False
        if event.get("amount_unit") not in {
            "USD", "CONTRACTS", "BASE_ASSET", "QUOTE_ASSET", "OTHER"
        }:
            return False
        try:
            amount = Decimal(str(event.get("amount_decimal")))
            if not amount.is_finite() or amount <= 0:
                return False
            price_raw = event.get("price_decimal")
            if price_raw is not None:
                price = Decimal(str(price_raw))
                if not price.is_finite() or price <= 0:
                    return False
        except (InvalidOperation, TypeError, ValueError):
            return False
        return event.get("data_state") in {"LIVE", "DELAYED", "PARTIAL"}

    def historical_liquidation(
        self, *, event_id: str, market_id: str, source_id: str
    ) -> dict[str, Any] | None:
        """Read one exact liquidation event without inferring stream continuity.

        Event-level integrity is reported from the stored row only. This
        boundary never borrows mutable current stream state or marks an event
        production-eligible; freshness and stream completeness remain
        unassessed.
        """
        self._required_identity(market_id, source_id)
        if not isinstance(event_id, str) or not event_id.strip():
            raise B01ReadRejected("event_id_required")
        self._validate_market(market_id, source_id, expected="derivatives")
        row = self.conn.execute(
            """SELECT * FROM liquidation_events
               WHERE event_id=? AND market_id=? AND source_id=?""",
            (event_id, market_id, source_id),
        ).fetchone()
        if row is None:
            return None
        result = dict(row)
        result["historical_integrity_status"] = result["integrity_status"]
        result["event_integrity_eligible"] = (
            result["integrity_status"] == "SYNCED"
            and result["origin"] == "LIVE"
            and self._liquidation_event_structure_valid(result)
        )
        result["current_stream_state_applied"] = False
        result["origin_eligible"] = result["origin"] == "LIVE"
        result["production_eligible"] = False
        result["freshness"] = "UNASSESSED"
        result["read_contract_version"] = self.CONTRACT_VERSION
        return result

    def latest_orderbook(self, *, market_id: str, source_id: str) -> dict[str, Any] | None:
        """Return the newest stored book with levels only when integrity permits.

        This is not a freshness decision: no unapproved age threshold is
        applied, and the response always reports freshness as UNASSESSED.
        """
        self._required_identity(market_id, source_id)
        self._validate_market(market_id, source_id, expected="spot")
        row = self.conn.execute(
            """SELECT * FROM orderbook_observations
               WHERE market_id=? AND source_id=?
               ORDER BY as_of DESC, received_at DESC, observation_id DESC
               LIMIT 1""",
            (market_id, source_id),
        ).fetchone()
        if row is None:
            return None
        result = dict(row)
        state = self.conn.execute(
            """SELECT connection_epoch, connection_health, integrity_status, last_sequence_id,
                      last_source_ts, reason_code, updated_at
               FROM orderbook_stream_state
               WHERE market_id=? AND source_id=? AND metric_id='orderbook'""",
            (market_id, source_id),
        ).fetchone()
        result["stream_state"] = None if state is None else dict(state)
        integrity_ok = (
            result["integrity_status"] == "SYNCED"
            and result["connection_health"] == "CONNECTED"
            and result["origin"] == "LIVE"
            and result["checksum_status"] in {"VERIFIED", "UNSUPPORTED"}
            and state is not None
            and state["integrity_status"] == "SYNCED"
            and state["connection_health"] == "CONNECTED"
            and state["last_sequence_id"] == result["sequence_id"]
            and state["connection_epoch"] == result["connection_epoch"]
        )
        result["stream_integrity_eligible"] = integrity_ok
        result["origin_eligible"] = result["origin"] == "LIVE"
        result["production_eligible"] = False
        result["freshness"] = "UNASSESSED"
        result["read_contract_version"] = self.CONTRACT_VERSION
        levels = []
        if integrity_ok:
            rows = self.conn.execute(
                """SELECT side, level_index, price_decimal, quantity_decimal
                   FROM orderbook_observation_levels
                   WHERE observation_id=?
                   ORDER BY side, level_index""",
                (result["observation_id"],),
            ).fetchall()
            levels = [dict(level) for level in rows]
        levels_ok = integrity_ok and self._levels_match_observation(result, levels)
        result["levels_integrity_eligible"] = levels_ok
        result["integrity_eligible"] = integrity_ok and levels_ok
        # Never leak an unsynchronized or structurally inconsistent book as usable depth.
        result["levels"] = levels if levels_ok else []
        return result

    def latest_derivative(self, *, metric: str, market_id: str,
                          source_id: str) -> dict[str, Any] | None:
        """Return one raw observation; never normalize or aggregate semantics."""
        self._required_identity(market_id, source_id)
        self._validate_market(market_id, source_id, expected="derivatives")
        if metric not in self._DERIVATIVE_TABLES:
            raise B01ReadRejected("unsupported_derivative_metric")
        table, stream_metric_id, sequence_prefix = self._DERIVATIVE_TABLES[metric]
        sql = f"""SELECT * FROM {table}
                  WHERE market_id=? AND source_id=?"""
        params = (market_id, source_id)
        if sequence_prefix is not None:
            sql += " AND sequence_id LIKE ?"
            params += (sequence_prefix,)
        sql += " ORDER BY (source_ts IS NULL) ASC, source_ts DESC, as_of DESC, received_at DESC, observation_id DESC LIMIT 1"
        row = self.conn.execute(sql, params).fetchone()
        if row is None:
            return None
        result = dict(row)
        state = None
        if stream_metric_id is not None:
            state = self.conn.execute(
                """SELECT connection_epoch, connection_health, integrity_status,
                          last_sequence_id, last_source_ts, reason_code, updated_at
                   FROM orderbook_stream_state
                   WHERE market_id=? AND source_id=? AND metric_id=?""",
                (market_id, source_id, stream_metric_id),
            ).fetchone()
        result["stream_state"] = None if state is None else dict(state)
        result["continuity_verified"] = bool(
            state is not None
            and result["origin"] == "LIVE"
            and state["connection_health"] == "CONNECTED"
            and state["integrity_status"] == "SYNCED"
            and state["connection_epoch"] == result["connection_epoch"]
            and state["last_sequence_id"] == result["sequence_id"]
        )
        result["origin_eligible"] = result["origin"] == "LIVE"
        result["production_eligible"] = False
        result["freshness"] = "UNASSESSED"
        result["read_contract_version"] = self.CONTRACT_VERSION
        return result
