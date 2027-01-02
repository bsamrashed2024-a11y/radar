"""Read-only application boundary for persisted Unit 23 alert history.

The service exposes the existing point-in-time store query. It does not mutate
records, infer delivery, or create alert candidates.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime

from radar.alerts.store import list_alert_decisions


class AlertHistoryReadService:
    """Narrow read service over the alert decision store."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        if not isinstance(connection, sqlite3.Connection):
            raise TypeError("sqlite_connection_required")
        self._connection = connection

    def list_decisions(
        self,
        *,
        as_of: datetime,
        instrument_id: str | None = None,
        include_suppressed: bool = False,
    ) -> list[dict]:
        if not isinstance(include_suppressed, bool):
            raise ValueError("include_suppressed_must_be_boolean")
        return list_alert_decisions(
            self._connection,
            as_of=as_of,
            instrument_id=instrument_id,
            include_suppressed=include_suppressed,
        )
