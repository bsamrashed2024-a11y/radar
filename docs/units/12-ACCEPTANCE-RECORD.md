# Unit 12 — Strategy Engine Acceptance Record

**Status:** PARTIAL RUNTIME — NOT ACCEPTED  
**Integrated branch:** `integration/units-09-26`  
**Acceptance scope:** registry and fail-closed evaluator only.

## Implemented
- Twelve distinct versioned strategy templates.
- Explicit entry, invalidation and exit condition IDs.
- Unit 11 OwnerSchoolResult dependency.
- Evidence/source lineage, timestamps and freshness limits.
- Fail-closed handling for partial/conflicted school results, unknown/duplicate conditions, duplicate evidence and future timestamps.
- No order execution, probabilities, expected returns, position sizing or leverage.

## Explicitly not implemented
- Validated per-strategy adapters deriving conditions from accepted school/indicator evidence.
- Owner-approved and independently verifiable risk-policy registry.
- Approved fee/spread/slippage assumptions.
- Persistent strategy lifecycle, cooldown, duplicate setup suppression and replay.
- Backtesting/out-of-sample validation and calibrated performance integration with Units 14/19.
- Independent review and owner acceptance.

## Safety invariant
Every otherwise-qualified entry is returned as `BLOCKED_POLICY_REQUIRED` until a verified owner risk-policy contract is integrated. A caller-supplied text identifier is not approval evidence.

## Required validation
Exact latest-head A0a/A0b/A0c/Unit04/Unit06/B01/B02 CI, cross-unit integration tests, replay tests, independent review and explicit owner acceptance.
