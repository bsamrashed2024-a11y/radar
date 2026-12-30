# Unit 16 — Macroeconomics Acceptance Record

**Status: SPECIFICATION DRAFT — NOT APPROVED / NOT IMPLEMENTED / NOT ACCEPTED**  
**Package:** B03  
**Specification PR:** #102

## Scope
Versioned registry of official/public macroeconomic series and scheduled releases, including policy rates, inflation, employment, growth, liquidity, yields and approved energy/macro observations. Each series retains unit, scale, frequency, geography, seasonal adjustment, observation period, publication time and revision/vintage metadata.

## Required implementation evidence
- Official-source registry, attribution/access terms, free-first access method and adapter state.
- Typed series definitions with explicit unit/frequency/geography/seasonal-adjustment semantics.
- Separate observation period, scheduled release time, actual publication time and received/ingested/evaluated times.
- Vintage-aware point-in-time query proving what was knowable at historical as-of time.
- Append-only revisions; no replacing first-release values with later revised values.
- No silent interpolation or forward-fill; all transformations versioned and traceable.
- Deterministic unit, negative, integration and full-regression tests on exact SHA.

## Exclusions
No invented macro values, unknown-unit conversions, assumed release timestamps, look-ahead use of revised vintages, paid provider without approval or causal claim that a macro observation moved crypto prices.

## Dependencies and gates
B03 shared provenance/time contract and source registry must be approved. Each source's vintage/revision behavior must be verified independently. Candidate providers do not imply an integrated adapter.

## Acceptance decision
No implementation or independent review evidence is attached to this draft. Acceptance requires exact-head reports/artifacts, vintage leakage tests, source terms review, unresolved-issue disposition and explicit owner decision.
