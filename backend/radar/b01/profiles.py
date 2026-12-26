"""Versioned venue profile contract. Missing/incomplete profiles fail closed."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class ExchangeProfile:
    exchange_id: str
    market_type: str
    profile_version: str
    snapshot_method: str | None
    sequence_policy_id: str | None
    checksum_policy_id: str | None
    depth_limit: int | None
    resync_method: str | None

    def validate_for_orderbook(self) -> None:
        required = (self.exchange_id, self.market_type, self.profile_version,
                    self.snapshot_method, self.sequence_policy_id,
                    self.checksum_policy_id, self.resync_method)
        if not all(required) or self.depth_limit is None or self.depth_limit <= 0:
            raise ValueError("PROFILE_REQUIRED")


@dataclass(frozen=True)
class CapabilityEvidence:
    exchange_id: str
    capability: str
    market_type: str
    profile_version: str
    tested_sha: str
    tested_at: str
    state: str

    def supports(self, *, current_profile_version: str, tested_sha: str) -> bool:
        return (self.state == "SUPPORTED" and self.profile_version == current_profile_version
                and self.tested_sha == tested_sha)
