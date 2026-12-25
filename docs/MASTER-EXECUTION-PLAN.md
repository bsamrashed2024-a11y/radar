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
