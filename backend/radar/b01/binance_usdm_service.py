"""Persistence orchestration for Binance USDⓈ-M public derivatives data.

REST observations remain PARTIAL and their continuity integrity remains
UNVERIFIED. All timestamps come from an injected clock; no wall-clock reads
or retries are hidden in this service.
"""
from __future__ import annotations

import asyncio
from collections.abc import Callable
from uuid import uuid4

import httpx

from radar.b01.binance_usdm_derivatives import (
    BinanceDerivativesHttpError,
    BinanceUSDMDerivativesAdapter,
)
from radar.b01.writer import B01ObservationWriter


SOURCE_ID = "binance"
PROFILE_VERSION = "binance-usdm-derivatives-v1"
CONTRACT_VERSION = "b01-v1"


class BinanceUSDMDerivativesCollector:
    def __init__(
        self,
        *,
        writer: B01ObservationWriter,
        clock: Callable[[], str],
        adapter: BinanceUSDMDerivativesAdapter | None = None,
        epoch_factory: Callable[[], str] = lambda: str(uuid4()),
    ):
        self.writer = writer
        self.clock = clock
        self.adapter = adapter or BinanceUSDMDerivativesAdapter()
        self.connection_epoch = epoch_factory()
        if not self.connection_epoch:
            raise ValueError("connection_epoch_required")

    def _state(
        self, *, market_id: str, metric_id: str, health: str,
        integrity: str, sequence_id: str | None, source_ts: str | None,
        reason: str | None,
    ) -> None:
        self.writer.write_stream_state(
            market_id=market_id, source_id=SOURCE_ID, metric_id=metric_id,
            connection_epoch=self.connection_epoch, connection_health=health,
            integrity_status=integrity, last_sequence_id=sequence_id,
            last_source_ts=source_ts, reason_code=reason, updated_at=self.clock(),
        )

    @staticmethod
    def _failure_state(error: Exception) -> tuple[str, str]:
        if isinstance(error, BinanceDerivativesHttpError):
            health = error.state if error.state != "ERROR" else "DEGRADED"
            reason = f"http_{error.status_code}"
            if error.retry_after:
                reason += f"_retry_after_{error.retry_after}"
            return health, reason
        return "DEGRADED", "adapter_or_persistence_error"

    def _persist_funding(self, market_id: str, rows, received_at: str, as_of: str) -> int:
        rows = sorted(rows, key=lambda row: row.funding_time_ms)
        count = 0
        for row in rows:
            self.writer.write_funding(
                market_id=market_id, source_id=SOURCE_ID,
                connection_epoch=self.connection_epoch,
                sequence_id=f"funding:{row.funding_time_ms}",
                observation=row.observation, source_ts=row.source_ts,
                received_at=received_at, as_of=as_of,
                profile_version=PROFILE_VERSION, contract_version=CONTRACT_VERSION,
                rate_kind=row.rate_kind, data_state="PARTIAL",
            )
            count += 1
        last = rows[-1] if rows else None
        self._state(
            market_id=market_id, metric_id="funding",
            health="CONNECTED", integrity="UNVERIFIED",
            sequence_id=f"funding:{last.funding_time_ms}" if last else None,
            source_ts=last.source_ts if last else None,
            reason="rest_poll_no_continuity_proof" if last else "empty_rest_response",
        )
        return count

    def _persist_open_interest(self, market_id: str, rows, metric_id: str,
                               comparability_key: dict, received_at: str, as_of: str,
                               *, sequence_prefix: str) -> int:
        rows = sorted(rows, key=lambda row: row.source_time_ms)
        count = 0
        for row in rows:
            if comparability_key.get("unit") != row.observation.raw_unit:
                raise ValueError("open_interest_comparability_unit_mismatch")
            self.writer.write_open_interest(
                market_id=market_id, source_id=SOURCE_ID,
                connection_epoch=self.connection_epoch,
                sequence_id=f"{sequence_prefix}:{row.source_time_ms}",
                observation=row.observation, source_ts=row.source_ts,
                received_at=received_at, as_of=as_of,
                profile_version=PROFILE_VERSION, contract_version=CONTRACT_VERSION,
                comparability_key=comparability_key, data_state="PARTIAL",
            )
            count += 1
        last = rows[-1] if rows else None
        self._state(
            market_id=market_id, metric_id=metric_id,
            health="CONNECTED", integrity="UNVERIFIED",
            sequence_id=f"{sequence_prefix}:{last.source_time_ms}" if last else None,
            source_ts=last.source_ts if last else None,
            reason="rest_poll_no_continuity_proof" if last else "empty_rest_response",
        )
        return count

    def _persist_long_short(self, market_id: str, rows, received_at: str, as_of: str) -> int:
        rows = sorted(rows, key=lambda row: row.timestamp_ms)
        count = 0
        for row in rows:
            self.writer.write_long_short(
                market_id=market_id, source_id=SOURCE_ID,
                connection_epoch=self.connection_epoch,
                sequence_id=f"global_accounts:{row.period}:{row.timestamp_ms}",
                long_pct=row.long_pct, short_pct=row.short_pct,
                ratio=row.provider_ratio, population_definition=row.population_definition,
                time_window_seconds=row.time_window_seconds, source_ts=row.source_ts,
                received_at=received_at, as_of=as_of,
                profile_version=PROFILE_VERSION, contract_version=CONTRACT_VERSION,
                data_state="PARTIAL",
            )
            count += 1
        last = rows[-1] if rows else None
        self._state(
            market_id=market_id, metric_id="long_short_global_accounts",
            health="CONNECTED", integrity="UNVERIFIED",
            sequence_id=f"global_accounts:{last.period}:{last.timestamp_ms}" if last else None,
            source_ts=last.source_ts if last else None,
            reason="rest_poll_no_continuity_proof" if last else "empty_rest_response",
        )
        return count

    async def collect_market(
        self,
        *,
        market_id: str,
        symbol: str,
        comparability_key: dict,
        period: str = "5m",
        funding_limit: int = 1,
        open_interest_history_limit: int = 1,
        long_short_limit: int = 1,
        notional_currency: str | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> dict:
        """Collect four independent REST metrics; one venue/metric failure does not trip others."""
        received_at = self.clock()
        as_of = received_at
        tasks = {
            "funding": self.adapter.fetch_funding_history(
                symbol, limit=funding_limit, client=client
            ),
            "open_interest_current": self.adapter.fetch_open_interest(symbol, client=client),
            "open_interest_history": self.adapter.fetch_open_interest_history(
                symbol, period=period, limit=open_interest_history_limit,
                notional_currency=notional_currency, client=client,
            ),
            "long_short_global_accounts": self.adapter.fetch_global_long_short(
                symbol, period=period, limit=long_short_limit, client=client
            ),
        }
        names = list(tasks)
        results = await asyncio.gather(*tasks.values(), return_exceptions=True)
        outcome = {}
        for name, result in zip(names, results):
            if isinstance(result, Exception):
                health, reason = self._failure_state(result)
                self._state(
                    market_id=market_id, metric_id=name, health=health,
                    integrity="STALE", sequence_id=None, source_ts=None, reason=reason,
                )
                outcome[name] = {"status": "UNAVAILABLE", "reason": reason, "written": 0}
                continue
            try:
                if name == "funding":
                    written = self._persist_funding(market_id, result, received_at, as_of)
                elif name == "open_interest_current":
                    written = self._persist_open_interest(
                        market_id, [result], name, comparability_key,
                        received_at, as_of, sequence_prefix="current",
                    )
                elif name == "open_interest_history":
                    written = self._persist_open_interest(
                        market_id, result, name, comparability_key,
                        received_at, as_of, sequence_prefix=f"history:{period}",
                    )
                else:
                    written = self._persist_long_short(market_id, result, received_at, as_of)
                outcome[name] = {"status": "PARTIAL", "written": written,
                                 "continuity": "UNVERIFIED"}
            except Exception as exc:
                health, reason = self._failure_state(exc)
                self._state(
                    market_id=market_id, metric_id=name, health=health,
                    integrity="STALE", sequence_id=None, source_ts=None, reason=reason,
                )
                outcome[name] = {"status": "UNAVAILABLE", "reason": reason, "written": 0}
        return {
            "source_id": SOURCE_ID,
            "market_id": market_id,
            "connection_epoch": self.connection_epoch,
            "data_state": "PARTIAL",
            "metrics": outcome,
        }

    async def collect_liquidations(
        self, *, stop: asyncio.Event, symbol: str, market_id: str, amount_unit: str,
    ) -> int:
        """Persist sampled liquidation snapshots as PARTIAL/UNVERIFIED, never as a complete tape."""
        count = 0
        try:
            async for event in self.adapter.liquidation_events(
                stop, amount_unit=amount_unit, market_id_by_symbol={symbol: market_id}
            ):
                received_at = self.clock()
                self.writer.write_liquidation(
                    market_id=market_id, source_id=SOURCE_ID,
                    connection_epoch=self.connection_epoch, provider_event_id=None,
                    dedupe_key=event.dedupe_key, source_event_ts=event.source_event_ts,
                    received_at=received_at, side=event.side, amount=event.amount,
                    amount_unit=event.amount_unit, price=event.price,
                    dedupe_method_version=event.dedupe_method_version,
                    profile_version=PROFILE_VERSION, contract_version=CONTRACT_VERSION,
                    integrity_status="UNVERIFIED", data_state="PARTIAL",
                )
                self._state(
                    market_id=market_id, metric_id="liquidations_sampled",
                    health="CONNECTED", integrity="UNVERIFIED",
                    sequence_id=event.dedupe_key, source_ts=event.source_event_ts,
                    reason=event.completeness,
                )
                count += 1
        except Exception:
            self._state(
                market_id=market_id, metric_id="liquidations_sampled",
                health="DEGRADED", integrity="STALE", sequence_id=None,
                source_ts=None, reason="liquidation_stream_error",
            )
            raise
        finally:
            if stop.is_set():
                self._state(
                    market_id=market_id, metric_id="liquidations_sampled",
                    health="DISCONNECTED", integrity="STALE", sequence_id=None,
                    source_ts=None, reason="stop_requested",
                )
        return count
