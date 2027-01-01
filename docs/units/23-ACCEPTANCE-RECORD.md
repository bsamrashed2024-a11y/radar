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


## Second CI incident and correction — 2027-01-01
- Candidate `695338df9d710cf1098b76ad84baed2f5fa0a697` failed broad exact-head regressions because three older Unit 02 assertions still expected only migration versions 1–13 (or 6–13) after additive migration 014.
- Failures: `test_migrations_apply_in_order`, `test_migration_006_defaults_preexisting_external_quotes_to_adapter_required`, `test_migration_010_is_idempotent_and_forward_only`. Unit06 full regression: **929 passed / 3 failed / 27 skipped**. These are stale test expectations; no migration 001–013 or runtime behavior was changed.
- Corrected expected sequences in `backend/tests/test_unit_02.py`, commit `cf04791b54fdd76cfb400d1056dee9fa5b35cc39`.
- Unit07/08 B01 jobs passed; Unit06 component/integration/package/frontend/Gold API proof jobs passed; Unit04 live-connectivity passed. Broad regression workflows failed on the three stale assertions.
- Fresh exact-head CI is required for the correction. Unit 23 remains NOT ACCEPTED.


## Exact-head CI recovery — 2027-01-01
- Corrected candidate SHA: `664f11f4cba36c77fd71c4c259e3f8b632459506`.
- A0a 53131231276 SUCCESS; A0b 53131231250 SUCCESS; A0c 53131231243 SUCCESS; Unit04 53131231221 SUCCESS; Unit06 53131231278 SUCCESS; B01 53131231211 SUCCESS.
- Unit06 full regression and all listed required jobs passed. Unit06 optional-live job was SKIPPED and is not represented as a pass.
- The previous three stale migration assertions are now cleared on this exact SHA.
- This is CI recovery evidence, not Unit23 acceptance. Unit23-specific integration, preferences/opt-in, quiet hours, delivery adapter, retry lifecycle, PostgreSQL parity, UI/API wiring and security review remain outstanding.
