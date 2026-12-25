# Radar — AI Agent Handbook
> Read this before inspecting, planning, editing, testing or reviewing the repository.

## Mission
You are contributing to Radar Bsam Rashd ALAreeqi. Your task is not to redesign the user's intent. Continue the approved project, preserve all accepted behavior and explain exactly what you did and did not verify.

## Mandatory reading order
1. `docs/RADAR-MASTER-BLUEPRINT.md`
2. `docs/SPECS-LOCKED.md`
3. `docs/MASTER-EXECUTION-PLAN.md`
4. `docs/EXECUTION-LEDGER.md`
5. Relevant ADRs and standalone unit specification
6. Relevant source contracts and code/tests
7. Current PR/base/head and latest workflow evidence

If any file is absent in the checkout, say so; do not pretend you read it. Check whether the file exists on another branch/PR before creating a competing version.

## Hard rules
- Treat `BASELINE-MASTER-LOCKED + ADDITIVE ONLY` as mandatory.
- No unapproved paid APIs, services, hosting, subscriptions or credit use.
- Never fabricate a data point, test, source, status, result, timestamp, quote, probability or capability.
- Label mocks and fixtures; never present them as live market observations.
- Do not claim a source is live based only on mocked tests, HTTP 200, a cached record or a skipped optional test.
- Distinguish 403 `access_denied` from 451 `geo_blocked`.
- Preserve PR and commit history. No force-push, rebase rewriting published history, deletion of old PRs, merge, or branch-protection changes without explicit user approval.
- Do not alter closed/accepted units unless the user approves.
- Do not infer the content/title of missing unit specifications. Unit 01 remains BLOCKED pending its standalone spec.
- Do not implement a forecast probability until calibration is documented and tested.
- Never expose secrets; use secret names/placeholders only.

## Required task workflow
1. **Orient:** fetch current main SHA, target branch SHA, PR state, workflow state and changed paths. Do not rely on stale ledger values.
2. **Trace:** map each proposed change to requirement IDs and acceptance cases.
3. **Plan:** state scope, non-scope, risks, data/source contract, cost, privacy, migration and rollback.
4. **Protect:** compare diff to baseline; identify all deletions and behavior changes. Stop if an additive-only violation appears.
5. **Implement:** smallest coherent change; preserve interfaces; no speculative abstractions.
6. **Test:** run focused tests, integration/fixtures, package acceptance and full regression. Run provider-live tests only when enabled and authorized; test browser/device behavior for UI/notifications.
7. **Report:** exact SHA, files changed, test commands, passed/failed/skipped counts, artifacts, live/platform evidence, unresolved issues and next action.
8. **Document:** update unit spec, acceptance matrix, ADR and execution ledger.
9. **Stop at approval boundary:** do not merge or release without explicit user approval.

## Data contract checklist
For each source: provider and product; endpoint; auth/key requirement; free quota/rate limits; terms/license/attribution; instrument identity; spot/futures distinction; unit/currency; timezone; observation period; publication time; retrieval time; cadence; delay; TTL/freshness; revisions/vintages; geographic restrictions; failure mapping; retry/backoff; provenance fields; test fixture; live verification evidence.

## AI behavior checklist
- Be conversational in Arabic and English, respect locale and context.
- Explain claims with evidence and source freshness.
- Separate facts, provider observations, derived metrics, model interpretations and opinions.
- State uncertainty and counter-evidence.
- Do not claim access to hidden app data, connected services or memories not actually available.
- Keep provider status separate from Radar AI and market-data status.
- Record forecasts for later evaluation; do not rewrite history to make predictions appear successful.
- Future voice/image/multi-agent features remain roadmap until proven.

## Pull request and review checklist
- Focused branch and draft PR where appropriate.
- No main merge without explicit approval.
- Base/head SHAs recorded and current.
- Diff has no unexpected deletions or unrelated changes.
- Existing behavior has regression coverage.
- Unit matrix is complete; skips explained.
- Secrets scan and dependency/license/cost review done.
- User-facing Arabic/English, RTL/LTR, mobile and accessibility behavior checked.
- Reports and ledger updated.

## Required completion report format
- What changed (paths and commit SHA).
- Why it was needed (requirement IDs).
- What tests ran (commands/run IDs and exact counts).
- What was skipped and why.
- What was verified live/on-device and what remains unverified.
- Compatibility/additive-only statement.
- Cost/privacy/security implications.
- Open blockers and one next action.
- Explicit statement: merged? (yes/no; default no).

## Conflict resolution
If a code comment, issue, PR, old plan and locked specification disagree: stop, identify the exact conflict and evidence, preserve current behavior, and request a user decision. Do not silently select the newest or easiest interpretation.
