"""DataOrigin + DataGate — بوابة إلزامية للتحقق من مصدر البيانات."""
from __future__ import annotations

import sqlite3
from enum import Enum


class DataOrigin(str, Enum):
    LIVE = "LIVE"
    MOCK = "MOCK"
    TEST_FIXTURE = "TEST_FIXTURE"
    ADAPTER_REQUIRED = "ADAPTER_REQUIRED"


class OriginViolation(Exception):
    """يُرفع عند انتهاك قواعد DataGate."""


class DataGate:
    """بوابة إلزامية — تعمل دائمًا، لا تُعطَّل."""

    def validate_origin(
        self,
        origin: DataOrigin | str,
        source_id: str,
        conn: sqlite3.Connection,
    ) -> None:
        if isinstance(origin, str):
            try:
                origin = DataOrigin(origin)
            except ValueError:
                raise OriginViolation(f"unknown_origin:{origin}")

        if origin != DataOrigin.LIVE:
            raise OriginViolation(f"non_live_origin:{origin.value}")

        if not source_id:
            raise OriginViolation("missing_source_id")

        known = conn.execute(
            """SELECT 1 FROM data_sources
               WHERE id = ? AND kind = 'exchange'
               LIMIT 1""",
            (source_id,),
        ).fetchone()
        if not known:
            raise OriginViolation(f"unknown_source:{source_id}")

        row = conn.execute(
            "SELECT status FROM source_status WHERE source_id = ?",
            (source_id,),
        ).fetchone()
        if row is None:
            raise OriginViolation(f"source_status_missing:{source_id}")
        if row["status"] != "ok":
            raise OriginViolation(
                f"source_not_ok:{source_id}:{row['status']}"
            )
