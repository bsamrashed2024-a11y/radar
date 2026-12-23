"""Sanitizer — المكوّن 7 (اختياري، opt-in).

يفرض 4 شروط (2-5):
    2. trust_score >= 0.40
    3. source_status.status == 'ok'
    4. wash_score < 0.60
    5. trust_score غير None

الشرط 1 (origin == LIVE) يُفرض في DataGate دائمًا ولا يُعطَّل.

عند wash_score = None: يمر مع تحذير (سياسة allow_with_warning).
"""
from __future__ import annotations

import json
import sqlite3

MIN_TRUST_DEFAULT = 0.40
WASH_HIGH = 0.60
WASH_SCORE_NONE_POLICY = "allow_with_warning"


class SanitizerRejection(Exception):
    """يُرفع عند رفض الإدخال بسبب شرط Sanitizer."""


class Sanitizer:
    def __init__(self, *, enabled: bool = False, min_trust: float = MIN_TRUST_DEFAULT):
        self.enabled = enabled
        self.min_trust = min_trust

    def validate(
        self,
        *,
        origin: str | None = None,
        trust_score: float | None,
        source_status: str | None,
        wash_score: float | None,
        conn: sqlite3.Connection | None = None,
        source_id: str | None = None,
        market_id: str | None = None,
    ) -> dict:
        """يتحقق من الشروط 2-5. يُعيد dict (warnings list).
        يرفع SanitizerRejection عند الفشل."""
        # إذا كان Sanitizer معطّلًا: لا شيء (DataGate لا يزال مسؤولًا عن origin)
        if not self.enabled:
            return {"enabled": False, "warnings": []}

        # الشرط 5: trust_score غير None
        if trust_score is None:
            raise SanitizerRejection("trust_score_unavailable")

        # الشرط 2: trust_score >= min_trust
        if trust_score < self.min_trust:
            raise SanitizerRejection(
                f"trust_score_too_low:{trust_score}<{self.min_trust}"
            )

        # الشرط 3: source_status == ok
        if source_status != "ok":
            raise SanitizerRejection(
                f"source_degraded:{source_status}"
            )

        warnings: list[str] = []

        # الشرط 4: wash_score < 0.60
        if wash_score is None:
            # سياسة allow_with_warning
            warnings.append("wash_score_unavailable")
            if conn is not None and source_id is not None:
                self._record_warning(
                    conn,
                    source_id=source_id,
                    market_id=market_id,
                )
        elif wash_score >= WASH_HIGH:
            raise SanitizerRejection(
                f"wash_trading_suspected:{wash_score}>={WASH_HIGH}"
            )

        return {"enabled": True, "warnings": warnings}

    @staticmethod
    def _record_warning(
        conn: sqlite3.Connection,
        *,
        source_id: str,
        market_id: str | None,
    ) -> None:
        from radar.quality.repositories.data_quality_repo import DataQualityRepo
        dq = DataQualityRepo(conn)
        dq.write(
            source_id=source_id,
            metric="wash_score_unavailable",
            value=1.0,
            notes=json.dumps({
                "market_id": market_id,
                "policy": WASH_SCORE_NONE_POLICY,
            }, ensure_ascii=False),
        )
