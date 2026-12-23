"""CapabilityMatrix — مصفوفة قدرات كل منصة.

لكل منصة 10 خصائص، كل خاصية بقيمة من 6:
    SUPPORTED    - اختُبرت ونجحت
    PARTIAL      - تعمل بقيود
    UNSUPPORTED  - لا تدعمها المنصة
    UNTESTED     - لم تُختبر بعد
    GEO_BLOCKED  - تعذر اختبارها بسبب حظر جغرافي مؤكد
    ERROR        - فشل الاختبار لسبب آخر
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class CapabilityValue(str, Enum):
    SUPPORTED = "SUPPORTED"
    PARTIAL = "PARTIAL"
    UNSUPPORTED = "UNSUPPORTED"
    UNTESTED = "UNTESTED"
    GEO_BLOCKED = "GEO_BLOCKED"
    ERROR = "ERROR"


# الخصائص العشر
CAPABILITIES: tuple[str, ...] = (
    "spot_ohlcv",
    "spot_trades",
    "spot_orderbook",
    "futures_ohlcv",
    "funding_rate",
    "open_interest",
    "liquidations",
    "long_short_ratio",
    "ws_public",
    "ws_derivatives",
)


def _now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


@dataclass
class CapabilityMatrix:
    exchange_id: str
    values: dict[str, CapabilityValue] = field(default_factory=dict)
    tested_at: str = ""
    details: dict[str, str] = field(default_factory=dict)

    def __post_init__(self):
        # املأ الخصائص غير الموجودة بـ UNTESTED
        for cap in CAPABILITIES:
            if cap not in self.values:
                self.values[cap] = CapabilityValue.UNTESTED
        if not self.tested_at:
            self.tested_at = _now_utc()

    def set(self, capability: str, value: CapabilityValue, detail: str = "") -> None:
        if capability not in CAPABILITIES:
            raise ValueError(f"unknown_capability:{capability}")
        self.values[capability] = value
        if detail:
            self.details[capability] = detail

    def get(self, capability: str) -> CapabilityValue:
        return self.values.get(capability, CapabilityValue.UNTESTED)

    def is_supported(self, capability: str) -> bool:
        return self.get(capability) == CapabilityValue.SUPPORTED

    def to_dict(self) -> dict:
        return {
            "exchange_id": self.exchange_id,
            "tested_at": self.tested_at,
            "values": {k: v.value if isinstance(v, CapabilityValue) else v
                       for k, v in self.values.items()},
            "details": self.details,
        }

    def summary(self) -> dict:
        """ملخص: عدد SUPPORTED/PARTIAL/..."""
        counts = {v.value: 0 for v in CapabilityValue}
        for v in self.values.values():
            val = v.value if isinstance(v, CapabilityValue) else v
            counts[val] = counts.get(val, 0) + 1
        return counts
