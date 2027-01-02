"""Explicit composition root for Unit22 read-only tools.

Services are injected by the application composition layer. Missing services
leave their tools unregistered, so invocation fails closed. This module does
not create providers, open databases, or invoke an AI model.
"""
from __future__ import annotations

from typing import Any

from radar.ai.context import ReadOnlyToolRegistry
from radar.ai.handlers import (
    register_alert_history_handler,
    register_b01_market_snapshot_handler,
    register_indicator_snapshot_handler,
    register_school_findings_handler,
    register_source_status_handler,
)


def build_read_only_registry(
    *,
    b01_service: Any | None = None,
    source_status_repository: Any | None = None,
    alert_history_service: Any | None = None,
    ai_evidence_read_service: Any | None = None,
) -> ReadOnlyToolRegistry:
    """Build an allowlisted registry from explicitly injected read services.

    No default service is constructed. Each absent dependency keeps its tool
    unavailable; each supplied dependency is validated by its concrete
    registration function before a handler is exposed.
    """
    registry = ReadOnlyToolRegistry()
    if b01_service is not None:
        register_b01_market_snapshot_handler(registry, b01_service)
    if source_status_repository is not None:
        register_source_status_handler(registry, source_status_repository)
    if alert_history_service is not None:
        register_alert_history_handler(registry, alert_history_service)
    if ai_evidence_read_service is not None:
        register_indicator_snapshot_handler(registry, ai_evidence_read_service)
        register_school_findings_handler(registry, ai_evidence_read_service)
    return registry
