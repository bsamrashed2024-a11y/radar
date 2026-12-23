"""Health Monitor — فحص صحة الاتصال + تحديث source_status + geo_blocked.

- يسجّل الحالة العامة (geo_blocked) في source_status.
- يسجّل التفصيل (confirmed/suspected) في data_quality.notes.
- يستخدم SourceStatusRepo.upsert من الوحدة 3 (بلا تعديل).
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from typing import Any

from radar.quality.repositories.data_quality_repo import DataQualityRepo
from radar.quality.repositories.source_status_repo import SourceStatusRepo

GEO_BLOCK_HTTP = {403, 451}
RATE_LIMIT_HTTP = {429}


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


class HealthMonitor:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def record_geo_blocked(
        self, *, source_id: str, http_status: int,
        evidence: str, confirmed: bool,
    ) -> None:
        """يضمن وجود سجل في source_status + detail في data_quality.

        - source_status.status = 'geo_blocked' (القيمة الموجودة).
        - data_quality.notes = {geo_reason, http_status, evidence}.
        """
        repo = SourceStatusRepo(self.conn)
        repo.upsert(
            source_id=source_id,
            status="geo_blocked",
            last_error=f"http_{http_status}",
            last_error_at=_now_utc(),
        )

        dq = DataQualityRepo(self.conn)
        dq.write(
            source_id=source_id,
            metric="geo_restriction",
            value=1.0,
            notes=json.dumps({
                "geo_reason": "confirmed" if confirmed else "suspected",
                "http_status": http_status,
                "evidence": evidence,
            }, ensure_ascii=False),
        )

    def record_rate_limit(
        self, *, source_id: str, http_status: int = 429,
        retry_after_sec: int | None = None,
    ) -> None:
        """يُسجّل تعرضًا لـ Rate Limit في data_quality."""
        dq = DataQualityRepo(self.conn)
        dq.write(
            source_id=source_id,
            metric="rate_limit_hit",
            value=1.0,
            notes=json.dumps({
                "http_status": http_status,
                "retry_after_sec": retry_after_sec,
            }),
        )

    def record_transient_error(
        self, *, source_id: str, error: str, http_status: int | None = None,
    ) -> None:
        """يُسجّل خطأ مؤقت (5xx, timeout) في data_quality."""
        dq = DataQualityRepo(self.conn)
        dq.write(
            source_id=source_id,
            metric="transient_error",
            value=1.0,
            notes=json.dumps({
                "error": error,
                "http_status": http_status,
            }, ensure_ascii=False),
        )

    def record_conn_test(
        self, *, source_id: str, transport: str, status: str,
        latency_ms: int | None = None, error: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        """يُسجّل نتيجة اختبار الاتصال (REST أو WS)."""
        value = 1.0 if status == "ok" else 0.0
        dq = DataQualityRepo(self.conn)
        dq.write(
            source_id=source_id,
            metric="conn_test",
            value=value,
            notes=json.dumps({
                "transport": transport,
                "status": status,
                "latency_ms": latency_ms,
                "error": error,
                "details": details or {},
            }, ensure_ascii=False),
        )
