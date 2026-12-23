"""Health Monitor — تسجيل نتائج REST/WS وحالة المصدر."""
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

    def record_geo_blocked(self, *, source_id: str, http_status: int,
                           evidence: str, confirmed: bool) -> None:
        SourceStatusRepo(self.conn).upsert(
            source_id=source_id, status="geo_blocked",
            last_error=f"http_{http_status}", last_error_at=_now_utc(),
        )
        DataQualityRepo(self.conn).write(
            source_id=source_id, metric="geo_restriction", value=1.0,
            notes=json.dumps({
                "geo_reason": "confirmed" if confirmed else "suspected",
                "http_status": http_status, "evidence": evidence,
            }, ensure_ascii=False),
        )

    def record_rate_limit(self, *, source_id: str, http_status: int = 429,
                          retry_after_sec: int | None = None) -> None:
        DataQualityRepo(self.conn).write(
            source_id=source_id, metric="rate_limit_hit", value=1.0,
            notes=json.dumps({"http_status": http_status,
                              "retry_after_sec": retry_after_sec}),
        )

    def record_transient_error(self, *, source_id: str, error: str,
                               http_status: int | None = None) -> None:
        DataQualityRepo(self.conn).write(
            source_id=source_id, metric="transient_error", value=1.0,
            notes=json.dumps({"error": error, "http_status": http_status},
                             ensure_ascii=False),
        )

    def record_conn_test(self, *, source_id: str, transport: str, status: str,
                         latency_ms: int | None = None, error: str | None = None,
                         details: dict[str, Any] | None = None) -> None:
        now = _now_utc()
        # لا نمحو حظرًا جغرافيًا مؤكدًا بسبب فشل نقل آخر.
        repo = SourceStatusRepo(self.conn)
        current = repo.get(source_id)
        if status == "ok":
            if current is not None and current["status"] == "geo_blocked":
                repo.upsert(source_id=source_id, status="geo_blocked",
                            latency_ms=latency_ms, last_success_at=now)
            else:
                repo.upsert(source_id=source_id, status="ok",
                            latency_ms=latency_ms, last_success_at=now)
        elif status == "geo_blocked":
            http_status = (details or {}).get("http_status")
            self.record_geo_blocked(
                source_id=source_id,
                http_status=int(http_status) if http_status is not None else 451,
                evidence=error or "HTTP 451 restriction response",
                confirmed=(http_status == 451),
            )
            repo = SourceStatusRepo(self.conn)
            repo.upsert(source_id=source_id, status="geo_blocked",
                        latency_ms=latency_ms, last_error=error,
                        last_error_at=now)
        else:
            next_status = "degraded"
            if current is not None and current["status"] == "geo_blocked":
                next_status = "geo_blocked"
            repo.upsert(source_id=source_id, status=next_status,
                        latency_ms=latency_ms, last_error=error or status,
                        last_error_at=now)

        DataQualityRepo(self.conn).write(
            source_id=source_id, metric="conn_test",
            value=1.0 if status == "ok" else 0.0,
            notes=json.dumps({
                "transport": transport, "status": status,
                "latency_ms": latency_ms, "error": error,
                "details": details or {},
            }, ensure_ascii=False),
        )
