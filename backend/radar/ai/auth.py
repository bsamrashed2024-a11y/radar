"""Fail-closed bearer authentication for the Unit22 read-only API."""
from __future__ import annotations

import hmac


class AIAuthError(ValueError):
    """Raised when the AI read API cannot authenticate a request."""

    def __init__(self, code: str, *, service_unavailable: bool = False) -> None:
        super().__init__(code)
        self.code = code
        self.service_unavailable = service_unavailable


def verify_ai_read_authorization(
    authorization_header: str | None,
    configured_token: str | None,
) -> None:
    """Verify one configured bearer token without logging or exposing secrets."""
    if not isinstance(configured_token, str) or len(configured_token) < 32:
        raise AIAuthError("ai_auth_not_configured", service_unavailable=True)
    if not isinstance(authorization_header, str):
        raise AIAuthError("ai_auth_required")
    scheme, separator, supplied = authorization_header.partition(" ")
    if not separator or scheme.lower() != "bearer" or not supplied or supplied.strip() != supplied:
        raise AIAuthError("ai_auth_required")
    if not hmac.compare_digest(
        supplied.encode("utf-8"), configured_token.encode("utf-8")
    ):
        raise AIAuthError("ai_auth_invalid")
