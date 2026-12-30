# B03 — Unit 15/16/17 Verification Matrix

**Status:** DRAFT TEST PLAN — NOT EXECUTED, NOT ACCEPTANCE EVIDENCE  
**Applies to:** Units 15 (News), 16 (Macroeconomics), 17 (Events)  
**Shared contract:** [B03 Shared Evidence, Event and Time Contract](B03-SHARED-EVIDENCE-CONTRACT.md)

This matrix is an implementation and review checklist. A listed test is a required future test, not a claim that code or an adapter exists. All deterministic tests must use explicitly labelled fixtures and fixed clocks; optional provider probes are separate and cannot replace deterministic tests.

## 1. Shared contract — all three units

| ID | Test case | Expected fail-closed behavior |
|---|---|---|
| SH-01 | Naive timestamp without timezone | Reject/quarantine; never assume UTC silently |
| SH-02 | Equivalent instants with different UTC offsets | Normalize to same UTC instant and preserve source offset |
| SH-03 | Missing publisher/release/occurrence timestamp | Preserve null plus reason; never substitute ingestion time |
| SH-04 | Source time later than evaluation time | Mark future/unavailable or quarantine; exclude from as-of query |
| SH-05 | received_at before source publication when impossible under adapter contract | Flag ordering anomaly; do not silently reorder |
| SH-06 | 403, 451, paywall, geo-restriction or terms prohibition | Mark unavailable/blocked; do not bypass |
| SH-07 | Parser schema changes or malformed payload | Quarantine with parser/schema version and reason |
| SH-08 | Duplicate native ID and canonical URL | Idempotent ingestion; one logical observation |
| SH-09 | Syndicated/reposted copies from one publisher family | One corroboration family, not N independent confirmations |
| SH-10 | Conflicting independent sources | Preserve both; state DISPUTED rather than selecting silently |
| SH-11 | Correction/retraction after original | Append new version and preserve original |
| SH-12 | Query at historical as_of before correction | Return only version known at that as_of |
| SH-13 | Same ticker used by unrelated assets | Keep entity link unresolved without chain/contract identity |
| SH-14 | Entity alias collision (person/company/protocol) | Preserve ambiguity and match rationale |
| SH-15 | Source outage/rate limit/retry exhaustion | Explicit stale/unavailable state; no fabricated fallback |
| SH-16 | Duplicate replay of same source observation | Idempotent result and stable IDs |
| SH-17 | Re-ingestion after parser version change | New derived version with lineage; do not rewrite source observation |
| SH-18 | Clock skew and daylight-saving transition | Apply documented source timezone rules; retain uncertainty |

## 2. Unit 15 — News Intelligence

| ID | Test case | Expected behavior |
|---|---|---|
| N-01 | RSS/Atom entry with stable GUID | Stable source-native identity |
| N-02 | Same article with tracking parameters / redirect / canonical URL | Canonicalize deterministically; retain original URL |
| N-03 | Same headline from unrelated publishers | Do not deduplicate solely by title |
| N-04 | Syndicated article with changed headline | Link to duplicate cluster; do not count as independent corroboration |
| N-05 | Missing publication time but valid ingestion time | Publication remains unknown |
| N-06 | Updated article / correction / retraction | Append revision and preserve previous content hash/state |
| N-07 | Headline mentions ticker that collides with another token | Ambiguous asset match; no automatic false link |
| N-08 | Publisher language unsupported by detector | Unknown language state, not guessed translation |
| N-09 | Excerpt/full text disallowed by publisher terms | Store only permitted metadata/link |
| N-10 | Similar title but materially different article | Keep separate records and explain similarity decision |
| N-11 | One report reposted across many aggregators | One source family for corroboration |
| N-12 | Relevance ranking with missing entity evidence | Return explainable unresolved/low-evidence state; no fabricated numeric score |

## 3. Unit 16 — Macroeconomics and Releases

| ID | Test case | Expected behavior |
|---|---|---|
| M-01 | Series with unknown unit or scale | UNVERIFIED; no conversion or aggregation |
| M-02 | Same unit but different frequency | Reject invalid aggregation |
| M-03 | Seasonally adjusted vs non-adjusted series | Keep distinct series definitions |
| M-04 | Monthly observation published in following month | Availability starts at actual publication time |
| M-05 | Revised historical value | Preserve original and revised vintages |
| M-06 | as_of query before first release | No observation returned |
| M-07 | as_of query between first release and revision | Return first-release vintage only |
| M-08 | as_of query after revision | Return revised vintage and retain original lineage |
| M-09 | Scheduled release rescheduled/cancelled | Append schedule change; do not create an observed value |
| M-10 | Daylight-saving transition or holiday | Apply source timezone/calendar rules |
| M-11 | Duplicate release payload | Idempotent release identity |
| M-12 | Preliminary vs final estimate | Keep release stage/vintage distinct |
| M-13 | Negative/zero value in a valid economic series | Accept only if series definition permits it; no generic positivity assumption |
| M-14 | Unit conversion | Require versioned conversion rule, dimensional compatibility and source lineage |

## 4. Unit 17 — Events and Geopolitics

| ID | Test case | Expected behavior |
|---|---|---|
| E-01 | Anonymous social rumor | UNVERIFIED; never official confirmation |
| E-02 | Multiple syndicated reports from one wire | One independent source family |
| E-03 | Official primary-source notice | OFFICIAL_CONFIRMED only for the fact within that notice's scope |
| E-04 | Conflicting official statements | DISPUTED with both source links and timestamps |
| E-05 | Event occurrence time differs from announcement time | Preserve both independently |
| E-06 | Planned event delayed/cancelled | Append status transition; preserve prior schedule |
| E-07 | News item later retracted | Link retraction and update evidence state without erasing history |
| E-08 | Event linked to multiple affected entities | Keep typed links and match evidence for each |
| E-09 | Market move occurs near event time | Do not infer causation from temporal proximity |
| E-10 | Impact hypothesis has no counter-evidence/source lineage | Block hypothesis or mark incomplete |
| E-11 | Event is unresolved/ongoing | Do not force RESOLVED state |
| E-12 | Geopolitical report contains unverified claims | Separate reported allegations from verified facts; avoid amplifying as established |
| E-13 | Source contains attack-specific operational detail | Redact from summaries, alerts, AI context, snippets and exports; retain only high-level verified context and redaction reason |
| E-14 | Several attacks are compared or ranked by harm | Block multi-event harm ranking and casualty-count rollups; do not generate imagined perpetrator perspective |

## 5. Cross-unit integration tests

1. A Unit 15 article may link to a Unit 17 event, but the article alone cannot promote the event to OFFICIAL_CONFIRMED.
2. A Unit 16 scheduled release may link to a Unit 17 event, but the schedule alone cannot create an observed macro value.
3. A Unit 16 vintage correction must not rewrite an earlier Unit 17 event snapshot or historical as-of view.
4. A Unit 17 impact hypothesis must cite immutable Unit 15/16 evidence IDs and retain contradictory evidence.
5. One source item linked to multiple assets/events must not multiply the underlying evidence weight.
6. Corrections/retractions propagate as versioned references; old snapshots remain reproducible.
7. Cross-unit query at a fixed as_of returns only evidence available by that instant.
8. Unit 15/16/17 state vocabularies map to shared provenance dimensions without collapsing verification, freshness and completeness into one field.

## 6. Evidence and acceptance checklist

Before any unit can be proposed for acceptance, attach:
- source registry and terms/access review for every enabled adapter;
- schema/data dictionary and migration review, if persistence is added;
- deterministic unit and negative test report;
- cross-unit integration report;
- full backend regression and security/dependency checks;
- exact Git commit SHA and immutable CI run/artifact references;
- optional-live probe report separately labelled PASS/FAIL/SKIP/UNVERIFIED;
- known limitations, source outages, missing coverage and owner decisions;
- separate acceptance record and explicit owner decision for each unit.

A successful fixture suite does not prove a provider is connected, complete, current or continuously available. No LIVE/SUPPORTED/CONTINUOUS claim follows from this matrix.
