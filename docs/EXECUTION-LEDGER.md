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


## Append-only correction — Unit 06 final evidence (2026-12-26)

The older PR #9 rows above are retained as historical snapshots and are superseded by this verified final record:

| Work item | Exact tested head | Final state | Merge / evidence |
|---|---|---|---|
| Unit 06 source ingestion (PR #9) | 39c906ac3e4c5ba7b473ccc109e8710f1e6f31b7 | CLOSED, MERGED | Merge commit 4b2812a98c0f170a3b51113bcef9225f9a476040; merged 2026-12-26T04:54:14Z |
| Unit 06 home-screen metals prices (PR #12) | 42abe7aec9046985f2006384f8bf27bc698a9378 | CLOSED, MERGED | Merge commit 7d89e9ea920da195dad0663a4a5b6b7e09482bed; merged 2026-12-26T05:38:48Z |
| Main Pages publication workflow | 7d89e9ea920da195dad0663a4a5b6b7e09482bed | SUCCESS | Run 51904105384; push event on main; completed 2026-12-26T05:39:14Z |

### PR #9 — final corrected ingestion branch
- Final tested head: 39c906ac3e4c5ba7b473ccc109e8710f1e6f31b7; PR #9 merged by squash to 4b2812a98c0f170a3b51113bcef9225f9a476040.
- Workflow run 51899003708: component 110 passed; integration success; package 110 passed / 27 skipped; full regression 450 passed / 27 skipped; optional live 20 passed / 7 skipped. Skips are opt-in/live cases and are not treated as passes.
- Live probes at that time: EIA 8 configured probes passed; FRED 3 passed; MetalCharts 5 configured spot-metal probes passed. Yahoo 4 probes passed; 2 unverified metal spot candidates returned HTTP 404 and were skipped, not substituted for spot. Goldprice.dev five symbols were stale and correctly remained UNVERIFIED.
- The earlier incorrect assumption of a 900-second MetalCharts delay was removed; no fixed MetalCharts delay is claimed. Goldprice.dev's documented 15-minute delay applies only to that retained fallback.

### PR #12 — final metals display branch
- Exact tested head 42abe7aec9046985f2006384f8bf27bc698a9378; merged to main as 7d89e9ea920da195dad0663a4a5b6b7e09482bed.
- Workflow run 51903785478: component, Gold API live smoke, frontend validation, integration, package and full regression jobs succeeded. The optional-live job was skipped on this event; this is not a pass.
- Browser validation included an actual Chromium Playwright smoke test: five cards, live-region scope and no uncaught page errors.
- Gold API smoke probe validated all five public symbols at probe time. It is point-in-time evidence, not an uptime or price-accuracy guarantee.
- Unit 04 companion run 51903785494: backend regression and live REST/WebSocket connectivity jobs succeeded.
- Retained artifacts: component 17894677527; integration 17893804015; package 17895195760; full regression 17894797507; Unit 04 backend 17893948775; live connectivity 17894797266.
- Main Pages workflow run 51904105384 completed success on the merge commit. This establishes workflow publication success, not independent end-user/device verification.

### Unit 06 closure decision
- Standalone bounded specification and acceptance matrix: docs/UNIT-06-MARKET-VISION.md (authored in the documentation branch; pending PR #11 review/merge).
- Source mapping and limitations: docs/UNIT-06-DATA-SOURCES.md on main, blob 489c505bfebbb86460c250a6bc596970519af676.
- Implementation status for the recovered bounded scope: COMPLETE; PR #9 and PR #12 merged; exact tested heads green; Pages workflow on main green.
- Residual limits remain explicit: market-data coverage PARTIAL; Goldprice.dev fallback freshness UNVERIFIED; EIA revision/vintage capture absent; all live probes are point-in-time; no tick-by-tick metal stream; no analysis/forecast/signal/probability is part of Unit 06.
- Do not expand this closure into a claim that the historical 26-unit catalogue or whole project archive is complete.

### Documentation branch status
- PR #11 remains OPEN and DRAFT; branch docs/radar-master-blueprint. This Unit 06 specification and ledger reconciliation are documentation-only additions on that branch.
- No merge to main is performed by this update. Owner review/approval remains required for PR #11.


## Superseding deployment finding — Unit 06 public UI (2026-12-26)

A post-merge architecture audit found that the successful Pages workflow is static-only and must not be treated as end-to-end deployment proof:

- .github/workflows/static.yml uploads only ./frontend to GitHub Pages.
- frontend/js/metals.js requests the absolute same-origin path /api/v1/markets/metals/spot/{symbol}.
- That route is implemented only by backend/radar/api.py under FastAPI. GitHub Pages does not run this Python backend.
- Thus run 51904105384 proves static artifact publication on main SHA 7d89e9ea920da195dad0663a4a5b6b7e09482bed, not successful public price-card API availability. The Playwright smoke test in run 51903785478 exercised the FastAPI-served application in CI, not the GitHub Pages origin.

**Corrected Unit 06 status:** source ingestion/provider adapters and FastAPI/UI implementation are merged and tested; public GitHub Pages price-card end-to-end availability is BLOCKED / NOT VERIFIED until a free backend host/routing architecture is approved, deployed and tested. No paid host, direct-provider browser bypass or secret exposure is authorized by this finding. Overall public-release closure must remain BLOCKED pending that deployment and actual public-origin browser/API proof. This correction supersedes any prior ledger wording that implied Pages workflow success equals complete public price-card operation.
