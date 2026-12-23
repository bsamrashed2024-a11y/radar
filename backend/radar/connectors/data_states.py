"""DataState — حالات جودة البيانات (منفصلة عن DataOrigin).

- DataOrigin (في الوحدة 3): مصدر البيانات (حقيقي أم تجريبي).
- DataState (هنا): جودة البيانات (حية أم متأخرة أم ناقصة).

القيم المعتمدة:
    LIVE         - بيانات حقيقية مستلمة الآن
    DELAYED      - بيانات حقيقية لكن متأخرة
    PARTIAL      - بيانات حقيقية لكن ناقصة
    MOCK         - بيانات تجريبية (لا تدخل التحليل)
    TEST_FIXTURE - بيانات اختبار (لا تدخل التحليل)
    ADAPTER_REQUIRED - لا موصل جاهز (لا بيانات)
    UNAVAILABLE  - المصدر غير متاح (لا بيانات)
"""
from __future__ import annotations

from enum import Enum


class DataState(str, Enum):
    LIVE = "LIVE"
    DELAYED = "DELAYED"
    PARTIAL = "PARTIAL"
    MOCK = "MOCK"
    TEST_FIXTURE = "TEST_FIXTURE"
    ADAPTER_REQUIRED = "ADAPTER_REQUIRED"
    UNAVAILABLE = "UNAVAILABLE"


# الحالات المسموحة للتحليل
STATE_ALLOWED_FOR_ANALYSIS: frozenset[str] = frozenset({
    DataState.LIVE.value,
    DataState.DELAYED.value,
    DataState.PARTIAL.value,
})

# الحالات المحجوبة (لا تدخل التحليل)
STATE_BLOCKED: frozenset[str] = frozenset({
    DataState.MOCK.value,
    DataState.TEST_FIXTURE.value,
    DataState.ADAPTER_REQUIRED.value,
    DataState.UNAVAILABLE.value,
})


class StateViolation(Exception):
    """يُرفع عند محاولة تمرير حالة محجوبة إلى التحليل."""


def is_state_allowed(state: str | DataState) -> bool:
    """يُعيد True إذا كانت الحالة مسموحة للتحليل."""
    value = state.value if isinstance(state, DataState) else state
    return value in STATE_ALLOWED_FOR_ANALYSIS


def validate_state(state: str | DataState) -> str:
    """يتحقق من الحالة. يُعيد القيمة النصية.
    يرفع StateViolation إذا كانت الحالة محجوبة."""
    value = state.value if isinstance(state, DataState) else state
    if value in STATE_BLOCKED:
        raise StateViolation(f"state_not_allowed:{value}")
    if value not in STATE_ALLOWED_FOR_ANALYSIS:
        raise StateViolation(f"unknown_state:{value}")
    return value
