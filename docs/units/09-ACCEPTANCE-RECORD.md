# Unit 09 — On-Chain Contracts Acceptance Record

**Status: PREPARATORY CONTRACTS VERIFIED — UNIT NOT ACCEPTED / NOT READY**

## Current authorized scope
Provider-neutral, no-I/O raw observation identity and replay contracts only. Production chain/provider adapters, persistence, public API, attribution and whale classification are not implemented or approved.

## Implemented files
- backend/radar/b05/__init__.py
- backend/radar/b05/onchain.py
- backend/tests/test_unit_09_onchain.py
- .github/workflows/b05-onchain.yml

## Contract behavior
- Stable event identity is chain/network-scoped and combines chain ID, transaction hash and opaque chain-adapter-supplied event locator.
- Block hash is deliberately excluded from stable identity so reorg/provider correction can be represented as an append-only revision rather than a new unrelated event.
- Raw transfer amount is accepted only as a finite, non-negative decimal string; floating-point inputs, invalid amounts and invalid block numbers fail closed.
- Finality states are explicit: PENDING_FINALITY, FINALIZED and REORGED_OR_ORPHANED.
- Replay classification distinguishes NEW, DUPLICATE and CONFLICT. A conflicting payload is not overwritten.
- The contract intentionally contains no wallet/entity attribution, USD valuation, inferred direction, intent, WHALE label or buy/sell signal.

## Verification
- Dedicated B05 workflow run 52781111926: SUCCESS on exact code head f7bba5c8431499427220624f92bda722ab140615.
- HTML test artifact: 18251709574 (present and unexpired at verification).
- No runtime dependency, migration, database write, API, external endpoint, credential or network request was added.

## Mandatory open gates
1. Owner selects first chain/network and asset standards.
2. Provider/endpoint terms, free-tier limits, geography, quotas, pagination, historical depth and finality behavior are evidenced.
3. Chain-specific event locator semantics are defined and independently fixture-tested.
4. Append-only reorg/correction record semantics and retention policy are approved.
5. Attribution evidence, confidence, expiry and conflict policy are approved.
6. Large-flow threshold and valuation policy are approved, or scope remains raw-only with no WHALE classification.
7. Existing schema/repository/consumer inventory is completed before any migration.
8. Exact-head full regression and the remaining acceptance/review/owner gates pass.

## Decision
**NOT READY / NOT ACCEPTED.** This preparatory contract does not authorize a live adapter, production chain coverage, migration, paid RPC/indexer, secret/key, WHALE label, USD ranking, public API or Radar AI exposure. TEST_FIXTURE results are not market data.
