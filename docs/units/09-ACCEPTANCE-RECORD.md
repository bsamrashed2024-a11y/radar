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


## 2026-12-31 — First additive runtime foundation (PR #123)

- Branch: `feat/unit09-onchain-observation-contract`; implementation head before this record update: `7ea4d9aa72d56cb3a80a0beb47d071fe68597ae5`.
- Added immutable on-chain observation dataclass and pure validation rules for chain/block/transaction/event identity, integer quantities, token decimals, hashes, UTC timestamps, provenance, finality, completeness and freshness.
- Raw amount remains integer; normalized amount is exact Decimal. USD valuation remains unavailable.
- Deterministic observation/idempotency keys preserve case-sensitive asset identifiers.
- Point-in-time gate requires both first-seen and ingestion timestamps to be at or before the requested as-of time.
- Fixture origin/state mismatch and ADAPTER_REQUIRED-as-LIVE are rejected. ORPHANED observations are marked stale.
- Serialization explicitly reports no wallet identity or buy/sell intent inference.
- Added deterministic/negative test file `backend/tests/test_unit_09_onchain_observations.py`.
- CI for the pre-record head was in progress (A0a `52994741179`, A0b `52994741342`, A0c `52994741155`, Unit04 `52994741211`); these runs are not evidence for the updated final head.
- This is a domain foundation only. No provider adapter, network coverage, persistence/migration, valuation, exchange labels/flows, whale detector or API/UI has been implemented.
- **Status remains NOT ACCEPTED.** Required next gates: exact-head CI, reviewed network/source scope, one lawful free/public adapter, deterministic provider fixtures, reorg/finality and historical replay tests, label/flow/threshold tests, full regression, review and explicit owner acceptance.


## 2026-12-31 — Unit 09 implementation-head CI results (PR #123)

- Exact tested SHA: `0c56b6bf4f200220b648524b6fc27d9ef77a6bb2`.
- A0a run `52994861041`: SUCCESS; D6 PASS; exact-main retrospective regression **911 passed / 27 skipped / 1 warning**; candidate deterministic regression **930 passed / 27 skipped / 1 warning**; final repository clean.
- A0b run `52994861246`: SUCCESS; candidate deterministic regression **930 passed / 27 skipped / 1 warning**.
- A0c run `52994861058`: SUCCESS; candidate deterministic regression **930 passed / 27 skipped / 1 warning**.
- Unit04 run `52994861129`: both `unit04` full backend suite and `live-connectivity` point-in-time probe jobs SUCCESS. Connectivity is not continuous on-chain adapter proof.
- All four required workflow families completed SUCCESS on the exact implementation SHA. The 27 optional live-market skips remain UNVERIFIED, not passes; the one Python warning remains recorded.
- This verifies the domain contract/tests and regression only. Unit 09 remains NOT ACCEPTED; no blockchain adapter, network coverage, persistent storage, LIVE feed or wallet attribution is established.


## Exact-head CI — 2027-01-01
- Candidate SHA: `faa3f10e3e0b0311440ba3cbd3a160497c052265`.
- A0a run 52995781327 SUCCESS; A0b 52995781362 SUCCESS; A0c 52995781427 SUCCESS; Unit04 52995781356 SUCCESS (full backend suite and point-in-time connectivity probes).
- Evidence validates the observation contract only. No blockchain provider adapter, persistent observation store, chain coverage or whale detector is implemented; Unit09 remains NOT ACCEPTED.


## 2027-01-01 — Additive persistence and first public RPC adapter (PR #126)

- Candidate branch: `feat/unit09-onchain-persistence`; implementation is still draft and unmerged.
- Added SQLite migration `015_unit09_onchain_observations.sql`, immutable append-only persistence, exact idempotent replay, conflict rejection, Decimal-safe raw amount storage, and as-of reads.
- Added `backend/radar/onchain/public_rpc.py`: a narrow read-only Ethereum mainnet ERC-20 Transfer adapter using PublicNode's free keyless shared HTTPS RPC endpoint. It requires a token allowlist, checks chain ID, bounds block range, verifies log/block hashes, records source and timestamps, and labels confirmation depth conservatively.
- Provider evidence is point-in-time only. PublicNode states its shared endpoint is rate-limited and archive requests require a token; no paid/archive access is configured. Provider errors fail closed.
- Adapter test fixtures are deterministic and do not call the public network. Live provider validation remains a separate, not-yet-run proof for this adapter.
- No other chain/network support, full backfill, wallet identity attribution, exchange labels/flows, whale threshold detector, USD valuation, API/UI, or continuous-live feed is claimed.
- Next: exact-head CI, then separate opt-in point-in-time public RPC probe (no archive scan), reorg/replay tests and independent review.
- **Status: PARTIAL IMPLEMENTATION — NOT ACCEPTED.**


## 2027-01-01 — PR #126 exact-head CI (candidate validation only)

- Exact PR source head: `ffa7fc6aa200244f7c5d80c108f1f3b12adfb561`; PR #126 is draft/open/unmerged.
- A0a Governance `53134204597`: SUCCESS; D6 PASS; exact-main baseline 911 passed / 27 skipped / 1 warning; candidate 950 passed / 27 skipped / 1 warning.
- A0b HTTP Status `53134204584`: SUCCESS; 950 passed / 27 skipped / 1 warning.
- A0c Source Provenance `53134204577`: SUCCESS; 950 passed / 27 skipped / 1 warning.
- Unit 04 `53134204519`: SUCCESS; full backend regression and point-in-time REST/WebSocket connectivity checks passed.
- Unit 06 `53134204561`: SUCCESS; full regression 950 passed / 27 skipped / 1 warning; component/frontend/browser/PWA/Gold API/package checks passed. Optional-live job SKIPPED.
- B01 `53134204635`: SUCCESS; Unit 07 167 passed; Unit 08 157 passed.
- The 27 optional-live checks remain SKIPPED / UNVERIFIED. Unit 09 PublicNode adapter tests are fixture-backed; no external RPC probe or continuous on-chain feed has been established.
- The exact-head CI validates deterministic implementation and cross-unit regression only. It does not establish complete chain coverage, exchange-wallet attribution, whale classification, reorg recovery policy, USD valuation or live continuity.
- **Status remains PARTIAL IMPLEMENTATION — NOT ACCEPTED.** Remaining gates: controlled point-in-time public RPC probe, stronger reorg/finality persistence replay, independent review and explicit owner acceptance. No merge authorized.


## 2027-01-01 — Docs-synchronized head exact CI completed

- Exact PR #126 head validated: `b86038d86edab4a0954633ebd390cff7c940b2d1`.
- A0a Governance `53135528879`: SUCCESS; D6 PASS; candidate regression **950 passed / 27 skipped / 1 warning**.
- A0b HTTP Status `53135528884`: SUCCESS; **950 passed / 27 skipped / 1 warning**.
- A0c Source Provenance `53135528839`: SUCCESS; focused source/provenance suite **18 passed**; complete regression **950 passed / 27 skipped / 1 warning**.
- Unit 04 `53135528887`: SUCCESS; full backend job and REST/WebSocket connectivity job succeeded.
- Unit 06 `53135528901`: SUCCESS; component, frontend/browser PWA, Gold API point-in-time proof, integration job, package tests and full regression succeeded; full regression **950 passed / 27 skipped / 1 warning**. Optional-live job was **SKIPPED**.
- B01 `53135528795`: SUCCESS; Unit 07 **167 passed**; Unit 08 **157 passed**.
- The 27 optional-live market checks remain SKIPPED / UNVERIFIED. The Ethereum RPC adapter remains fixture-tested only; no external Ethereum RPC probe or continuous-feed claim.
- This confirms the docs-synchronized PR head did not introduce regression. It does not change Unit 09 acceptance: **PARTIAL IMPLEMENTATION — NOT ACCEPTED** pending controlled RPC probe, reorg/finality persistence replay, independent review and owner acceptance.


## Controlled live Ethereum RPC probe — 2027-01-01

- Exact PR #127 head: `5796088d899c502e82f8bca08f97b6a6f576a888`.
- B04 Integrated Scanner run `53142019277`, job `164561721360`: SUCCESS. The new controlled PublicNode point-in-time probe called the actual Unit09 `EthereumErc20TransferAdapter` against Ethereum mainnet chain ID 1, with explicit USDC contract/decimals allowlist and a five-block recent range.
- Probe result: `ONCHAIN_RPC_POINT_IN_TIME=PASS chain=1 range=26757569-26757573 observations=240 continuity=NOT_PROVEN`.
- This establishes one successful bounded external RPC + eth_getLogs + block metadata parsing point-in-time sample. It does not establish continuous availability, historical/archive coverage, all tokens/chains, wallet identity, exchange attribution, whale classification, USD valuation or trade intent.
- Deterministic B04 cross-unit suite on the same head: **75 passed**.
- Unit09 remains PARTIAL / NOT ACCEPTED pending reorg persistence replay, broader adapter coverage, independent review and owner acceptance.


## 2027-01-01 — PR #127 integrated Unit09 contract and adapter tests

- Exact PR #127 source head: 83c76bfde851582a4ce40d443a642a3579b72818.
- B04 Integrated Scanner run 53190174765, job 164713479292: SUCCESS.
- The B04 job now runs Unit09 observation validation, append-only store, PublicNode Ethereum RPC adapter tests, plus integrated scanner/strategy/AI/alerts/security tests.
- Deterministic test suite: 174 passed in 1.05s.
- Controlled external Ethereum mainnet point-in-time probe: ONCHAIN_RPC_POINT_IN_TIME=PASS, chain=1, range=26759577-26759581, 492 observations; continuity=NOT_PROVEN.
- This is bounded point-in-time provider evidence only. It does not establish continuous operation, all-token coverage, other networks, historical archive access, wallet identity, exchange labels, whale detection quality, USD valuation or trading intent.
- Unit09 remains PARTIAL IMPLEMENTATION — NOT ACCEPTED pending broader lawful network coverage, reorg/finality replay acceptance, independent review and explicit owner acceptance. PR #127 remains open/unmerged.


## 2027-01-01 — Exact-head integrated gate closure (ef470103aee747d0225172dd6e12bb65b02e8953)

- A0a Governance Gate run `53191180153`: SUCCESS. Retrospective main baseline: **911 passed / 27 skipped**; full PR deterministic regression: **1309 passed / 27 skipped**. D6 governance, ledger/map validation and integrity checks completed successfully.
- A0b HTTP Status Policy run `53191180182`: SUCCESS; deterministic PR regression **1309 passed / 27 skipped**.
- A0c Source Provenance Gate run `53191180148`: SUCCESS; deterministic PR regression **1309 passed / 27 skipped**.
- Unit 04 Connector Tests run `53191180147`: backend and point-in-time public connectivity jobs SUCCESS. REST+WS both responded for OKX, Coinbase, KuCoin, Gate.io, Bitget, MEXC and HTX; Bybit WebSocket responded while REST returned HTTP 403; Kraken WebSocket responded while REST payload validation failed; Binance was geo-blocked (HTTP 451) and its StreamEngine ticker probe timed out. These are single point-in-time probes, not continuity or full adapter acceptance.
- Unit 06 Market Vision run `53191180179`: component, Gold API point-in-time proof, browser/PWA validation, integration, package and full-regression jobs SUCCESS. Full deterministic regression: **1309 passed / 27 skipped**. Browser freshness-boundary and fallback matrix checks passed. The 27 optional live market tests remain SKIPPED / UNVERIFIED; optional-live job was skipped.
- Unit 11 canonical school suite: **183 passed** in B02 run `53191180177`. Unit 09/strategy/scanner cross-unit B04 run `53191180183`: **182 passed**; Ethereum RPC point-in-time sample returned 380 observations, with continuity **NOT_PROVEN**.
- All results above belong only to the exact SHA stated in this entry. They do not grant owner acceptance or imply production readiness. Unit 09 remains PARTIAL; Unit 11 remains PARTIAL due missing adapters. Provider gaps and optional-live skips remain explicit.


## 2027-01-01 — Exact-head CI revalidation (6f02add5c0d0441c33fc119b6ed271ac4f979c4d)

All eight required workflows completed successfully on this exact documentation-updated head; no merge was performed:
- A0a Governance Gate run 53192416186: SUCCESS. D6 change-control, positive/negative fixtures, governance ledger/maps, integrity evidence passed; baseline regression 911 passed / 27 skipped; full PR deterministic regression 1309 passed / 27 skipped (1 warning).
- A0b HTTP Status Policy run 53192416122: SUCCESS. Focused HTTP policy suite 157 passed; complete deterministic regression 1309 passed / 27 skipped (1 warning).
- A0c Source Provenance Gate run 53192416115: SUCCESS. Stream provenance regression 18 passed; complete deterministic regression 1309 passed / 27 skipped (1 warning).
- Unit04 Connector Tests run 53192416117: SUCCESS. Live-connectivity probe completed. Point-in-time REST+WS succeeded for OKX, Coinbase, KuCoin, Gate.io, Bitget, MEXC and HTX; Bybit REST HTTP 403 with WS success; Kraken REST HTTP 200 but invalid payload with WS success; Binance stream ticker timed out. These are point-in-time results, not uptime or production certification.
- Unit06 Market Vision run 53192416100: SUCCESS. Component tests 140 passed; full regression 1309 passed / 27 skipped; browser checks confirmed 90-second quote expiry, independent snapshot-envelope expiry and fallback matrix (500/502/503/504/429, timeout, invalid JSON). Gold API proof is point-in-time only. Optional-live job was SKIPPED, not passed.
- B02 Analytics run 53192416107: SUCCESS. Unit11 canonical suite 183 passed; Unit12 strategy suite 17 passed; Unit13 timeframe suite 30 passed; Unit18 scanner 6 passed; Unit10, Unit14, Unit19 and Unit20 jobs SUCCESS.
- B04 integrated scanner run 53192416120: SUCCESS. 182 passed; Ethereum RPC point-in-time range 26759672–26759676 returned 890 observations; continuity NOT_PROVEN.
- B01 Acceptance Evidence run 53192416135: SUCCESS; Unit07 and Unit08 limited-scope evidence jobs SUCCESS.

Interpretation: these CI results prove deterministic test and bounded point-in-time behavior only. They do not close the documented coverage gaps, establish continuous LIVE feeds, validate all 51 school adapters, grant production eligibility, or constitute owner acceptance. Unit 09 remains PARTIAL; Unit 11 remains PARTIAL; Units 21–25 remain partial; Unit 26 packaging/device acceptance remains deferred. No APK was built.


## 2027-01-01 — latest exact-head point-in-time probe

On code head `47281bb4a76f16a0b86452cc7b278742fac6f87d`, B04 run `53195240393` succeeded: Ethereum chain 1 sample blocks 26759788–26759792 returned 720 observations. This is a bounded point-in-time sample only; continuous operation, multi-network coverage and reorg/finality replay remain NOT_PROVEN. Unit09 remains PARTIAL / NOT ACCEPTED.


## 2027-01-01 — latest bounded RPC sample

B04 run `53196347288` on code head `9b2147449ef2e241bc13720b27ecd6478a67f4d2` passed 182 focused cross-unit tests. Ethereum chain 1 sample blocks 26759833–26759837 returned 668 observations. The sample is point-in-time and does not prove continuity, multi-network support or reorg/finality replay acceptance. Unit09 remains PARTIAL / NOT ACCEPTED.


## 2027-01-02 — External RPC probe availability classification

The B04 bounded Ethereum public RPC probe received HTTP 403 in GitHub Actions. The probe is now explicitly classified as `UNAVAILABLE` on `EvmRpcError`, while deterministic on-chain adapter tests remain mandatory. A successful point-in-time probe may be reported separately; `UNAVAILABLE` is not a pass, does not prove provider health, and does not change continuous coverage status (`NOT_PROVEN`). Workflow correction commit: `39ad74d95ea7ebd7b4a35040829a84946513278a`; exact-head CI pending. Unit09 remains PARTIAL / NOT ACCEPTED.
