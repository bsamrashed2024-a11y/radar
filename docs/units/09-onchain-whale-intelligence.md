# Unit 09 — On-chain Flows and Whale Intelligence

**Batch:** B05 (designed alongside Unit 20; separate implementation and acceptance records)  
**Status:** SPECIFICATION DRAFT — NOT APPROVED / NO IMPLEMENTATION AUTHORIZED  
**Specification branch:** `spec/unit09-onchain-whale-intelligence`  
**Base:** `main @ 9feae0ab40c5febe4b4731ead41d4c301af1f666`  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY; FREE-FIRST STUDENT MODE

## 1. Purpose

Provide auditable, evidence-backed on-chain transfer and entity-flow intelligence that can identify unusually large or behaviorally notable wallet activity without inventing wallet identities, inferring intent, or treating a transfer as a buy/sell signal.

Unit 09 is an evidence and interpretation layer. It is not a trade execution system, a price oracle, a token-safety certification system, or a guarantee that an address belongs to a named person/entity.

## 2. Dependency and batch boundary

B05 groups Units 09 and 20 because both consume chain/network, token-contract, wallet, transfer, liquidity-risk and provenance evidence.

- **Unit 09 owns:** chain event ingestion contracts, normalized transfer observations, wallet/address profiles, evidence-backed entity attribution, flow aggregation, whale-activity features, confidence/uncertainty explanations and read-only context.
- **Unit 20 owns:** meme-token discovery/intelligence, token launch and contract-risk context, token-specific market/liquidity risk and its own intelligence subsystem.
- Shared primitives must be versioned and owned explicitly; neither unit may silently redefine chain identity, token identity, wallet identity, source provenance or transfer semantics.
- Separate PRs, migrations where needed, tests, acceptance records and acceptance decisions are required for Units 09 and 20. A combined batch is not combined acceptance.

## 3. Non-negotiable truth and safety rules

1. An address is an address, not a person. Named entity attribution requires explicit evidence with source, timestamp, scope, confidence basis and expiry/revalidation policy.
2. Never infer that a transfer is a buy, sell, accumulation, distribution, exchange deposit or exchange withdrawal unless the transaction semantics and supporting evidence justify that exact label.
3. Never infer wallet ownership from a single transfer, shared funding source, timing correlation, token balance or social-media claim.
4. Preserve raw provider facts separately from normalized/derived metrics. Never overwrite raw payload identity or timestamps with derived values.
5. Preserve chain/network, chain ID where applicable, transaction hash, block height/hash, log/event index, token contract, token decimals as source metadata, raw integer amount, normalized amount and their units.
6. Deduplicate by stable chain event identity, not by amount/time heuristics. Reorgs, replaced blocks and removed logs must be represented explicitly; do not silently erase history.
7. Source timestamp, received timestamp, block timestamp, evaluation timestamp and observed age are distinct. UTC-aware timestamps only.
8. Unknown, incomplete, delayed, stale, reorg-affected, unsupported or conflicting evidence must remain visibly so. Missing values are not zero.
9. No fabricated data, no fixtures in production, no paid API/provider/package/hosting, and no bypass of provider rate, access or geographic restrictions.
10. All AI-facing outputs are read-only, traceable to stable evidence IDs and include limitations. No numeric probability or confidence percentage until a separately approved calibration design and validation evidence exist.

## 4. Proposed logical data contract (design only)

The following are logical fields, not an instruction to create tables or migrations yet.

### 4.1 Chain/network identity
- `chain_id` / network identifier, canonical network name, environment (mainnet/testnet), native asset and finality/reorg model.
- Chain profile version, supported event families, source adapter identity and capability evidence.
- A network must be `UNTESTED` or `ADAPTER_REQUIRED` until its exact event family has been validated.

### 4.2 Raw transfer observation
- Stable event key: network + transaction hash + event/log index (and trace/call index where the chain contract requires it).
- Block height, block hash, block timestamp, transaction status, canonicality/finality state and reorg/replacement linkage.
- From/to addresses, token contract or native-asset identity, raw integer quantity, decimals source, normalized quantity and explicit unit.
- Provider/source ID, source timestamp, received timestamp, payload hash, schema/profile version, ingestion state and evidence reference.
- Raw provider payload is stored only where retention, privacy, size and license constraints have been approved.

### 4.3 Wallet/address profile
- Network-scoped address identity; never merge identical address strings across networks without explicit proof.
- Observed activity summary with window boundaries, input event IDs, completeness, source coverage and calculation version.
- Contract / exchange / bridge / protocol / smart-wallet classifications remain separate from person/entity attribution.
- Unknown wallet type remains `UNKNOWN`; no default assumption.

### 4.4 Entity attribution evidence
- Address + network + entity candidate + attribution label + evidence source + source URL/reference + observed_at + valid_from/valid_to.
- Evidence class and review state: `UNVERIFIED`, `PARTIAL`, `REVIEWED`, `REJECTED`, `EXPIRED`.
- Attribution scope is explicit (e.g. exchange hot wallet, bridge contract, public treasury address); it must not imply beneficial ownership.
- Conflicting sources are retained as conflicts; no silent winner selection.
- No user-generated private labels are exposed to other users.

### 4.5 Derived flow / whale features
- Aggregation window, network, asset, direction semantics, event count, raw/normalized totals, distinct addresses, coverage ratio and missing-source indicators.
- Thresholds and entity labels must be configuration/version controlled and never hard-coded as universal whale definitions.
- A whale event is a notable observed movement under an explicit rule, not proof of market intent or price impact.
- Net flow is computed only when inbound/outbound coverage is comparable and complete enough; otherwise emit partial components and suppress the net figure.
- Each derived feature includes input event IDs, formula ID/version, evaluated_at, completeness and limitations.

## 5. Capability tiers

- `FIXTURE_VERIFIED`: deterministic recorded test fixtures only; no production source capability.
- `INTEGRATION_VERIFIED`: adapter contract and controlled integration behavior passed; not continuous service.
- `LIVE_POINT_IN_TIME`: exact public provider request succeeded at a recorded time with provenance; not continuous.
- `CONTINUOUS`: only after a separately defined sustained observation window, reorg/reconnect/gap metrics and independent evidence. Never infer from a single probe.
- `ADAPTER_REQUIRED`, `UNTESTED`, `PARTIAL`, `STALE`, `GEO_BLOCKED`, `ACCESS_DENIED` remain explicit fail-closed states.

No network or event family is pre-approved as LIVE by this specification.

## 6. Source and cost policy

FREE-FIRST. Candidate sources must be evaluated individually for:
- free/public access terms, rate limits, geographic restrictions and attribution requirements;
- event coverage (native transfers, token transfers, internal traces, logs, historical depth);
- pagination/cursor guarantees, finality/reorg handling, timestamps and payload stability;
- retention/license restrictions and whether an API key is required;
- actual observed limits and failure semantics.

Do not assume a free tier is unlimited or suitable for production. No paid source, paid tier, hosted indexing service or new runtime dependency may be enabled without explicit owner approval. No proxy/VPN or other access-control bypass.

## 7. Initial implementation strategy (proposed, not yet authorized)

1. Audit existing repository code, migrations, source registries, data-quality contracts, API routes and tests at the then-current main SHA.
2. Inventory candidate networks and free/public sources; publish a source capability matrix with exact evidence and exclusions.
3. Define stable network/event identity, timestamp, reorg and deduplication contracts.
4. Decide whether existing tables/contracts can be reused additively. If a migration is required, add a forward-only migration; never edit historical migrations or destructively backfill.
5. Implement one bounded network + one event family only after the owner approves that scope and source feasibility is demonstrated.
6. Keep raw ingestion, normalization, storage, attribution, aggregation, scoring and UI separate.
7. Add deterministic fixtures, malformed/reorg/duplicate/partial/clock-skew/429/403/451 tests, persistence integration tests, package tests and full regression.
8. Add a read-only context contract; do not expose a public UI or AI claim until the underlying data is verified.

## 8. Required negative tests

- Duplicate transaction/event replay; same transaction with multiple logs; identical address text on different networks.
- Reorg, removed log, non-canonical block, replaced block and late-arriving event.
- Malformed hashes/addresses/contracts, invalid decimals, negative or overflowing raw amounts, NaN/Infinity in derived values.
- Missing block time, naive timestamps, future timestamps, clock skew, stale provider payload and out-of-order pages.
- Partial pagination, provider gaps, source disagreement, duplicate provider records and unavailable history.
- HTTP 429 vs 403 vs 451 distinction; timeout, 5xx, invalid JSON, cursor loops and rate-limit exhaustion.
- False attribution attempts, conflicting labels, expired attribution and entity labels with insufficient evidence.
- Incomplete inbound/outbound coverage must suppress net-flow claims.
- Fixture data must never be exposed as LIVE or persisted into production observation tables.

## 9. Acceptance gates

Unit 09 cannot be accepted until:
- scope and exact network/event-family coverage are owner-approved;
- source matrix, terms, limits and evidence are documented;
- identity, reorg, deduplication, timestamps, provenance and completeness contracts are implemented;
- schema/migration review is forward-only and backward compatible where required;
- all applicable deterministic, negative, integration, package and full-regression tests pass on the exact final PR head;
- exact SHA, test counts, skips, warnings and report artifacts are recorded;
- review route and limitations are explicit;
- owner acceptance is recorded in `docs/units/09-ACCEPTANCE-RECORD.md`;
- no LIVE/SUPPORTED/CONTINUOUS claim exceeds its evidence.

## 10. Owner decisions required before implementation

These are intentionally unresolved. Safe default is to keep capability unenabled rather than guess.

- Initial network(s) and whether scope is EVM-only or includes non-EVM networks.
- Initial event families: native transfers, token transfers/logs, internal traces, bridge flows or other.
- Historical lookback and retention policy.
- Whether raw payloads may be retained, subject to provider terms and storage budget.
- Any numeric whale threshold, minimum event coverage, aggregation windows or alert thresholds.
- Entity attribution source allowlist and what evidence qualifies for a reviewed label.
- Freshness, finality depth, reorg window, retry budget and rate-limit budgets.
- Whether any external indexing service is permitted; paid services remain disallowed unless separately approved.

## 11. Current readiness decision

**NOT READY FOR IMPLEMENTATION — OWNER_DECISION_REQUIRED.** This is a specification draft created because the master delivery map identifies B05 (Units 09 + 20), but the repository currently has no dedicated Unit 09 specification or approved initial network/source scope. No production code, schema, migration, provider, dependency, API or capability status is changed by this document.

Next gate: complete repository-specific source/schema audit and present a minimal, evidence-based scope proposal for the owner.

## 12. Repository-specific audit snapshot (main @ 9feae0a)

Read-only reconnaissance performed against the post-PR-89 main baseline:
- SQLite migrations present: 001–008. The next unused numeric slot is 009 at this snapshot; recheck before implementation.
- Migration 007 contains B01 order-book and derivatives observation structures; migration 008 adds derivative semantics and leverage observations. Neither is an on-chain transfer/wallet schema.
- The current migration runner discovers numbered SQL files and rejects duplicate migration numbers. It applies forward migrations transactionally; historical migration files must remain immutable.
- Existing crypto `DataGate` validates LIVE origin, known exchange source and source_status=ok, but it does not establish chain-event finality, timestamp freshness, wallet attribution or reorg safety. It must not be treated as sufficient for Unit 09.
- Existing `DataState` distinguishes LIVE/DELAYED/PARTIAL from MOCK/TEST_FIXTURE/ADAPTER_REQUIRED/UNAVAILABLE. Unit 09 must preserve these separate dimensions and add chain-specific integrity/finality state without weakening existing gates.
- The repository tree contains no dedicated wallet, chain, blockchain, on-chain, whale or token-transfer implementation module at this baseline. The data provenance map assigns on-chain/entity flows to Units 03, 09 and 20.
- No approved chain, provider, event family, historical lookback, retention policy or attribution source allowlist was found in the reviewed master map/ADR set. These remain owner decisions.

This audit is a bounded repository search, not proof that no relevant code exists outside the searched tree/terms. Re-run targeted code and schema search at the implementation branch SHA before writing code.
