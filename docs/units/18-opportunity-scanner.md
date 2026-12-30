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
