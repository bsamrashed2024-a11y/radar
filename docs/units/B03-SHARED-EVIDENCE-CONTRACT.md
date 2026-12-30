# B03 — Shared Evidence, Event and Time Contract

**Package:** B03 — Units 15, 16 and 17  
**Status:** DRAFT CONTRACT — TECHNICAL / OWNER REVIEW REQUIRED  
**Scope:** Shared domain contract only. It does not assert any source is connected or any unit is implemented.

## 1. Design rule

B03 shares identity, provenance, temporal and correction semantics while preserving distinct domain records:
- Unit 15 owns published news/report records.
- Unit 16 owns economic series, observations, vintages and release-calendar records.
- Unit 17 owns normalized event records and evidence-linked impact hypotheses.

A news article is not an event confirmation. A scheduled macro release is not an observed macro value. An event hypothesis is not a measured market impact. The three records may reference one another, but must not be collapsed into one ambiguous row or one confidence score.

## 2. Shared source observation envelope

Every source observation consumed by B03 must expose these fields or an explicit missing-state:
- `observation_id` (stable internal ID), `source_id`, source-native identifier if available;
- `source_class`, publisher/institution, canonical source URL and access/attribution policy;
- `source_timestamp` (publisher/release/event-provided time, nullable with reason);
- `received_at`, `ingested_at`, `evaluated_at` (UTC-aware and distinct);
- `source_timezone` when supplied, plus the normalized UTC instant and conversion rule;
- `origin`, `data_state`, `freshness_state`, `completeness_state`, `verification_state`;
- `content_hash` or value hash, parser/adapter version and schema version;
- `supersedes_id`, `correction_of_id`, `duplicate_cluster_id` where applicable;
- source lineage and explicit reason codes for absent or invalid fields.

Do not substitute ingestion time for publication/release/occurrence time. Do not use a guessed timestamp to make a record appear current.

## 3. Canonical time semantics

All instants are timezone-aware UTC in storage. Preserve the original source timezone/offset and source-provided local time when available.

The following concepts are separate and must never share one overloaded timestamp:
1. occurrence time — when the real-world event happened;
2. publication time — when a publisher released a report;
3. scheduled time — when a release/event was expected;
4. actual release time — when the responsible institution published the value;
5. first-seen/received time — when Radar observed the source;
6. ingestion time — when normalized data entered the system;
7. evaluation time — when a consumer evaluated the evidence.

Unknown time is nullable plus a reason/state, not zero, epoch, or ingestion-time fallback. Future timestamps, naive timestamps, impossible ordering and clock skew are quarantined or marked invalid according to a versioned policy.

## 4. Entity identity and linking

Entity resolution is typed and namespace-aware. A symbol/ticker alone is not a globally unique asset identity. Use stable internal IDs plus provider-native identifiers and chain/contract identifiers where relevant.

- Asset, protocol, exchange, institution, government body, jurisdiction, person, instrument and macro series are distinct entity types.
- Ambiguous matches remain unresolved; do not link a similarly named person, token, company or institution by fuzzy title alone.
- A link records match method, rule/model version, evidence and qualitative match state.
- Corrections to identity links are append-only revisions; retain the former link and reason.

## 5. Deduplication and corroboration

Duplicate syndication and reposts are one evidence family, not independent corroboration. Keep:
- source-native ID and canonical URL matches;
- exact normalized content/title hash;
- near-duplicate cluster with algorithm/version and threshold;
- independent publisher/institution family;
- representative record and all linked copies.

Corroboration requires genuinely independent source families. Official primary-source publication is its own evidence class, not a reason to delete conflicting reports. Contradictions remain visible and can move a record to `DISPUTED`.

## 6. Corrections, revisions and append-only history

Never overwrite an observed source record in place. Corrections, retractions, macro revisions, rescheduling and event-state changes create new versioned observations linked to the superseded record. Queries must support both:
- latest-known view; and
- point-in-time/as-of view that reconstructs what Radar knew at the requested instant.

Backtests must use the as-of view, never a later correction or revised vintage.

## 7. Evidence versus interpretation

Keep sourced facts separate from:
- sentiment or topic classification;
- asset/entity relevance;
- event categorization;
- possible transmission channels;
- potential market-impact hypotheses;
- any later measured market response.

Every derived label requires versioned rules, input IDs, evaluation time, reason codes and limitations. No causal claim may be inferred from temporal proximity alone. No numeric confidence or impact score is enabled by this shared contract.

## 8. Source adapter and cost gates

Adapters are independent and read-only. Each source registration must document:
- public/free access method and terms, attribution, geographic constraints and rate limits;
- expected publication cadence versus observed retrieval delay;
- schema and parser versions, retry/backoff and outage states;
- source identity verification and timestamp semantics;
- data retention/content reuse limitations;
- credentials needed, stored only in environment secrets and never in code/logs/chat.

A candidate provider is not an integrated source. Until tested, mark it `ADAPTER_REQUIRED` or `UNTESTED`. Do not bypass HTTP 403/451, paywalls, geo-blocks or access controls. No paid API/hosting is enabled without explicit owner approval.

## 9. Shared state vocabulary

Use separate dimensions, not one overloaded status:
- origin: `PROVIDER`, `OFFICIAL_PRIMARY`, `SYNDICATED`, `DERIVED`, `TEST_FIXTURE`;
- data state: `OBSERVED`, `REVISED`, `RETRACTED`, `MOCK`, `TEST_FIXTURE`;
- freshness: `FRESH`, `STALE`, `UNKNOWN`;
- completeness: `COMPLETE`, `PARTIAL`, `MISSING`;
- verification: `UNASSESSED`, `SINGLE_SOURCE`, `CORROBORATED`, `OFFICIAL_PRIMARY_SOURCE`, `DISPUTED`, `UNVERIFIED`.

Unit-specific state enums may extend these values but must not contradict their meanings.

## 10. Integration and acceptance gates

B03 acceptance requires:
- shared source registry and typed entity namespace;
- deterministic time normalization, deduplication and as-of reconstruction;
- separate schemas for news, macro observations/releases and events;
- source attribution/access review and no unapproved paid dependencies;
- immutable correction/revision lineage;
- negative tests for ambiguous identity, duplicate source families, future/naive timestamps, corrections and conflicting evidence;
- integration tests proving each unit consumes the shared envelope without collapsing domain semantics;
- full regression and exact-head artifacts;
- separate owner acceptance for Units 15, 16 and 17.

Drafting this contract does not approve the B03 baseline, implement an adapter, or accept any of the three units.
