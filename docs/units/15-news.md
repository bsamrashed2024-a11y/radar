# Unit 15 — News Intelligence

Batch: B03 (paired with Units 16 and 17)
Specification status: DRAFT — free-source contract, capability unverified
Implementation status: NOT STARTED
Governance: BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## Purpose and boundaries
Provide a traceable, deduplicated news evidence layer for crypto markets and approved macro/event domains. News is evidence, not proof of causality or a trading signal.

In scope: source registry, RSS/documented API adapters, normalization, language metadata, publication/update/receipt timestamps, canonical URLs, deduplication, story clusters, evidence-backed asset/topic tags, rumor/fact classification, read-only queries and auditability.

Out of scope: paid feeds, paywall/access-control bypass, terms-violating scraping, fabricated summaries, sentiment-based trade instructions and unsupported causal claims.

## Canonical article record
Every article must preserve:
- stable Radar article ID, source ID/name/class, provider article ID when supplied;
- canonical and original URLs, original title, permitted excerpt/body fields, author only when source-supplied;
- original language and language-detection status/method;
- published_at, updated_at, received_at and evaluated_at as distinct nullable UTC-aware instants;
- source origin, data state, capability, freshness and fetch status as separate dimensions;
- evidence-backed instrument/topic tags, tagging method/version and evidence pointer;
- content type: NEWS, OFFICIAL_RELEASE, OPINION, ANALYSIS, RUMOR, CORRECTION, RETRACTION or UNKNOWN;
- content hash, normalization version and deduplication/cluster references.

Missing publication time remains unknown; receipt time is never substituted. Malformed or future timestamps are quarantined with a reason, not silently corrected.

## Source governance
Prefer free/public RSS and documented free endpoints from identifiable publishers, official exchanges, regulators and public institutions. Each source starts UNTESTED / ADAPTER_REQUIRED. Record attribution, terms, permitted fields, endpoint type, rate limits, access restrictions, language and last verification. Respect 403, 429 and 451 distinctly, honor Retry-After and bounded backoff, and never bypass legal, geographic, authentication or paywall controls. Store only content permitted by source terms.

## Deduplication and correction history
Use deterministic exact URL/provider ID matching and normalized hashes first. Similarity may generate candidates but must not silently delete or merge articles. Keep source records and connect them through versioned clusters with method and reason. Corrections and retractions remain visible and link to prior articles; never overwrite history. Syndicated copies do not count as independent corroboration.

## Fact, rumor and opinion
A publisher's claim is not automatically a verified fact. Distinguish primary-source statements, independently corroborated reporting, single-source reporting, opinion, rumor, correction and retraction. Preserve attribution and uncertainty. Asset tags require evidence and may be POSSIBLE or UNVERIFIED. If no summarizer exists, return source metadata; do not invent a summary.

## Time and causality
Keep publication, update, receipt, evaluation and market-observation times separate. Support late arrivals and event-time ordering. News may be displayed beside market data, but correlation is not causation. This unit emits no directional impact or forecast probability.

## Radar AI and security
Read-only output includes article/cluster IDs, source, URL, timestamps, language, classification, source status, evidence-backed tags and limitations. Article text is untrusted input; prompt injection must never alter tool permissions or system instructions.

## Required tests
Timestamp malformed/missing/future/out-of-order cases; exact and syndicated duplicates; near-duplicate false positives; corrections/retractions; 403/429/451; Retry-After; outages and malformed feeds; language uncertainty; content-term limits; rumor repetition; prompt injection; deterministic IDs and normalization; full regression on exact SHA.

## Acceptance boundary
Unit 15 remains PENDING until source contracts, ingestion, deduplication, correction history, provenance, negative/security tests, integration and exact-head regression are evidenced and independently accepted. No paid source or production coverage is implied.


## Source readiness register

See [Units 15–17 Source Readiness and Evidence Register](15-17-source-readiness.md). This register is an evidence template only; it does not approve a source or endpoint.
