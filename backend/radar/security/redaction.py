"""Best-effort secret redaction for diagnostic payloads.

This is a defense-in-depth helper, not a substitute for preventing secrets from
entering logs. Callers must still avoid logging raw credentials and payloads.
"""
from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

_REDACTED = "[REDACTED]"
_MAX_DEPTH = 8

_SECRET_KEY = re.compile(
    r"(?:api[_-]?key|access[_-]?token|refresh[_-]?token|token|auth(?:orization)?|"
    r"client[_-]?secret|password|passwd|private[_-]?key|secret|credential)",
    re.IGNORECASE,
)
_KEY_VALUE = re.compile(
    r"""(?i)(\b(?:api[_-]?key|access[_-]?token|refresh[_-]?token|token|authorization|"
    r"client[_-]?secret|password|passwd|private[_-]?key|secret|credential)\b"""
    r"""\s*[:=]\s*)(["']?)[^\s,;&"']+"""
)
_BEARER = re.compile(r"(?i)(\bBearer\s+)[A-Za-z0-9._~+/=-]+")
_QUERY_SECRET = re.compile(
    r"(?i)([?&](?:api[_-]?key|access[_-]?token|refresh[_-]?token|token|secret|key)=)[^&#\s]+"
)
_PEM_PRIVATE_KEY = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----",
    re.DOTALL,
)


def redact_text(value: str) -> str:
    """Redact common credential forms from a string before diagnostic output."""
    if not isinstance(value, str):
        raise TypeError("redact_text_requires_string")
    result = _PEM_PRIVATE_KEY.sub(_REDACTED, value)
    result = _BEARER.sub(lambda match: match.group(1) + _REDACTED, result)
    result = _KEY_VALUE.sub(lambda match: match.group(1) + _REDACTED, result)
    result = _QUERY_SECRET.sub(lambda match: match.group(1) + _REDACTED, result)
    return result


def redact_payload(value: Any, *, depth: int = 0) -> Any:
    """Return a redacted copy of nested diagnostic data; never mutate the input."""
    if depth > _MAX_DEPTH:
        return "[TRUNCATED_DEPTH]"
    if isinstance(value, Mapping):
        result: dict[str, Any] = {}
        for key, item in value.items():
            safe_key = str(key)
            result[safe_key] = _REDACTED if _SECRET_KEY.search(safe_key) else redact_payload(item, depth=depth + 1)
        return result
    if isinstance(value, (list, tuple)):
        return [redact_payload(item, depth=depth + 1) for item in value]
    if isinstance(value, str):
        return redact_text(value)
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return redact_text(str(value))
