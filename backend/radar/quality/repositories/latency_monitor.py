"""Latency Monitor — المكوّن 4.

- يُسجّل حالة المصدر في source_status.
- يُسجّل latency_ms في data_quality فقط عند تغيّر > 20% أو تغيّر الحالة.
- يتعامل مع previous=0.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone

LATENCY_OK_MS = 2000
LATENCY_CHANGE_PCT = 20.0
CONSECUTIVE_ERRORS_THRESHOLD = 5

GEO_BLOCK_HTTP = {451}


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def should_record_latency(
    previous_ms: int | None,
    current_ms: int,
    status_changed: bool,
) -> bool:
    if status_changed:
        return True
    if previous_ms is None:
        return True
    if previous_ms == 0:
        return current_ms != 0
    change_pct = abs(current_ms - previous_ms) / previous_ms * 100.0
    return change_pct > LATENCY_CHANGE_PCT


def classify_http_error(http_status: int) -> str:
    if http_status == 451:
        return "geo_blocked"
    if http_status == 403:
        # HTTP 403 means access denied; it is not proof of geographic restriction.
        return "access_denied"
    return "degraded"


def classify_error_message(message: str) -> str:
    msg = message.lower()
    if "method not available" in msg or "not supported" in msg:
        return "needs_custom_adapter"
    if "timeout" in msg or "timed out" in msg:
        return "degraded"
    return "degraded"


def record_success(
    conn: sqlite3.Connection,
    *,
    source_id: str,
    latency_ms: int,
) -> dict:
    from radar.quality.repositories.source_status_repo import SourceStatusRepo
    from radar.quality.repositories.data_quality_repo import DataQualityRepo

    repo = SourceStatusRepo(conn)
    prev = repo.get(source_id)
    prev_latency = prev["latency_ms"] if prev else None
    prev_status = prev["status"] if prev else None

    new_status = "ok" if latency_ms < LATENCY_OK_MS else "degraded"
    now = _now_utc()

    repo.upsert(
        source_id=source_id,
        status=new_status,
        latency_ms=latency_ms,
        last_success_at=now,
    )

    dq = DataQualityRepo(conn)
    status_changed = (prev_status != new_status)
    if should_record_latency(prev_latency, latency_ms, status_changed):
        dq.write(
            source_id=source_id,
            metric="latency_ms",
            value=float(latency_ms),
            notes=json.dumps({
                "status": new_status,
                "status_changed": status_changed,
                "previous_ms": prev_latency,
            }),
        )
        # إعادة تصفير عدّاد الأخطاء عند النجاح
        dq.write(
            source_id=source_id,
            metric="consecutive_errors",
            value=0.0,
        )

    return {
        "source_id": source_id,
        "status": new_status,
        "latency_ms": latency_ms,
    }


def record_error(
    conn: sqlite3.Connection,
    *,
    source_id: str,
    error_message: str,
    http_status: int | None = None,
) -> dict:
    from radar.quality.repositories.source_status_repo import SourceStatusRepo
    from radar.quality.repositories.data_quality_repo import DataQualityRepo

    repo = SourceStatusRepo(conn)
    prev = repo.get(source_id)
    now = _now_utc()

    # تصنيف الحالة الجديدة
    if http_status is not None:
        new_status = classify_http_error(http_status)
    else:
        new_status = classify_error_message(error_message)

    # إذا كانت الحالة السابقة غير ok، لا نغيّرها إلا إذا كان الخطأ حظرًا جغرافيًا
    if prev and prev["status"] in ("geo_blocked", "needs_custom_adapter"):
        if new_status not in ("geo_blocked", "needs_custom_adapter"):
            new_status = prev["status"]

    repo.upsert(
        source_id=source_id,
        status=new_status,
        last_error=error_message,
        last_error_at=now,
    )

    # عدّاد الأخطاء المتتالية (في data_quality)
    dq = DataQualityRepo(conn)
    latest_ce = dq.latest(source_id=source_id, metric="consecutive_errors")
    prev_count = int(latest_ce["value"]) if latest_ce and latest_ce["value"] is not None else 0
    new_count = prev_count + 1

    dq.write(
        source_id=source_id,
        metric="consecutive_errors",
        value=float(new_count),
        notes=json.dumps({"http_status": http_status, "new_status": new_status}),
    )

    # إذا وصلنا العتبة → status = degraded (باستثناء geo_blocked / needs_custom_adapter)
    if (new_count >= CONSECUTIVE_ERRORS_THRESHOLD
            and new_status not in ("geo_blocked", "needs_custom_adapter")):
        repo.upsert(source_id=source_id, status="degraded")

    return {
        "source_id": source_id,
        "status": new_status,
        "consecutive_errors": new_count,
    }
