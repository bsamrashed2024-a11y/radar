"""Canonical JSON + SHA-256 — لسلسلة التدقيق وللقطات الأدلة."""
import hashlib
import json
from typing import Any

GENESIS_HASH = "GENESIS"

AUDIT_CANONICAL_FIELDS: tuple[str, ...] = (
    "action", "actor", "entity", "entity_id", "payload_json", "ts_utc",
)


def canonical_json(obj: Any) -> str:
    """JSON معياري: مفاتيح مرتبة، بدون مسافات، unicode محفوظ.
    allow_nan=False يرفض NaN/Infinity (غير متوافقة مع JSON القياسي).
    """
    return json.dumps(
        obj,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )


def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def audit_row_hash(prev_hash: str, row: dict) -> str:
    """يحسب row_hash من الحقول القياسية + prev_hash.
    يستخدم canonical_json نفسها في الإدخال والتحقق — لا صيغة موازية.
    """
    payload = {k: row.get(k) for k in AUDIT_CANONICAL_FIELDS}
    canonical = canonical_json(payload)
    return sha256_hex(prev_hash + "|" + canonical)
