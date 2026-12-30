# Unit 16 — Macroeconomics Acceptance Record

**Status: NOT STARTED — NOT ACCEPTED**  
**Specification status:** DRAFT — OWNER / TECHNICAL REVIEW REQUIRED  
**Batch:** B03

## Scope boundary

Normalize public/official macroeconomic series, release calendars, observation periods, units, seasonal adjustment and historical vintages. Candidate institutions/providers in the specification are not enabled integrations. A scheduled release is not an observed value; a revised vintage must not overwrite what was known historically.

## Required implementation evidence

- Versioned series registry with provider-native ID, institution, definition, geography, units, scale, currency, frequency and seasonal-adjustment semantics.
- Separate observation period, scheduled time, actual publication/release time, received time, ingestion time and evaluation time.
- Immutable first-release and revised-vintage history with deterministic as-of queries.
- Dimensional/unit/frequency validation and versioned transformations with complete lineage.
- No silent interpolation, forward-fill, assumed publication time or incomparable-series aggregation.
- Unit 16 test matrix M-01 through M-14 and shared matrix SH-01 through SH-18.
- Cross-unit tests proving a future/revised value cannot leak into earlier Unit 17 or backtest snapshots.
- Full regression, security/access review, exact-head reports and source metadata evidence.

## Current evidence

- Draft contract: `16-macroeconomics.md`.
- Shared contract: `B03-SHARED-EVIDENCE-CONTRACT.md`.
- Planned tests: `B03-TEST-MATRIX.md`.
- No runtime implementation, connected macro provider or historical-vintage query is claimed.

## Open gates

1. Owner/technical approval of B03 specifications.
2. Source-by-source free-access, license, API terms, attribution and rate-limit review.
3. Verified vintage/revision semantics for each enabled series; providers without vintage evidence must be labelled limited/unverified.
4. Deterministic implementation and negative/integration tests pass on exact SHA.
5. No paid service, invented units, assumed release times or causal market-impact claim.
6. Explicit owner acceptance after independent review and evidence reconciliation.

## Owner decisions

Initial macro series universe, geography, default units, calendar coverage, retention and alert relevance remain `OWNER_DECISION_REQUIRED` unless an approved decision already exists.
