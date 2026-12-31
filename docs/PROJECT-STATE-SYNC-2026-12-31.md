# Project State Synchronization — 2026-12-31

**Purpose:** one auditable checkpoint showing the verified repository position, what is merged, what is accepted within a limited scope, what remains open, and the next safe starting point.

**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY; FREE-FIRST STUDENT MODE.
**Verified main HEAD:** `b14783c855defdca7523abe235d64a1379529a8f` (after PR #108).
**This checkpoint is documentation only.** It does not change runtime code, unit scope, or owner acceptance decisions.

## 1. Merged baseline

| PR | Result | Scope / boundary |
|---|---|---|
| #87 | MERGED | Units 10 and 13: deterministic indicators and timeframe engine. Acceptance is limited; 10m is derived only. |
| #97 | MERGED | Units 15–17 deterministic news/macro/event domain and SQLite foundations, migration 009. Limited-scope acceptance only; not complete provider ingestion or product integration. |
| #101 | MERGED | PWA service-worker registration fix. |
| #105 | MERGED | B01 read APIs, readiness and legal disclosure. API readiness is not proof of full data-source coverage or continuous LIVE service. |
| #107 | MERGED | Migration 010: additive composite observation indexes and liquidation-provider identity index. |
| #108 | MERGED | Governance documentation recording PR #107 and preserving scope boundaries. |

## 2. Acceptance state — interpret the latest dated append-only decision

The dated limited-scope acceptance entries in the individual records supersede their earlier introductory status lines for the accepted scope only. The introductory lines are retained historical text and must not be read as the current decision.

| Units | Current decision | Explicit exclusions / limits |
|---|---|---|
| 07 | ACCEPTED — LIMITED SCOPE | Binance/Bybit/OKX SPOT fixture profiles only; no LIVE/SUPPORTED/CONTINUOUS claim. |
| 08 | ACCEPTED — LIMITED SCOPE | Binance USD-M raw/partial metric scope only; leverage and excluded capabilities remain out of scope. |
| 10 | ACCEPTED — LIMITED SCOPE | 127 focused tests; no LIVE/API/UI acceptance. |
| 13 | ACCEPTED — LIMITED SCOPE | 30 focused tests; 10m derived only. |
| 15 | ACCEPTED — LIMITED SCOPE | Deterministic domain/storage foundation and migration 009; no scheduled/full live ingestion, complete terms/entity coverage, API/UI integration or continuity. |
| 16 | ACCEPTED — LIMITED SCOPE | As-of/vintage and release foundation; no complete macro catalog, provider/calendar ingestion or continuity. |
| 17 | ACCEPTED — LIMITED SCOPE | Event evidence/state/revision foundation; no full source ingestion, entity resolution, API/UI integration or continuity. |

No limited-scope acceptance expands automatically because later PRs add adjacent infrastructure.

## 3. Units 01–06 current-main revalidation

PR #109 (`docs/revalidate-01-06-after-pr108`) is OPEN and DRAFT, based on the exact main head above. It is six commits ahead and zero behind.

- Its A0a candidate run `52820424401` completed SUCCESS on candidate head `3306f3fe438ca966d08f976cf4eb9d527b736fef`.
- The PR description records D6 PASS and exact-main baseline/candidate regression as 897 passed / 27 skipped / 1 warning.
- The dedicated Unit 04, Unit 06 and B01 workflow_dispatch evidence is still outstanding on current main.
- The 27 optional-live checks remain SKIPPED / UNVERIFIED.
- Units 01–06 are not newly owner-accepted by this revalidation.

Therefore PR #109 is not a completed revalidation and must not be merged as if the remaining gates had passed.

## 4. Open specification work — not runtime completion

| PR | Package | Current status | Required synchronization |
|---|---|---|---|
| #94 | B04 — Units 11–12 | CLOSED — SUPERSEDED; stale base and bundled already-merged B02 files | Use clean replacement PR #111 only. |
| #98 | B06 — Units 14, 18, 19 | OPEN / DRAFT; based on main | Review dependencies and align contracts with merged B02/B03/B01 foundations before implementation. |
| #99 | B07 — Units 21–23 | OPEN / DRAFT; based on main | Align UI/API, AI and alert contracts with current API/readiness and truthful status semantics. |
| #100 | B08 — Units 24–26 | OPEN / DRAFT; based on main | Align verification, security and delivery gates with current repository workflows and FREE-FIRST constraints. |

These PRs are specification artifacts. Their existence does not mean the units are implemented, tested, accepted or ready to merge.

## 5. Known documentation consistency issue

The top-level rows for Units 15–17 in `docs/ACCEPTANCE-MATRIX.md` still show older pending wording, while each unit's append-only record contains a later owner-approved limited-scope acceptance entry after PR #97. The opening status lines in the three individual acceptance records also retain older wording.

This is a documentation reconciliation task, not a reason to erase history or broaden acceptance. The next documentation change should update the matrix's current-status summary and add an explicit dated supersession note to each record while preserving all historical entries.

## 6. Safe next execution order

1. Finish PR #109's dedicated Unit 04, Unit 06 and B01 current-main evidence; keep skipped optional-live tests unverified.
2. Reconcile the Unit 15–17 matrix and record headers using append-only status notes, with exact accepted boundaries unchanged.
3. Synchronize PR #94 from its stale base to current main and review B04 dependencies.
4. Review and synchronize #98, #99 and #100 against the merged code and the current unit dependency map.
5. Start runtime implementation only from a reviewed, current-main specification and in dependency order. Keep implementation, evidence, owner acceptance and merge as separate gates.



## 8. B04 clean synchronization follow-up

- PR #111 (`docs(B04): transplant Units 11–12 onto current main`) is the clean replacement specification branch based on the verified post-PR-108 main SHA.
- It carries only Unit 11/12 specifications and a dated unit-map note; the stale PR #94 branch's 71-commit divergence and bundled B02 runtime files are deliberately excluded.
- PR #94 remains the historical draft and must not be used as the implementation base. PR #111 remains DRAFT / NOT MERGED / SPECIFICATION ONLY.

## 7. Handoff pointer

**Last verified repository baseline:** `main @ b14783c855defdca7523abe235d64a1379529a8f`.
**Immediate active docket:** PR #109 (Units 01–06 revalidation; incomplete).
**Next documentation cleanup:** Units 15–17 acceptance matrix/status wording.
**Do not start from:** stale pre-PR-108 baselines or old PR #94 base.
**Never infer:** LIVE, continuous availability, complete provider coverage, full unit acceptance, or merge from a green aggregate CI run alone.


## 9. Active Unit 15 implementation after checkpoint creation

- PR #112 is the current additive Unit 15 implementation docket, based on the same verified main SHA.
- Its exact branch head is tracked by the PR; the latest recorded implementation includes migration 011, explicit per-source terms/access review, invalidation of prior approval after endpoint/type/terms changes, and bounded RSS/Atom batch ingestion with idempotent persistence.
- CI is in progress on the recorded head; do not infer pass or closure until all exact-head jobs complete.
- PR #110 has been synchronized with the PR #112 documentation entries to avoid overwriting its acceptance/ledger notes when these PRs are merged in sequence.


## 10. Superseded PR closure

- PR #94 was closed as **SUPERSEDED / NOT MERGED** on 2026-12-31. Its stale branch is no longer an active work docket.
- Clean replacement PR #111 remains the only active Unit 11/12 specification review branch.


## 11. Active B03 follow-on implementation dockets

- PR #112: Unit 15 source access governance and bounded RSS/Atom batch ingestion; exact-head CI has A0a/A0b/A0c, Unit 04 and B01 SUCCESS, with Unit 06 full regression completing; limited Unit 15 closure is not claimed.
- PR #113: Unit 16 immutable versioned macro series registry and append-only access reviews; stacked on PR #112 branch. Exact-head CI is pending until dependency synchronization/merge.
- PR #114: Unit 17 versioned event/news evidence links and conservative public-context redaction layer; stacked on PR #113 branch. Exact-head CI is pending.
- Dependency order is #112 → #113 → #114. Do not merge out of order or treat any of these partial increments as full Unit 15/16/17 closure.
