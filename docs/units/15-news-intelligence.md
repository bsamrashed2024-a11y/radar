# Unit 15 — News Intelligence

**Batch:** B03 (paired with Units 16 and 17)  
**Specification status:** DRAFT — OWNER / TECHNICAL REVIEW REQUIRED  
**Implementation status:** NOT STARTED — NO ACCEPTANCE  
**Dependencies:** Units 03–06 provenance/source contracts; B03 shared event and timestamp model.  
**Governance:** FREE-FIRST; BASELINE-MASTER-LOCKED + ADDITIVE ONLY.

## 1. Scope

Collect and normalize public news items relevant to crypto assets, exchanges, protocols, companies, policy, wars, politics and macroeconomic developments. Candidate source classes include public RSS/Atom feeds, GDELT and official institutional/newsroom feeds, subject to each publisher's terms and access restrictions. No paid news API or subscription is enabled without explicit approval.

This unit stores and explains reports; it does not assert that a headline is true, that an event caused a price move, or that a market will move in a predicted direction.

## 2. Canonical news record

Required fields:
- stable internal item ID and source-native ID when available;
- publisher/source identity, canonical URL, source tier and attribution/license/access notes;
- headline, summary/excerpt where permitted, language and content hash;
- published time, updated time if supplied, first-seen/received time, ingestion time and evaluation time, all UTC-aware;
- named entities and explicit asset/project references with match method and match confidence category;
- topic taxonomy, geographic scope and event links;
- duplicate/near-duplicate cluster ID and canonical representative;
- verification state: `UNASSESSED`, `SINGLE_SOURCE`, `CORROBORATED`, `OFFICIAL_PRIMARY_SOURCE`, `DISPUTED`, `RETRACTED`, `UNAVAILABLE`;
- data origin/state, freshness and completeness kept as separate dimensions.

Missing publication time remains missing; ingestion time must never be substituted as publication time.

## 3. Deduplication and relevance

Deduplication uses source-native IDs, canonical URL, normalized title/content hashes and bounded similarity rules. Reposts and syndicated copies remain linked to the canonical cluster rather than counted as independent corroboration. Entity matching must distinguish similarly named tokens, organizations and people; ambiguous matches remain unresolved.

Relevance ranking is explainable and versioned. It must expose why an item matched an asset/topic. Do not invent numeric relevance or sentiment confidence until validated and calibrated.

## 4. Integrity and negative behavior

Reject or quarantine malformed URLs, invalid/future timestamps, ambiguous source identity, empty payloads, impossible publication/ingestion ordering and content whose access terms prohibit collection. Preserve corrections and retractions as append-only state changes. Never silently overwrite the original story.

Unverified reports and rumors remain visibly unverified. A single article, social repost or anonymous claim is not corroboration.

## 5. Tests and acceptance

Tests must cover duplicate syndication, same title from unrelated publishers, URL redirects/canonicalization, timestamp ambiguity, time-zone offsets, future dates, edits/retractions, language detection failure, entity collisions, source outage, malformed feed, rate limits, 403/451, and missing source attribution.

Acceptance requires source registry, canonical schema, immutable provenance, deterministic deduplication, explainable entity/relevance matching, negative tests, integration/full regression, source terms review and exact-head reports. No causal market-impact claims or LIVE/continuous coverage claims follow from fixture tests.

## Shared B03 contract

This unit MUST implement the shared source envelope, timestamp semantics, typed entity identity, append-only correction lineage and point-in-time/as-of rules defined in [B03 Shared Evidence, Event and Time Contract](B03-SHARED-EVIDENCE-CONTRACT.md). Unit-specific records remain separate; do not collapse news, macro observations and event hypotheses into a single status or confidence field.
