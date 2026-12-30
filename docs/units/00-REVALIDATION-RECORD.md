# Units 01–06 — Revalidation Record

**Status:** REVALIDATED ON EXACT MAIN BASELINE — LIMITED EVIDENCE; NO UNIT RE-ACCEPTANCE IS IMPLIED.
**Policy:** This record establishes regression evidence only. A skipped test is UNVERIFIED, never PASS. Unit-specific owner acceptance remains separate.

## Exact main head

- Revalidated main head: `8003d75e0ab38edfe6c624e0f8ab082d6ca2f177` (merge commit for PR #87).
- Date: 2026-12-30.
- Exact-main evidence was executed by the A0a Governance Gate on PR #105's test event; the workflow explicitly checked out `main @ 8003d75e0ab38edfe6c624e0f8ab082d6ca2f177` into a detached worktree for its retrospective baseline run. This is exact-main baseline evidence, not a claim that every other workflow ran on main.
- PR #105 candidate head for supplementary evidence: `c12e6ac5192be89026fb09dd9670b3013751bf65`.

## Required workflow evidence

| Workflow | Run ID | Conclusion | Notes / artifact |
|---|---:|---|---|
| A0a Governance Gate | `52804671092` | SUCCESS | Exact-main baseline: **850 passed / 27 skipped / 1 warning**; PR #105 regression: 861 passed / 27 skipped / 1 warning; D6 PASS. Baseline artifact: `18264415298`. |
| A0b HTTP Status Policy | `52804671114` | SUCCESS | PR #105 candidate regression: 861 passed / 27 skipped / 1 warning; not an exact-main-only run. |
| A0c Source Provenance | `52804671166` | SUCCESS | PR #105 candidate regression: 861 passed / 27 skipped / 1 warning; not an exact-main-only run. |
| Unit 04 Connector Tests | `52804671161` | SUCCESS | PR #105 candidate unit04 and point-in-time connectivity jobs; connectivity is not continuity evidence. |
| Unit 06 Market Vision | `52804671111` | SUCCESS | PR #105 candidate: component 140 passed; integration 27 skipped; package 140 passed / 27 skipped; full regression 861 passed / 27 skipped; optional-live skipped. |
| B01 Acceptance Evidence (supplementary) | `52804671091` | SUCCESS | Unit 07 selected suite 167 passed; Unit 08 selected suite 157 passed. Not evidence of Units 01–06 acceptance. |

## Per-unit disposition

| Unit | Evidence on exact main baseline | Disposition |
|---|---|---|
| 01 Foundation | Included in A0a full deterministic baseline regression (850 passed / 27 skipped); no separate isolated count in this run. | VERIFIED IN REGRESSION ONLY — NOT RE-ACCEPTED |
| 02 Database | Migration/transaction tests included in A0a exact-main baseline; no destructive migration was run against production data. | VERIFIED IN REGRESSION ONLY — NOT RE-ACCEPTED |
| 03 Data Trust | Provenance and DataGate tests included in A0a exact-main baseline. | VERIFIED IN REGRESSION ONLY — NOT RE-ACCEPTED |
| 04 Connectors | Connector tests included in A0a exact-main baseline; supplementary Unit 04 job on PR #105 candidate succeeded. Live connectivity was point-in-time only. | PARTIAL — NOT RE-ACCEPTED |
| 05 Stream Engine | Deterministic stream tests included in A0a exact-main baseline. Optional live checks remain skipped. | PARTIAL — TICKER SCOPE ONLY; NOT RE-ACCEPTED |
| 06 Market Vision | Deterministic tests included in A0a exact-main baseline. Supplementary PR #105 candidate Unit 06 run: 140 component tests passed; 27 integration tests skipped; optional-live skipped. | PARTIAL — SELECTED FAMILIES ONLY; NOT RE-ACCEPTED |

## Counting and claim rules

- Exact-main full deterministic baseline: **850 passed / 27 skipped / 1 warning**.
- The 27 skipped optional-live checks are UNVERIFIED, never PASS.
- PR #105 candidate regression counts are kept separate from exact-main baseline counts.
- Point-in-time connectivity does not prove continuity or production availability.
- This record is revalidation evidence, not a substitute for each unit's owner acceptance.
- The acceptance matrix records revalidation status only; no unit 01–06 is promoted to ACCEPTED by this record.
