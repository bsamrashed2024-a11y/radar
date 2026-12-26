# D6 — Exceptions and Change-Control Register

**Rule:** No exception is implicit. Each exception needs a number, rationale, affected files, evidence, approval reference, rollback, and closure status.

| ID | Decision / exception | Scope | Approval reference | Evidence / rollback | Status |
|---|---|---|---|---|---|
| D6-001 | HTTP classification is directional and non-interchangeable: `403 → access_denied`; `451 → geo_blocked` only when the response/evidence explicitly establishes geographic restriction. Never infer `geo_blocked → ok` without an independent successful source check. | A0b health/status policy and market engine; forward-only SQLite migration `005_access_denied_source_status.sql`; migrations `001–004` remain immutable. PR #14 contains the proposed C-01 implementation and remains separate/unmerged. | Project-owner decision recorded in conversation; migration sequence `005` is resolved after the PR #3 numbering conflict. | Deterministic transition and SQLite integration evidence in PR #14; rollback only by a new forward migration or disabling the affected write path, never by editing `001–004`. | Decision approved; implementation proposed in PR #14, pending independent review/merge |
| D6-002 | External Markets must use a separate provenance/freshness/identity gate from crypto DataGate | Later A0c / external market pipeline | Project owner approved in conversation; ADR required before implementation | Source-tier, TTL, stale/future/identity tests; disable external writes if gate unavailable | Approved in principle; not implemented |
| D6-003 | Unit 06 workflow references missing test files at measured baseline | CI workflow and backend tests | Baseline finding, not an implementation exception | Add/repair tests only after scope review; do not mark absent tests as passed | Open |
| D6-004 | Main full-regression run reports 338 passed, but run SHA is not independently exposed by retrieved job payload | Baseline evidence qualification | ADR-0001 | Re-run against exact main SHA when a supported dispatch/push route is available | Open |
| D6-005 | A0a GitHub connector can create branch/files but does not expose local shell or workflow_dispatch action | Execution environment | ADR-0001 | Record only verified remote operations; no fabricated local status or test result | Open |

## D6 review checklist for every batch

- [ ] Only approved paths changed; additive-only compatibility preserved.
- [ ] No secrets, tokens, API keys, or keyed URLs in diff, tests, artifacts, or logs.
- [ ] No new paid dependency, service, hosting, or subscription without approval.
- [ ] No edits to migrations 001–004; new migrations are forward-only and ADR-approved.
- [ ] No unauthorized source-status writes or default LIVE claims.
- [ ] No test skip, missing file, 403, 404, 451, or provider outage counted as PASS.
- [ ] Evidence tied to exact commit SHA and command.
- [ ] Rollback and operational impact documented.
- [ ] No merge to main or force push.

## Closure rule

Close an exception only after evidence is linked and the acceptance conditions are met. Never delete a closed exception; append the closure evidence.
