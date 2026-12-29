# ADR-0002 — B01 Liquidity and Derivatives Owner Decisions

- **Status:** `PARTIALLY APPROVED — BUILD-FIRST CLARIFICATIONS (§13.4–§13.5); REMAINDER PROPOSED / OWNER DECISION REQUIRED`
- **Date:** 2026-12-27
- **Repository baseline:** `main @ eab2507ab22a6810a36e3286ce0cdb7f3a3ef698`
- **Related specifications:** `docs/units/07-liquidity.md`, `docs/units/08-derivatives.md`, `docs/units/README.md`
- **Related governance:** `docs/adr/ADR-0001-a0a-governance-baseline.md`
- **Scope:** B01 (Units 07 + 08), including shared storage, connector, clock, rate-limit, API and evidence contracts.
- **Decision authority:** repository owner. No item in this ADR is approved merely by being proposed here.

> This ADR is a decision proposal, not implementation evidence. It authorizes no SQL, runtime code, provider-live claim, public API exposure, paid service, or change to historical migrations. All recommendations remain `PROPOSED` until the owner explicitly approves them.

## 1. Context and verified baseline

PR #22 was merged into `main` as merge commit `eab2507ab22a6810a36e3286ce0cdb7f3a3ef698`. Its first parent is the former `main` baseline `d56a69c09da86458c6a949228a31956fb8b334d7`; its second parent is PR head `e63f12b7d4b6a3a9ea784995a01a3cbfb598533b`. PR #22 changed three documentation files only. A0a succeeded on the PR head; the merge commit itself had a separate `deploy` success and must not be represented as having run A0a.

At the specification baseline, migrations 001–006 exist. Existing crypto tables have incomplete provenance and semantic metadata. Ten exchange adapters expose REST order-book methods, but this does not prove normalized correctness or capability support; derivatives fetch methods have no proven usable implementation in the recorded audit. Existing websocket support is ticker-oriented, not proven depth/derivatives sequence streaming. The crypto `DataGate` and `validate_state` remain mandatory; Unit 06 `ExternalDataGate` is not a crypto order-book or derivatives gate.

Before implementation, re-read the live repository at the exact implementation branch SHA. If the migration head, code, schema, provider terms, endpoint behavior or CI contracts have changed, record the difference and revise this proposal through a new ADR revision or superseding ADR. Do not rely on stale observations.

## 2. Decision status and classification

Each decision below has:
- **Options:** plausible alternatives, not a hidden approval.
- **Recommendation:** the preferred design direction and rationale.
- **Safe default:** behavior until explicit owner approval.
- **Class:** `BUILD` means needed to finalize schema/contracts and deterministic tests; `LIVE` means needed before fresh/live eligibility, `SUPPORTED`, or continuity claims; `BOTH` means both.

No numeric limit is invented in this ADR. Where a value requires measurement or venue-specific evidence, the recommendation is to store it as an explicit versioned policy and leave its value unset until approved.

## 3. Unit 07 decisions — liquidity and order book

| ID | Class | Decision and options | Recommendation | Safe default until approval |
|---|---|---|---|---|
| U07-OD-01 | LIVE | Freshness windows per venue × spot metric × REST/WS. Options: one global age; separate policy per metric/transport; derive age from provider cadence. | Separate versioned policy per venue, metric and transport; provider cadence is evidence, not a substitute for an owner-approved maximum age. | No fresh/LIVE eligibility; deterministic age-boundary tests use injected test policies only. |
| U07-OD-02 | BUILD | Depth bands and basis. Options: fixed absolute price; percentage from mid; basis points from mid; configurable named bands. | Named bands expressed in bps from mid, with side and notional/base-quantity basis explicit; allow additional bands only through versioned registry entries. This is deterministic and comparable when units match. | Do not publish band-depth metric until band set and unit are approved. |
| U07-OD-03 | BUILD | Slippage target sizes and denomination. Options: fixed quote notional; fixed base quantity; configurable per market. | Explicit target ladder in quote notional for spot execution-cost estimation, with a separate base-quantity mode only where needed. Never infer legacy `1k/10k` suffix semantics. | Existing legacy fields remain uninterpreted until mapped; return unavailable for unapproved target sizes. |
| U07-OD-04 | BUILD | Locked/crossed book policy. Options: reject all; accept locked only with venue evidence; venue-specific classifier. | Reject crossed books. Treat locked books as invalid by default; allow a venue-specific exception only with a documented venue profile, recorded evidence and explicit test fixture. | Reject locked/crossed books; do not compute spread/depth metrics. |
| U07-OD-05 | BUILD | Decimal precision, rounding and duplicate price levels. Options: binary float; Decimal with reject-on-duplicate; Decimal with deterministic aggregation. | Decimal/exact decimal parsing; tick/lot rules from the versioned venue profile; deterministic aggregation only when provider semantics establish that duplicate levels are additive, otherwise reject. Explicit rounding per formula output. | Reject ambiguous precision/duplicates; no silent float rounding. |
| U07-OD-06 | BOTH | Raw depth/diff retention, compaction and diagnostic payload size. Options: retain all; retain normalized only; bounded raw sample plus normalized observations; tiered retention. | Bounded, configurable retention with normalized observations as the durable analytical record and tightly bounded/redacted raw samples for diagnostics. Exact durations, byte caps and compaction schedule require measured storage and owner approval. | No unbounded persistence; do not introduce raw payload retention or purge jobs until policy is approved. |
| U07-OD-07 | BUILD | Migration columns, constraints, indexes and raw-depth representation. Options: store full JSON only; normalized level tables; hybrid normalized levels plus bounded raw diagnostic reference. | Hybrid design: normalized depth levels/snapshots with explicit source, origin/state, timestamps, connection epoch, sequence/checksum/integrity and profile/normalizer versions; optional bounded redacted raw sample reference. Final names/nullability/indexes require schema review. | No SQL. Existing legacy rows stay `LEGACY_UNVERIFIED`; no fabricated provenance/backfill. |
| U07-OD-08 | LIVE | Minimum observation window for continuity claims. Options: one global duration; per venue/capability window; claim only after a defined count plus elapsed duration. | Per venue × capability evidence policy combining elapsed observation window, sample/sequence coverage, reconnect/gap accounting and independent test SHA. A duration alone is insufficient. | No CONTINUOUS claim; point-in-time success is not continuity proof. |

## 4. Unit 08 decisions — derivatives

| ID | Class | Decision and options | Recommendation | Safe default until approval |
|---|---|---|---|---|
| U08-OD-01 | LIVE | Freshness limits by venue × metric × transport. Options: global max age; per-metric policy; derive from provider update cadence. | Separate versioned policy for funding, OI, long/short and liquidation events, by venue and transport. Preserve source/receive timestamps independently. | No fresh/LIVE eligibility; no invented max age. |
| U08-OD-02 | BUILD | Contract multiplier/unit source and refresh. Options: static local map; provider market metadata; versioned provider metadata with reconciliation. | Versioned venue market metadata is the primary source, with source timestamp and mapping version; cross-check when independent public metadata is available. Refresh triggers on listing/spec changes and scheduled revalidation, with cadence owner-approved. | Do not convert contract counts or aggregate unlike contracts. |
| U08-OD-03 | BUILD | Funding convention and annualization. Options: raw per interval only; simple linear annualization; compounded annualization. | Preserve raw provider rate and documented interval/convention. Display raw rate first; annualize only as a separately named derived metric with formula/version and explicit compounding convention. | Raw rate only; no annualized value if interval/convention unknown. |
| U08-OD-04 | BUILD | OI normalized quote currency and price source. Options: raw only; provider-reported quote notional; Radar conversion using a permitted same-venue price. | Preserve raw value/unit and provider-reported notional separately. Radar conversion only from an approved, same-contract, same-venue price reference with timestamp/freshness lineage and explicit formula. | Raw OI only; no USD/quote conversion from unrelated or stale ticker. |
| U08-OD-05 | BUILD | Long/short population eligible for comparison. Options: accounts; positions; top traders; provider-defined population kept separate. | Keep each population as a distinct metric identity; compare/aggregate only identical documented population, endpoint methodology and time window. No universal “long/short” aggregate. | No cross-population or cross-venue aggregation; missing population means incomparable. |
| U08-OD-06 | BUILD | Liquidation deduplication key and retention. Options: provider event ID; composite event key; time-window heuristic. | Use provider event ID where available; otherwise a documented deterministic composite key scoped to venue, market, event time, side, raw amount/unit and price. Heuristics must expose collision risk; retention is bounded and owner-approved. | Do not claim complete liquidation totals or silently count reconnect duplicates. |
| U08-OD-07 | BUILD | Leverage formulas, margin assumptions and maintenance tiers. Options: reported-only; simple notional/equity ratio; contract-specific margin engine. | Separate provider-reported values from Radar-calculated exposure/leverage. Start with validated unit conversion and notional exposure only. Add leverage ratio only after approved denominator semantics; liquidation estimates require venue/contract-specific maintenance tiers, fees and margin rules. | No liquidation price or risk probability; missing/stale inputs => unavailable. |
| U08-OD-08 | BUILD | Migration columns, constraints and indexes. Options: add metadata to existing tables; new observation tables; hybrid with normalized event table. | Prefer additive semantic/provenance columns to existing tables where one row maps to one observation; use a dedicated event identity/uniqueness structure for liquidations if required. Exact schema follows the shared migration decision below. | No SQL; preserve all existing rows and migration files. |
| U08-OD-09 | LIVE | Minimum live observation window for continuity claims. Options: global duration; per venue/metric window; duration plus event/sequence coverage. | Per venue × metric capability evidence combining elapsed window, expected observation cadence, gap/error accounting and test SHA. Event streams require event/heartbeat evidence appropriate to their semantics. | No CONTINUOUS claim; no `SUPPORTED` based on method presence. |

## 5. Shared B01 decisions

| ID | Class | Decision and options | Recommendation | Safe default until approval |
|---|---|---|---|---|
| B01-OD-01 | LIVE | Resync retry count, backoff and maximum elapsed time. Options: unbounded retry; fixed count/time; bounded policy per venue profile. | Bounded per-venue profile policy with retry budget, maximum elapsed time, jittered backoff where allowed, and explicit terminal state `STALE` or `DISABLED`. Determine values from venue limits and deterministic failure tests; no universal number. | Stop publishing the affected book; terminate safely as stale/disabled with reason when configured budget is exhausted. |
| B01-OD-02 | BOTH | Clock-skew threshold and future timestamp tolerance. Options: accept provider time; fixed global tolerance; per-source policy. | Inject clock provider; keep UTC wall-clock timestamps and monotonic elapsed durations distinct. Use per-source policy based on provider timestamp semantics and measured clock behavior. | Reject invalid/naive timestamps; mark suspicious future/skewed observations unverified; no LIVE eligibility without approved threshold. |
| B01-OD-03 | LIVE | Request budget, concurrency and Retry-After behavior. Options: one global budget; per-venue token bucket; per-venue × endpoint-class budgets. | Reuse existing rate limiter and apply bounded per-venue × endpoint-class budgets; honor provider `Retry-After`; distinguish 429 `RATE_LIMITED`, 403 `ACCESS_DENIED`, 451 `GEO_BLOCKED`. Do not bypass provider restrictions. | No retry storm; obey Retry-After; if no safe budget is configured, disable the affected polling/stream action. |
| B01-OD-04 | LIVE | `capability_evidence` validity and revalidation cadence. Options: never expire; fixed global expiry; per capability policy plus profile-change invalidation. | Evidence binds venue × capability × market type × profile version × tested SHA × date. Profile change invalidates evidence immediately; otherwise revalidate on an owner-approved cadence based on provider stability and risk. | Missing/expired evidence => `UNTESTED`; never retain `SUPPORTED` by assumption. |
| B01-OD-05 | BUILD | API exposure: internal-only contract or public read API. Options: internal service/read model only; authenticated public read API; unauthenticated public endpoint. | B01 first exposes an internal, read-only service contract and testable repository boundary. A public API route is a separate decision after auth, rate limits, privacy, abuse and security review. No unauthenticated public endpoint in B01. | Internal-only; no new externally reachable route. |
| B01-OD-06 | BUILD | Migration numbering and grouping. Options: one combined `007`; `007` for Unit 07 and `008` for Unit 08; defer schema to later batch. | One additive `007` for B01 because Units 07/08 share provenance, capability, clock and integrity contracts and are delivered as one batch. Re-check the migration tree at implementation HEAD; if 007 is already taken, stop and propose the next valid forward number—never overwrite. | No SQL until owner approves this decision and migration head is reverified. |
| B01-OD-07 | BOTH | Failure isolation and state model. Options: global circuit breaker; per-source breaker; per-source × market × metric isolation. | Per-source × market × metric isolation; maintain distinct `connection_health` and `orderbook_integrity`; derivatives metric state is independent of order-book integrity. | No global disable; invalid data remains unavailable only for affected source/market/metric. |
| B01-OD-08 | BUILD | Shared metric registry and comparability contract. Options: ad hoc formulas per unit; central registry; shared registry plus unit-owned implementations. | Central declarative registry for `metric_id`, unit, `formula_id/version`, rounding and `comparability_key`; Units 07/08 produce canonical values using it and later Units 19/22 consume the same definitions. | No cross-venue aggregate without exact comparability match. |

## 6. Cross-cutting non-negotiable invariants

1. **BASELINE-MASTER-LOCKED + ADDITIVE ONLY.** Do not delete, replace, weaken or silently reinterpret accepted code, APIs, schema, tests, behavior or decisions.
2. Migrations 001–006 are immutable. Migration 007 (if approved and still next) is forward-only and additive. No destructive backfill, reset or rewrite.
3. No fabricated source, sequence, timestamp, contract unit, multiplier, event ID, depth, price, capability, probability or test result.
4. Pre-007 observations lacking real provenance remain `LEGACY_UNVERIFIED`; preserve `origin=ADAPTER_REQUIRED` until actual provenance exists. Never invent source/epoch/sequence.
5. `connection_epoch` is generated by Radar per connection session. Sequence numbers are comparable only within the same epoch. Reconnect requires a new snapshot before synchronization.
6. `connection_health` and `orderbook_integrity` are separate. A readable book requires allowed connection health, `SYNCED` integrity, valid data and approved freshness.
7. `checksum_status` is `VERIFIED` only after a supported checksum actually passes. Unsupported checksum => `UNSUPPORTED`, never success.
8. Dropped/overflowed depth diff invalidates the complete candidate book and triggers resync. No silent drop-oldest continuation.
9. Cross-venue derivatives aggregation requires matching `comparability_key` across contract type, settlement currency, multiplier/size, interval where relevant, population, unit and time window. Otherwise `NOT_COMPARABLE`.
10. Spoofing/wall-persistence remains a probabilistic heuristic, not proof of manipulation.
11. FREE-FIRST: public/free interfaces only within published terms, rate limits, access and geographic restrictions. Paid APIs, hosting, services or subscriptions require separate explicit owner approval.
12. No use of Unit 06 `ExternalDataGate` for crypto depth or derivatives. Do not weaken crypto `DataGate` or `validate_state`.
13. Radar AI read tools are read-only and return source, timestamps, state, integrity, freshness, units, formula/profile/contract/tool versions and limitations.
14. No numeric liquidation prediction, risk probability or forecast confidence until the relevant model/formula has approved inputs and validation evidence.
15. No `LIVE`, `SUPPORTED` or `CONTINUOUS` claim without evidence tied to venue, capability, profile version, tested SHA and date. Optional-live skips are not passes.
16. No new dependency without a separate justification and owner approval. Deterministic property/fuzz-style tests should use the standard library unless separately approved.

## 7. Proposed migration 007 — design sketch only, not SQL

This section is a semantic proposal for review. It does not freeze physical table names, SQL types, nullability, indexes or constraints.

### 7.1 Shared observation metadata
Candidate fields, attached to the relevant crypto observation records or normalized observation tables:
- `source_id`, `origin`, `data_state`, `capability_status`;
- `source_ts`, `received_at`, `evaluated_as_of`, and monotonic elapsed durations (durations are not wall-clock timestamps);
- `exchange_profile_version`, `normalizer_version`, `formula_version`, `contract_version`;
- `connection_epoch` for stream observations;
- `integrity_status`, `freshness_status`, `completeness_status`;
- raw unit and normalized unit, with explicit denomination.

### 7.2 Unit 07 order-book candidates
- snapshot identity, sequence kind/range, checksum value/status, depth limit and truncation marker;
- normalized bid/ask level representation with exact decimal semantics;
- `connection_health` and `orderbook_integrity` as distinct fields;
- source × market × metric idempotency identity, including epoch and sequence;
- bounded diagnostic raw-payload reference only if retention/redaction policy is approved.

### 7.3 Unit 08 derivatives candidates
- funding raw rate, convention, settled/predicted classification, funding interval and next funding timestamp;
- OI raw value/unit, contract multiplier/denomination, normalized value and price reference lineage;
- long/short population and sampling window;
- liquidation provider event ID or documented deterministic dedupe key, side and raw amount unit;
- reported-vs-computed leverage status, input references and formula version.

### 7.4 Constraints and indexes to evaluate
- uniqueness for order-book observation identity `(market_id, source_id, connection_epoch, seq)` where sequence semantics permit it;
- unique provider liquidation event identity scoped by source/market where provider guarantees it;
- indexes for market/source/time, metric/time and state/time read patterns;
- foreign keys to existing source/market registries where compatible with current schema;
- explicit handling of nullable provider timestamps/event IDs without fake substitutes.

### 7.5 Migration acceptance requirements
- Verify latest migration at implementation SHA; do not assume 006 remains latest.
- Fresh database migration and upgrade from the exact pre-007 schema.
- Preserve all pre-existing rows and verify legacy classification without fabricated metadata.
- Idempotency/deduplication, transaction rollback and forward-fix tests.
- No migration is written until the owner approves the physical schema plan and the PR includes a reviewed migration diff.

## 8. Acceptance test matrix derived from decisions

| Decision family | Deterministic tests | Integration / negative evidence | Live evidence required for claims |
|---|---|---|---|
| U07-OD-01, U08-OD-01, B01-OD-02 | Fresh/stale boundaries, future/naive timestamps, injected clock, exact `as_of` behavior | Persistence/API read preserves source/receive/evaluation timestamps | Per venue × metric freshness observation and approved threshold |
| U07-OD-02..05 | Depth bands, units, spread/imbalance/slippage arithmetic, decimals, duplicates, locked/crossed, NaN/Inf | Real schema/API serialization and invalid payload rejection | Venue profile and source behavior only where claiming provider capability |
| U07-OD-06, U08-OD-06 | Retention cutoff, redaction, dedupe collisions, reconnect replay | Bounded storage and transaction behavior | No LIVE claim; operational storage measurements support selected caps |
| U07-OD-07, U08-OD-08, B01-OD-06 | Migration fresh/upgrade/preservation/rollback-forward-fix; legacy state | Query/index/constraint integration and Unit 02 regression | None for schema correctness; exact tested SHA required |
| U07-OD-08, U08-OD-09, B01-OD-04 | Evidence expiry, profile version change, evidence-to-SHA binding | Capability registry state transitions | Independent venue × feature observation window; point-in-time probe is insufficient for continuity |
| U08-OD-02..05 | Linear/inverse conversion, settlement currency, funding convention, population mismatch, comparability key | Provider metadata normalization and contract identity persistence | Provider endpoint evidence for each claimed capability |
| U08-OD-07 | Reported/computed separation, denominator validation, stale/mixed inputs, formula version | Integration with exact contract metadata; negative tests for unsupported liquidation inputs | No liquidation estimate claim until venue-specific rules are validated |
| B01-OD-01, B01-OD-03 | Retry budget, backoff, 429/403/451 classification, Retry-After, queue overflow | Resync race/gap/overflow, bounded worker/resource use | Real provider limits and observed behavior; never bypass restrictions |
| B01-OD-05 | Route absence/internal boundary tests; read-only contract tests | Auth/rate-limit/security tests before any later public API | Public API requires separate approval and security acceptance |
| B01-OD-07..08 | Per-source isolation, registry schema, incompatible comparability rejection | Read-model/AI serialization and no-write tests | None unless underlying source/capability claim is live |

All test reports must identify exact repository SHA, commands, counts (pass/fail/skip), environment and artifacts. A skipped test is not a pass. Any optional-live probe is separately labelled and cannot replace deterministic/integration coverage.

## 9. Alternatives rejected or deferred

- **One global freshness or retry number:** rejected because venues, metrics and transports have different semantics and rate constraints.
- **Unbounded retries or automatic continuation after a dropped diff:** rejected because it can publish an invalid book and create uncontrolled provider load.
- **Treating method presence or HTTP 200 as `SUPPORTED`:** rejected; capability is venue × feature × market type and requires independent evidence.
- **Treating provider-reported values as Radar-calculated values:** rejected; provenance and formula lineage differ.
- **Combining unlike contracts/populations/units:** rejected; values without matching comparability keys are `NOT_COMPARABLE`.
- **Public unauthenticated API in B01:** deferred; it expands attack surface before auth/rate-limit/security design.
- **One migration per unit:** not preferred because B01 shares core contracts; reconsider only if implementation review establishes an independent release boundary or a technical dependency.
- **Backfilling legacy provenance:** rejected because missing historical evidence cannot be reconstructed safely.

## 10. Rollback and recovery policy

- Database evolution is forward-only. Do not edit or delete migration 001–006, and do not ship destructive down migrations as the recovery strategy.
- If migration 007 causes a defect, stop affected writes/read eligibility, preserve evidence, and issue a reviewed additive forward-fix migration. Restore from a verified backup only under an owner-approved operational recovery plan.
- If an adapter/profile fails, downgrade only the affected venue × market × capability to `UNTESTED`, `STALE`, `DISABLED` or `ADAPTER_REQUIRED` as appropriate; do not globally disable unrelated sources.
- If a sequence gap, overflow or checksum mismatch occurs, invalidate the candidate book and resynchronize from a new snapshot. Do not patch missing sequence data.
- If rate-limited or access-restricted, honor provider instructions and disable/back off the affected request path. Never evade access or geographic controls.
- If an API contract is defective, preserve the internal read contract and withdraw only the affected exposure; no public route is authorized by this ADR.

## 11. Approval record

The owner must explicitly approve or amend every decision ID. Approval should record:
- decision ID;
- selected option or exact approved value;
- rationale/source evidence (including provider documentation URL and access date where relevant);
- approver and approval date;
- whether the decision is `BUILD`, `LIVE` or `BOTH`;
- any deferred conditions and the fail-closed behavior that remains.

**Current approval state (reconciled with §13):** the explicit staged BUILD-first direction and the design selections enumerated in §13.5 are approved for implementation planning only. Every unselected decision ID in `U07-OD-01..08`, `U08-OD-01..09` and `B01-OD-01..08` remains `PROPOSED / OWNER_DECISION_REQUIRED`; in particular, no production numeric freshness, depth, slippage, rounding, retention, continuity, resync, clock-skew, request/concurrency budget or capability-revalidation value is approved by this ADR. The blanket wording in this section must be read subject to the limited approvals expressly listed in §13.4–§13.5.

Deterministic BUILD work may proceed only within the staged boundary expressly approved in §13.4–§13.5; unselected BUILD decisions remain blocked and must be approved before implementing the affected behavior. Any unresolved LIVE decision must remain isolated behind a fail-closed gate. No production `LIVE`/continuity claim may be made until all relevant `LIVE` decisions and evidence requirements are satisfied.

## 12. Change control

This ADR is additive. Do not rewrite the merged Unit 07/08 specifications as part of this proposal; they remain the historical specification record from PR #22. Once approved, record the accepted decision IDs and link this ADR from implementation PRs. Any later change to an approved decision requires a superseding ADR or explicit versioned amendment with impact analysis.


## 13. Owner-approved implementation clarifications — 2026-12-27

This section records the owner's direction to accelerate B01 through a staged BUILD-first path. It clarifies the proposed design without approving any unselected numeric operating threshold or making any LIVE/SUPPORTED claim. If wording elsewhere in this proposal conflicts with this section on the specific matters below, this section controls.

### 13.1 Legacy primary keys: new observation tables only

The existing crypto tables and their primary keys remain immutable and are retained for compatibility/history. In particular, the existing primary keys on `orderbook_snapshots`, `funding_rates`, `open_interest` and `long_short` are not altered or rebuilt.

New provenance-complete observations MUST be stored in new, purpose-built observation tables (and normalized child/level tables where required), with identities that support source and connection-epoch isolation. Existing rows remain `LEGACY_UNVERIFIED`; no fabricated `source_id`, `connection_epoch`, sequence, source timestamp or origin is backfilled. This resolves the one-row-per-market/timestamp limitation without rewriting historical schema.

For Unit 08, new funding, OI and long/short observation tables are used wherever source/epoch/multiple-observation identity is required. Liquidation event identity is stored in a new event/identity structure; the legacy local `id` is not accepted as provider deduplication evidence.

### 13.2 Exact decimal persistence

For new observations, canonical price, quantity, rate, notional and contract values MUST preserve exact decimal semantics. SQLite persistence uses either normalized decimal `TEXT` or a rigorously defined scaled-integer representation, selected consistently per metric with explicit scale/unit metadata. Binary floating-point `REAL` columns remain legacy compatibility fields and MUST NOT be the canonical precision store for new financial values. Parsing, comparison and arithmetic use exact decimal semantics; rounding is explicit and formula-versioned.

### 13.3 Liquidation event identity

Use the provider's stable event ID when the provider documents its uniqueness semantics. Where unavailable, use a deterministic composite identity scoped by source and market and built only from fields actually supplied by the provider (event timestamp, side, raw amount/unit, price and any provider sequence/trade reference available). Persist the dedupe method/version and collision limitations. Do not invent provider IDs or claim perfect deduplication from a heuristic. Reconnect replay tests are mandatory.

### 13.4 Build-first approval boundary

The owner approves the staged delivery policy:
1. BUILD and deterministic-test the shared contracts, new additive schema, normalization, exact-decimal handling, metric registry, state machines, read-only internal service boundary and failure-isolation behavior.
2. Keep any feature whose required numeric policy or venue evidence is unresolved disabled/unavailable for production eligibility. Tests may use explicitly named deterministic test policies/fixtures; those values MUST NOT leak into production configuration or be represented as owner-approved operating thresholds.
3. LIVE eligibility, `SUPPORTED`, freshness claims, continuous-stream claims, automatic polling/retry budgets and provider capability claims remain gated by their respective LIVE decisions and evidence. A build-complete feature is not thereby live-enabled.

This staged policy supersedes any interpretation that all LIVE decisions must be numerically settled before deterministic BUILD work can begin. It does NOT waive approval of BUILD architecture/schema decisions before implementation, and does NOT authorize arbitrary production defaults.

### 13.5 Approved design selections and still-open values

The following design directions are approved for implementation planning:
- U07-OD-07 / U08-OD-08: new observation/event tables for provenance-complete records; preserve all legacy tables and primary keys.
- U07-OD-05: exact decimal semantics; canonical persistence is decimal TEXT or explicitly scaled integer, never REAL as the authoritative new-value store.
- U08-OD-06: provider event ID where documented; otherwise deterministic, source/market-scoped composite identity with collision limitations recorded.
- U08-OD-03: preserve raw funding rate and documented interval/convention; no annualization unless its formula and interval semantics are explicitly defined.
- U08-OD-04: preserve raw OI value/unit and provider-reported notional separately; no inferred conversion without valid same-contract/same-venue price lineage.
- B01-OD-05: internal read-only service contract first; no new public route in B01.
- B01-OD-06: one forward-only shared migration numbered 007 only if it is still the next free migration at the implementation SHA; otherwise stop and use the next available number after owner-visible review.
- B01-OD-07 / B01-OD-08: per-source × market × metric failure isolation and a shared canonical metric/comparability registry.

The following remain `OWNER_DECISION_REQUIRED` and MUST NOT receive invented production values: freshness windows; depth bands; slippage target sizes; rounding/scales where not derivable from venue tick/lot rules; retention/byte limits/compaction; continuity observation windows; resync retry/time budgets; clock-skew/future-time tolerances; request/concurrency budgets; and capability-evidence revalidation cadence. Their associated production metrics/paths remain disabled or unavailable until approved. Funding annualization, OI conversion, population comparisons and leverage/liquidation calculations remain unavailable unless their semantic inputs are established.

### 13.6 Profiles, evidence, migrations and regression

- Declarative `exchange_profile_version` manifests are version-controlled in the repository and reviewed like code. Runtime `capability_evidence` records bind venue × capability × market type × profile version × tested SHA × date and current state. Profile changes invalidate dependent evidence.
- Before writing migration SQL, inspect the actual migration directory and schema at the exact implementation base SHA. Migration 007 is conditional, not assumed.
- Update `test_unit_02.py` migration expectations to include the new migration only after it exists, while retaining the full prior migration-integrity, immutability, ordering and schema checks. Do not weaken or delete existing assertions; add explicit coverage for legacy primary-key preservation and new observation-table identities.
- Funding and OI adapters remain unavailable/disabled unless the provider endpoint, units, contract mapping and semantic contract are independently validated. No placeholder values or assumed funding interval.
- No new dependency, paid API, paid hosting, credential, or public API route is authorized by this amendment.

### 13.7 Implementation acceptance split

B01 implementation may be split into reviewable PRs while retaining separate Unit 07 and Unit 08 acceptance records. A shared migration/contract PR may precede adapter/engine PRs. Each PR must pass A0a and the relevant deterministic regression on its exact head. Unit 07 and Unit 08 remain NO-GO until their own acceptance matrices, evidence reports, limitations and exact tested SHAs are complete. A0a success on the current documentation-only head validates governance checks only; it is not implementation or unit-acceptance evidence.


## 14. Limited-scope delivery direction — 2026-12-29

This section records the owner's instruction to choose and execute the safest appropriate route after the independent review. It selects the staged limited-scope path; it does **not** grant blanket approval to unresolved metrics, production thresholds or LIVE capability.

### 14.1 Selected route

Proceed with limited-scope acceptance preparation, not full ten-venue/LIVE coverage.

- **Unit 07 candidate:** Binance, Bybit and OKX SPOT order-book fixture profiles only. The other seven venues remain `PROFILE_REQUIRED`.
- **Unit 08 candidate:** Binance USD-M only, with the exact metric limitations recorded in `docs/units/08-derivatives.md`. The other nine derivatives venues remain `ADAPTER_REQUIRED`.
- Both units remain NO-GO until separate acceptance records, test traceability, evidence links, limitations and explicit acceptance are complete. Selecting a candidate scope is not itself acceptance.

### 14.2 Conservative disposition of unresolved BUILD decisions

| Decision | Current disposition for the limited candidate | Production consequence |
|---|---|---|
| U07-OD-02 depth bands | Not selected; no default bands or basis invented | Depth-at-band output unavailable until approved |
| U07-OD-03 slippage targets | Not selected; legacy `1k/10k` names are not reinterpreted | Slippage estimates unavailable for unapproved targets |
| U07-OD-04 locked/crossed books | Retain the ADR safe default: reject locked and crossed books; no venue exception | No spread/depth metric from locked/crossed book |
| U08-OD-02 contract multiplier/unit source | Use only provider metadata with source/version/timestamp where actually validated; preserve raw value/unit otherwise | No conversion/aggregation when multiplier or denomination is unknown |
| U08-OD-05 long/short population | Keep global all-account population as its own metric identity | No mixing with top-trader, positions or other populations |
| U08-OD-07 leverage | Computed leverage and liquidation-price/risk calculations disabled in B01 | Values unavailable; no formula/denominator/maintenance tier invented |

These dispositions are conservative scope exclusions or the already documented safe default; they do not approve any numeric production value. Any future expansion requires a versioned ADR amendment with evidence.

### 14.3 Unresolved LIVE decisions — still fail-closed

The following remain `OWNER_DECISION_REQUIRED`: freshness windows, depth/slippage numeric policies, retention and compaction, continuity observation windows, resync retry/time budgets, clock skew/future timestamp tolerance, request/concurrency budgets and capability evidence revalidation cadence. No scheduler, automatic retry/resync policy, production freshness or continuous operation is enabled by this scope selection.

### 14.4 Evidence and approval boundary

- Fixture tests prove deterministic adapter behavior for recorded payloads; they do not prove provider capability in production.
- `FIXTURE_VERIFIED` is not `SUPPORTED`; `READY_FOR_TEST` is not `SUPPORTED`; point-in-time connectivity is not continuity.
- Optional-live skips remain UNVERIFIED, not PASS.
- The 27 skipped optional-live tests are excluded from passing counts.
- Unit 07 and Unit 08 require separate acceptance records tied to exact final tested SHAs and exact command/environment/count/artifact evidence.
- No public API, Radar AI tool, paid service, new dependency or production threshold is authorized by this section.


## 14.5 Traceability review execution — 2026-12-30

The owner-directed limited-scope route in §14.1 has been advanced to a requirement-to-test traceability review. The two separate acceptance dockets now list exact test names and distinguish verified internal/fixture behavior from partial, excluded and unproven requirements.

This review does not approve any previously unresolved production numeric policy, does not convert a conservative exclusion into a general BUILD decision, and does not constitute final acceptance. Per-unit test counts, independent reviewer sign-off and explicit final owner acceptance remain outstanding. Units 07 and 08 remain NO-GO until those items are resolved and their records are approved.


## 15. Limited-scope owner decision and acceptance boundaries — 2026-12-30

The repository owner explicitly directed execution of the limited-scope route for Units 07 and 08 on 2026-12-30. This is an owner approval of the bounded candidate scopes recorded in the two acceptance dockets only. It is not a production approval or a waiver of independent review.

- **Unit 07:** Binance, Bybit and OKX SPOT order-book fixture profiles only. The other seven venues remain `PROFILE_REQUIRED`.
- **Unit 08:** Binance USD-M only, preserving raw/settled/sampled metric semantics. The other nine derivatives venues remain `ADAPTER_REQUIRED`.
- **U07-OD-02 / U07-OD-03:** depth-band and slippage target outputs remain disabled unless explicit owner-supplied inputs/policies exist; no fixture-derived defaults.
- **U07-OD-04:** locked/crossed books remain fail-closed; no venue exception.
- **U08-OD-02:** no inferred multiplier, denomination or OI conversion; raw provider units remain preserved.
- **U08-OD-05:** global all-account long/short population remains distinct; no cross-population aggregation.
- **U08-OD-07:** computed leverage, liquidation price and liquidation-risk estimates remain disabled.
- Production freshness, continuity, scheduler/retry/resync, clock-skew, retention, request/concurrency and capability-revalidation policies remain unresolved and excluded.
- No `LIVE`, `SUPPORTED`, `CONTINUOUS`, public API or Radar AI integration is authorized.
- The B01 Acceptance Evidence workflow supplies separate report artifacts; shared B01 tests overlap between unit selections and must not be represented as disjoint counts.
- Independent reviewer sign-off is still required. Owner approval does not substitute for independent acceptance, and final unit status must remain NO-GO until that sign-off is recorded against the exact tested head.


- Preliminary selected-suite evidence: Unit 07 167 passed and Unit 08 157 passed on head `915b90e9c9c9500d98fdcb9b80d282ee5267fc6b` (run `52621233498`; artifacts `18187026973` and `18186763994`). Shared B01 modules overlap; do not sum these as independent tests. A final exact-head rerun and separate reviewer sign-off remain outstanding.


### 15.1 Evidence run docket — 2026-12-30

- Selected Unit 07 suite: 167 passed; Unit 08 suite: 157 passed; run `52622000380`, source head `0d691b3880952bedd813342e754ca3148ca66bb2`; report artifacts `18186498275` and `18185499463`.
- A0a `52622000569`, A0b `52622000455`, A0c `52622000431`, Unit 04 `52622000516`: all SUCCESS on that same source head. A0a/A0b/A0c each reported 690 passed / 27 skipped / 1 warning. Live optional skips remain unverified; Unit 04 connectivity is point-in-time only.
- Shared B01 test files overlap between the selected unit commands; these counts are not exclusive or additive.
- Independent review remains pending. No final acceptance or production capability is implied.


## 15.2 Final limited-scope acceptance — 2026-12-30

Units 07 and 08 are accepted within the bounded scopes recorded in `docs/units/07-ACCEPTANCE-RECORD.md` and `docs/units/08-ACCEPTANCE-RECORD.md`, based on exact-head evidence run `52622767535` (head `0571f6e0d34d9f5fecf9dbfd908129a115ee6e8a`) and the independent read-only review attestation supplied by the project owner. All unresolved decisions remain excluded and fail-closed; no LIVE/SUPPORTED/CONTINUOUS, public API, AI tool, production freshness/resync or production threshold is approved. Unit 07 is limited to Binance/Bybit/OKX SPOT fixture profiles; Unit 08 is limited to Binance USD-M raw/partial metric semantics with leverage disabled. Final documentation commit requires exact-head CI before merge.
