# Unit 23 — Acceptance Record

**Current status:** IMPLEMENTATION IN PROGRESS — NOT ACCEPTED  
**Latest candidate:** `70e898a2645d3ec3daf6ef2826191b7ff04c179c`  
**PR:** #124 (Draft; open; unmerged)

## Implemented increments

### Candidate and eligibility core
- Immutable candidate and decision contracts.
- Deterministic idempotency key derived from alert type, instrument, rule/version, sorted evidence IDs and event window.
- Fail-closed evidence eligibility; unsupported, stale, partial, fixture and unverified inputs are suppressed with reason codes.
- Delivery status remains `NOT_ATTEMPTED`.

### SQLite persistence increment
- Migration 014 adds `alert_records`; prior migrations 001–013 are untouched.
- Persisted CREATED/SUPPRESSED decisions include evidence/source identifiers, candidate provenance snapshot, event timestamps, expiry and immutable `NOT_ATTEMPTED` delivery state.
- Exact replay returns `UNCHANGED`; conflicting reuse of an idempotency key fails closed.
- As-of reader excludes expired records and suppresses suppressed decisions by default.
- Schema inventory updated from 77 to 78 tables and migration expectations to versions 1–14.

## Tests added
- Candidate eligibility, suppression, idempotency and timestamp tests.
- Persistence insert/replay, suppression audit, expiry, instrument filter, key-conflict and migration idempotence tests.
- Existing Unit 02, Unit 06 and B01 migration/schema regression expectations updated for additive migration 014.

## Verification state
- Previous exact-head candidate `1d5c9c3b5595d4936f010b875e46101e60d5a48a`: A0a/A0b/A0c/Unit04 SUCCESS (runs 52995712583, 52995712532, 52995712527, 52995712526). These results do **not** validate the new persistence code.
- Current candidate `70e898a2645d3ec3daf6ef2826191b7ff04c179c`: Actions run listing for push and pull_request and combined commit status returned no runs/statuses at the time recorded. Exact-head CI is **PENDING / NOT VERIFIED**.
- No local execution result is claimed.

## Exclusions / remaining gates
- No user opt-in/preferences, quiet hours, notification channel adapters, retries, browser/device push, UI/API integration or delivery claims.
- PostgreSQL schema/store parity and production database wiring remain open.
- No independent third-party review or owner acceptance has occurred.
- Unit 23 remains NOT ACCEPTED. This record describes a partial increment only.


## CI incident and correction — 2027-01-01
- Candidate `f0a96e05064e29a58ba8c058bf97d8a10bf5b764`: Unit 08 exposed one remaining migration expectation at line 465 in `test_b01_contracts.py`; expected 1–13 while migration 014 correctly applied. Result: **156 passed / 1 failed**.
- Corrected in commit `1b6ae14a6b1d6c19b0bad3e5409d945efad43944` to expect 1–14.
- Correction is not verified until fresh exact-head CI completes. The failed run is preserved and not reclassified as success.
