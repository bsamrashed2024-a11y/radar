"""Point-in-time REST book collector for the ten registered exchanges.

It deliberately persists REST snapshots in a separate UNVERIFIED table and
never synthesizes a stream sequence or marks the book SYNCED.
"""
from __future__ import annotations

from collections.abc import Callable
from uuid import uuid4

from radar.b01.writer import B01ObservationWriter


class MultiVenueRestBookCollector:
    def __init__(
        self,
        *,
        writer: B01ObservationWriter,
        clock: Callable[[], str],
        epoch_factory: Callable[[], str] = lambda: str(uuid4()),
    ):
        self.writer = writer
        self.clock = clock
        self.epoch_factory = epoch_factory

    async def collect(self, *, connector, market_id: str, symbol: str,
                      depth_limit: int = 20) -> dict:
        source_id = connector.exchange_id
        connection_epoch = self.epoch_factory()
        if not connection_epoch:
            raise ValueError("connection_epoch_required")
        try:
            snapshot = await connector.fetch_orderbook_snapshot(symbol, depth_limit)
        except Exception as exc:
            state = getattr(exc, "state", "DEGRADED")
            if state not in {
                "DEGRADED", "DISCONNECTED", "RATE_LIMITED", "ACCESS_DENIED", "GEO_BLOCKED"
            }:
                state = "DEGRADED"
            self.writer.write_stream_state(
                market_id=market_id, source_id=source_id, metric_id="orderbook_rest",
                connection_epoch=connection_epoch, connection_health=state,
                integrity_status="STALE", last_sequence_id=None, last_source_ts=None,
                reason_code="rest_snapshot_fetch_or_normalization_failed",
                updated_at=self.clock(),
            )
            return {
                "status": "UNAVAILABLE", "source_id": source_id,
                "market_id": market_id, "reason": "rest_snapshot_fetch_or_normalization_failed",
                "connection_epoch": connection_epoch,
            }

        received_at = self.clock()
        as_of = self.clock()
        observation_id = self.writer.write_rest_snapshot(
            market_id=market_id, source_id=source_id,
            connection_epoch=connection_epoch, snapshot=snapshot,
            received_at=received_at, as_of=as_of, contract_version="b01-v1",
            connection_health="CONNECTED", origin="LIVE", data_state="PARTIAL",
        )
        return {
            "status": "PARTIAL",
            "integrity_status": "UNVERIFIED",
            "checksum_status": snapshot.checksum_status,
            "data_state": "PARTIAL",
            "source_id": source_id,
            "market_id": market_id,
            "observation_id": observation_id,
            "profile_version": snapshot.profile_version,
            "provider_snapshot_ref": snapshot.provider_snapshot_ref,
            "source_ts": snapshot.source_ts,
            "connection_epoch": connection_epoch,
            "depth_limit": snapshot.depth_limit,
        }
