"""Repository لجدول data_quality — قراءة/كتابة آمنة."""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from uuid import uuid4


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


class DataQualityRepo:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def write(
        self,
        *,
        source_id: str,
        metric: str,
        value: float | None,
        notes: str | None = None,
        ts_utc: str | None = None,
    ) -> str:
        row_id = str(uuid4())
        self.conn.execute(
            """INSERT INTO data_quality
               (id, source_id, ts_utc, metric, value, notes)
               VALUES (?,?,?,?,?,?)""",
            (row_id, source_id, ts_utc or _now_utc(), metric, value, notes),
        )
        return row_id

    def latest(self, *, source_id: str, metric: str) -> sqlite3.Row | None:
        return self.conn.execute(
            """SELECT * FROM data_quality
               WHERE source_id = ? AND metric = ?
               ORDER BY ts_utc DESC, rowid DESC LIMIT 1""",
            (source_id, metric),
        ).fetchone()

    def recent(
        self,
        *,
        source_id: str,
        metric: str,
        limit: int = 10,
    ) -> list[sqlite3.Row]:
        return self.conn.execute(
            """SELECT * FROM data_quality
               WHERE source_id = ? AND metric = ?
               ORDER BY ts_utc DESC LIMIT ?""",
            (source_id, metric, limit),
        ).fetchall()
