# Unit 17 — Events and Geopolitical Intelligence Acceptance Record

**Status: SPECIFICATION DRAFT — NOT APPROVED / NOT IMPLEMENTED / NOT ACCEPTED**  
**Package:** B03  
**Specification PR:** #102

## Scope
Evidence-graded event records for regulation, policy, elections, sanctions, court decisions, ETF decisions, conflicts, exchange/protocol incidents, network upgrades, listings and major scheduled economic events. Verified facts remain separate from impact hypotheses and measured market responses.

## Required implementation evidence
- Typed event schema linked to B03 shared provenance/time and entity contracts.
- Separate occurrence, announcement/publication, scheduled, actual, first-seen, ingestion and evaluation times.
- Evidence states for unverified, reported, corroborated, official-confirmed, disputed, retracted and resolved records.
- Independent-source-family corroboration; syndicated copies count as one family.
- Append-only correction, dispute, cancellation and resolution transitions.
- Impact hypotheses with evidence, affected entities, possible channels and counter-evidence; no unsupported causality.
- Deterministic unit, negative, integration and full-regression tests on exact SHA.

## Exclusions
No rumor presented as fact, numeric impact/probability score, unsupported price-direction forecast, causal claim based on temporal proximity, or operational/tactical detail that could facilitate violence. Public sources must be accessed within terms and restrictions.

## Dependencies and gates
B03 shared evidence contract, source registry and typed entity identity must be approved. Official confirmation must link to a primary source. Conflicting evidence remains visible.

## Acceptance decision
No implementation or independent review evidence is attached to this draft. Acceptance requires exact-head reports/artifacts, event-state and corroboration tests, unresolved-issue disposition and explicit owner decision.
