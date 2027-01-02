# Unit 22 — AI Assistant Acceptance Record

## Current disposition
**PARTIAL / NOT ACCEPTED** — deterministic read-only boundaries pass, but the complete AI product is not implemented or accepted.

## Implemented read-only handlers
- `market.snapshot.read`: explicit B01 read-service injection; fixed projection; order-book levels withheld unless integrity is verified; freshness and production eligibility remain unassessed.
- `source.status.read`: bounded source telemetry projection; raw provider error text withheld; legacy operational status is not mapped to LIVE or SUPPORTED.
- `alert.history.read`: reads persisted Unit23 decisions as-of a timezone-aware timestamp; no delivery, retry, or mutation; delivery remains `NOT_ATTEMPTED`.

## Security and evidence boundaries
- The tool registry only invokes registered read-only handlers from the allowlist.
- Unknown/unregistered handlers fail closed; unsafe arguments and SQL-like inputs are rejected.
- Persisted point-in-time evidence does not establish continuous feed health, freshness, production eligibility, or execution authority.
- No model/provider integration, user-facing conversational orchestration, authentication/authorization composition, or complete UI workflow is claimed.

## Verified CI evidence
Exact PR head: `b5a56359924430eaaa506686f1a3af9a522c63c2`.
- B04 Integrated Scanner run `53193568361`: **182 passed** across Units 09/12/15–17/18/22/23/25 and integrated pipeline tests. Ethereum public RPC probe: chain 1, blocks 26759719–26759723, 642 observations; point-in-time only, continuity `NOT_PROVEN`.
- B02 Analytics run `53193568255`: Unit11 suite **183 passed**; Unit10/12/13/14/18/19/20 jobs all SUCCESS.
- Unit06 run `53193568336`: frontend/browser, component, package, integration and full regression jobs SUCCESS; full regression **1309 passed, 27 skipped, 1 warning**. Optional-live job SKIPPED.
- A0a/A0b/A0c, Unit04 and B01 workflows completed SUCCESS on the same exact head. Live connector probes remain point-in-time and provider-specific.

## Remaining acceptance requirements
1. Add real, persisted indicator and school read services before exposing `indicator.snapshot.read` and `school.findings.read`; the allowlist alone is not an implementation.
2. Define production composition and authenticated, least-privilege invocation.
3. Implement and test the conversational AI interface, provider/model policy, context assembly, prompt-injection isolation, and clear evidence/source/timestamp display.
4. Validate complete Arabic/English UX and end-to-end behavior.
5. Obtain owner review and acceptance.

No APK was built. No merge or production-readiness claim is made.


## 2027-01-02 — Persisted Unit10/11 evidence readers added (CI pending)

Added additive SQLite migration `017_unit22_ai_evidence_snapshots.sql`: append-only Unit10 indicator snapshots, append-only Unit11 school findings, explicit indicator-snapshot evidence links, lookup/as-of indexes, and UPDATE/DELETE rejection triggers. Legacy `indicator_values` is untouched and is never read as verified evidence. Added `AIEvidenceReadService` and persistence/read functions that preserve formula ID/version, normalized parameters, market/source/timeframe/candle identity, timestamps, values/units, input candle IDs, full provenance, origin/data/capability state, and evidence links. School finding writes require matching persisted indicator snapshots for the same market/source/timeframe/candle and are atomic via SAVEPOINT. Added `indicator.snapshot.read` and `school.findings.read` as bounded, timezone-aware, allowlisted read-only handlers; both return point-in-time evidence only, freshness `AS_OF_QUERY_ONLY`/`UNASSESSED` and `production_eligible=false`. Added tests for idempotency, append-only enforcement, as-of filtering, provenance, evidence identity, handler argument safety and read-only behavior. Relevant commits: `639ce514988ae3ed62b274db3fbf701cc51c26bd`, `276826bb30e7f403a79776ef4db3405b35121761`, `2b2f8e8a4bf626115322e8af2e3139214d4623bc`, `96496f7661f1a11b6c0e288877b6ff03ca4d28a8`, `ce2bbab3dc8991b7be51e2b15df46066408f1ff6`, `6e8641b66426924c9d6738b1389fd8fbd375649d`, `239fcd201b6dae3eae8bfabb72d3cf4e0ca306e2`, `1e367aa4bd9564056a9145450156be857bd07880`, `579a4c251ba3e03a479e597f21c47b7466b7c7a1`, `d7e76545be15028acfa2c9d0c075957c76b8e137`. Exact-head CI pending. Unit22 remains PARTIAL / NOT ACCEPTED pending authenticated least-privilege composition, model/provider and conversational UX, Arabic/English workflow, security review and owner acceptance.
