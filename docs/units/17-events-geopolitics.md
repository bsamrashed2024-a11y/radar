# Unit 17 — Events, Geopolitics and Impact Context

**Batch:** B03 (paired with Units 15 and 16)  
**Specification status:** DRAFT — OWNER / TECHNICAL REVIEW REQUIRED  
**Implementation status:** NOT STARTED — NO ACCEPTANCE  
**Dependencies:** B03 news and macro provenance contracts; Units 03–06 source quality.  
**Governance:** FREE-FIRST; BASELINE-MASTER-LOCKED + ADDITIVE ONLY.

## 1. Scope

Represent material events relevant to crypto and broader markets: regulation, elections, policy decisions, conflicts, sanctions, court decisions, ETF decisions, exchange/protocol incidents, network upgrades, listings/delistings and major economic announcements.

The event engine organizes sourced facts and uncertainty. It must not infer a definitive cause of price movement, amplify rumors, provide operational details that could facilitate violence, or turn a speculative narrative into a confirmed event.

## 2. Canonical event record

Each event includes:
- stable event ID, event family/type and version;
- concise factual description and affected entities/markets/geographies;
- occurrence time, announcement/publication time, first-seen time and ingestion/evaluation time, separately represented;
- source references, primary/official source flag and corroborating independent sources;
- evidence state: `UNVERIFIED`, `REPORTED`, `CORROBORATED`, `OFFICIAL_CONFIRMED`, `DISPUTED`, `RETRACTED`, `RESOLVED`;
- confidence rationale as qualitative evidence grade, never an invented percentage;
- expected/observed time window, status and revision history;
- related news items and macro releases;
- impact hypotheses separated from verified facts, with rationale and counter-evidence;
- data provenance, completeness, freshness and source limitations.

## 3. Rumor and corroboration policy

- A rumor remains `UNVERIFIED` until supported by independent evidence.
- Multiple syndicated copies of one report count as one source family, not multiple confirmations.
- Official confirmation must link to the primary institution or responsible entity.
- Disputed, corrected or withdrawn information remains visible with an append-only status transition.
- Anonymous social content alone never becomes confirmed fact.

## 4. Impact context

Impact categories may include regulatory, liquidity, operational, macro, security, geopolitical and protocol-specific context. Each hypothesis must identify evidence, affected entities, possible channels and counter-evidence. It must use language such as “potential relevance” rather than asserting causal effect.

No numeric impact score, price direction or probability is enabled until independently validated, calibrated and approved. No alert may imply certainty from a single event.

## 5. Safety, access and integrity

Use public sources within their terms and geographic restrictions; never bypass access controls. Store only permitted content and retain source links/metadata where full text reuse is not licensed. Use UTC-aware times and distinguish event occurrence from publication and ingestion. Preserve corrections and source outages without inventing missing facts.

## 6. Safety and public presentation

Security and conflict reporting must remain high-level, factual and prevention/context oriented. Do not reproduce attack-specific weapon or ammunition details, attack times, entry points, positioning, movements or action sequences. Do not rank three or more attacks by harm or notoriety, and do not create perpetrator-perspective or imagined reaction content. Avoid casualty-count rollups or comparative harm scoring across multiple attacks. Preserve source links and evidence metadata without exposing restricted operational detail in user-facing summaries.

The event record must separate verified public-interest context from sensitive operational content. If a source contains restricted detail, retain only permitted high-level facts and a redaction reason; never infer or reconstruct omitted details. This safety filter applies to summaries, alerts, AI context and exported reports, not only the main UI.

## 7. Tests and acceptance

Cover rumor vs official confirmation, syndicated duplicates, conflicting sources, retraction, delayed reporting, future/naive timestamps, timezone changes, ambiguous entity match, event rescheduling, false causal attribution, incomplete impact evidence, source outage and safety redaction of operational attack details. Verify that restricted detail cannot leak through alerts, AI context, search snippets or exports.

Acceptance requires source traceability, event-state transitions, independent-source deduplication, factual/hypothesis separation, deterministic tests, integration/full regression, exact-head artifacts and explicit owner decision. No geopolitical narrative or impact claim may be presented as established fact without its supporting evidence.

## Shared B03 contract

This unit MUST implement the shared source envelope, timestamp semantics, typed entity identity, append-only correction lineage and point-in-time/as-of rules defined in [B03 Shared Evidence, Event and Time Contract](B03-SHARED-EVIDENCE-CONTRACT.md). Unit-specific records remain separate; do not collapse news, macro observations and event hypotheses into a single status or confidence field.
