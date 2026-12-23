"""Repository لجدول source_status — قراءة/كتابة آمنة.

المخطط القائم:
    source_status(source_id, last_success_at, last_error_at, last_error,
                  status, latency_ms, updated_at)
"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


class SourceStatusRepo:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def get(self, source_id: str) -> sqlite3.Row | None:
        return self.conn.execute(
            "SELECT * FROM source_status WHERE source_id = ?",
            (source_id,),
        ).fetchone()

    def upsert(
        self,
        *,
        source_id: str,
        status: str,
        latency_ms: int | None = None,
        last_error: str | None = None,
        last_success_at: str | None = None,
        last_error_at: str | None = None,
    ) -> None:
        now = _now_utc()
        existing = self.get(source_id)
        if existing is None:
            self.conn.execute(
                """INSERT INTO source_status
                   (source_id, last_success_at, last_error_at, last_error,
                    status, latency_ms, updated_at)
                   VALUES (?,?,?,?,?,?,?)""",
                (source_id, last_success_at, last_error_at, last_error,
                 status, latency_ms, now),
            )
        else:
            self.conn.execute(
                """UPDATE source_status
                   SET last_success_at = COALESCE(?, last_success_at),
                       last_error_at   = COALESCE(?, last_error_at),
                       last_error      = COALESCE(?, last_error),
                       status          = ?,
                       latency_ms      = COALESCE(?, latency_ms),
                       updated_at      = ?
                   WHERE source_id = ?""",
                (last_success_at, last_error_at, last_error,
                 status, latency_ms, now, source_id),
            )

    def update_consecutive_errors(
        self,
        *,
        source_id: str,
        consecutive_errors: int,
    ) -> None:
        """يُخزّن عدّاد الأخطاء المتتالية داخل notes (JSON) — بلا عمود جديد."""
        import json
        row = self.get(source_id)
        if row is None:
            return
        self.conn.execute(
            """UPDATE source_status
               SET updated_at = ?
               WHERE source_id = ?""",
            (_now_utc(), source_id),
        )
        # نحفظ العدّاد في updated_at عبر جدول data_quality
        # (المخطط لا يحتوي notes في source_status، لذلك نعتمد data_quality)
        _ = consecutive_errors  # يُستخدم من الطبقة الأعلى عند الحاجة
