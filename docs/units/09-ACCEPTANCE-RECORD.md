# Unit 09 — Acceptance Record

**Status:** SPECIFICATION BASELINE ONLY — NOT STARTED / NOT ACCEPTED  
**Branch:** `spec/unit09-whales-onchain-foundation`  
**Base:** `b4ead64ba4615a46846111388c09605f89a3c053`  
**Runtime implementation:** None claimed  
**Migration:** None added  
**Paid providers/dependencies:** None added

## Existing repository evidence reviewed
- Current main contains migration `009_b03_intelligence.sql` for Units 15–17 news, event and macro records. It is not a Unit 09 whale/on-chain schema and was not modified.
- Existing `smart_connection.py` and `test_smart_connection.py` cover bounded retry/network diagnostics; they are not blockchain indexers or whale intelligence adapters.
- Existing Units 15–17 specs establish useful shared principles: provenance, UTC timestamps, append-only revisions, no causal claims, public-source terms and negative tests.

## Specification delivered
- `09-whales-onchain.md`: source registry, canonical observation contract, whale-event detection, label provenance, exchange flows, concentration/supply, reorg/finality, downstream contracts and acceptance gates.
- Unit 11 and Unit 12 specs receive additive references to Unit 09; Unit 18 is identified as a downstream consumer but its separate PR is not modified here.

## Verification
- Documentation-only change. No runtime tests are claimed as Unit 09 tests.
- A0a/A0b/A0c/Unit04/B02 exact-head CI is pending for the final PR head.
- No network is claimed supported and no LIVE feed is claimed.

## Outstanding
1. Owner review of public networks and source scope.
2. Design and review an additive schema/migration only after the observation contract is approved.
3. Implement one limited public-source adapter and deterministic fixtures.
4. Add reorg/finality, label lineage, flow and threshold tests.
5. Run exact-head governance and full deterministic regression.
6. Obtain independent review and owner acceptance.

## Non-claims
No wallet owner identity inference, no complete exchange wallet coverage, no live whale feed, no accumulation/distribution certainty, no price prediction, no accuracy/profitability claim and no trade execution.


## 2026-12-31 — PR #120 exact-head governance verification

- Exact source head tested: `ca29d63a1d8ff418f56e2aaf7a7b003bf6117668`.
- A0a Governance Gate run `52988085399`: workflow **SUCCESS**; job `governance-and-regression` **SUCCESS**. All 17 reported steps completed SUCCESS, including exact-base resolution, D6 change-control guard, isolated positive/negative fixtures, governance ledger/map validation, exact-main retrospective regression, full deterministic backend regression, report uploads and final repository-integrity evidence.
- This is governance and deterministic-regression evidence for the documentation-only Unit 09 specification. It is not blockchain adapter/runtime evidence, network support, live whale coverage, dependency acceptance, or owner acceptance.
- PR #120 remains draft/open/unmerged. Unit 09 remains SPECIFICATION BASELINE ONLY — NOT STARTED / NOT ACCEPTED.
