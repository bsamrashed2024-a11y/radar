# Units 01–06 — Revalidation Record

**Status:** REVALIDATED ON EXACT MAIN BASELINE — LIMITED EVIDENCE; NO UNIT RE-ACCEPTANCE IS IMPLIED.
**Policy:** This record establishes regression evidence only. A skipped test is UNVERIFIED, never PASS. Unit-specific owner acceptance remains separate.

## Exact main head

- Revalidated main head: `faf4dc654b55fd21ad0287b20086d41e5d65540a` (PR #105 merge commit; includes B02 #87 and B01 read-only API/PWA completion).
- Date: 2026-12-30.
- Exact-main evidence was executed by A0a Governance Gate run `52806643285` on PR #97's test event. The workflow explicitly checked out `main @ faf4dc654b55fd21ad0287b20086d41e5d65540a` into a detached worktree for its retrospective baseline run. This is exact-main baseline evidence; other workflow runs below are supplementary PR-candidate evidence.
- Supplementary PR candidate head: `6023dc6404a44f613a989ade033201fb33670784` (B03 branch rebased onto latest main).

## Required workflow evidence

| Workflow | Run ID | Conclusion | Notes / artifact |
|---|---:|---|---|
| A0a Governance Gate | `52806643285` | SUCCESS | Exact-main baseline: **861 passed / 27 skipped / 1 warning**; PR #97 regression: 895 passed / 27 skipped / 1 warning; D6 PASS. |
| A0b HTTP Status Policy | `52806643233` | SUCCESS | PR #97 candidate regression: 895 passed / 27 skipped / 1 warning; not an exact-main-only run. |
| A0c Source Provenance | `52806643314` | SUCCESS | PR #97 candidate regression: 895 passed / 27 skipped / 1 warning; not an exact-main-only run. |
| Unit 04 Connector Tests | `52806643303` | SUCCESS | PR #97 candidate unit04 and point-in-time connectivity jobs; connectivity is not continuity evidence. |
| Unit 06 Market Vision | `52806643331` | SUCCESS | PR #97 candidate: component 140 passed; integration 27 skipped; package 140 passed / 27 skipped; full regression 895 passed / 27 skipped; optional-live skipped. |
| B01 Acceptance Evidence (supplementary) | `52806643242` | SUCCESS | PR #97 candidate: Unit 07 selected suite 167 passed; Unit 08 selected suite 157 passed. Not evidence of Units 01–06 acceptance. |

## Per-unit disposition

| Unit | Evidence on exact main baseline | Disposition |
|---|---|---|
| 01 Foundation | Included in A0a exact-main full deterministic baseline regression (861 passed / 27 skipped); no separate isolated count in this run. | VERIFIED IN REGRESSION ONLY — NOT RE-ACCEPTED |
| 02 Database | Migration/transaction tests included in A0a exact-main baseline; no destructive migration was run against production data. | VERIFIED IN REGRESSION ONLY — NOT RE-ACCEPTED |
| 03 Data Trust | Provenance and DataGate tests included in A0a exact-main baseline. | VERIFIED IN REGRESSION ONLY — NOT RE-ACCEPTED |
| 04 Connectors | Connector tests included in A0a exact-main baseline; supplementary Unit 04 job on PR #97 candidate succeeded. Live connectivity was point-in-time only. | PARTIAL — NOT RE-ACCEPTED |
| 05 Stream Engine | Deterministic stream tests included in A0a exact-main baseline. Optional live checks remain skipped. | PARTIAL — TICKER SCOPE ONLY; NOT RE-ACCEPTED |
| 06 Market Vision | Deterministic tests included in A0a exact-main baseline. Supplementary PR #97 candidate Unit 06 run: 140 component tests passed; 27 integration tests skipped; optional-live skipped. | PARTIAL — SELECTED FAMILIES ONLY; NOT RE-ACCEPTED |

## Counting and claim rules

- Exact-main full deterministic baseline: **861 passed / 27 skipped / 1 warning**.
- PR #97 candidate full regression: **895 passed / 27 skipped / 1 warning**; do not transfer this count to main.
- The 27 skipped optional-live checks are UNVERIFIED, never PASS.
- Point-in-time connectivity does not prove continuity or production availability.
- This record is revalidation evidence, not a substitute for each unit's owner acceptance.
- The acceptance matrix records revalidation status only; no unit 01–06 is promoted to ACCEPTED by this record.


## 2026-12-30 — Revalidation after PR #108 (current main)

- Current main head after PR #108: `b14783c855defdca7523abe235d64a1379529a8f`.
- This section supersedes the earlier `faf4dc654b55fd21ad0287b20086d41e5d65540a` entry as the latest-main pointer only; all historical run records above are retained unchanged.
- Exact-main Unit 04, Unit 06 and B01 workflow_dispatch runs on `b14783c855defdca7523abe235d64a1379529a8f`: **NOT YET EXECUTED / NO RUN IDs AVAILABLE** at the time this record was prepared. The available GitHub integration cannot dispatch these workflows.
- A0a retrospective exact-main evidence is also pending for this head. Earlier A0a run `52817301284` checked out baseline `366e4e27cea41dfe4f9b903a8c8a30a8deaad1fc`, not the current head, and must not be represented as current-main evidence.
- Therefore no current-head pass/skip/warning counts or artifacts are claimed. Units 01–06 remain regression-revalidated / partial only, **NOT newly owner-accepted**.
- The 27 optional-live checks remain SKIPPED / UNVERIFIED in the last evidenced suites; no continuity or production availability claim is made.
- Required next evidence: manually dispatch Unit 04 on `main`; Unit 06 on `main` with `run_live=false`; optionally B01 Scheduled Health on `main`; then obtain A0a exact-main retrospective evidence on a PR candidate based on this head. Record each run ID, exact SHA, conclusion, pytest counts, D6 result and artifact IDs before updating this docket.


## 2026-12-30 — A0a exact-main retrospective evidence after PR #108

- A0a Governance Gate run: [52819356957](https://github.com/bsamrashed2024-a11y/radar/actions/runs/52819356957) — **SUCCESS**.
- PR candidate branch/head: `docs/revalidate-01-06-after-pr108` / `fb999b478da054c37a4c5035c304ab9a8a35dc06`; event base and exact retrospective checkout: `b14783c855defdca7523abe235d64a1379529a8f`.
- D6 change-control guard: **PASS**, compared `b14783c855defdca7523abe235d64a1379529a8f...fb999b478da054c37a4c5035c304ab9a8a35dc06`.
- Exact-main baseline pytest: **897 passed / 27 skipped / 1 warning** (71.71s).
- PR candidate deterministic regression pytest: **897 passed / 27 skipped / 1 warning** (71.39s).
- Artifacts: `a0a-main-baseline-report` ID `18269423005`; `a0a-regression-report` ID `18267899963`.
- This resolves the A0a exact-main evidence pending item above. It does **not** replace the still-pending dedicated Unit 04, Unit 06 or B01 workflow_dispatch runs. The 27 optional-live checks remain SKIPPED / UNVERIFIED. Units 01–06 remain regression-revalidated / partial only and are **NOT newly owner-accepted**.
