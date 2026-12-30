# Unit 17 — Events and Geopolitics Acceptance Record

**Status: NOT STARTED — NOT ACCEPTED**  
**Specification status:** DRAFT — OWNER / TECHNICAL REVIEW REQUIRED  
**Batch:** B03

## Scope boundary

Evidence-graded event records linked to public news, official notices and macro releases. The engine must distinguish occurrence, announcement, publication, scheduled and ingestion times; separate facts from impact hypotheses; retain disputed/retracted evidence; and apply safe high-level reporting boundaries.

## Required implementation evidence

- Typed event taxonomy, stable IDs, affected-entity links and immutable source lineage.
- Evidence-state transitions for unverified, reported, corroborated, official-confirmed, disputed, retracted and resolved.
- Independent-source-family deduplication; syndicated copies cannot manufacture corroboration.
- Fact/hypothesis separation, counter-evidence, qualitative rationale and no causal claim from temporal proximity.
- Append-only rescheduling, correction, retraction and resolution history with point-in-time queries.
- Safe high-level conflict reporting: no attack-specific operational details in summaries, alerts, AI context, snippets or exports.
- Unit 17 test matrix E-01 through E-14 and shared matrix SH-01 through SH-18.
- Cross-unit tests proving Unit 15 reports and Unit 16 schedules do not automatically become confirmed events or observed macro values.
- Full regression, security/access review, exact-head reports and independent review.

## Current evidence

- Draft contract: `17-events-geopolitics.md`.
- Shared contract: `B03-SHARED-EVIDENCE-CONTRACT.md`.
- Planned tests: `B03-TEST-MATRIX.md`.
- No runtime event engine, verified event feed or market-impact model is claimed.

## Open gates

1. Owner/technical approval of B03 specifications.
2. Unit 15 and 16 source/evidence contracts are implemented and available.
3. Safety redaction tests cover UI, alerts, AI context, snippets and exports.
4. Deterministic implementation and cross-unit tests pass on exact SHA.
5. No uncalibrated numeric impact score, probability, causal attribution or LIVE/continuous coverage claim.
6. Explicit owner acceptance after independent review and evidence reconciliation.

## Owner decisions

Event taxonomy priorities, geographic coverage, retention, alert severity and user-facing detail level remain `OWNER_DECISION_REQUIRED` unless already approved.
