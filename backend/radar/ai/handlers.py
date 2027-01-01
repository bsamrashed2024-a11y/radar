"""Concrete, fail-closed Unit22 read adapter for B01 market observations.

The adapter is read-only and requires an explicitly supplied B01ReadService.
It does not fetch providers or infer freshness/production eligibility.
"""
from __future__ import annotations

from typing import Any

from radar.ai.context import RadarAIContextError, ReadOnlyToolRegistry
from radar.b01.read_service import B01ReadRejected, B01ReadService


def register_b01_market_snapshot_handler(
    registry: ReadOnlyToolRegistry, service: B01ReadService
) -> None:
    """Register the B01 latest spot order-book reader as market.snapshot.read."""
    if not isinstance(registry, ReadOnlyToolRegistry):
        raise RadarAIContextError("read_tool_registry_invalid")
    if not isinstance(service, B01ReadService):
        raise RadarAIContextError("b01_read_service_required")

    def read_market_snapshot(arguments: dict[str, Any]) -> dict[str, Any]:
        if set(arguments) != {"market_id", "source_id"}:
            raise RadarAIContextError("market_snapshot_arguments_invalid")
        market_id, source_id = arguments["market_id"], arguments["source_id"]
        if any(not isinstance(value, str) or not value.strip()
               for value in (market_id, source_id)):
            raise RadarAIContextError("market_snapshot_identity_invalid")
        try:
            record = service.latest_orderbook(
                market_id=market_id.strip(), source_id=source_id.strip()
            )
        except B01ReadRejected as exc:
            raise RadarAIContextError(f"market_snapshot_read_rejected:{exc}") from None
        if record is None:
            return {
                "status": "UNAVAILABLE",
                "market_id": market_id.strip(),
                "source_id": source_id.strip(),
                "reason": "no_persisted_orderbook_observation",
                "freshness": "UNASSESSED",
                "production_eligible": False,
            }
        # Explicitly project fields; do not expose arbitrary DB columns.
        eligible = record.get("integrity_eligible") is True
        return {
            "status": (
                "INTEGRITY_VERIFIED_FRESHNESS_UNASSESSED"
                if eligible else "INTEGRITY_NOT_VERIFIED"
            ),
            "market_id": market_id.strip(),
            "source_id": source_id.strip(),
            "observation_id": record.get("observation_id"),
            "as_of": record.get("as_of"),
            "origin": record.get("origin"),
            "data_state": record.get("data_state"),
            "integrity_status": record.get("integrity_status"),
            "connection_health": record.get("connection_health"),
            "checksum_status": record.get("checksum_status"),
            "freshness": "UNASSESSED",
            "production_eligible": False,
            "levels_integrity_eligible": record.get("levels_integrity_eligible") is True,
            "levels": record.get("levels", []) if eligible else [],
            "read_contract_version": record.get("read_contract_version"),
            "limitations": [
                "freshness_not_assessed",
                "production_eligibility_not_granted",
                "point_in_time_persisted_observation_only",
            ],
        }

    registry.register(
        "market.snapshot.read", read_market_snapshot, read_only=True
    )
