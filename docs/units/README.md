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
