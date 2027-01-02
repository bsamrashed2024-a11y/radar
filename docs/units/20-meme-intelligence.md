# Unit 20 — Meme and New-Listing Intelligence

**Batch:** B05 (paired with Unit 09)  
**Specification:** DRAFT BASELINE — SOURCE, IDENTITY AND RISK GATED  
**Implementation:** PARTIAL LISTING EVIDENCE CONTRACT — PR #127 — NOT ACCEPTED  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## Purpose and boundary
Provide a research-only evidence layer for meme tokens, newly listed instruments and rapidly changing low-history assets. It identifies observable characteristics and risks; it does not infer intent, guarantee returns or issue trade instructions.

## Dependencies and identity
Requires accepted instrument identity, venue capability and market-data contracts. On-chain observations require accepted Unit 09 adapters and provenance; social/news/event context requires accepted Units 15–17; scoring and scanner consumption require Unit 19 and Unit 18 acceptance respectively. Symbols and names are not identities: preserve chain/network, contract address, venue instrument ID, quote asset, market type, migration/renaming history and source timestamps. Unverified identity is ineligible for downstream scoring.

## Evidence domains
Track only evidence with source, timestamp, coverage and state: listing/creation time; verified contract/network; supply definitions; holder concentration and unlock schedules; liquidity, spread, depth and turnover; volatility, gaps and abnormal verified volume; attributable contract/security observations; ownership/deployer/treasury allocations only where independently sourced; social/news attention, bot/spam uncertainty and source diversity; and material listings, delistings, unlocks, burns, emissions and governance events.

## Risk and manipulation controls
Treat wash volume, spoofing, honeypot, rug-pull, insider activity, coordinated promotion and wallet intent as hypotheses unless directly evidenced. Separate observed facts from heuristics and allegations. Never equate transfer with buy/sell, holder count with unique beneficial owners, liquidity-pool presence with executable depth, or social volume with genuine demand. Unknown is UNKNOWN, never safe/zero. Critical unverified risks remain visible and may block eligibility.

## Low-history handling
Do not extrapolate missing history or compare short-lived assets as if sample sizes were equivalent. Expose observation window, missing intervals, source coverage and limitations. Apply no universal listing-age, liquidity, concentration or social thresholds until owner-approved and empirically tested. Insufficient history returns INSUFFICIENT_EVIDENCE.

## Outputs and downstream contracts
Read-only output includes canonical identity, category, source/evidence IDs, event/received/evaluation times, observation windows, data state, coverage, risk flags, unresolved attribution, rule version and limitations. Unit 19 may consume only accepted evidence and must collapse correlated sources. Unit 18 must expose eligibility/exclusion reasons and may not silently remove candidates. No ranking, numeric score, probability, buy/sell call or execution is enabled by this specification.

## Required tests
Identity collision and contract migration; chain/venue mismatch; stale/future/partial observations; newly listed low-history asset; delisted/renamed asset; duplicate social syndication; bot/spam uncertainty; concentration denominator errors; transfer-not-buy/sell; unsupported wallet labels; unverified contract claims; source outage; missing/unknown values; deterministic point-in-time replay; downstream exclusion and provenance; exact-head regression.

## Definition of Ready and acceptance
Implementation requires accepted source/identity contracts and explicit adapter capability. Unit 20 remains NOT STARTED / NOT ACCEPTED until evidence coverage, risk semantics, identity resolution, deterministic tests, downstream contract tests, security review and owner acceptance are complete. No paid provider, private account access or live-coverage claim is authorized.


## Integrated runtime increment — 2027-01-01

Added `backend/radar/meme/listings.py` and `backend/tests/test_unit_20_listings.py`.

- Immutable listing observations with exchange/market/asset identities, canonical symbols, source reference, payload hash and full lifecycle timestamps.
- Point-in-time listing view requires source, first-seen, ingestion and evaluation times not later than `as_of`.
- Exact observation replay is deduplicated; same observation ID with a different payload fails closed.
- Conflicting lifecycle states for the same exchange/market/base/quote identity are surfaced as conflicts rather than silently selecting one.
- Chain-qualified asset IDs remain distinct even when symbols match.
- No provider adapters, token legitimacy/risk score, holder analysis, contract safety, liquidity/volume, buy/sell intent or ranking are inferred.

This is a listing-evidence foundation, not completed meme intelligence. Remaining: exchange announcement/listing adapters, token identity resolution, contract/holder/liquidity risk evidence, social/news provenance, low-history insufficiency, cross-source corroboration, downstream scanner/score integration, security review and owner acceptance.
