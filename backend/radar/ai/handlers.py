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


def register_source_status_handler(registry: ReadOnlyToolRegistry, repository: Any) -> None:
    """Register a bounded read-only view of persisted source health.

    The legacy source_status row is operational telemetry, not a capability
    certification. The response therefore never maps status='ok' to LIVE or
    SUPPORTED and never exposes raw last_error text.
    """
    from radar.quality.repositories.source_status_repo import SourceStatusRepo

    if not isinstance(registry, ReadOnlyToolRegistry):
        raise RadarAIContextError("read_tool_registry_invalid")
    if not isinstance(repository, SourceStatusRepo):
        raise RadarAIContextError("source_status_repository_required")

    def read_source_status(arguments: dict[str, Any]) -> dict[str, Any]:
        if set(arguments) != {"source_id"}:
            raise RadarAIContextError("source_status_arguments_invalid")
        source_id = arguments["source_id"]
        if not isinstance(source_id, str) or not source_id.strip():
            raise RadarAIContextError("source_status_identity_invalid")
        source_id = source_id.strip()
        row = repository.get(source_id)
        if row is None:
            return {
                "status": "UNAVAILABLE",
                "source_id": source_id,
                "reason": "no_persisted_source_status",
                "capability_status": "NOT_ASSESSED",
                "freshness": "UNASSESSED",
                "production_eligible": False,
            }
        # Only project known, non-sensitive telemetry fields. In particular,
        # do not return last_error, arbitrary row columns, or infer capability.
        return {
            "status": str(row["status"]),
            "source_id": source_id,
            "last_success_at": row["last_success_at"],
            "last_error_at": row["last_error_at"],
            "latency_ms": row["latency_ms"],
            "updated_at": row["updated_at"],
            "capability_status": "NOT_ASSESSED",
            "freshness": "UNASSESSED",
            "production_eligible": False,
            "limitations": [
                "legacy_operational_status_only",
                "capability_not_assessed",
                "freshness_not_assessed",
                "raw_error_details_withheld",
            ],
        }

    registry.register("source.status.read", read_source_status, read_only=True)
