# Unit 17 — Event Intelligence and Impact Context

Batch: B03 (paired with Units 15 and 16)
Specification status: DRAFT — event evidence contract, capability unverified
Implementation status: NOT STARTED
Governance: BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## Purpose and boundaries
Normalize scheduled and unscheduled events relevant to crypto markets while preserving source evidence, time uncertainty, status changes and rationale. Events are contextual evidence, not proof of future price movement.

In scope: event taxonomy, registry, source-backed records, schedule/status changes, affected entities/instruments, time windows, evidence links, confidence tiers, deduplication and read-only queries.

Out of scope: unsupported causal assertions, fabricated event dates, geopolitical speculation, automated trading and numeric impact probabilities without calibration.

## Initial event taxonomy
Monetary policy and central-bank decisions; inflation/employment/GDP and official macro releases; regulatory/legal/enforcement announcements; exchange listings/delistings/maintenance/product launches; protocol upgrades/hard forks/token unlocks/governance votes/network incidents; security incidents and verified service outages; market-structure/ETF/institutional announcements; geopolitical, conflict, sanctions and public-policy events only where attributable evidence exists. Taxonomy changes are versioned and tags do not imply impact direction.

## Canonical event contract
Each event includes stable event ID, type and taxonomy version, title and source-attributed description; source IDs, primary/secondary role, canonical URL and source status; announced_at, scheduled_start, scheduled_end, occurred_at, published_at, received_at and evaluated_at as distinct nullable UTC-aware fields; time precision/uncertainty and source timezone; lifecycle status TENTATIVE, SCHEDULED, CONFIRMED, IN_PROGRESS, COMPLETED, POSTPONED, CANCELLED or UNKNOWN; affected entities/instruments/jurisdictions/networks with evidence and tag status; append-only update history, duplicate cluster, confidence tier and limitations; links to related news and macro IDs without inheriting their authority.

Missing or uncertain time remains unknown or an interval. Never invent an exact timestamp. Keep announced, scheduled and actual times separate.

## Evidence and confidence
Use explainable tiers, not an uncalibrated numeric probability: PRIMARY_CONFIRMED, MULTI_SOURCE_CORROBORATED, SINGLE_SOURCE_REPORTED, UNVERIFIED_RUMOR, CONFLICTED, RETRACTED or UNKNOWN. Syndicated copies are not independent corroboration. Preserve conflicts and retractions. An official schedule confirms a schedule, not that the event occurred.

## Impact context
Relevance may be tagged by transparent, versioned rules such as direct instrument, jurisdiction, sector or protocol dependency, with evidence. This unit emits no directional impact or percentage. Any later impact model requires separate out-of-sample validation and calibration. Historical event windows use only information available at the time.

## Lifecycle and security
Exact IDs/URLs and deterministic fingerprints identify duplicate candidates. Similarity alone cannot merge contradictory events. Preserve schedule changes, postponements, cancellations and prior states. Source text is untrusted; prompt injection remains inert. Radar AI output is read-only and includes evidence IDs, source roles, time uncertainty, status history and limitations.

## Required tests
Missing/ambiguous/future times; timezone/DST; scheduled versus actual distinction; postponement/cancellation/completion; conflicting sources; corrections/retractions; syndicated duplicate handling; entity-tag false positives; 403/429/451; delayed updates; no historical look-ahead; prompt injection; deterministic taxonomy/version; full exact-head regression.

## Acceptance boundary
Unit 17 remains PENDING until lifecycle, evidence tiers, provenance, deduplication, time uncertainty and negative/security tests are verified, exact-head reports are recorded and independent acceptance is obtained. No impact probability or causal claim is authorized.


## Source readiness register

See [Units 15–17 Source Readiness and Evidence Register](15-17-source-readiness.md). This register is an evidence template only; it does not approve a source or endpoint.
