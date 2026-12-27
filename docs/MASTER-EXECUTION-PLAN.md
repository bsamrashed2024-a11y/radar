# Radar — Master Execution Plan
> This plan governs sequencing. It does not mark planned work as implemented.

## 0. Entry gates
1. Read `RADAR-MASTER-BLUEPRINT.md`, `SPECS-LOCKED.md`, `AI-AGENT-HANDBOOK.md`, `EXECUTION-LEDGER.md` and relevant ADR/unit spec.
2. Fetch the current protected baseline SHA and PR head SHA. Never assume yesterday's SHA remains current.
3. Confirm the task is additive and within approved scope.
4. Identify data contracts, migrations, frontend/API impact, privacy/cost impact and tests before coding.
5. If a required decision/spec is missing, stop and mark BLOCKED rather than guess.

## 1. Approved macro-sequence
| Group | Scope | Gate |
|---|---|---|
| A0 | Governance baseline and protection gates | Governance checks, clean diff, traceability, tests |
| A | Units 01–06 | Unit 01 BLOCKED pending standalone spec; Units 02–06 require their own acceptance evidence |
| B/C | Units 07–10 | Acceptance matrices and dependencies first |
| D/E | Units 11–17 | Acceptance matrices and dependencies first |
| F1/F2 | Units 18–20 | Acceptance matrices and dependencies first |
| G | FastAPI/API, UI, Radar AI, alerts | End-to-end API/UI/AI/alert capability and platform proof |
| H | Units 24–26 | Acceptance matrices, regression and final operational readiness |

**Do not invent missing unit titles or assume sequence gaps are errors.** Import the approved unit catalogue from the historical specifications and preserve exact titles, scope and dependencies.

## 2. Required artifacts before each unit
- Standalone unit specification: objective, in-scope/out-of-scope, dependencies, data contracts, interfaces, error behavior, security/cost/privacy constraints.
- Acceptance matrix: requirement ID, test case, expected result, evidence path, status.
- ADRs for architecture/provider/source/contract decisions.
- Source register: provider, endpoint/product, terms, auth, quota, attribution, cadence, delay, units, geographic restrictions, known failures and tier.
- Data lineage and point-in-time/vintage policy where applicable.
- Migration and rollback plan for persistence changes.
- Baseline compatibility plan and regression tests.
- Documentation update and execution-ledger entry.

## 3. Mandatory unit completion evidence
A unit is not COMPLETE until all applicable gates pass:
1. Specification approved and traceable to user requirements.
2. Implementation reviewed against the spec.
3. Unit/component tests pass.
4. Deterministic integration tests pass; MOCK/TEST_FIXTURE clearly identified.
5. Package/acceptance tests pass.
6. Full regression passes against protected baseline.
7. Live provider tests pass when the unit claims real provider connectivity; otherwise status remains UNVERIFIED.
8. Browser/device tests pass for UI/PWA/notifications where claimed.
9. Security, privacy, cost and license/attribution review pass.
10. Reports and exact commit SHA are retained; no unexplained skips.
11. Before/after diff and compatibility statement reviewed.
12. User approval recorded for any merge or breaking change.

## 4. Evidence levels (never conflate)
- L0 SPECIFIED: requirement exists on paper.
- L1 IMPLEMENTED: code exists and has been reviewed.
- L2 DETERMINISTIC_TESTED: unit/mock/package/regression evidence passes.
- L3 PROVIDER_VERIFIED: live provider request validated with current timestamp and safe redacted evidence.
- L4 PLATFORM_VERIFIED: real browser/device/OS behavior verified.
- L5 ACCEPTED: user-approved acceptance/merge gate.
A task may have different levels for different capabilities. Skipped tests do not raise evidence level.

## 5. Baseline and regression protection
- Compare every PR against its declared base SHA and protected main baseline.
- Reject unrelated file changes, unexpected deletions, generated artifacts, secrets and accidental lockfile churn.
- Preserve prior accepted behavior; additive migrations and compatibility tests required.
- Do not rewrite Git history or force-push.
- Keep PRs reviewable and focused. Docs-only changes should not silently bundle unrelated feature code.
- Report changed paths, insertions/deletions, tests, skipped reasons and remaining risks.

## 6. Current known work snapshot (2026-12-25)
- Main baseline recorded in this documentation branch: `c8f2a713516c9b987d29a58334aaa54f14a5a22f`.
- PR #9 Unit 06 combined candidate head: `2d80c803efb7a6e9cedcd1d483390475a8764e1f`; open/draft/unmerged.
- PR #9 deterministic manual run #51856326295 passed component, integration, package and full regression; optional-live was skipped. Therefore live EIA/FRED/Goldprice validation remained UNVERIFIED at that run.
- A subsequent manual run #51856979472 was observed queued/in progress at time of last check; do not mark its result until re-fetched.
- PR #10 docs-only consistency follow-up was reported redundant in content after its correction was included in PR #9; it remained open/draft and based on an older snapshot at last inspection. Do not close automatically.
- PR #7 metals and PR #8 EIA weekly are predecessor/review history; PR #6 and A0a/A0b/A0c work are historical context. Preserve links and statuses in ledger after refreshing live state.
- Unit 04 point-in-time probe on PR #9 head: REST 7/10, WebSocket 9/10, StreamEngine first ticker adapters 9/10. Binance 451/WS unavailable/adapter timeout; Bybit REST 403 while WS/ticker passed; Kraken REST 200 but invalid payload while WS/ticker passed; remaining seven exchanges passed tested probes. This is point-in-time evidence only.

## 7. Final release gates
- Full acceptance matrix and traceability closure.
- Data provenance, freshness, coverage, calibration, point-in-time and source-license checks.
- AI hallucination/uncertainty and provider-fallback tests.
- Alert delivery matrix across browsers/devices and app states.
- Accessibility, Arabic RTL/English LTR, mobile performance and offline behavior.
- Security/privacy review, secret scanning, dependency/license review.
- Cost report proving no unapproved paid dependency/service.
- Backup/restore, incident response, monitoring and operational runbook.
- User review and explicit approval before merge/release.

## Detailed multi-file batch execution protocol

### Fixed documentation inventory
The target is exactly 32 documentation files: six shared reference documents plus 26 unit specifications (one per unit). Do not create a 33rd planning/specification file without explicit owner approval. Each unit file retains its own scope and acceptance contract.

### Batch workflow
1. Fetch the current branch head and each target file's latest blob SHA.
2. Read the complete current contents and recover relevant historical requirements before editing.
3. Define batch boundary, dependencies, target files, expected outputs and verification checks.
4. Update several related files in one batch, preserving valid prior content and decisions.
5. Perform sequential writes to repository contents; never race updates to the same path.
6. Record resulting commit/blob SHAs and update the ledger.
7. Compare branch against base; verify only intended files changed, file count remains 32, links/IDs resolve and cross-file requirements agree.
8. Keep the PR draft until historical reconciliation and owner review are complete.

### Planned batches
- Batch 1: six shared reference documents, reviewed together.
- Batch 2: unit specifications 01–06.
- Batch 3: unit specifications 07–12.
- Batch 4: unit specifications 13–18.
- Batch 5: unit specifications 19–26.
- Batch 6: cross-document consistency, inventory/count audit, traceability closure and AI handover simulation.
These are work batches, not claims that exact unit titles/scopes have already been recovered. If historical scope is missing, mark HISTORICAL_RECOVERY_REQUIRED; never guess.

### Mandatory structure of each unit specification
Each unit file must define:
1. Unit ID, exact title, purpose, scope and non-goals.
2. Historical user requirements, decisions and evidence references.
3. Dependencies, upstream contracts and downstream consumers.
4. Inputs, outputs, schemas, units, identifiers and versioning.
5. Components/services/modules and responsibilities.
6. API, event and data contracts; state transitions and error semantics.
7. Provider/source matrix, licensing, cost, quotas, delays and coverage.
8. Data quality, provenance, freshness, trust and missing-data behavior.
9. Security, privacy, permissions, secrets and audit requirements.
10. UI surfaces and every user action/state, where applicable.
11. Algorithms/formulas, assumptions and reproducibility requirements.
12. Deterministic, contract, integration, regression and optional live tests.
13. Acceptance criteria, observable evidence and exact commands/workflows.
14. Failure modes, recovery, rollback and operational monitoring.
15. Per-capability status: PLANNED, IMPLEMENTED, TESTED, PROVIDER_VERIFIED, PLATFORM_VERIFIED, COMPLETE, BLOCKED or UNVERIFIED.
16. Open questions and owner decisions.

### Global implementation gates
- A — Specification: contracts reviewed; no unresolved blocking ambiguity.
- B — Implementation: additive diff, review, migration safety and cost/secret checks.
- C — Deterministic verification: tests and reports on exact SHA.
- D — Provider verification: only when explicitly enabled and credentials/quotas permit; skipped is not passed.
- E — Platform verification: actual browser/device evidence for UI claims.
- F — Release: explicit owner approval; no automatic merge/deploy.

Independent research/spec drafting may run in parallel. Shared contracts, migrations, overlapping files and sequential repository writes must be coordinated. Never claim a workflow was dispatched unless a permitted tool actually did so.


## Verified current snapshot — Unit 06 closeout (2026-12-26)

The historical snapshot in section 6 is intentionally retained; it describes the earlier state when this plan was first written. The following is the later verified state:

- Current main after Unit 06 PR #12: 7d89e9ea920da195dad0663a4a5b6b7e09482bed.
- Unit 06 source-ingestion PR #9: tested head 39c906ac3e4c5ba7b473ccc109e8710f1e6f31b7; squash-merged as 4b2812a98c0f170a3b51113bcef9225f9a476040.
- Unit 06 home-screen metals PR #12: tested head 42abe7aec9046985f2006384f8bf27bc698a9378; squash-merged as 7d89e9ea920da195dad0663a4a5b6b7e09482bed.
- Unit 06 deterministic, integration, package and full-regression checks passed on the exact tested heads; provider and browser evidence is recorded in EXECUTION-LEDGER.md and UNIT-06-MARKET-VISION.md.
- The Pages deployment workflow on main for merge commit 7d89e9e... completed success (run 51904105384).
- Implementation for the recovered bounded Unit 06 scope is COMPLETE. Coverage is still PARTIAL and source freshness/revision limitations remain; consult the Unit 06 specification and data-source register.
- The new standalone Unit 06 specification is part of the six-reference-plus-26-unit documentation plan. It is on the open documentation PR branch pending review; no docs PR merge is implied by this status update.

### Updated sequencing gate
Unit 06 implementation may be treated as closed for its bounded, documented scope. Do not infer that Units 01–05 are all complete or that Unit 07 may start automatically: the approved sequence still requires each prior unit's own standalone specification, dependency checks and acceptance evidence. Unit 01 remains BLOCKED until its standalone specification is recovered and approved.


## Blocking deployment finding — Unit 06 public price cards (2026-12-26)

The successful main Pages workflow is not an end-to-end backend deployment. The static workflow uploads only ./frontend, while the price widget calls /api/v1/markets/metals/spot/{symbol}, a route served only by FastAPI in backend/radar/api.py. GitHub Pages cannot execute this Python backend. CI Playwright validation ran against the FastAPI-served application, not the public Pages origin.

Accordingly, Unit 06 source-ingestion and FastAPI/UI code are implemented and tested, and static frontend publication succeeded, but public price-card availability remains BLOCKED / NOT VERIFIED. Do not close Unit 06's public-release gate until the owner approves a FREE-FIRST backend hosting/routing choice, the backend is deployed, frontend routing is configured, and live API plus real-browser tests pass against the public origin. No paid hosting, direct-provider frontend bypass or new recurring cost may be introduced without explicit approval.


## Live execution checkpoint — 2026-12-27

Current main is `618bb10a735c80f0284200bdf6aaeecb442be908`. PR #35 (`fix/b01-utc-timestamp-writer-validation`) is open, non-draft and mergeable at exact head `43c042a95938e2076c53479af0ef0d08b78e3a55`. A0a, A0b, A0c and Unit 04 exact-head workflows succeeded (runs 52052095261, 52052095270, 52052095285 and 52052095286). The retrieved exact-head workflow set did not include Unit 06 or B01-focused/full-regression evidence; these remain required before merge readiness. No merge performed.

Documentation PR #11 is stale relative to current main (20 ahead / 230 behind, diverged). Preserve its six reference docs and Unit 06 specification as source material, but carry them forward on a new branch based on current main. The 32-file target remains six references + 26 unit specifications. Exact titles/scope/dependencies for all 26 units are still a historical-recovery task; Unit 01 remains blocked pending its standalone spec. This plan does not claim that all 26 specs exist.


## Live execution checkpoint — 2026-12-27

Current main is `618bb10a735c80f0284200bdf6aaeecb442be908`. PR #35 (`fix/b01-utc-timestamp-writer-validation`) is open, non-draft and mergeable at exact head `43c042a95938e2076c53479af0ef0d08b78e3a55`. A0a, A0b, A0c and Unit 04 exact-head workflows succeeded (runs 52052095261, 52052095270, 52052095285 and 52052095286). The retrieved exact-head workflow set did not include B01-focused, Unit 06 or full-regression evidence; these remain required before merge readiness. No merge performed.

Documentation PR #11 is stale relative to current main (20 ahead / 230 behind, diverged). Preserve its six references and Unit 06 specification as source material, but carry them forward on a current-main-based branch. The 32-file target remains six references + 26 unit specifications. Exact titles/scope/dependencies for all 26 units are still a historical-recovery task; Unit 01 remains blocked pending its standalone specification. This plan does not claim that all 26 specs exist.
