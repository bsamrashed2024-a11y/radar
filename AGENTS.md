# Radar Project Agent Charter

## Mission
Build and maintain **Radar Bsam Rashd ALAreeqi**, a mobile-first Arabic RTL market-intelligence PWA with a Python/FastAPI backend and SQLite persistence, designed for a later portable migration to Supabase. The product covers crypto and the six approved external market families: crypto, metals, energy, forex, equities, and macroeconomics.

This file is the persistent operating contract for every AI coding agent. Read it and the applicable specifications before proposing or changing code. Do not assume that a task description is the complete product context.

## Current authoritative plan (2026-12-26)

- Current verified planning baseline: `main @ d56a69c09da86458c6a949228a31956fb8b334d7`.
- Unit 06 is technically closed for its accepted scope on this baseline. Its limitations remain explicit in `docs/EXECUTION-LEDGER.md` and `docs/UNIT-06-DATA-SOURCES.md`: continuous streaming is NOT_PROVEN; skipped optional-live tests are not passes; the Yahoo external quote path fails closed without a configured freshness limit; home metal cards use a separate Gold API path. Do not reopen Unit 06 solely for optional improvements.
- The current remaining-unit plan and AI-agent reading order are authoritative in `docs/units/README.md`. B01 specifications are `docs/units/07-liquidity.md` and `docs/units/08-derivatives.md`.
- Current batch grouping for Units 07–26: B01=07+08; B02=10+13; B03=15+16+17; B04=11+12; B05=09+20; B06=14+18+19; B07=21+22+23; B08=26. Units 24 and 25 are cross-cutting gates applied to every batch, not work postponed to B08.
- If the historical snapshots or earlier grouping below conflict with this current section or `docs/units/README.md`, follow the current section and master map, while preserving all historical evidence as historical.
- A plan/specification is not implementation evidence. Unit 07 and Unit 08 remain unimplemented/unaccepted until their acceptance records contain tested SHA, commands, counts, CI/report evidence and review.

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

Use `docs/units/README.md` as the detailed, current map. The remaining units are grouped as follows:
- **B01 — Units 07 + 08:** Liquidity/order-book integrity; derivatives and independent leverage engine.
- **B02 — Units 10 + 13:** Technical indicators and timeframes/candle lineage.
- **B03 — Units 15 + 16 + 17:** News, macroeconomics and events/geopolitics.
- **B04 — Units 11 + 12:** Analysis schools and strategies.
- **B05 — Units 09 + 20:** Whales/on-chain plus separately scoped Radar Intelligence Memory and Meme Intelligence.
- **B06 — Units 14 + 18 + 19:** Backtesting, opportunity scanner and scoring/calibration.
- **B07 — Units 21 + 22 + 23:** PWA/localization, context-aware Radar AI and alerts.
- **B08 — Unit 26:** Final packaging and delivery, including reproducible PWA/APK build and install verification.
- **Units 24 and 25:** Testing and security are continuous cross-cutting gates for every batch; B08 performs final closure only.

Each unit must have explicit scope, interfaces, migration impact, source/data truth rules, deterministic tests, optional external tests where appropriate, documentation, and acceptance criteria. Test components individually, then integration, package acceptance, and full regression. Batches may be split into smaller PRs when risk or CI boundaries require it; each unit keeps its own acceptance criteria and evidence.

## Historical repository baseline at charter creation (not current state)
The following entries are retained for audit history only. They must not be used as the current repository state:
- The original charter snapshot described Unit 06 as an open draft PR #3 and cited older CI run #129 / ID `51694446329`.
- It recorded earlier Yahoo 404 probes, limited EIA coverage and the initial FRED/ALFRED/EIA secret handling guidance.
- Those historical observations are superseded for current status by the current baseline and evidence in `docs/EXECUTION-LEDGER.md` and `docs/UNIT-06-DATA-SOURCES.md`.

## Historical operational baseline at H-01 branch creation (not current state)
- Earlier main HEAD: `cec9d30cea2819a94770e13ebf415f46e1c237ee` (2026-12-26T05:57:26Z).
- Earlier PR #4/#5/#14 relationships and workflow trigger descriptions belong to that historical audit only.
- GitHub branch protection / required-check settings remain owner-controlled. Do not change them unless the owner explicitly requests and authorizes the change.

## Unit 06 specific boundaries
Unit 06 collects and stores observations only; it does not generate analysis, forecasts, signals, or recommendations. Keep the six market families explicit. Distinguish spot from futures and index/yield/macro/production/inventory/consumption series. Record actual observed delay and fetch latency separately from documented expected delay. ALFRED vintage intervals must prevent look-ahead bias. External-market tables must remain separate from legacy crypto tables. See the current Unit 06 source document and execution ledger for accepted scope and limitations.

## Required workflow for every task
1. Read this file, `docs/units/README.md`, the applicable unit specification(s), acceptance matrix, execution ledger, repository structure, current branch/PR, and recent CI.
2. Inspect existing code and tests before proposing changes. Report risks and a minimal additive plan.
3. Create/use a dedicated feature branch. Never work directly on `main`.
4. Implement the smallest complete additive change; update docs and tests in the same PR.
5. Run focused tests, integration tests, package tests, and full regression. Live tests are optional, explicit, and must fail/skip transparently without valid credentials/network.
6. Review the diff for deletions, unrelated changes, secret leakage, compatibility, and unverified claims.
7. Publish a concise completion report: commit SHA, PR, changed files, commands/results, CI run, artifacts, limitations, and next dependency.
8. Stop before merge and request/await explicit user approval.

## Agent communication
The user prefers concise, direct Arabic updates. Explain only actions the user must perform. Never ask them to repeat project decisions already documented here. If a decision is genuinely missing, ask one focused question; otherwise proceed within the approved scope.
