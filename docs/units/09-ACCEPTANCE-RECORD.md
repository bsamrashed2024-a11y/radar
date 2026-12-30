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


## 2026-12-30 — Unit 09 preparatory contract exact-head CI reconciliation

- Exact current PR #91 head: 9411ab1e158c6efa7c4f61ece80cc20109cbd0a8; base main: 333b2f38283d0bbccfa892dcca8bd7424a972299.
- B05 On-Chain Contract Tests run 52781370641: SUCCESS; artifact 18253721877 is present and unexpired.
- A0a Governance Gate run 52781370719: SUCCESS. A0b HTTP Status Policy run 52781370662: SUCCESS. A0c Source Provenance Gate run 52781370794: SUCCESS. Unit 04 Connector Tests run 52781370653: SUCCESS.
- The tests cover only provider-neutral deterministic fixtures for identity, chain scoping, native decimal validation, finality-state representation and replay NEW/DUPLICATE/CONFLICT behavior. They do not establish provider or chain capability.
- No migration, database writer, API, external endpoint, paid RPC, credential, attribution, USD valuation or WHALE label is implemented.
- Unit 09 remains **NOT READY / NOT ACCEPTED** pending owner chain/provider and policy decisions. The preparatory contract is not production support.


## 2026-12-30 — Unit 09 canonical-validation fix and exact-head CI

- Exact tested PR #91 head: 7ee9d144d610bf22499867aa77e9f969e362c7c6; base main: 333b2f38283d0bbccfa892dcca8bd7424a972299.
- Added fail-closed rejection of leading/trailing whitespace in identity components and native decimal strings; added negative fixtures for padded chain IDs and amounts.
- B05 On-Chain Contract Tests run 52783299772: SUCCESS; artifact 18255150134 is present and unexpired.
- A0a Governance Gate run 52783299941: SUCCESS. A0b HTTP Status Policy run 52783299754: SUCCESS. A0c Source Provenance Gate run 52783299747: SUCCESS. Unit 04 Connector Tests run 52783299733: SUCCESS.
- The verified scope remains provider-neutral fixture contracts only. No production adapter, migration, API, endpoint, paid RPC, credential, attribution, USD valuation or WHALE label exists.
- Unit 09 remains **NOT READY / NOT ACCEPTED** pending first-chain/provider selection and owner policy decisions. The review comment on this exact code head is COMMENT ONLY / NOT APPROVAL and is not human review.


## 2026-12-30 — Unit 09 final exact documentation-head CI confirmation

- Exact current PR #91 head: 7d1dc62c0b049ee5f4ad58e95893d8ae47e82097; base main: 333b2f38283d0bbccfa892dcca8bd7424a972299.
- B05 On-Chain Contract Tests run 52783932243: SUCCESS; artifact 18255022237 is present and unexpired.
- A0a Governance Gate run 52783932072: SUCCESS. A0b HTTP Status Policy run 52783932097: SUCCESS. A0c Source Provenance Gate run 52783932099: SUCCESS. Unit 04 Connector Tests run 52783932348: SUCCESS.
- Exact-head verification covers only provider-neutral TEST_FIXTURE identity/replay contracts. No production adapter, schema migration, API, paid endpoint, credentials, attribution, USD valuation, WHALE label or live chain coverage is present.
- Unit 09 remains **NOT READY / NOT ACCEPTED** pending owner selection of first chain/network and provider, plus attribution, threshold, finality/reorg and retention decisions.
