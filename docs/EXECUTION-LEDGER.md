; migration 013 applied in order and the expected result includes version 13.
- Corrected the remaining sequence assertions to include migration 013. No production migration or legacy schema was modified. Fresh exact-head CI is required.

## 2026-12-31 — PR #116 pre-rerun migration expectation audit

- A follow-up scan of Unit 02 found two additional migration-version assertions still ending at 12 (`test_unit_02.py`, legacy schema migration sequence and final schema version list). Updated both to include migration 013 before the next CI attempt.
- This is a test-expectation-only correction; no migration implementation or prior migration was changed. Fresh exact-head CI remains required.

## 2026-12-31 — PR #116 exact-head CI reconciliation

- Exact PR head tested: `e86a221a5a19cf69c27ac4473601a4b2efc09993`; GitHub pull-request test merge ref: `a27fd61811783a24cab8d439d784bbc58ee4afe9` (base `cdba80f8af3ec95cb8bc89370abd29262406d087`).
- A0a Governance Gate run `52902988227`: SUCCESS; D6 PASS; exact-main baseline 906 passed / 27 skipped / 1 warning; PR regression 911 passed / 27 skipped / 1 warning.
- A0b HTTP Status Policy run `52902988219`: SUCCESS; 911 passed / 27 skipped / 1 warning.
- A0c Source Provenance Gate run `52902988251`: SUCCESS; 911 passed / 27 skipped / 1 warning.
- Unit 04 Connector Tests run `52902988215`: SUCCESS; full backend test job passed; point-in-time connectivity probe passed, not continuity.
- Unit 06 Market Vision run `52902988252`: SUCCESS; component, frontend, integration, package and full-regression jobs passed; full regression 911 passed / 27 skipped / 1 warning; optional-live SKIPPED.
- B01 Acceptance Evidence run `52902988255`: SUCCESS; Unit 07 167 passed; Unit 08 157 passed.
- All six required workflow families completed SUCCESS for this exact PR head. The 27 optional-live checks remain SKIPPED / UNVERIFIED. No continuous LIVE status is established.
- Unit 17 remains NOT ACCEPTED / partial. This CI confirms the implementation candidate only; it does not satisfy complete source ingestion, automated entity resolution, semantic safety classification, downstream API/AI/alert/export integration, independent review or owner acceptance.

## 2026-12-31 — B04 clean-mainline specification port (PR #117)

- Current main baseline: `2e647fe6b56f0c9c2af9f96cd0dd0de162cb3e6c` (verified from `refs/heads/main`). The previous B04 documentation PR #111 was stacked on an older base and reported `mergeable=false`; its additive specification files were transplanted onto a clean branch based directly on current main rather than merging stale history.
- Ported Unit 11 analysis-schools and Unit 12 strategy-engine specifications only. The master map receives only the dated B04 section appended; no older map, acceptance matrix, ledger history, runtime code, schema, or migration was replaced.
- Scope is specification-only. No Unit 11/12 runtime implementation or acceptance is claimed. Unit 10 and Unit 13 are limited-scope dependencies; their excluded LIVE/API/UI capability remains excluded.
- Unit 11 catalogue target: 50+ genuinely distinct versioned methods; Unit 12 target: 12+ distinct versioned strategies. These are design targets, not implemented catalogues. Risk/fee/slippage/stop/target defaults remain owner-decision-gated where not already approved.
- No trade execution, numeric forecast probability, performance claim, or paid dependency is authorized.


## 2026-12-31 — Unit 18 specification port and readiness audit (documentation only)

- Created dedicated branch `docs/unit18-opportunity-scanner-current-main` from current main `b4ead64ba4615a46846111388c09605f89a3c053`.
- Ported `docs/units/18-opportunity-scanner.md` and `docs/units/18-ACCEPTANCE-RECORD.md` from the B06 specification branch onto the current-main baseline; preserved all existing main history and files.
- Added operational requirements for fail-closed dependency states, candidate lifecycle, cursor/pagination integrity, universe reconciliation, market/contract identity, owner-approved thresholds, risk gates, correlated evidence, scan scheduling provenance and immutable candidate output lineage.
- Added negative-test requirements for pagination loops/caps, identity collisions, missing/stale/future/conflicting evidence, unapproved risk thresholds, Unit 19 disabled ranking, Unit 14 absent calibration, correlated evidence, expiry/withdrawal and deterministic replay.
- Dependency audit: Units 07/08/10/13/16/17 are accepted only within documented limited scopes; Unit 09 pending; Units 11/12 pending; Unit 14 not started; Unit 15 partial; Unit 19 not accepted; Unit 20 not accepted. The full Unit 18 implementation gate therefore remains CLOSED.
- No runtime code, database migration, adapter, API/UI, ranking, scoring, probability, alert, trading behavior, paid service or new dependency was introduced.
- Unit 18 remains NOT STARTED / NOT ACCEPTED. This branch contains a completed specification/readiness docket only, not a completed scanner.

## 2026-12-31 — PR #119 exact-head governance verification

- PR #119 exact source head `b7cb710a0b1590eab02fc04f467eefc0e1064fd5`: A0a Governance Gate run `52954341012` completed **SUCCESS**; job `governance-and-regression` completed **SUCCESS**.
- The workflow result is recorded as governance verification for the documentation-only PR. It is not Unit 18 runtime evidence and does not satisfy scanner implementation, upstream dependency acceptance or owner acceptance.
- The evidence was appended to Unit 18's acceptance record and execution ledger on the follow-up documentation commits. PR #119 remains draft and unmerged; Unit 18 remains NOT STARTED / NOT ACCEPTED.
