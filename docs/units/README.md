# Radar Master Delivery Map and Agent Entry Point
**Baseline:** `main @ d56a69c09da86458c6a949228a31956fb8b334d7` (verified 2026-12-26)  
**Governance:** `BASELINE-MASTER-LOCKED + ADDITIVE ONLY`  
**Operating mode:** `FREE-FIRST STUDENT MODE`  
**Document status:** planning specification; not implementation evidence and not unit acceptance.

> Read this file first, then the applicable unit specification, then `/AGENTS.md`, `docs/ACCEPTANCE-MATRIX.md`, and the relevant code/tests. If a historical note conflicts with this master map, the current main SHA and this dated map take precedence; never treat historical baseline notes as current state.

## 1. Mission and execution contract

Radar is a mobile-first Arabic-first market-intelligence PWA with a Python/FastAPI backend and SQLite development storage, designed to remain portable to Supabase Free or another approved persistence layer. It covers the full discoverable crypto universe, including new and meme tokens, without a fixed top-N restriction, and approved external market families. The phone is primarily the display, notification and Radar AI query client; collection and heavy analysis belong in the backend.

Every agent must:
1. Verify the current branch, exact HEAD, open PRs and relevant workflow runs before editing.
2. Read `AGENTS.md`, this map, the unit spec(s), acceptance matrix, execution ledger and relevant implementation/tests.
3. Report a minimal additive plan before implementation where scope or migration risk exists.
4. Work on a dedicated branch. Never work directly on `main`.
5. Preserve every accepted API, schema, migration, test, feature, visual identity and user decision. No destructive reset except isolated test fixtures.
6. Separate deterministic fixtures, integration tests and optional provider-live probes. A skip is not a pass.
7. Never claim a capability, freshness, coverage, live feed, confidence or result without exact evidence.
8. Run unit tests, integration tests, package gates and full regression as applicable; tie results to exact SHA and reports.
9. Stop before merging and obtain explicit user approval for each merge. No force-push, history rewrite, branch-protection change or paid service without separate approval.
10. Leave unresolved decisions as `OWNER_DECISION_REQUIRED`; do not guess.

## 2. Global invariants

- `BASELINE-MASTER-LOCKED + ADDITIVE ONLY`: no deleting, replacing, weakening, silently changing or bypassing accepted behavior.
- `FREE-FIRST`: free/public sources and local development first. No paid API, package, hosting, subscription, or cost-bearing service without prior explicit approval.
- No fabricated prices, order-book levels, derivatives values, source coverage, AI output, probability, uptime or test results. Use `MOCK` / `TEST_FIXTURE` only in isolated tests. Missing integrations remain `ADAPTER_REQUIRED`; not-yet-tested capability remains `UNTESTED`.
- Do not label data `LIVE` merely because an endpoint responds or a method exists. State the transport, provider, timestamp semantics, observed latency, test scope and continuity evidence. A point-in-time probe does not prove continuous streaming.
- Keep source origin, data state, freshness, completeness and transport health as separate concepts.
- UTC-aware timestamps only. Reject naive timestamps, invalid/future timestamps and suspicious clock skew according to a documented policy.
- Keep collection, normalization, persistence, validation, analysis, scoring, AI, alerts and UI as separate responsibilities.
- No numeric forecast probability or confidence claim until calibration, out-of-sample validation, sample-size sufficiency and model-risk reporting pass.
- Prevent correlated/duplicate evidence families from inflating scores.
- AI provider status, application status, market-data status and Radar AI status are independent.
- Never bypass geo restrictions, provider limits or access controls through proxies/VPNs.

## 3. Current package plan: units 07–26

The remaining 20 units are delivered in eight dependency-aware batches. Units 24 and 25 are cross-cutting quality gates from the first batch onward; they are not postponed until final delivery.

| Batch | Units | Purpose and dependency rationale | Entry / exit gate |
|---|---|---|---|
| **B01** | **07 + 08** | Liquidity/order-book integrity and derivatives/leverage. Both consume exchange market identity, provenance, capability evidence and stream health. | Specs approved first. Exit requires per-capability evidence, deterministic + integration + negative tests, and independent live proof for any LIVE claim. |
| **B02** | **10 + 13** | Indicators and timeframes are specified together so every indicator has explicit candle lineage, warm-up, close/open status and no future leakage. | B01 is not a direct dependency for all indicators, but market OHLCV/data-quality contracts from 04–06 must be stable. |


B02 approved design baseline (implementation not yet accepted): [Unit 10 — Technical Indicators](10-indicators.md) and [Unit 13 — Timeframes](13-timeframes.md). The initial indicator catalogue/parameters and 10m derived-candle rule are approved; per-venue native timeframe capability, volume semantics, and exact implementation evidence remain verification gates. Open candles are excluded from derived candles and indicator calculations. The approved periods are 1m, 5m, 15m, 30m, 1h, 4h, 6h, 12h, 1d, 1w, 1M; 10m is derived.
| **B03** | **15 + 16 + 17** | News, macro and events share source provenance, publication/release/ingestion timestamps, deduplication and event-causality controls. | Official/free sources, vintage semantics, source attribution and rumor-vs-fact rules. |
| **B04** | **11 + 12** | Analysis schools and strategies are coupled: each school has reproducible rules; strategies define entry/exit/risk on those rules. | B02 indicators/timeframes accepted; no look-ahead; explicit costs and risk. |
| **B05** | **09 + 20** | On-chain/whale attribution and meme-token intelligence share chain, wallet, token-contract and liquidity-risk evidence. Unit 20 must keep Radar Intelligence Memory and Meme Intelligence as separate sub-systems. | Free source coverage and chain boundaries; no false wallet attribution or unsupported token safety claim. |
| **B06** | **14 + 18 + 19** | Backtesting, opportunity scanning and scoring form the decision/evaluation layer. | All required inputs from B01–B05 accepted; no duplicate evidence inflation; out-of-sample validation and calibration before probabilities. |
| **B07** | **21 + 22 + 23** | PWA/localization, context-aware Radar AI and alerts form the user-facing layer. | Stable read contracts from data modules; AI tools read-only by default; transparent source/status/latency and alert delivery state. |
| **B08** | **26** | Final reproducible delivery: PWA packaging and Android APK build/sign/install verification. | B07 accepted; B24/B25 gates green; signing key remains owner-controlled and never enters repo/logs/chat. |

### Cross-cutting gates (always active)
- **Unit 24 — Testing:** every batch must add/maintain deterministic unit tests, integration tests, package tests, full regression and evidence reports tied to SHA. Optional-live tests are separate and explicitly marked PASS/FAIL/SKIP/UNVERIFIED.
- **Unit 25 — Security:** every batch must apply secret scanning, dependency review, least privilege, auditability, cost review, input validation and threat-model updates. B08 performs final security closure; it does not introduce security for the first time.
- Any batch may be split into smaller PRs if risk, file ownership or CI path filters require it. A batch is a planning/acceptance grouping, not permission to combine unrelated implementation into one giant PR.
- Each unit retains its own acceptance criteria and result record even when implemented in the same batch/PR.

## 4. Radar AI contract — designed from the beginning (Unit 22)

Every unit specification and eventual service must expose a declarative, read-only context contract. At minimum:
- `unit_id`, `instrument_id/market_id`, source identifier and source display name;
- source timestamp, received timestamp, evaluation timestamp, timezone and observed age;
- origin, data state, capability status, freshness status, completeness and any conflict/degradation;
- units, formula/normalizer version, market/contract type and relevant limitations;
- evidence references and stable IDs sufficient to inspect the underlying observation;
- explicit `NOT_PROVEN`, `UNVERIFIED`, `ADAPTER_REQUIRED`, `PARTIAL` or `STALE` labels when applicable.

AI may explain and compare evidence, but must not:
- invent a quote, source, timestamp, market state, capability or probability;
- convert an unknown/unsupported value into zero;
- treat absence of evidence as evidence of absence;
- write to production tables, trigger trades, change settings, execute arbitrary commands or mutate user data through a read tool;
- present a spoofing flag, leverage estimate or model score as a verified fact.

The AI contract is an interface requirement, not a requirement to select or pay for an AI provider now. Provider adapters remain switchable and optional.

## 5. Common Definition of Ready (DoR)

A batch cannot start implementation until:
1. Each included unit has an approved scope, explicit exclusions and dependencies.
2. Current repository state has been re-read; statements about existing files/tables/functions are verified at a pinned SHA.
3. Input/output schemas, units, timestamps, provenance, freshness and failure semantics are defined.
4. Migration impact is identified; historical migrations are immutable; proposed new migration numbers are checked against the tree.
5. Free/public source feasibility and rate limits are documented; paid costs require owner approval.
6. Deterministic, integration and negative tests are specified before code.
7. AI read-context contracts and UI/API integration implications are defined.
8. Rollback/forward-compatibility and data retention implications are documented.
9. `OWNER_DECISION_REQUIRED` items are resolved or explicitly accepted as non-blocking with a safe default that does not fabricate data.

## 6. Common Definition of Done (DoD)

A unit is not complete because code exists or a PR is merged. It requires:
- implementation and documentation consistent with the approved spec;
- unit tests and negative tests;
- integration tests against the actual persistence/API boundary;
- package and full-regression evidence on the exact tested SHA;
- live/provider proof only for claims explicitly labelled LIVE; otherwise transparent UNVERIFIED/ADAPTER_REQUIRED;
- report/artifact links, exact commands, pass/fail/skip counts and known limitations;
- no unapproved cost, secret leakage, destructive migration, unrelated deletion or weakened gate;
- acceptance-matrix row and append-only execution-ledger record;
- user acceptance/approval as required by project governance.

## 7. Evidence vocabulary

| Term | Meaning |
|---|---|
| `SUPPORTED` | Capability passed a defined independent probe/test on the exact venue + market type + feature, with evidence and test timestamp. |
| `PARTIAL` | Capability works only under documented limits; limits are visible to consumers. |
| `UNSUPPORTED` | Provider/API documentation or repeatable evidence establishes no support for the specific capability. |
| `UNTESTED` | No sufficient test evidence. This is the safe initial state. |
| `GEO_BLOCKED` | Explicit provider/geographic restriction was observed; do not bypass it. |
| `ERROR` | A non-geographic test failure; preserve reason and retry policy. |
| `LIVE` | Data came from a real provider with valid source identity and timestamps, passed all required validations and has a defined freshness window. Does not by itself mean continuous. |
| `CONTINUOUS` | Sustained stream behavior independently measured over a documented observation window, with reconnect/gap metrics. Never inferred from a one-time probe. |
| `ADAPTER_REQUIRED` | No approved adapter/contract is available. No substitute or fixture may be presented as market data. |
| `OWNER_DECISION_REQUIRED` | Product/threshold/retention/contract decision intentionally left to the owner. |

## 8. Current baseline facts and known boundaries

The current baseline for this plan is `main @ d56a69c09da86458c6a949228a31956fb8b334d7` (2026-12-26). Unit 06 is treated as technically closed under the previously recorded scope, with limitations still explicit: continuous streaming is `NOT_PROVEN`, optional-live tests skipped are not passes, Yahoo external quote is fail-closed without a freshness limit, and home metal cards use a separate Gold API path. Do not reopen Unit 06 merely to resolve optional follow-up improvements unless a new defect or separately approved scope is found.

Current verified code observations relevant to B01 (recheck before implementation):
- `DataGate` in `backend/radar/quality/origin.py` requires origin LIVE, a known `data_sources.kind='exchange'` source and `source_status.status='ok'`; it does not enforce timestamp freshness or order-book sequencing.
- `validate_state` in `backend/radar/connectors/data_states.py` accepts LIVE/DELAYED/PARTIAL for analysis and blocks MOCK/TEST_FIXTURE/ADAPTER_REQUIRED/UNAVAILABLE. Origin and state are separate dimensions.
- `ExternalDataGate` in `backend/radar/quality/external_origin.py` is specific to external-market quote tables and must not be generalized to crypto/order-book/derivatives.
- SQLite migrations 001–006 exist. Historical migrations are immutable. Crypto order-book/derivatives tables exist but lack the full provenance, receipt-time, sequence and contract-unit metadata required by B01.
- The 10 exchange connectors expose a REST `fetch_orderbook` method, but method presence is not a capability proof. The current capability matrix defaults to UNTESTED. Existing WS adapters in `websocket_adapters.py` are ticker-oriented; they do not implement the B01 order-book depth/diff sequence contract.
- Existing stream buffering can use a drop-oldest policy. That behavior is not acceptable for order-book diffs unless a dropped event invalidates the book and forces a complete resnapshot/resynchronization.
- At the audit snapshot, `fetch_derivatives` is a placeholder returning no usable derivatives payload across the ten adapters; Coinbase capability declarations include unsupported derivatives. Re-audit all adapters individually before changing status.
- Existing `spoofing.py` explicitly describes its output as probabilistic, not proof. Preserve this distinction.

These are point-in-time observations at the stated baseline, not promises that later commits have not changed them.

## 9. Required reading for a new AI agent

1. `AGENTS.md` — non-negotiable project charter.
2. `docs/units/README.md` — current master plan and batch map.
3. The exact unit spec(s) for the requested batch.
4. `docs/ACCEPTANCE-MATRIX.md` — acceptance gates.
5. `docs/EXECUTION-LEDGER.md` — append-only evidence and current verified SHA.
6. Relevant code, tests, migrations, workflow files and open PRs at the current base SHA.
7. Unit 06 source documentation only when using external-market contracts; do not confuse it with crypto contracts.

Before coding, the agent must state: current SHA, batch/unit scope, dependencies, files expected to change, migration decision, test plan, source limitations and owner decisions. If any conflict exists, stop and report it instead of silently choosing a version.


## 10. B01 shared contracts — approved specification amendments

The following requirements are normative for Units 07 and 08. They refine this planning contract; they do not authorize implementation or settle any owner decision.

### 10.1 Versioned exchange profiles and capability evidence
- Every venue/market-feature implementation must declare an immutable, reviewable `exchange_profile_version` covering snapshot acquisition, diff ordering, sequence semantics, checksum support/algorithm, supported depth limits, snapshot/diff race handling, resynchronization procedure and provider request-limit behavior.
- Missing or incompatible profile is fail-closed as `PROFILE_REQUIRED`; no generic sequencing or checksum assumptions may be substituted. Capture and test representative recorded payload fixtures per venue/feature; fixtures are tests only, never market data.
- A `SUPPORTED` capability requires a `capability_evidence` record keyed by venue × capability × profile version × tested code SHA × evidence date, with test scope/result and a revalidation policy. Revalidation interval is `OWNER_DECISION_REQUIRED`. Profile change, evidence expiry or code incompatibility automatically downgrades the capability to `UNTESTED` until re-proven.

### 10.2 Connection epoch, health and integrity
- `connection_epoch` is generated by Radar (monotonic counter or UUID) for each connection session, not supplied by the exchange. Persist it with every snapshot and diff. Never compare sequence values across epochs. Reconnect creates a new epoch and requires a new accepted initial snapshot before diffs can make a book readable. This replaces the earlier `session_id` terminology.
- Persist and expose connection health separately from book integrity. `connection_health`: `CONNECTED / DEGRADED / DISCONNECTED / RATE_LIMITED / ACCESS_DENIED / GEO_BLOCKED`. `orderbook_integrity`: `SYNCING / SYNCED / GAP_DETECTED / STALE / LEGACY_UNVERIFIED / UNVERIFIED`. A usable current book requires both a permitted connection state and `orderbook_integrity=SYNCED`, plus all freshness and validation gates.
- Failures are isolated per source × market × metric. No global circuit breaker. Resync retry/time bounds are `OWNER_DECISION_REQUIRED`; exhaustion must settle safely to `STALE` or `DISABLED` with a reason, never an infinite retry loop.

### 10.3 Time, history and read semantics
- Core logic receives a clock provider; do not call wall-clock `now()` directly in business logic. Inject deterministic clocks in tests. Use UTC wall time for event timestamps and a monotonic clock for elapsed receive/fetch/latency measurements.
- Keep `source_ts`, `received_at`, evaluation `as_of`, and measured fetch/processing durations distinct. Clock-skew thresholds and freshness limits remain `OWNER_DECISION_REQUIRED`.
- Historical reads must return the integrity/freshness state applicable to the historical observation. Never use the latest healthy book to conceal a previous gap or stale interval. Current and historical query semantics must be explicit.
- Existing pre-migration rows receive `integrity_status=LEGACY_UNVERIFIED` as a schema default for rows predating migration 007; no destructive backfill and no fabricated source, sequence or epoch fields. Their origin remains `ADAPTER_REQUIRED` until provenance is actually established.

### 10.4 Shared metric and contract version registry
- Define a central metric registry with `metric_id`, unit, `formula_id`, `formula_version`, rounding policy and `comparability_key`. Units 07/08 consume it; Units 19/22 must reuse the same definitions rather than silently redefining metrics.
- Maintain a coherent version matrix: `exchange_profile_version`, `formula_version`, internal `contract_version`, and AI `tool_contract_version`. Serialize versions and provenance in every AI-facing metric payload.
- AI read tools remain read-only and include source, source/receive/evaluation timestamps, state, integrity, freshness, units, formula/profile/contract versions and explicit limitations.

### 10.5 Operational, request-limit and evidence rules
- Distinguish 429/rate-limit, 403/access-denied and 451/geographic/legal restriction. A 429 is never `GEO_BLOCKED`. Respect `Retry-After`, bounded backoff and per-source isolation; use the existing rate-limiter where suitable. Do not bypass access or geographic controls.
- Expose read-only operational counters for gaps, resync attempts/success/failure, rejected payloads, stale books and rate-limit responses. Logs must be structured and secret-safe.
- Snapshot/diff storage strategy, retention, summary-table reuse, request budgets and all numeric thresholds remain `OWNER_DECISION_REQUIRED` until an explicit owner decision.
- No new runtime dependencies. Deterministic property/fuzz-style tests use the standard library. Do not weaken or bypass Unit 02 migration/schema tests, including `test_unit_02.py`.

### 10.6 FREE-FIRST source governance
Use free/public exchange interfaces only within their published terms, rate limits and geographic/access restrictions. Record source attribution and material restrictions. A source requiring payment, a paid tier, or a paid service is not enabled without prior explicit owner approval.


## 11. B01 current status and acceptance dockets — 2026-12-29

The B01 implementation has progressed beyond the historical audit snapshot above. Recheck the live repository and the dated B01 execution ledger before acting; do not use the 2026-12-26 baseline as current implementation state.

- Latest B01 verified main after PR #78: `0b5d78f1b002821ff12d512536ed619618556635`.
- Unit 07: Binance/Bybit/OKX SPOT orderbook profiles are `FIXTURE_VERIFIED`; seven other venues remain `PROFILE_REQUIRED`. This is not `SUPPORTED`/LIVE/continuity.
- Unit 08: Binance USD-M remains `READY_FOR_TEST`; nine other derivatives venues remain `ADAPTER_REQUIRED`. Leverage calculations remain disabled.
- Both units remain `BUILD IN PROGRESS / NO-GO`. A limited-scope candidate is being prepared; it is not accepted.

Read the separate evidence dockets:
- [Unit 07 limited-scope acceptance record](07-ACCEPTANCE-RECORD.md)
- [Unit 08 limited-scope acceptance record](08-ACCEPTANCE-RECORD.md)
- [B01 append-only execution ledger](B01-EXECUTION-LEDGER.md)
- [B01 implementation status](B01-IMPLEMENTATION-STATUS.md)
- [ADR-0002 decisions and scope boundary](../adr/ADR-0002-b01-liquidity-derivatives-decisions.md)


## B03 implementation status — 2026-12-30

The implementation branch `feat/b03-news-macro-events` adds an additive SQLite migration and deterministic domain foundations for Units 15–17:
- Unit 15: source-scoped news identity, safe URL canonicalization, explicit publication/receipt timestamps, content hash and duplicate candidate key. Duplicate candidates are not auto-merged and unverified content is not promoted.
- Unit 16: point-in-time macro vintage selection over existing Unit 06 `macro_data`; ALFRED-style vintages are selected only when available at `as_of`, while non-vintage rows remain `UNVERIFIED_NO_VINTAGE`.
- Unit 17: evidence-family-based event state derivation, append-only-compatible state transitions, and separate factual descriptions from impact hypotheses; numeric impact/probability fields are rejected.

The implementation remains partial: provider adapters, ingestion scheduling, source-term verification, entity resolution, persistence services for news/events, historical release calendars, and API/UI integration are not claimed. See the three unit specifications and B03 acceptance dockets. No LIVE/continuous coverage is claimed.


### B03 additional deterministic coverage — 2026-12-30

- RSS/Atom payload parsing is size-bounded and rejects DTD/entity declarations; GDELT JSON records are normalized without truth or impact claims.
- Macro series metadata validation requires explicit unit, frequency, geography and seasonal-adjustment classification. Release calendar records normalize named time zones and retain reschedule/release revisions.
- Seven additive tables now bring the registered schema inventory from 67 to 74. Legacy tables and migrations remain unchanged.


### B03 source-governance refinement — 2026-12-30

- RSS/Atom fetching is available through a bounded adapter that fetches only enabled, registered source URLs; redirects, unapproved content types, oversized payloads, 403/429/451 and timeouts are classified fail-closed.
- Feed descriptions are not stored by default. Source family and primary-source tier are explicit registry metadata; event corroboration is re-derived from the registry rather than trusting article-supplied family labels.
- Event state mismatches are rejected, explicit dispute/retraction reasons are retained, and duplicate deliveries do not create redundant revisions.


- Feed URL validation also rejects local hostnames and non-global IP literals before HTTP access; source registration requires explicit display name, source family and valid terms URL. DNS-based destination restrictions still depend on controlled source registry configuration.


## B02 implementation candidate — PR #87

- Provider-neutral domain modules and deterministic tests for Units 10 and 13 are under review in PR #87.
- Scope is limited to timeframe/candle contracts, 10m derivation and the 19-indicator Decimal engine. Persistence, collectors, API/UI and venue capability evidence remain outside this slice.
- Units 10/13 remain PENDING / NOT ACCEPTED until fresh exact-head CI, required edge/integration evidence and acceptance records are complete.


## B02 implementation candidate — exact-head CI status

- PR #87 head `27ba3ca086c775b122fc7810d811e665b08560d4`: A0a/A0b/A0c and Unit 04 all SUCCESS; deterministic regression 798 passed, 27 skipped, 1 warning.
- 27 optional live-market checks remain UNVERIFIED; point-in-time connectivity does not establish continuous LIVE support.
- Units 10/13 remain PENDING / NOT ACCEPTED pending independent technical review and per-unit acceptance records.


- Final B02 acceptance docket creation recorded on branch head `c444bf4ad99231ad7f887c543518a97b2d55a440`. Per-unit records explicitly remain NOT ACCEPTED pending independent review and a fresh CI run on the final head.


## 2026-12-31 — B03 source access and batch-ingestion increment

- PR #112 adds additive migration 011 for explicit per-source terms/access review. Legacy and newly registered sources default to UNREVIEWED.
- RSS/Atom registered fetches fail closed unless the source is enabled, has a terms URL and has an explicit APPROVED access review.
- A bounded source-isolated batch ingestion function persists normalized feed items idempotently. Its output explicitly reports `continuity=NOT_PROVEN`; no scheduler or continuous feed is claimed.
- Deterministic tests cover access review, terms URL/reviewer requirements and repeated batch ingestion.
- Unit 15 remains partial pending exact-head CI, integration/scheduling/API work, GDELT and official source adapters, source-specific terms/retention review, entity resolution and owner acceptance of expanded scope. Units 16 and 17 are unchanged by this increment.

- Additional fail-closed refinement: changing a registered feed endpoint, terms URL or source type invalidates its prior access approval and clears reviewer metadata; a fresh review is required. A regression test covers terms-URL change.

- First exact-head CI exposed **8 migration-sequence expectation failures** in Unit 02/B01 tests because those assertions still stopped at migration 010. Migration 011 itself applied in order; updated only expected forward migration lists/ranges in `test_unit_02.py`, `test_b01_contracts.py`, `test_b01_migration_upgrade.py`, and `test_b01_writer.py`. No production B01 behavior or historical migration was changed. A fresh exact-head CI run is required before acceptance.


## 2026-12-31 — Exact-head CI evidence for PR #112

Tested candidate SHA: `b1ee9088efcfe0415400803eb24a6e82d4c5d8bd`.

| Gate | Run | Result | Evidence |
|---|---:|---|---|
| A0a Governance | 52897695979 | SUCCESS | D6 PASS; exact-main baseline 897 passed / 27 skipped / 1 warning; candidate 901 passed / 27 skipped / 1 warning. Artifacts: main 18302630742; candidate 18302461149. |
| A0b HTTP Status | 52897695963 | SUCCESS | 901 passed / 27 skipped / 1 warning. Artifact 18302596786. |
| A0c Source Provenance | 52897695991 | SUCCESS | SUCCESS on exact candidate SHA. |
| Unit 04 | 52897695926 | SUCCESS | Backend suite and point-in-time connectivity job passed; artifact 18301804448. Connectivity is not continuity. |
| Unit 06 | 52897695945 | SUCCESS | Component, frontend, integration, package and full regression passed; full regression 901 passed / 27 skipped / 1 warning. Artifact 18302536067. |
| B01 Unit 07/08 evidence | 52897695960 | SUCCESS | Unit 07: 167 passed (artifact 18301658546); Unit 08: 157 passed (artifact 18302591017). |

The 27 optional-live market checks remain SKIPPED / UNVERIFIED. These runs validate the current PR #112 candidate and its additive migration 011 integration; they do not establish continuous LIVE data, complete Unit 15 coverage, independent review, or full Unit 15 acceptance. Unit 15 remains partial.


## 2026-12-31 — Unit 16 macro series registry increment

- PR #113 adds additive migration 012: immutable versioned macro series definitions plus append-only access review history.
- No macro series is implicitly approved or enabled. Only definitions whose latest review is APPROVED are returned by the approved-series reader.
- Deterministic tests cover definition immutability, latest-review semantics, approval withdrawal, URL validation and scale validation.
- This does not claim complete provider ingestion, a complete macro catalog, release calendar scheduling, or API/UI integration. Unit 16 remains partial.

- Additional verification coverage: schema version expectations now include migrations 011 and 012; Unit 02 and Unit 06 table-count assertions were updated from 74 to 76, and the B03 table inventory includes both macro registry tables. Added an explicit migration-012 idempotence test.

## 2026-12-31 — Unit 17 event/news evidence linkage increment

- PR #114 adds migration 013 and a versioned event-to-news evidence link contract with candidate/reviewed/rejected states, mandatory rationale, reviewer gate, registered-source provenance snapshot and append-only revisions.
- The relation is auditable and does not auto-confirm a candidate or infer causality.
- Automated entity resolution, full event source ingestion, safety classification/redaction, API/UI and alerts remain unimplemented; Unit 17 is not closed.

- Added a conservative deterministic public-event-context redaction layer: structured operational fields are removed, marked free-text is replaced, and casualty fields are suppressed for multi-event rollups. The function labels its filter version and redaction paths; it explicitly is not a semantic safety classifier and still requires downstream integration and review.

### Unit 17 — PR #116 exact-head CI reconciliation (2026-12-31)

- Exact PR head tested: `e86a221a5a19cf69c27ac4473601a4b2efc09993`; GitHub pull-request test merge ref: `a27fd61811783a24cab8d439d784bbc58ee4afe9` (base `cdba80f8af3ec95cb8bc89370abd29262406d087`).
- A0a Governance Gate run `52902988227`: SUCCESS; D6 PASS; exact-main baseline 906 passed / 27 skipped / 1 warning; PR regression 911 passed / 27 skipped / 1 warning.
- A0b HTTP Status Policy run `52902988219`: SUCCESS; 911 passed / 27 skipped / 1 warning.
- A0c Source Provenance Gate run `52902988251`: SUCCESS; 911 passed / 27 skipped / 1 warning.
- Unit 04 Connector Tests run `52902988215`: SUCCESS; full backend test job passed; point-in-time connectivity probe passed, not continuity.
- Unit 06 Market Vision run `52902988252`: SUCCESS; component, frontend, integration, package and full-regression jobs passed; full regression 911 passed / 27 skipped / 1 warning; optional-live SKIPPED.
- B01 Acceptance Evidence run `52902988255`: SUCCESS; Unit 07 167 passed; Unit 08 157 passed.
- All six required workflow families completed SUCCESS for this exact PR head. The 27 optional-live checks remain SKIPPED / UNVERIFIED. No continuous LIVE status is established.
- Unit 17 remains NOT ACCEPTED / partial. This CI confirms the implementation candidate only; it does not satisfy complete source ingestion, automated entity resolution, semantic safety classification, downstream API/AI/alert/export integration, independent review or owner acceptance.

## 2026-12-31 — B04 synchronization onto current main

- Unit 11 and Unit 12 specifications have been transplanted onto the post-PR-108 main baseline in PR #111, without carrying forward stale B02 runtime files, old acceptance-matrix edits, or historical ledger rewrites from PR #94.
- Unit 10 and Unit 13 are ACCEPTED — LIMITED SCOPE. B04 may consume only their documented deterministic contracts; their excluded LIVE/API/UI capabilities remain excluded.
- Unit 11 remains specification-only: 50+ genuinely distinct, versioned schools are a target, not an implemented catalogue.
- Unit 12 remains specification-only: 12+ genuinely distinct, versioned strategies are a target, not implemented strategies.
- Implementation and acceptance remain blocked until the B04 specification is reviewed and owner-approved. No trade execution or probability claim is authorized.


### Unit 11 — PR #118 evidence-contract foundation (2026-12-31)

- Added immutable school definition/evidence/result contracts and fail-closed eligibility validation for required evidence, timestamps, freshness, closed candles, market/timeframe identity, duplicate evidence and unverified inputs.
- Eight deterministic tests added; exact-head A0a candidate regression: 919 passed / 27 skipped / 1 warning (baseline 911 passed / 27 skipped / 1 warning); D6 PASS.
- This is a foundation slice only. The 50+ distinct-school catalogue and full Unit 11 acceptance remain outstanding. No directional analysis, forecast, score, probability, trade execution, API/UI integration or LIVE claim is introduced.


### Unit 11 — additive catalogue expansion (2026-12-31)

- Expanded the deterministic registry to 51 unique versioned rule IDs (18 existing + 33 new), covering trend, structure, momentum, volatility, volume and breadth.
- Added direct-value categorical evaluators and parameterized tests for the 33 new methods.
- The 33 new methods are not yet connected to Unit 10 indicator outputs; the bridge explicitly fails closed for them pending adapters. This is a registry/evaluator milestone, not full Unit 11 acceptance or proof of 51 integrated predictive models.
- PR #118 remains draft and unmerged. Unit 11 remains NOT ACCEPTED pending adapter coverage, evidence contracts, complete tests, independent review and owner acceptance.


### Historical baseline wording retained verbatim

The following original baseline line is retained verbatim for additive-only audit traceability; the dated catalogue expansion notes above clarify its superseding status:

- Unit 11 remains specification-only: 50+ genuinely distinct, versioned schools are a target, not an implemented catalogue.


### Current Unit 11 implementation clarification — 2026-12-31

PR #118 has since added a 51-ID deterministic rule registry. Three of the 33 additional rules are now connected to existing Unit 10 outputs (SMA alignment, Bollinger bandwidth and relative volume); thirty remain adapter-required. The full unit remains NOT ACCEPTED, and the historical baseline wording above is preserved verbatim.

### Unit 11 — DEMA/TEMA bridge increment (2026-12-31)

- Unit 10 adds Decimal DEMA/TEMA with explicit recursive warm-up, full-segment lineage and gap/open-candle reset semantics.
- Unit 11 connects `trend.dema_alignment` and `trend.tema_alignment` to real Unit 10 period-9/period-21 outputs.
- Current documented bridge coverage: 23/51 rule IDs; 28 expansion rules remain adapter-required. This is a limited increment, not Unit 11 acceptance.


## 2026-12-31 — B04 owner strategy synchronization

The owner's proprietary analysis school and strategy are named **BSAM ALARYQY**:
- Unit 11 school definition: `docs/units/11-analysis-schools.md`.
- Unit 12 strategy definition: `docs/units/12-strategy-engine.md`.
- School evidence orchestration currently uses compatibility ID `owner.integrated_radar`; a new public identifier is not activated until an additive compatibility change is tested.
- Strategy ID: `bsam.alaryqy.strategy`, version `1.0.0`, lifecycle `RESEARCH_ONLY`.
- The aspiration to outperform other schools is a research objective only. No predictive superiority, accuracy, probability or profitability is claimed without fair out-of-sample validation and independent review.
- Unit 11 remains IN PROGRESS / NOT ACCEPTED. Unit 12 remains specification/design only / NOT ACCEPTED. Unit 14 validation and Unit 19 calibration gates remain mandatory before performance claims or probability output.
- This dated note supersedes the earlier B04 specification-only status only to the extent of the implementation/design increments explicitly listed in the current ledger; it does not accept either unit.


## 2026-12-31 — B04 exact-head CI reconciliation

- PR #118 exact candidate `1c8899278fb3b88c1a7fabae13d51ed5d7135630` passed A0a `52987097855`, A0b `52987097930`, A0c `52987097950`, Unit 04 `52987097880` and B02 `52987097921`.
- These are exact-head workflow results for the candidate only. They do not accept Unit 11/12 or establish live continuity, complete school adapter coverage, calibrated probabilities or predictive superiority.
- The following documentation-only synchronization commit requires its own exact-head CI. No PR merge is inferred.
