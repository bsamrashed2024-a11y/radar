# Unit 23 — Alerts and Notification Delivery

**Batch:** B07 (paired with Units 21 and 22)  
**Specification:** DRAFT BASELINE — SIGNAL AND DELIVERY DEPENDENCY GATED  
**Implementation:** NOT STARTED  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## Purpose
Deliver timely, explainable alerts derived only from accepted Radar evidence and approved user preferences. An alert is a notification of a defined event/candidate, not a guarantee or automatic trade instruction.

## Alert sources and eligibility
Alert types may include price/level crossing, accepted indicator or strategy condition, liquidity/derivatives change, listing/delisting, verified news/macro/event, on-chain observation, data-source degradation and system health. Each alert type has an explicit upstream unit, rule/version, required source capability and freshness boundary.

Do not emit an alert from TEST_FIXTURE, stale/unverified data, unsupported capability, unknown units or uncalibrated probability. Opportunity/strategy alerts require accepted Units 12, 18 and 19 as applicable. Whale alerts must distinguish raw transfer observation from attributed entity and must not imply intent.

## User preferences
Store explicit opt-in, instrument/category filters, thresholds, locale, timezone, quiet hours, delivery channels and expiration. Do not infer account balance, risk tolerance or trading intent. Defaults must be safe and disclosed. Numeric alert thresholds remain user-configured or OWNER_DECISION_REQUIRED; no hidden global threshold.

## Deduplication and lifecycle
Use deterministic idempotency keys based on alert type, instrument, rule version, evidence IDs and event window. Preserve states CREATED, QUEUED, SENT, DELIVERED where provider confirms, FAILED, EXPIRED, SUPPRESSED and ACKNOWLEDGED. A send attempt is not proof of delivery. Retries are bounded and idempotent; no duplicate storm on reconnect or replay.

Every alert includes created/observed/received times, source/evidence, freshness, rule version, reason, limitations and deep link. Expired evidence withdraws or marks the alert stale; history remains auditable.

## Channels and delivery
In-app inbox is the baseline. Browser push, Android notification and optional Telegram/email integrations require explicit capability, permission, privacy and cost verification. Background delivery must not be claimed until tested on supported browsers/devices and lifecycle states. Respect platform permissions, quiet hours, user opt-out and rate limits.

## Privacy and security
No secrets or sensitive account details in notification payloads. Deep links require authorization and must not expose private data. Validate all preferences and payloads; audit changes and delivery outcomes. No external messaging cost without owner approval.

## Required tests
Idempotent duplicate suppression; reconnect/replay; stale/expired evidence; unsupported source; fixture exclusion; threshold boundaries; timezone/DST/quiet hours; locale; permission denied; browser closed/background limitations; delivery failure/retry/backoff; deep link authorization; rate limiting; opt-out; data minimization; no fake delivered status; full exact-head regression.

## Definition of Ready and acceptance
Implementation is blocked until source signals and read contracts are accepted and delivery channels are verified. Unit 23 remains PENDING until alert rules are versioned, lifecycle/deduplication is deterministic, delivery status is truthful, privacy/permission behavior passes, supported-device tests and full regression pass, and owner acceptance is recorded.
