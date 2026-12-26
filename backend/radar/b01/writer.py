"""Transactional persistence for B01 observations.

The writer is intentionally internal and fail-closed. It does not publish a
market-data API and never routes crypto through Unit 06 ExternalDataGate.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from contextlib import contextmanager
from uuid import uuid4
from decimal import Decimal

from radar.b01.decimal_utils import canonical_decimal
from radar.b01.liquidity import BookSession, BookIntegrity
from radar.b01.derivatives import FundingObservation, OpenInterestObservation
from radar.connectors.data_states import validate_state
from radar.quality.origin import DataGate
from radar.db.connection import transaction


class B01WriteRejected(ValueError):
    pass


class B01ObservationWriter:
    def __init__(self, conn: sqlite3.Connection, data_gate: DataGate | None = None,
                 freshness_policies: dict[str, dict[str, int]] | None = None):
        self.conn = conn
        self.data_gate = data_gate or DataGate()
        self.freshness_policies = {}
        for policy_id, limits in (freshness_policies or {}).items():
            if not policy_id or not isinstance(limits, dict) or not limits:
                raise ValueError("invalid_leverage_freshness_policy_registry")
            for source_id, maximum in limits.items():
                if not isinstance(source_id, str) or not source_id or isinstance(maximum, bool) or not isinstance(maximum, int) or maximum <= 0:
                    raise ValueError("invalid_leverage_freshness_policy_limit")
            self.freshness_policies[policy_id] = dict(limits)

    def _validate(self, *, source_id: str, origin: str, data_state: str) -> None:
        self.data_gate.validate_origin(origin, source_id, self.conn)
        validate_state(data_state)

    @contextmanager
    def _transaction(self):
        try:
            with transaction(self.conn, immediate=True):
                yield
        except sqlite3.IntegrityError as exc:
            if "UNIQUE constraint failed" in str(exc):
                raise B01WriteRejected("duplicate_observation_identity") from exc
            raise

    @staticmethod
    def _validate_identity(connection_epoch: str, sequence_id: str,
                           profile_version: str, contract_version: str) -> None:
        if not all((connection_epoch, sequence_id, profile_version, contract_version)):
            raise B01WriteRejected("missing_observation_identity_or_version")

    def _market_is_spot(self, market_id: str, source_id: str) -> None:
        row = self.conn.execute(
            "SELECT market_type,exchange_id FROM markets WHERE id=?", (market_id,)
        ).fetchone()
        if row is None:
            raise B01WriteRejected("unknown_market")
        if row["exchange_id"] != source_id:
            raise B01WriteRejected("market_source_exchange_mismatch")
        if row["market_type"] != "spot":
            raise B01WriteRejected("unit_07_accepts_spot_only")

    def write_rest_snapshot(self, *, market_id: str, source_id: str,
                            connection_epoch: str, snapshot,
                            received_at: str, as_of: str,
                            contract_version: str,
                            connection_health: str = "CONNECTED",
                            origin: str = "LIVE", data_state: str = "PARTIAL") -> str:
        self._validate(source_id=source_id, origin=origin, data_state=data_state)
        if not received_at or not as_of:
            raise B01WriteRejected("observation_timestamps_required")
        self._market_is_spot(market_id, source_id)
        self._validate_identity(
            connection_epoch, snapshot.provider_snapshot_ref or "REST_SNAPSHOT",
            snapshot.profile_version, contract_version,
        )
        if snapshot.exchange_id != source_id:
            raise B01WriteRejected("rest_snapshot_source_mismatch")
        if connection_health != "CONNECTED":
            raise B01WriteRejected("connection_not_healthy_for_rest_snapshot")
        if snapshot.integrity_status != "UNVERIFIED" or snapshot.checksum_status not in {"UNSUPPORTED", "UNVERIFIED"}:
            raise B01WriteRejected("rest_snapshot_integrity_must_remain_unverified")
        if data_state != "PARTIAL":
            raise B01WriteRejected("rest_snapshot_must_remain_partial")
        if isinstance(snapshot.depth_limit, bool) or not isinstance(snapshot.depth_limit, int) or snapshot.depth_limit <= 0:
            raise B01WriteRejected("positive_rest_snapshot_depth_limit_required")
        book = snapshot.book
        if book is None or not book.bids or not book.asks:
            raise B01WriteRejected("rest_snapshot_book_required")
        observation_id = str(uuid4())
        with self._transaction():
            self.conn.execute(
                """INSERT INTO orderbook_rest_observations(
                    observation_id,market_id,source_id,connection_epoch,provider_snapshot_ref,
                    source_ts,received_at,as_of,depth_limit,connection_health,
                    integrity_status,checksum_status,exchange_profile_version,contract_version,
                    top_bid_price,top_bid_quantity,top_ask_price,top_ask_quantity,origin,data_state)
                   VALUES(?,?,?,?,?,?,?,?,?,'CONNECTED','UNVERIFIED',?,?,?,?,?,?,?,?,?)""",
                (observation_id, market_id, source_id, connection_epoch,
                 snapshot.provider_snapshot_ref, snapshot.source_ts, received_at, as_of,
                 snapshot.depth_limit, snapshot.checksum_status, snapshot.profile_version,
                 contract_version, canonical_decimal(book.best_bid),
                 canonical_decimal(book.bids[0].quantity), canonical_decimal(book.best_ask),
                 canonical_decimal(book.asks[0].quantity), origin, data_state),
            )
            self.conn.executemany(
                """INSERT INTO orderbook_rest_observation_levels(
                    observation_id,side,level_index,price_decimal,quantity_decimal)
                   VALUES(?,?,?,?,?)""",
                [(observation_id, side, index, canonical_decimal(level.price),
                  canonical_decimal(level.quantity))
                 for side, levels in (("BID", book.bids), ("ASK", book.asks))
                 for index, level in enumerate(levels)],
            )
            self.conn.execute(
                """INSERT INTO orderbook_stream_state(
                    market_id,source_id,metric_id,connection_epoch,connection_health,
                    integrity_status,last_sequence_id,last_source_ts,reason_code,updated_at)
                   VALUES(?,?,'orderbook_rest',?,'CONNECTED','UNVERIFIED',NULL,?,
                          'rest_snapshot_no_continuity_proof',?)
                   ON CONFLICT(market_id,source_id,metric_id) DO UPDATE SET
                    connection_epoch=excluded.connection_epoch,
                    connection_health=excluded.connection_health,
                    integrity_status=excluded.integrity_status,
                    last_sequence_id=NULL,last_source_ts=excluded.last_source_ts,
                    reason_code=excluded.reason_code,updated_at=excluded.updated_at""",
                (market_id, source_id, connection_epoch, snapshot.source_ts, as_of),
            )
        return observation_id

    def write_orderbook(self, *, market_id: str, source_id: str,
                        connection_epoch: str, sequence_id: str,
                        session: BookSession, source_ts: str | None,
                        received_at: str, as_of: str, profile_version: str,
                        contract_version: str, observation_kind: str,
                        connection_health: str,
                        origin: str = "LIVE", data_state: str = "PARTIAL") -> str:
        self._validate(source_id=source_id, origin=origin, data_state=data_state)
        if not received_at or not as_of:
            raise B01WriteRejected("observation_timestamps_required")
        self._market_is_spot(market_id, source_id)
        self._validate_identity(connection_epoch, sequence_id, profile_version, contract_version)
        if session.profile is None or session.profile.profile_version != profile_version:
            raise B01WriteRejected("exchange_profile_version_mismatch")
        if observation_kind not in {"SNAPSHOT", "DIFF"}:
            raise B01WriteRejected("invalid_orderbook_observation_kind")
        if connection_health != "CONNECTED":
            raise B01WriteRejected("connection_not_healthy_for_book_publish")
        if (session.market_id != market_id or session.source_id != source_id
                or session.connection_epoch != connection_epoch
                or session.last_sequence != str(sequence_id)
                or session.integrity is not BookIntegrity.SYNCED or session.book is None):
            raise B01WriteRejected("book_session_not_synced_or_identity_mismatch")
        book = session.book
        if session.checksum_status not in {"VERIFIED", "UNSUPPORTED"}:
            raise B01WriteRejected("checksum_not_acceptable")
        observation_id = str(uuid4())
        with self._transaction():
            self.conn.execute(
                """INSERT INTO orderbook_observations(
                    observation_id,market_id,source_id,connection_epoch,sequence_id,
                    observation_kind,source_ts,received_at,as_of,connection_health,
                    integrity_status,checksum_status,origin,data_state,
                    exchange_profile_version,contract_version,
                    top_bid_price,top_bid_quantity,top_ask_price,top_ask_quantity)
                   VALUES(?,?,?,?,?,?,?,?,?,?, 'SYNCED',?,?,?,?,?,?,?,?,?)""",
                (observation_id, market_id, source_id, connection_epoch, sequence_id,
                 observation_kind, source_ts, received_at, as_of, connection_health,
                 session.checksum_status, origin, data_state,
                 profile_version, contract_version, canonical_decimal(book.best_bid),
                 canonical_decimal(book.bids[0].quantity),
                 canonical_decimal(book.best_ask), canonical_decimal(book.asks[0].quantity)),
            )
            self.conn.executemany(
                """INSERT INTO orderbook_observation_levels(
                    observation_id,side,level_index,price_decimal,quantity_decimal)
                   VALUES(?,?,?,?,?)""",
                [(observation_id, side, i, canonical_decimal(level.price),
                  canonical_decimal(level.quantity))
                 for side, levels in (("BID", book.bids), ("ASK", book.asks))
                 for i, level in enumerate(levels)],
            )
            self.conn.execute(
                """INSERT INTO orderbook_stream_state(
                    market_id,source_id,metric_id,connection_epoch,connection_health,
                    integrity_status,last_sequence_id,last_source_ts,reason_code,updated_at)
                   VALUES(?,?,'orderbook',?,'CONNECTED','SYNCED',?,?,NULL,?)
                   ON CONFLICT(market_id,source_id,metric_id) DO UPDATE SET
                    connection_epoch=excluded.connection_epoch,
                    connection_health=excluded.connection_health,
                    integrity_status=excluded.integrity_status,
                    last_sequence_id=excluded.last_sequence_id,
                    last_source_ts=excluded.last_source_ts,
                    reason_code=NULL,updated_at=excluded.updated_at""",
                (market_id, source_id, connection_epoch, sequence_id, source_ts, as_of),
            )
        return observation_id

    def write_funding(self, *, market_id: str, source_id: str,
                      connection_epoch: str, sequence_id: str,
                      observation: FundingObservation, source_ts: str | None,
                      received_at: str, as_of: str, profile_version: str,
                      contract_version: str, rate_kind: str,
                      origin: str = "LIVE", data_state: str = "PARTIAL") -> str:
        self._validate(source_id=source_id, origin=origin, data_state=data_state)
        if not received_at or not as_of:
            raise B01WriteRejected("observation_timestamps_required")
        if rate_kind not in {"SETTLED", "PREDICTED"}:
            raise B01WriteRejected("invalid_funding_rate_kind")
        self._market_is_derivative(market_id, source_id)
        self._validate_identity(connection_epoch, sequence_id, profile_version, contract_version)
        observation_id = str(uuid4())
        with self._transaction():
            self.conn.execute(
                """INSERT INTO funding_observations(
                    observation_id,market_id,source_id,connection_epoch,sequence_id,
                    source_ts,received_at,as_of,funding_rate_decimal,
                    funding_interval_seconds,next_funding_ts,funding_convention,
                    exchange_profile_version,contract_version,origin,data_state,rate_kind)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (observation_id, market_id, source_id, connection_epoch, sequence_id,
                 source_ts, received_at, as_of, canonical_decimal(observation.rate),
                 observation.interval_seconds, observation.next_funding_ts,
                 observation.convention, profile_version, contract_version, origin, data_state, rate_kind),
            )
        return observation_id

    def write_open_interest(self, *, market_id: str, source_id: str,
                            connection_epoch: str, sequence_id: str,
                            observation: OpenInterestObservation, source_ts: str | None,
                            received_at: str, as_of: str, profile_version: str,
                            contract_version: str, origin: str = "LIVE",
                            data_state: str = "PARTIAL", comparability_key: dict | None = None) -> str:
        self._validate(source_id=source_id, origin=origin, data_state=data_state)
        if not received_at or not as_of:
            raise B01WriteRejected("observation_timestamps_required")
        self._market_is_derivative(market_id, source_id)
        self._validate_identity(connection_epoch, sequence_id, profile_version, contract_version)
        observation_id = str(uuid4())
        with self._transaction():
            self.conn.execute(
                """INSERT INTO open_interest_observations(
                    observation_id,market_id,source_id,connection_epoch,sequence_id,
                    source_ts,received_at,as_of,raw_value_decimal,raw_unit,
                    provider_notional_decimal,notional_currency,comparability_key,
                    exchange_profile_version,contract_version,origin,data_state)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (observation_id, market_id, source_id, connection_epoch, sequence_id,
                 source_ts, received_at, as_of, canonical_decimal(observation.raw_value),
                 observation.raw_unit,
                 None if observation.provider_notional is None else canonical_decimal(observation.provider_notional),
                 observation.notional_currency,
                 None if comparability_key is None else json.dumps(comparability_key, sort_keys=True),
                 profile_version, contract_version, origin, data_state),
            )
        return observation_id

    def _market_is_derivative(self, market_id: str, source_id: str) -> None:
        row = self.conn.execute(
            "SELECT market_type,exchange_id FROM markets WHERE id=?", (market_id,)
        ).fetchone()
        if row is None:
            raise B01WriteRejected("unknown_market")
        if row["exchange_id"] != source_id:
            raise B01WriteRejected("market_source_exchange_mismatch")
        if row["market_type"] not in {"futures", "swap"}:
            raise B01WriteRejected("derivatives_market_required")

    def write_long_short(self, *, market_id: str, source_id: str,
                         connection_epoch: str, sequence_id: str,
                         long_pct, short_pct, ratio, population_definition: str,
                         source_ts: str | None, received_at: str, as_of: str,
                         profile_version: str, contract_version: str,
                         time_window_seconds: int | None = None,
                         comparability_key: dict | None = None,
                         origin: str = "LIVE", data_state: str = "PARTIAL") -> str:
        self._validate(source_id=source_id, origin=origin, data_state=data_state)
        if not received_at or not as_of:
            raise B01WriteRejected("observation_timestamps_required")
        self._market_is_derivative(market_id, source_id)
        self._validate_identity(connection_epoch, sequence_id, profile_version, contract_version)
        if not population_definition:
            raise B01WriteRejected("population_definition_required")
        if time_window_seconds is not None and (
            isinstance(time_window_seconds, bool) or not isinstance(time_window_seconds, int)
            or time_window_seconds <= 0
        ):
            raise B01WriteRejected("invalid_long_short_time_window")
        values = [None if v is None else canonical_decimal(v, non_negative=True)
                  for v in (long_pct, short_pct, ratio)]
        for pct in values[:2]:
            if pct is not None and not (Decimal("0") <= Decimal(pct) <= Decimal("100")):
                raise B01WriteRejected("percentage_out_of_range")
        observation_id = str(uuid4())
        with self._transaction():
            self.conn.execute(
                """INSERT INTO long_short_observations(
                    observation_id,market_id,source_id,connection_epoch,sequence_id,
                    source_ts,received_at,as_of,long_pct_decimal,short_pct_decimal,
                    ratio_decimal,population_definition,time_window_seconds,comparability_key,
                    exchange_profile_version,contract_version,origin,data_state)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (observation_id, market_id, source_id, connection_epoch, sequence_id,
                 source_ts, received_at, as_of, values[0], values[1], values[2],
                 population_definition, time_window_seconds,
                 None if comparability_key is None else json.dumps(comparability_key, sort_keys=True),
                 profile_version, contract_version, origin, data_state),
            )
        return observation_id

    def write_liquidation(self, *, market_id: str, source_id: str,
                          connection_epoch: str, provider_event_id: str | None,
                          dedupe_key: str, source_event_ts: str, received_at: str,
                          side: str, amount, amount_unit: str, price=None,
                          dedupe_method_version: str, profile_version: str,
                          contract_version: str, integrity_status: str = "SYNCED",
                          origin: str = "LIVE", data_state: str = "PARTIAL") -> str:
        self._validate(source_id=source_id, origin=origin, data_state=data_state)
        if not received_at or not source_event_ts:
            raise B01WriteRejected("observation_timestamps_required")
        self._market_is_derivative(market_id, source_id)
        if side not in {"LONG", "SHORT"}:
            raise B01WriteRejected("invalid_liquidation_side")
        self._validate_identity(connection_epoch, dedupe_key, profile_version, contract_version)
        if not dedupe_method_version:
            raise B01WriteRejected("liquidation_dedupe_identity_required")
        allowed_units = {"USD", "CONTRACTS", "BASE_ASSET", "QUOTE_ASSET", "OTHER"}
        if amount_unit not in allowed_units:
            raise B01WriteRejected("invalid_liquidation_amount_unit")
        allowed_integrity = {"SYNCING", "SYNCED", "GAP_DETECTED", "STALE", "LEGACY_UNVERIFIED", "UNVERIFIED"}
        if integrity_status not in allowed_integrity:
            raise B01WriteRejected("invalid_liquidation_integrity_status")
        event_id = str(uuid4())
        with self._transaction():
            self.conn.execute(
                """INSERT INTO liquidation_events(
                    event_id,market_id,source_id,connection_epoch,provider_event_id,
                    dedupe_key,source_event_ts,received_at,side,amount_decimal,
                    amount_unit,price_decimal,dedupe_method_version,
                    exchange_profile_version,contract_version,integrity_status,origin,data_state)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (event_id, market_id, source_id, connection_epoch, provider_event_id,
                 dedupe_key, source_event_ts, received_at, side,
                 canonical_decimal(amount, non_negative=True), amount_unit,
                 None if price is None else canonical_decimal(price, positive=True),
                 dedupe_method_version, profile_version, contract_version,
                 integrity_status, origin, data_state),
            )
        return event_id


    def write_leverage(self, *, market_id: str, source_id: str,
                       connection_epoch: str, sequence_id: str, status: str,
                       value, source_ts: str | None, received_at: str, as_of: str,
                       profile_version: str, contract_version: str,
                       input_source_ids: list[str] | tuple[str, ...] = (),
                       formula_id: str | None = None, formula_version: str | None = None,
                       reason_code: str | None = None, freshness_policy_id: str | None = None,
                       source_timestamps: dict[str, str] | None = None,
                       origin: str = "LIVE", data_state: str = "PARTIAL") -> str:
        self._validate(source_id=source_id, origin=origin, data_state=data_state)
        if not received_at or not as_of:
            raise B01WriteRejected("observation_timestamps_required")
        self._market_is_derivative(market_id, source_id)
        self._validate_identity(connection_epoch, sequence_id, profile_version, contract_version)
        if status not in {"VENUE_REPORTED", "COMPUTED", "UNAVAILABLE"}:
            raise B01WriteRejected("invalid_leverage_status")
        if any(not isinstance(item, str) or not item for item in input_source_ids):
            raise B01WriteRejected("invalid_leverage_input_source")
        sources = sorted(set(input_source_ids))
        freshness_evidence = []
        if bool(formula_id) != bool(formula_version):
            raise B01WriteRejected("leverage_formula_version_required")
        if status == "VENUE_REPORTED":
            if value is None or formula_id is not None or formula_version is not None:
                raise B01WriteRejected("invalid_venue_reported_leverage")
            if not sources:
                sources = [source_id]
            if source_id not in sources:
                raise B01WriteRejected("venue_leverage_source_required")
        elif status == "COMPUTED":
            if value is None or not formula_id or not formula_version:
                raise B01WriteRejected("computed_leverage_formula_required")
            if not sources:
                raise B01WriteRejected("computed_leverage_inputs_required")
            if not freshness_policy_id:
                raise B01WriteRejected("computed_leverage_freshness_policy_required")
            policy_limits = self.freshness_policies.get(freshness_policy_id)
            if policy_limits is None:
                raise B01WriteRejected("computed_leverage_freshness_policy_unapproved")
            if not isinstance(source_timestamps, dict) or set(source_timestamps) != set(sources):
                raise B01WriteRejected("computed_leverage_freshness_evidence_required")
            if not set(sources).issubset(policy_limits):
                raise B01WriteRejected("computed_leverage_freshness_sources_mismatch")
            try:
                evaluated_at = datetime.fromisoformat(as_of.replace("Z", "+00:00"))
                if evaluated_at.tzinfo is None:
                    raise ValueError("timezone_required")
                evaluated_at = evaluated_at.astimezone(timezone.utc)
            except (AttributeError, ValueError) as exc:
                raise B01WriteRejected("invalid_leverage_as_of") from exc
            for input_source in sources:
                max_age = policy_limits[input_source]
                source_ts = source_timestamps[input_source]
                try:
                    source_time = datetime.fromisoformat(source_ts.replace("Z", "+00:00"))
                    if source_time.tzinfo is None:
                        raise ValueError("timezone_required")
                    source_time = source_time.astimezone(timezone.utc)
                except (AttributeError, ValueError) as exc:
                    raise B01WriteRejected("invalid_leverage_source_timestamp") from exc
                age_seconds = (evaluated_at - source_time).total_seconds()
                if age_seconds < 0:
                    raise B01WriteRejected("leverage_input_timestamp_in_future")
                if age_seconds > max_age:
                    raise B01WriteRejected("computed_leverage_inputs_stale")
                freshness_evidence.append({
                    "source_id": input_source, "source_ts": source_ts,
                    "age_seconds": round(age_seconds, 6), "max_age_seconds": max_age,
                })
        else:
            if value is not None or not reason_code:
                raise B01WriteRejected("unavailable_leverage_reason_required")
        for input_source in sources:
            exists = self.conn.execute(
                "SELECT 1 FROM data_sources WHERE id=?", (input_source,)
            ).fetchone()
            if exists is None:
                raise B01WriteRejected("unknown_leverage_input_source")
        value_text = None if value is None else canonical_decimal(value, positive=True)
        sources_json = json.dumps(sources, sort_keys=True, separators=(",", ":"))
        freshness_json = json.dumps(freshness_evidence, sort_keys=True, separators=(",", ":"))
        observation_id = str(uuid4())
        with self._transaction():
            self.conn.execute(
                """INSERT INTO leverage_observations(
                    observation_id,market_id,source_id,connection_epoch,sequence_id,
                    source_ts,received_at,as_of,status,value_decimal,input_source_ids_json,
                    formula_id,formula_version,reason_code,freshness_policy_id,
                    freshness_evidence_json,exchange_profile_version,contract_version,
                    origin,data_state)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (observation_id, market_id, source_id, connection_epoch, sequence_id,
                 source_ts, received_at, as_of, status, value_text, sources_json,
                 formula_id, formula_version, reason_code, freshness_policy_id,
                 freshness_json, profile_version, contract_version, origin, data_state),
            )
        return observation_id

    def write_stream_state(self, *, market_id: str, source_id: str, metric_id: str,
                           connection_epoch: str | None, connection_health: str,
                           integrity_status: str, last_sequence_id: str | None,
                           last_source_ts: str | None, reason_code: str | None,
                           updated_at: str) -> None:
        """Persist connection health separately from book integrity per source/market/metric."""
        allowed_health = {"CONNECTED", "DEGRADED", "DISCONNECTED", "RATE_LIMITED",
                          "ACCESS_DENIED", "GEO_BLOCKED"}
        allowed_integrity = {"SYNCING", "SYNCED", "GAP_DETECTED", "STALE",
                             "LEGACY_UNVERIFIED", "UNVERIFIED"}
        if connection_health not in allowed_health:
            raise B01WriteRejected("invalid_connection_health")
        if integrity_status not in allowed_integrity:
            raise B01WriteRejected("invalid_orderbook_integrity")
        if not market_id or not source_id or not metric_id or not updated_at:
            raise B01WriteRejected("stream_state_identity_required")
        source = self.conn.execute(
            "SELECT kind FROM data_sources WHERE id=?", (source_id,)
        ).fetchone()
        market = self.conn.execute(
            "SELECT exchange_id FROM markets WHERE id=?", (market_id,)
        ).fetchone()
        if source is None or source["kind"] != "exchange":
            raise B01WriteRejected("exchange_source_required")
        if market is None:
            raise B01WriteRejected("unknown_market")
        if market["exchange_id"] != source_id:
            raise B01WriteRejected("market_source_exchange_mismatch")
        with self._transaction():
            self.conn.execute(
                """INSERT INTO orderbook_stream_state(
                    market_id,source_id,metric_id,connection_epoch,connection_health,
                    integrity_status,last_sequence_id,last_source_ts,reason_code,updated_at)
                   VALUES(?,?,?,?,?,?,?,?,?,?)
                   ON CONFLICT(market_id,source_id,metric_id) DO UPDATE SET
                    connection_epoch=excluded.connection_epoch,
                    connection_health=excluded.connection_health,
                    integrity_status=excluded.integrity_status,
                    last_sequence_id=excluded.last_sequence_id,
                    last_source_ts=excluded.last_source_ts,
                    reason_code=excluded.reason_code,updated_at=excluded.updated_at""",
                (market_id, source_id, metric_id, connection_epoch, connection_health,
                 integrity_status, last_sequence_id, last_source_ts, reason_code, updated_at),
            )
