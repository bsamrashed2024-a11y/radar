# Unit 15 — News Intelligence Acceptance Record

**Status: NOT STARTED — NOT ACCEPTED**  
**Specification status:** DRAFT — OWNER / TECHNICAL REVIEW REQUIRED  
**Batch:** B03

## Scope boundary

Public-source news normalization, immutable source attribution, timestamps, deduplication, typed entity matching, explainable relevance and correction/retraction history. Candidate RSS/Atom, GDELT and official newsroom feeds are not enabled integrations until access, terms, attribution, geographic restrictions and adapter behavior are verified.

## Required implementation evidence

- Versioned source registry and adapter contract for every enabled publisher/feed.
- Canonical news schema with source-native identity, canonical URL, permitted content fields, separate publication/received/ingested/evaluated timestamps and provenance.
- Deterministic duplicate clusters that do not count syndicated copies as independent corroboration.
- Typed asset/person/organization/protocol identity resolution; ambiguous ticker/name collisions remain unresolved.
- Append-only correction/retraction records and point-in-time reconstruction.
- Unit 15 test matrix N-01 through N-12 and shared matrix SH-01 through SH-18.
- Cross-unit tests proving news alone cannot confirm Unit 17 events.
- Full regression, security/access review, exact-head reports and source terms evidence.

## Current evidence

- Draft contract: `15-news-intelligence.md`.
- Shared contract: `B03-SHARED-EVIDENCE-CONTRACT.md`.
- Planned tests: `B03-TEST-MATRIX.md`.
- No runtime implementation, connected adapter, provider coverage or execution test is claimed.

## Open gates

1. Owner/technical approval of B03 specifications.
2. Unit 03–06 provenance/source contracts and adapter integration dependencies verified.
3. Source-by-source free-access, license, attribution, retention and geo-access review.
4. Deterministic implementation and negative/integration tests pass on exact SHA.
5. No paid API, scraping bypass, unsupported source freshness or LIVE/continuous claim.
6. Explicit owner acceptance after independent review and evidence reconciliation.

## Owner decisions

Source prioritization, permitted excerpt length/retention, default relevance behavior, alert thresholds and enabled geographies remain `OWNER_DECISION_REQUIRED` unless an approved decision already exists.
