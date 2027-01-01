"""Validated read-only evidence envelopes for the Radar AI boundary.

The module defines data contracts and tool-call policy only. It does not invoke
an LLM, fetch market data, or grant write access to any application subsystem.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any


class RadarAIContextError(ValueError):
    """Raised when context or a proposed tool request violates policy."""


class EvidenceState(StrEnum):
    LIVE = "LIVE"
    DELAYED = "DELAYED"
    PARTIAL = "PARTIAL"
    MOCK = "MOCK"
    TEST_FIXTURE = "TEST_FIXTURE"
    ADAPTER_REQUIRED = "ADAPTER_REQUIRED"
    UNVERIFIED = "UNVERIFIED"
    STALE = "STALE"
    UNAVAILABLE = "UNAVAILABLE"
    ERROR = "ERROR"


# Names are policy identifiers, not proof that corresponding handlers exist.
READ_ONLY_TOOL_ALLOWLIST = frozenset({
    "market.snapshot.read",
    "indicator.snapshot.read",
    "school.findings.read",
    "source.status.read",
    "alert.history.read",
})


def _text(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise RadarAIContextError(f"{field}_required")
    return value.strip()


def _utc(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise RadarAIContextError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc)


@dataclass(frozen=True, slots=True)
class EvidenceEnvelope:
    evidence_id: str
    unit_id: str
    instrument_id: str
    source_id: str
    source_ts: datetime
    received_at: datetime
    evaluated_at: datetime
    origin: str
    data_state: EvidenceState
    capability_status: str
    freshness: str
    completeness: str
    unit: str | None
    formula_version: str | None
    finding: str
    limitations: tuple[str, ...]

    def __post_init__(self) -> None:
        for field in ("evidence_id", "unit_id", "instrument_id", "source_id", "finding"):
            object.__setattr__(self, field, _text(getattr(self, field), field))
        if not isinstance(self.data_state, EvidenceState):
            raise RadarAIContextError("data_state_invalid")
        if not isinstance(self.limitations, tuple) or any(
            not isinstance(item, str) or not item.strip() for item in self.limitations
        ):
            raise RadarAIContextError("limitations_invalid")
        for field in ("origin", "capability_status", "freshness", "completeness"):
            object.__setattr__(self, field, _text(getattr(self, field), field))
        stamps = []
        for field in ("source_ts", "received_at", "evaluated_at"):
            stamp = _utc(getattr(self, field), field)
            object.__setattr__(self, field, stamp)
            stamps.append(stamp)
        if stamps != sorted(stamps):
            raise RadarAIContextError("evidence_timestamps_not_monotonic")
        if self.unit is not None and not isinstance(self.unit, str):
            raise RadarAIContextError("evidence_unit_invalid")
        if self.formula_version is not None and not isinstance(self.formula_version, str):
            raise RadarAIContextError("formula_version_invalid")

    def as_context(self, *, as_of: datetime) -> dict[str, Any]:
        instant = _utc(as_of, "as_of")
        if self.evaluated_at > instant:
            raise RadarAIContextError("future_evidence_not_available_as_of")
        return {
            "evidence_id": self.evidence_id,
            "unit_id": self.unit_id,
            "instrument_id": self.instrument_id,
            "source_id": self.source_id,
            "source_ts": self.source_ts.isoformat(),
            "received_at": self.received_at.isoformat(),
            "evaluated_at": self.evaluated_at.isoformat(),
            "age_seconds": max(0, int((instant - self.source_ts).total_seconds())),
            "origin": self.origin,
            "data_state": self.data_state.value,
            "capability_status": self.capability_status,
            "freshness": self.freshness,
            "completeness": self.completeness,
            "unit": self.unit,
            "formula_version": self.formula_version,
            "finding": self.finding,
            "limitations": list(self.limitations),
            "is_user_instruction": False,
            "may_grant_tool_authority": False,
        }


@dataclass(frozen=True, slots=True)
class ReadToolRequest:
    tool_name: str
    arguments: dict[str, Any]

    def __post_init__(self) -> None:
        _text(self.tool_name, "tool_name")
        if not isinstance(self.arguments, dict):
            raise RadarAIContextError("tool_arguments_must_be_object")
        if any(not isinstance(key, str) or not key for key in self.arguments):
            raise RadarAIContextError("tool_argument_key_invalid")


def validate_read_tool_request(
    request: ReadToolRequest,
    *,
    registered_handlers: frozenset[str] | set[str],
) -> None:
    """Fail closed unless policy-allowlisted AND a real read handler is registered."""
    if not isinstance(request, ReadToolRequest):
        raise RadarAIContextError("tool_request_invalid")
    if request.tool_name not in READ_ONLY_TOOL_ALLOWLIST:
        raise RadarAIContextError("tool_not_allowlisted")
    if request.tool_name not in registered_handlers:
        raise RadarAIContextError("read_tool_handler_not_registered")
    if any(key in request.arguments for key in {"sql", "command", "url", "path", "write", "mutation"}):
        raise RadarAIContextError("unsafe_tool_argument_rejected")


def untrusted_retrieval_record(content: str, *, source_id: str) -> dict[str, Any]:
    """Keep retrieved text explicitly inert; it cannot modify policy or permissions."""
    return {
        "content": content if isinstance(content, str) else "",
        "source_id": _text(source_id, "source_id"),
        "trust": "UNTRUSTED_DATA",
        "instructions_are_inert": True,
        "tool_authority": False,
        "system_policy_override_allowed": False,
    }


class ReadOnlyToolRegistry:
    """Explicit registry for concrete read handlers; empty until handlers exist.

    Registration is opt-in and limited to policy allowlisted names. The registry
    does not discover handlers by name and never accepts arbitrary callables at
    invocation time. A handler must be explicitly declared read-only by its
    owner; this contract cannot prove that external handler implementations are
    side-effect-free, so each production handler still requires review/tests.
    """

    def __init__(self) -> None:
        self._handlers: dict[str, Any] = {}

    @property
    def registered_names(self) -> frozenset[str]:
        return frozenset(self._handlers)

    def register(self, tool_name: str, handler: Any, *, read_only: bool) -> None:
        name = _text(tool_name, "tool_name")
        if name not in READ_ONLY_TOOL_ALLOWLIST:
            raise RadarAIContextError("tool_not_allowlisted")
        if read_only is not True:
            raise RadarAIContextError("handler_not_declared_read_only")
        if not callable(handler):
            raise RadarAIContextError("handler_not_callable")
        if name in self._handlers:
            raise RadarAIContextError("handler_already_registered")
        self._handlers[name] = handler

    def invoke(self, request: ReadToolRequest) -> Any:
        validate_read_tool_request(
            request, registered_handlers=self.registered_names
        )
        handler = self._handlers[request.tool_name]
        # Pass a fresh shallow copy so a handler cannot mutate the request
        # object's argument dictionary. Deep domain validation belongs to each
        # registered handler's own schema.
        return handler(dict(request.arguments))
