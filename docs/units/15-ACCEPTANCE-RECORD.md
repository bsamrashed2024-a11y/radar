# Unit 15 — News Intelligence Acceptance Record

**Status: SPECIFICATION DRAFT — NOT APPROVED / NOT IMPLEMENTED / NOT ACCEPTED**  
**Package:** B03  
**Specification PR:** #102

## Scope
Public-source news/report normalization, publisher attribution, publication/received/ingestion timestamps, typed entity relevance, independent-source deduplication, verification states and append-only corrections/retractions.

## Required implementation evidence
- Separate source registry and adapter contracts with terms, attribution, rate limits, geographic restrictions and observed latency.
- Canonical news record linked to the B03 shared evidence/time contract.
- Distinct publication, first-seen, received, ingestion and evaluation timestamps; no ingestion-time substitution.
- Deduplication that does not count syndicated copies as independent corroboration.
- Explainable entity matching with ambiguous matches left unresolved.
- Append-only edits/retractions and point-in-time/as-of queries.
- Deterministic unit, negative, integration and full-regression tests on exact SHA.

## Exclusions
No paid news API, paywall bypass, unlicensed full-text storage, rumor promotion, numeric impact score, causal market-move claim or continuous coverage claim.

## Dependencies and gates
B03 shared provenance contract and source registry must be approved. Source access/terms review is required before enabling each adapter. Provider candidates are not connected sources. Missing adapters remain ADAPTER_REQUIRED.

## Acceptance decision
No implementation or independent review evidence is attached to this draft. Acceptance requires exact-head reports/artifacts, source terms review, unresolved-issue disposition and explicit owner decision.
