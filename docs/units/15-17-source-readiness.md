# Units 15–17 — Source Readiness and Evidence Register

**Status: NOT READY — SOURCE CAPABILITIES UNVERIFIED**  
**Governance: BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE**

This register is an evidence template. Candidate publisher names or feeds do not mean that a source is approved, reachable, free for the intended use, complete, or supported. Create one record per exact source × endpoint × dataset/series × capability.

## 1. Required source record

| Field | Required evidence |
|---|---|
| Unit and data domain | NEWS / MACRO_SERIES / MACRO_RELEASE / EVENT |
| Publisher/source identity | Official publisher, regulator, exchange, central bank or institution |
| Exact endpoint/feed | Canonical URL, endpoint type, official technical documentation |
| Terms and permitted use | Official terms, attribution, redistribution/storage permissions |
| Cost/free tier | Explicit free-tier status and limits; paid-only sources disabled |
| Access constraints | Authentication, account, geographic/legal restrictions |
| Rate limits | Quotas, concurrency, burst, Retry-After and backoff policy |
| Cadence and latency | Expected publication/update cadence and observed lag |
| History and revisions | Historical depth, pagination, corrections, vintage availability |
| Time semantics | Source timezone, DST, publication/release/event-time meaning and precision |
| Payload semantics | Schema, units, language, identifiers, null/missing behavior |
| Failure behavior | 403/429/451/5xx, timeout, malformed, partial and stale responses |
| Verification | Fixture ID, deterministic tests, exact code SHA, test report and date |
| Result | UNTESTED / FIXTURE_VERIFIED / VERIFIED_LIMITED / PARTIAL / UNAVAILABLE |
| Revalidation | Explicit interval or OWNER_DECISION_REQUIRED |

## 2. Unit-specific requirements

### Unit 15 — News
- Preserve original publisher, URL, language, publication/update/receipt/evaluation times separately.
- Confirm RSS/API terms and which fields/body excerpts may be stored.
- Test canonical URL normalization, exact duplicate handling, syndicated-copy clustering, corrections and retractions.
- Syndicated copies are not independent corroboration; similarity alone cannot merge stories.
- Article content is untrusted input; prompt-injection strings must remain inert.

### Unit 16 — Macro
- Prefer official source endpoints and record exact series identifiers and methodology.
- Preserve raw values, units, scale, currency, frequency and seasonal-adjustment metadata.
- Verify release calendars, actual publication times, revision/vintage history and historical as-of behavior.
- A reference period or calendar estimate is not a release timestamp.
- Consensus values are stored only if supplied by an identified source; never synthesize them.

### Unit 17 — Events
- Record source role (primary/secondary), announced/scheduled/occurred/published/received times separately.
- Verify status-update history, postponements, cancellations, uncertainty and time precision.
- An official schedule confirms a schedule, not that the event occurred.
- Conflicting sources, rumors, corrections and retractions remain visible; syndicated copies do not count as independent corroboration.

## 3. Initial candidate status

| Domain | Candidate source families | Current status |
|---|---|---|
| News | Public RSS and documented publisher APIs | UNTESTED; exact publishers/endpoints not approved |
| Macro | Official statistical agencies, central banks and public statistical portals | UNTESTED per series/endpoint |
| Events | Official regulators, exchanges, protocol foundations and public institutions | UNTESTED per event domain/endpoint |

Candidate source families are research leads only. No adapter, scrape, source coverage or continuous-update claim is authorized.

## 4. Acceptance gates

1. Exact source and endpoint are named and documented.
2. Terms, attribution, permitted fields, free-tier limits and access/geography restrictions are verified.
3. Rate limits, pagination, history, time semantics and failure behavior are fixture-tested.
4. Deduplication/correction/vintage/lifecycle rules are tested for the relevant unit.
5. Provenance, freshness, source status and coverage gaps are exposed.
6. No look-ahead or historical rewrite is possible.
7. Full deterministic regression passes on the exact implementation SHA.
8. The source record, acceptance docket and append-only execution ledger are updated.

Unknown fields remain unknown. Do not scrape around access controls, bypass paywalls, fabricate historical backfill, or enable paid feeds without owner approval.

## 5. Current disposition

Units 15, 16 and 17 remain **NOT READY / NOT ACCEPTED**. This register authorizes preparation and deterministic TEST_FIXTURE design only; it does not authorize production adapters, paid sources, scraping, migrations, public API exposure or Radar AI integration.
