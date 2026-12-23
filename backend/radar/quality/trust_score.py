"""DataTrustScore — المكوّن 1: حساب درجة الثقة.

المعادلة:
    score = sum(S_i * w_i) / sum(w_i)  على المكونات المتاحة فقط
    coverage_ratio = sum(w_i)  (0..1)
    is_complete = (كل الـ5 مكونات متاحة)

لا نستبدل None بـ 0. لا نوزّع الأوزان تلقائيًا.
التصنيف لا يقول "موثوق" إلا إذا is_complete=True.
"""
from __future__ import annotations

import json
import sqlite3
from typing import Any

WEIGHTS: dict[str, float] = {
    "latency": 0.20,
    "completeness": 0.25,
    "agreement": 0.20,
    "volume": 0.20,
    "history": 0.15,
}

LATENCY_FULL_MS = 5000
AGREEMENT_TOLERANCE_PCT = 0.5
CONFLICT_THRESHOLD_PCT = 5.0
HISTORY_MIN_SAMPLES = 3

# تصنيفات
CLASS_REJECTED = 0
CLASS_SUSPICIOUS = 1
CLASS_ACCEPTABLE = 2
CLASS_TRUSTED = 3


# ── دوال مساعدة للمكونات ────────────────────────────────

def _s_latency(latency_ms: int | None) -> float | None:
    if latency_ms is None:
        return None
    if latency_ms < 0:
        raise ValueError(f"latency_ms must be >= 0, got {latency_ms}")
    if latency_ms >= LATENCY_FULL_MS:
        return 0.0
    return 1.0 - (latency_ms / LATENCY_FULL_MS)


def _s_completeness(actual: int | None, expected: int | None) -> float | None:
    if actual is None or expected is None:
        return None
    if expected <= 0:
        raise ValueError(f"expected_candles must be > 0, got {expected}")
    if actual < 0:
        raise ValueError(f"actual_candles must be >= 0, got {actual}")
    return min(1.0, actual / expected)


def _s_agreement(price_a: float | None, price_b: float | None) -> tuple[float | None, dict]:
    """يُعيد (S_agreement | None, detail)."""
    detail: dict[str, Any] = {}
    if price_a is None or price_b is None:
        return None, {"reason": "missing_price"}
    if price_a <= 0 or price_b <= 0:
        return None, {"reason": "invalid_price", "price_a": price_a, "price_b": price_b}

    avg = (price_a + price_b) / 2.0
    rel_diff_pct = abs(price_a - price_b) / avg * 100.0
    detail["relative_diff_pct"] = rel_diff_pct
    detail["price_a"] = price_a
    detail["price_b"] = price_b

    s = max(0.0, 1.0 - rel_diff_pct / AGREEMENT_TOLERANCE_PCT)
    if rel_diff_pct > CONFLICT_THRESHOLD_PCT:
        detail["conflict"] = True
        detail["resolution"] = "not_resolved_automatically"
    else:
        detail["conflict"] = False

    return s, detail


def _s_volume(wash_score: float | None) -> float | None:
    if wash_score is None:
        return None
    return max(0.0, 1.0 - wash_score)


def _s_history(history_values: list[float] | None) -> float | None:
    if not history_values or len(history_values) < HISTORY_MIN_SAMPLES:
        return None
    return sum(history_values) / len(history_values)


# ── الدالة الرئيسية ────────────────────────────────────

def compute_trust_score(
    *,
    latency_ms: int | None = None,
    actual_candles: int | None = None,
    expected_candles: int | None = None,
    price_a: float | None = None,
    price_b: float | None = None,
    wash_score: float | None = None,
    history_values: list[float] | None = None,
) -> dict[str, Any]:
    """يُعيد dict كامل يحتوي:
        score (float|None), class (int|None), coverage_ratio (float),
        is_complete (bool), available_weight (float), components (dict),
        missing (list[str]), detail (dict)
    """
    s_agree, agree_detail = _s_agreement(price_a, price_b)
    components: dict[str, float | None] = {
        "latency": _s_latency(latency_ms),
        "completeness": _s_completeness(actual_candles, expected_candles),
        "agreement": s_agree,
        "volume": _s_volume(wash_score),
        "history": _s_history(history_values),
    }

    available = {k: v for k, v in components.items() if v is not None}
    available_weight = sum(WEIGHTS[k] for k in available)
    missing = [k for k, v in components.items() if v is None]

    if available_weight == 0:
        score = None
        class_id = None
    else:
        score = sum(available[k] * WEIGHTS[k] for k in available) / available_weight
        # التصنيف يعتمد على (score + is_complete)
        if score >= 0.85 and not missing:
            class_id = CLASS_TRUSTED
        elif score >= 0.65:
            class_id = CLASS_ACCEPTABLE
        elif score >= 0.40:
            class_id = CLASS_SUSPICIOUS
        else:
            class_id = CLASS_REJECTED

    return {
        "score": score,
        "class": class_id,
        "coverage_ratio": available_weight,
        "is_complete": len(missing) == 0,
        "available_weight": available_weight,
        "components": components,
        "missing": missing,
        "detail": {"agreement": agree_detail},
    }


def persist_trust_score(
    conn: sqlite3.Connection,
    *,
    source_id: str,
    result: dict[str, Any],
) -> None:
    """يكتب النتائج إلى data_quality."""
    from radar.quality.repositories.data_quality_repo import DataQualityRepo
    repo = DataQualityRepo(conn)

    if result["score"] is None:
        repo.write(
            source_id=source_id,
            metric="trust_score_insufficient_data",
            value=1.0,
            notes=json.dumps(result, ensure_ascii=False),
        )
        return

    repo.write(
        source_id=source_id,
        metric="trust_score",
        value=result["score"],
        notes=json.dumps(result, ensure_ascii=False),
    )
    repo.write(
        source_id=source_id,
        metric="trust_class",
        value=float(result["class"]),
    )
    repo.write(
        source_id=source_id,
        metric="trust_coverage_ratio",
        value=result["coverage_ratio"],
    )
    repo.write(
        source_id=source_id,
        metric="trust_is_complete",
        value=1.0 if result["is_complete"] else 0.0,
    )
  
