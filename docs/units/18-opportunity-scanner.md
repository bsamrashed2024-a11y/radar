# Unit 18 — Full-Universe Opportunity Scanner

**Batch:** B06 (paired with Units 14 and 19)  
**Specification:** DRAFT BASELINE — SCORING AND SOURCE DEPENDENCY GATED  
**Implementation:** NOT STARTED  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## Purpose
Discover and surface explainable candidates across the full discoverable instrument universe, including new listings and meme tokens. No fixed top-N list or BTC/ETH/SOL-only restriction. An opportunity is a research candidate, not a buy/sell instruction or probability forecast.

## Dependencies
Requires accepted data/source contracts from Units 03–17 as consumed, and Unit 19 scoring/evidence-family rules. Unit 20 meme intelligence may be consumed only after its separate risk and contract checks are accepted. No scanner ranking is enabled while required inputs or scoring contracts are unverified.

## Universe coverage
Discover instruments through paginated, provenance-backed registries and accepted capability matrices. Preserve spot/derivatives/chain distinctions, symbol collisions, wrapped assets, contract migrations, delistings and network identity. Include new listings with explicit limited-history state. Report snapshot time, discovered/eligible/excluded counts, source coverage, duplicates and unverified instruments. Pagination limits must be visible; no fixed top-N cutoff may silently define the universe.

## Eligibility
Versioned gates may include instrument identity, source provenance, market type, data trust/freshness/completeness, method-specific history, verified liquidity/depth/spread, wash-trading risk, venue status, listing/delisting events and token/contract risk. Missing values are UNKNOWN/UNVERIFIED, not zero. Unsupported calculations fail closed. Universal numeric liquidity or listing-age thresholds remain OWNER_DECISION_REQUIRED until approved and tested.

## Candidate categories
Potential descriptive categories include trend continuation, breakout/retest, range candidate, volatility expansion, relative strength, unusual verified volume, liquidity change, derivatives positioning, new listing, on-chain flow and event-context candidate. Each category needs a versioned eligibility contract and evidence. A transfer is not automatically accumulation; a sweep is not proof of manipulation; a news tag is not a causal prediction.

## Scoring interface
Unit 18 consumes Unit 19 outputs; it must not create a hidden competing score. Until Unit 19 is accepted, show explainable candidate groups without fabricated ranking weights or probabilities. When enabled, expose score version, evidence-family contributions, trust/freshness, conflicts, penalties, exclusions and missing inputs. Correlated indicators from the same candle series cannot count as independent confirmation.

## Output and scheduling
Every candidate includes stable instrument/market identity, universe snapshot, category/rule version, timeframe/closed-candle boundary, evidence IDs, source/received/evaluation times, eligibility gates, exclusion reasons, risk flags, coverage and limitations. Score state is NOT_ENABLED until Unit 19 acceptance. Outputs are read-only.

Batch/periodic/continuous modes must be explicit and evidenced. Record actual run times, source update times, processing latency, missed cycles and coverage. Expired evidence is marked stale or withdrawn; never display fabricated last-updated claims.

## Required tests
Pagination/coverage accounting; no top-N truncation; new listing with insufficient history; symbol collisions and migrations; spot/derivatives separation; missing/stale/partial data; unverified liquidity; correlated evidence; score disabled before Unit 19 acceptance; critical risk visibility; event-time ordering; deterministic membership; stale-candidate withdrawal; no fabricated probability; exact-head integration/regression.

## Definition of Ready and acceptance
Implementation is blocked until Unit 19 and relevant upstream data/source contracts are accepted. Unit 18 remains PENDING until universe coverage is auditable, eligibility is versioned, gaps are disclosed, candidate categories are deterministic, unsupported ranking is absent, and exact-head regression plus owner acceptance are recorded.


## Current-main readiness clarification — 2026-12-31

This section is additive to the baseline above. It makes the dependency gate operational and prevents a partial upstream implementation from being mistaken for a ready input.

### Dependency contract and fail-closed states

The scanner must resolve each dependency at runtime through a versioned capability/acceptance manifest. A unit being merged, having passing CI, or being accepted for limited scope does not imply that every capability it could eventually provide is available.

For every required input, preserve one of:
- `ACCEPTED`: exact capability is inside the accepted scope and its evidence contract is available.
- `PARTIAL`: a documented subset is available; the scanner may use only that subset and must disclose the omitted coverage.
- `ADAPTER_REQUIRED`: no supported adapter exists for the requested source/market/capability.
- `UNVERIFIED`: evidence exists but has not passed its acceptance gate.
- `STALE`, `MISSING`, `CONFLICTED`, or `ERROR`: the candidate cannot pass the affected eligibility gate.

Never coerce these states to zero, false, neutral, or a positive candidate signal. If a required field is unknown, the relevant gate is `BLOCKED_UNKNOWN`, not eligible.

### Candidate lifecycle

Use a deterministic lifecycle with immutable identity and versioned transitions:
1. `DISCOVERED` — instrument identity observed in a source registry.
2. `IDENTITY_PENDING` — collisions, chain/contract mapping or wrapped-asset relation unresolved.
3. `ELIGIBILITY_PENDING` — required evidence or capability not yet resolved.
4. `ELIGIBLE_UNRANKED` — all Unit 18 eligibility gates pass; Unit 19 ranking is unavailable or disabled.
5. `RANKED` — permitted only after Unit 19 acceptance and explicit score-contract availability.
6. `EXCLUDED` — a deterministic exclusion rule applies; include rule/version and reason.
7. `WITHDRAWN` — previously surfaced candidate is stale, delisted, invalidated or no longer supported.

Every transition records previous/new state, rule version, evaluation timestamp, evidence IDs and reason. No silent state overwrite.

### Coverage and pagination invariants

- Traverse every page exposed by the accepted registry adapter until its explicit completion cursor; persist page/cursor lineage.
- If a provider imposes a hard result cap or pagination cannot be completed, report `coverage=PARTIAL`, the cap, last successful cursor and omitted/unknown population. Never imply full-universe coverage.
- Universe accounting must reconcile: discovered = eligible + excluded + pending/unknown, with duplicates and unresolved identities separately disclosed and not double-counted.
- Keep each venue/chain/market population separate until identity resolution establishes equivalence. Never merge spot, perpetual, dated futures, wrapped tokens or chain contracts by ticker text alone.
- New listings are discoverable even with insufficient history; their state remains history-limited and cannot pass history-dependent rules.

### Eligibility and risk invariants

- Eligibility rules are versioned, deterministic and explainable. Each rule declares inputs, freshness bounds, market scope, minimum history, missing-data behavior and invalidation.
- Do not set universal liquidity, spread, depth, turnover, listing-age or risk thresholds without an owner-approved policy record. Until approved, threshold-dependent eligibility is `OWNER_DECISION_REQUIRED`.
- Wash-trading, spoofing, contract-risk, venue-status and source-trust evidence must retain provenance and confidence/status; no single heuristic can certify safety.
- Critical risk flags are surfaced independently of candidate category or score. An unknown critical risk blocks eligibility or leaves the candidate explicitly unverified.
- Correlated evidence is grouped by evidence family; Unit 18 does not count repeated indicators, venues or derived observations as independent confirmations.

### Scheduling and output contract

Each scan run records immutable `scan_id`, scanner/rule versions, universe snapshot ID, mode (`BATCH`, `PERIODIC`, `CONTINUOUS`), scheduled/start/end timestamps, source timestamps, received timestamps, latency, page/cursor counts, failures, coverage and reconciliation totals. A configured schedule is not evidence that a run occurred; a successful batch is not continuous availability.

Each candidate record includes stable instrument and market identity, lifecycle state, category/rule version, timeframe and CLOSED-candle boundary, evidence lineage, source/received/evaluation timestamps, eligibility decisions, exclusions, risk flags, missing/partial inputs, universe snapshot and expiry/invalidation reason.

Unit 18 is read-only. It does not place orders, generate buy/sell instructions, invent expected returns, or produce probabilities. Unit 19 is the sole scoring interface; until accepted, scanner output is unranked.

### Required negative tests added to the acceptance plan

- Provider page cap, repeated cursor, cursor loop, empty page with continuation and interrupted pagination.
- Universe accounting mismatch, duplicate instrument across venues, symbol collision, chain/contract mismatch and contract migration.
- New listing with insufficient history; delisted or suspended instrument; spot/perpetual identity confusion.
- Missing, stale, future-dated, conflicting, unverified and partial evidence; clock skew and source timestamp inversion.
- Unknown liquidity/spread/depth, unapproved thresholds and unverified wash-trading/contract risk.
- Unit 19 absent, pending, rejected or unaccepted: prove ranking and score fields are unavailable.
- Unit 14 calibration absent: prove no probability/confidence forecast is exposed.
- Correlated evidence duplication; prove one evidence family cannot inflate independent support.
- Candidate invalidation/withdrawal and expiry; prove stale candidates are not retained as current.
- Repeated scan determinism, replay/idempotency and audit-lineage preservation.
- No hidden top-N truncation; explicit pagination limits and coverage disclosure.

### Implementation gate — current repository assessment

The implementation gate remains CLOSED. Current-main upstream foundations are accepted only within limited scopes; Units 09, 11 and 12 remain pending, Unit 14 is not started, Unit 15 remains partial, Units 16 and 17 have limited-scope acceptance, and Unit 19 is not accepted. Consequently the full set of inputs and the mandatory scoring contract are not available. This document may be refined, but runtime scanner code, ranking, or claims of candidate eligibility must not be introduced until the dependency docket is satisfied and recorded.


## Unit 09 on-chain enrichment dependency — 2026-12-31

Unit 09 is a separate, draft specification PR (#120), not an accepted runtime dependency. The scanner may expose public on-chain context only when a future Unit 09 adapter provides verified chain/network identity, block and transaction provenance, confirmation/finality, as-of timestamps, coverage, source/adapter version and reorg state. Wallet labels must carry provenance and historical revision; unlabelled transfers cannot be classified as exchange flows. Large transfers must not be interpreted as buying, selling, accumulation or distribution by default.

Until Unit 09 is implemented and accepted, on-chain enrichment is `ADAPTER_REQUIRED` / unavailable. It must not silently affect eligibility, ranking or candidate exclusion. The full-universe scanner may still report the candidate with explicit missing-evidence state where other mandatory eligibility gates permit; no zero-fill or fabricated neutral score is allowed. Unit 18 remains blocked by its wider dependency docket and Unit 19 scoring contract.


## Integrated runtime increment — 2027-01-01

PR #127 adds `backend/radar/scanner/opportunities.py` and `backend/tests/test_unit_18_scanner.py`.

- Bounded deterministic batch (maximum 500 targets by default).
- Consumes Unit 11 owner-school results and Unit 12 strategy conditions; does not poll exchanges or infer missing conditions.
- Preserves each strategy state, sorts output deterministically, rejects duplicate market/strategy targets and school-market mismatch.
- Scan identity includes as-of, school status/version/evidence/source lineage and condition states/lineage/timestamps/freshness.
- Does not rank by unsupported confidence, calculate probabilities, or issue orders.
- Because Unit 12 risk-policy verification is not integrated, scanner reports zero eligible setups and preserves `BLOCKED_POLICY_REQUIRED` rather than promoting them.

This is a read-only orchestration slice, not a live market scanner or completed Unit 18. Remaining: source adapters/market universe integration, freshness scheduling, cross-exchange normalization, persisted scan history, scanner UI/alerts, rate limiting, operational observability, independent review and owner acceptance.
