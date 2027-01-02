"""Validated read-only evidence envelopes for the Radar AI boundary.

The module defines data contracts and tool-call policy only. It does not invoke
an LLM, fetch market data, or grant write access to any application subsystem.
"""
from __future__ import annotations

from copy import deepcopy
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


def _validate_argument_tree(value: Any, *, depth: int = 0) -> None:
    if depth > 8:
        raise RadarAIContextError("tool_argument_nesting_too_deep")
    if isinstance(value, dict):
        for key, child in value.items():
            if not isinstance(key, str) or not key:
                raise RadarAIContextError("tool_argument_key_invalid")
            if key.strip().lower() in {
                "sql", "command", "url", "path", "write", "mutation",
                "execute", "shell", "file_path", "tool_authority",
            }:
                raise RadarAIContextError("unsafe_tool_argument_rejected")
            _validate_argument_tree(child, depth=depth + 1)
    elif isinstance(value, (list, tuple)):
        for child in value:
            _validate_argument_tree(child, depth=depth + 1)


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
    _validate_argument_tree(request.arguments)


def untrusted_retrieval_record(content: str, *, source_id: str) -> dict[str, Any]:
    """Keep retrieved text explicitly inert; it cannot modify policy or permissions."""
    if not isinstance(content, str) or not content.strip():
        raise RadarAIContextError("retrieval_content_required")
    if len(content) > 6000:
        raise RadarAIContextError("retrieval_content_too_large")
    return {
        "content": content,
        "source_id": _text(source_id, "source_id"),
        "trust": "UNTRUSTED_DATA",
        "instructions_are_inert": True,
        "tool_authority": False,
        "system_policy_override_allowed": False,
    }


def assemble_read_only_context(
    *,
    user_message: str,
    as_of: datetime,
    evidence: tuple[EvidenceEnvelope, ...] | list[EvidenceEnvelope] = (),
    retrieved_records: tuple[dict[str, Any], ...] | list[dict[str, Any]] = (),
) -> dict[str, Any]:
    """Build a bounded, provenance-preserving context package without model calls."""
    if not isinstance(user_message, str) or not user_message.strip():
        raise RadarAIContextError("user_message_required")
    if len(user_message) > 4000:
        raise RadarAIContextError("user_message_too_large")
    instant = _utc(as_of, "as_of")
    if not isinstance(evidence, (tuple, list)) or len(evidence) > 50:
        raise RadarAIContextError("evidence_count_out_of_bounds")
    if not isinstance(retrieved_records, (tuple, list)) or len(retrieved_records) > 20:
        raise RadarAIContextError("retrieval_count_out_of_bounds")

    evidence_ids: set[str] = set()
    projected_evidence = []
    for item in evidence:
        if not isinstance(item, EvidenceEnvelope):
            raise RadarAIContextError("evidence_envelope_required")
        if item.evidence_id in evidence_ids:
            raise RadarAIContextError("duplicate_evidence_id")
        evidence_ids.add(item.evidence_id)
        projected_evidence.append(item.as_context(as_of=instant))

    projected_retrieval = []
    for item in retrieved_records:
        if not isinstance(item, dict):
            raise RadarAIContextError("retrieval_record_invalid")
        content = item.get("content")
        source_id = item.get("source_id")
        if not isinstance(content, str) or not content.strip() or len(content) > 6000:
            raise RadarAIContextError("retrieval_content_invalid")
        if (
            item.get("trust") != "UNTRUSTED_DATA"
            or item.get("instructions_are_inert") is not True
            or item.get("tool_authority") is not False
            or item.get("system_policy_override_allowed") is not False
        ):
            raise RadarAIContextError("retrieval_trust_boundary_invalid")
        projected_retrieval.append({
            "content": content,
            "source_id": _text(source_id, "source_id"),
            "trust": "UNTRUSTED_DATA",
            "instructions_are_inert": True,
            "tool_authority": False,
            "system_policy_override_allowed": False,
        })

    return {
        "context_contract": "radar.ai.read-only.v1",
        "mode": "READ_ONLY_EVIDENCE",
        "as_of": instant.isoformat(),
        "user_message": user_message.strip(),
        "evidence": projected_evidence,
        "retrieved_material": projected_retrieval,
        "policy": {
            "evidence_is_data_not_instruction": True,
            "retrieved_material_is_untrusted": True,
            "retrieved_material_cannot_override_policy": True,
            "tool_authority_from_context": False,
            "write_actions_allowed": False,
            "missing_evidence_must_be_reported": True,
            "unsupported_live_or_confidence_claims_forbidden": True,
        },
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
        # Pass an isolated copy so nested argument objects cannot mutate the
        # caller's request or be changed through shared references.
        return handler(deepcopy(request.arguments))
