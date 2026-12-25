# Radar — Execution Ledger
> Append-only evidence register. Refresh live GitHub state before relying on any status below.
> Snapshot date: 2026-12-25/26; baseline main SHA: `c8f2a713516c9b987d29a58334aaa54f14a5a22f`.

## Status vocabulary
- NOT_STARTED — no implementation evidence.
- SPECIFIED — approved specification exists.
- IMPLEMENTED — code exists; tests not yet sufficient.
- TESTED — exact test scope and SHA recorded.
- PROVIDER_VERIFIED — live provider evidence on exact SHA.
- PLATFORM_VERIFIED — browser/device proof on exact target.
- COMPLETE — all unit gates met and acceptance approved.
- BLOCKED — required specification/decision/access is missing.
- UNVERIFIED — evidence has not been collected or is stale.
- SUPERSEDED — replaced by a newer candidate; history retained.

## Governance and execution decisions
| ID | Decision/evidence | Status |
|---|---|---|
| GOV-001 | BASELINE-MASTER-LOCKED + ADDITIVE ONLY | LOCKED |
| GOV-002 | FREE-FIRST; no paid API/hosting/subscription without explicit approval | LOCKED |
| GOV-003 | No fabricated data, fake Live or uncalibrated probability | LOCKED |
| GOV-004 | No merge to main / force push / history rewrite without explicit approval | LOCKED |
| GOV-005 | Approved macro-order A0→A→B→C→D→E→F1→F2→G→H | LOCKED |
| GOV-006 | Unit 01 blocked until standalone specification is recovered/approved | BLOCKED |

## Unit and PR evidence snapshot
| Work item | Reference | Last known state | Evidence / limitation |
|---|---|---|---|
| A0a Governance | PR #5, branch `chore/a0a-governance-baseline` | Draft/history; refresh required | Earlier 338 tests passed; pycache cleanliness issue and cleanup were discussed; final status not reconfirmed |
| A0b HTTP Status Policy | branch `fix/a0b-http-status-policy` | Historical | 403 access_denied, 451 geo_blocked; 115 focused and 409 full tests passed per prior report |
| A0c Source Provenance Gate | branch `fix/a0c-source-provenance-gate` | Historical | 18 focused and 410 full tests passed per prior report |
| PR #3 / PR #4 | Historical governance/feature history | Preserve | User explicitly required preserving history; do not rewrite |
| PR #6 | PR #6, head `3eead29a783432edb934e41aff2615dee03fc4c5` | Draft, unmerged at last record | Full backend 410 passed/10 skipped; Unit 04 live connectivity success in earlier report |
| PR #7 Metals | PR #7, head `92e81c9a69af7154791202f818d403aabf8ddf3b` | Draft/history | 85 focused passed/15 skipped; full 425 passed/15 skipped; live Goldprice unverified; attribution needed |
| PR #8 EIA weekly | PR #8, head `88bb02fe44f787a995db19f71a44b5b5e893ef64` | Draft/history | 89 focused passed/19 skipped; full 429 passed/19 skipped; live EIA/FRED unverified |
| PR #9 Unit 06 combined | head `2d80c803efb7a6e9cedcd1d483390475a8764e1f` | Open, draft, unmerged | Candidate combines metals/EIA/FRED; deterministic checks passed in run #51856326295; optional-live skipped |
| PR #10 docs follow-up | head `3b2ca91020984c905c13c2b3266496543b0c834b` | Open/draft at last record | Reported redundant after docs correction landed in PR #9; based on older snapshot; do not close without approval |

## Unit 06 exact recorded details
- PR: https://github.com/bsamrashed2024-a11y/radar/pull/9
- Candidate branch: `feature/unit06-energy-prices`
- Candidate SHA: `2d80c803efb7a6e9cedcd1d483390475a8764e1f`
- Base main SHA recorded: `c8f2a713516c9b987d29a58334aaa54f14a5a22f`
- Scope: crypto, metals, energy, forex, equities, macro; coverage PARTIAL.
- Metals: Goldprice.dev spot XAU/XAG/XPT/XPD/HG, free/keyless, delayed 15 minutes; Yahoo futures separate; public display attribution required.
- Energy: EIA daily WTI/Brent/Henry Hub spot series and weekly stocks/production/storage; explicit series allowlist, cadence and unit checks.
- Macro: FRED/ALFRED rates, CPI, unemployment, GDP, PCE; free registered key needed for live access; vintage intervals retained where supplied.
- EIA revision/vintage capture missing; do not use revised EIA data for point-in-time backtests until implemented.
- Unit 06 ingestion/storage only; no analysis/forecast/signal/probability.
- Run #51856326295: component, integration, package, full-regression succeeded; optional-live skipped. Artifact IDs: component 17875392922; integration 17876306499; package 17876535553; full regression 17876515086.
- Run #51856979472 was seen queued/in progress at last poll; component job had completed success and integration job was queued. Final overall/live result NOT YET RECORDED; refresh before updating.
- Unit 04 probes on exact PR #9 head: REST 7/10; WebSocket 9/10; first-ticker adapters 9/10. Binance 451; Bybit 403; Kraken HTTP 200 invalid payload; others passed tested probes. Point-in-time only.

## Evidence discipline
Every new entry must include: UTC timestamp, unit/PR/branch, exact SHA, test command/workflow/run ID, passed/failed/skipped counts, skipped reasons, artifact/report links, live/provider/platform status, blockers, reviewer and next action. Never overwrite older evidence; append a correction with a reason.

## Documentation baseline — PR #11

| Item | Recorded state | Evidence / limitation |
|---|---|---|
| Documentation branch | docs/radar-master-blueprint | PR #11 head observed at 83f7abfb7e4a8a94772bedbd5646ae7e7a3c33a5 before this batch |
| Base | main | Base SHA c8f2a713516c9b987d29a58334aaa54f14a5a22f |
| PR state | OPEN, DRAFT, unmerged | PR #11; no merge without explicit approval |
| Reference inventory | 6 files | Blueprint, locked specs, execution plan, ledger, AI handbook, traceability |
| Unit specification inventory | 26 planned files | Not yet fully authored/reconciled |
| Total target | 32 files | Six reference + 26 unit specifications |
| Batch 1 | Blueprint + AI handbook expanded | Documentation only; no application feature implementation implied |
| Batch 2 | Four remaining reference files expanded | Record resulting SHAs after successful writes |

### Status rules
- The 18 Radar AI specialist roles are logical responsibilities, not 18 deployed agents or paid model instances.
- Radar AI chat and agent execution remain specifications unless separate implementation evidence is recorded.
- Unit 06 live-provider checks must distinguish deterministic success from optional-live skipped/failed/passed. A skipped live job is never provider verification.
- A draft PR is a review container, not approval or release.
- Verify current branch/base before each batch; this ledger is a snapshot and must be refreshed.

### Append-only evidence entry template
| Date | Batch/unit | Branch + exact SHA | Files changed | Checks and result | Live/platform status | Decision/next action |
|---|---|---|---|---|---|---|
| YYYY-MM-DD | BATCH-N / UNIT-NN | branch @ SHA | paths | command/workflow and passed/failed/skipped counts | VERIFIED / UNVERIFIED / SKIPPED | owner approval or blocker |
