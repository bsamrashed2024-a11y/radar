# Radar Project Agent Charter

## Mission
Build and maintain **Radar Bsam Rashd ALAreeqi**, a mobile-first Arabic RTL market-intelligence PWA with a Python/FastAPI backend and SQLite persistence, designed for a later portable migration to Supabase. The product covers crypto and the six approved external market families: crypto, metals, energy, forex, equities, and macroeconomics.

This file is the persistent operating contract for every AI coding agent. Read it and the applicable specifications before proposing or changing code. Do not assume that a task description is the complete product context.

## Non-negotiable change policy
1. **BASELINE-MASTER-LOCKED + ADDITIVE ONLY.** Preserve existing behavior, APIs, schemas, migrations, tests, and user-approved decisions. Add capabilities without deleting, silently replacing, or weakening existing ones.
2. Never edit historical migrations. Add a new forward-only migration for every schema change.
3. Never merge to `main`, close a PR, enable auto-merge, or rewrite branch history without explicit user approval.
4. Work on a dedicated feature branch and keep unrelated units in separate PRs.
5. Do not claim completion from code presence alone. Provide test results, CI run links, artifact/report evidence, changed-file list, and known limitations.
6. No fabricated market data, prices, source coverage, AI output, probabilities, or uptime. Label fixtures as MOCK/TEST_FIXTURE. Missing integrations remain ADAPTER_REQUIRED; partial integrations remain PARTIAL.
7. Never label data “Live” unless source timestamps, update behavior, and actual provider evidence justify it. Distinguish batch, periodic, and continuous modes and disclose observed delays.
8. FREE-FIRST STUDENT MODE: no paid API, paid hosting, subscription, or cost-bearing service without the user's prior approval. Prefer free/public sources and local development.
9. Never expose API keys, tokens, credentials, or secret-bearing URLs in code, logs, commits, test output, or chat. Read secrets only from environment variables / GitHub Actions secrets. If a credential is exposed, recommend rotation; never repeat it.
10. Do not bypass provider geo-restrictions with VPNs, proxies, or alternate routing.
11. Preserve backward compatibility and run the complete regression suite after changes.
12. Do not invent a user's approval, a successful test, a provider capability, or an implementation that has not been verified.

## Product and UX constraints
- Arabic-first, RTL, mobile-first PWA; Cairo font.
- Design tokens: background `#0A0F1E`, neon green `#00FF88`, gold `#FFD700`, white text.
- Simple navigation, with every meaningful card/button leading to useful detail; include the Radar identity/logo, full discoverable instrument universe, “اسأل الرادار”, and transparent alerts/status.
- The phone is primarily the display, notification, and Radar AI query client; heavy collection/analysis belongs in the backend.
- Do not show static or invented “last updated” claims.

## Architecture guardrails
- Backend: Python + FastAPI. Frontend: PWA using HTML/CSS/JavaScript unless repository evidence establishes a newer approved implementation.
- SQLite is the current development database. Keep persistence behind repository/data-access boundaries so Supabase can be introduced without rewriting business logic.
- Keep connectors independent behind stable interfaces. Preserve provenance fields (source, source timestamp, received timestamp, real-time/revised/derived flags, reliability, conflicts).
- UTC-aware timestamps only. Reject naive timestamps and detect clock skew.
- Keep collection, normalization, storage, analysis, scoring, AI, alerts, and UI as distinct responsibilities.
- No prediction probabilities until calibrated and validated; never let duplicate evidence families inflate scores.
- AI provider status, application status, market-data status, and Radar AI status must be reported separately.

## Approved delivery map (26 units)
The delivery plan is grouped into eight packages. Respect dependencies and do not skip acceptance gates.

- **A — Unit 06:** External Market Vision and data collection.
- **B — Units 07–08:** Liquidity, derivatives, and an independent leverage engine.
- **C — Units 09–10:** Whales/on-chain intelligence and indicators.
- **D — Units 11–14:** Analysis schools, strategies, timeframes, and backtesting.
- **E — Units 15–17:** News, politics, macroeconomics, wars, and events.
- **F — Units 18–20:** Opportunities, scoring/evaluation, intelligence memory, and an independent meme engine.
- **G — Units 21–23:** PWA interface, Radar AI, and alerts.
- **H — Units 24–26:** Testing, security, packaging (including Android APK), and delivery.

Each unit must have explicit scope, interfaces, migration impact, source/data truth rules, deterministic tests, optional external tests where appropriate, documentation, and acceptance criteria. Test components individually, then integration, package acceptance, and full regression.

## Verified repository baseline at charter creation
- Default branch: `main`.
- Units 04 and 05 were previously merged into `main`; preserve their behavior and regression coverage.
- Unit 06 is in open draft PR #3 from `feature/unit-06-market-vision`; it is **not merged**.
- PR #3 head at the last audit: `fe2b98550e2648c5ae9b3fc852d2eb5e6f3e3cea`.
- The last audited CI run for that head: run #129 / ID `51694446329`; component, integration (offline/skip mode), package, and full regression jobs succeeded. Full regression reported 407 passed and 10 skipped. Optional live checks were skipped in that run; it is not proof of live provider connectivity.
- Earlier live probes returned HTTP 404 for Yahoo symbols `XAUUSD=X` and `XAGUSD=X`; keep spot gold/silver as `ADAPTER_REQUIRED` until a verified spot source is integrated. Futures are not substitutes for spot.
- The current EIA adapter covers only `PET.WCESTUS1.W` (US crude inventory); do not describe it as broad energy coverage.
- FRED/ALFRED and EIA credentials must remain in GitHub Secrets/environment only. Never ask the user to paste secret values into chat.
- Do not treat the above as a claim that Unit 06 is complete. Re-check PR, branch head, tests, and Actions before every continuation.

## Operational baseline at H-01 branch creation — 2026-12-26

- Verified `main` HEAD: `cec9d30cea2819a94770e13ebf415f46e1c237ee` (2026-12-26T05:57:26Z).
- PR #4 (AGENTS charter) and PR #5 (A0a governance artifacts) remain separate, unmerged source branches; H-01 consolidates their reviewed contents on one branch rather than creating duplicate files.
- PR #14 (C-01 access-denied persistence) is separate and remains unmerged; do not copy its code into H-01.
- A0b and A0c on this baseline are push-only workflows scoped to their repair branches. H-01 adds pull-request triggers targeting `main`.
- GitHub branch-protection / required-check settings are outside repository-file changes and are not modified by this work.

## Unit 06 specific boundaries
Unit 06 collects and stores observations only; it does not generate analysis, forecasts, signals, or recommendations. Keep the six market families explicit. Distinguish spot from futures and index/yield/macro/production/inventory/consumption series. Record actual observed delay and fetch latency separately from documented expected delay. ALFRED vintage intervals must prevent look-ahead bias. External-market tables must remain separate from legacy crypto tables.

## Required workflow for every task
1. Read this file, relevant unit specifications, repository structure, current branch/PR, and recent CI.
2. Inspect existing code and tests before proposing changes. Report risks and a minimal additive plan.
3. Create/use a dedicated branch. Never work directly on `main`.
4. Implement the smallest complete additive change; update docs and tests in the same PR.
5. Run focused tests, integration tests, package tests, and full regression. Live tests are optional, explicit, and must fail/skip transparently without valid credentials/network.
6. Review the diff for deletions, unrelated changes, secret leakage, compatibility, and unverified claims.
7. Publish a concise completion report: commit SHA, PR, changed files, commands/results, CI run, artifacts, limitations, and next dependency.
8. Stop before merge and request/await explicit user approval.

## Agent communication
The user prefers concise, direct Arabic updates. Explain only actions the user must perform. Never ask them to repeat project decisions already documented here. If a decision is genuinely missing, ask one focused question; otherwise proceed within these constraints.
