# Radar — Requirements Traceability and Historical Reconciliation
> This is a reconciliation register, not a claim that every old chat detail has already been recovered.

## Requirement domains
| ID range | Domain | Required trace |
|---|---|---|
| GOV | Governance, additive-only, approvals, baseline | Decision → ADR → diff guard → reviewer evidence |
| COST | Free-first, quotas, hosting, keys, recurring cost | Service/source register → cost report → approval |
| UX | Brand, responsive/mobile, simple navigation, full detail routes | Screen spec → accessibility/browser tests |
| I18N | Arabic/English, RTL/LTR, translations | String inventory → locale tests |
| UNI | Asset discovery, listings, meme assets, exchange universe | Universe contract → coverage report |
| DATA | Connectors, provenance, freshness, quality, trust, audit | Source register → DataGate tests |
| MKT | Technical, derivatives, liquidity, on-chain, macro, news | Metric contracts → evidence tests |
| SCORE | Radar Score, evidence-family weighting, calibration | Versioned model spec → calibration/backtest |
| AI | Ask Radar, context, memory, provider switching, multi-agent roadmap | AI contract → safety/evidence tests |
| ALT | Smart alerts, deduplication, cancellation, delivery | Alert contract → browser/device matrix |
| OPS | CI, reports, logs, privacy, incident response, backup | Runbook → operational tests |
| REL | Units 01–26, acceptance, release gates | Unit matrix → ledger → user acceptance |

## Explicit historical details that must not be lost
- User wants all previous decisions, corrections, observations, rejected approaches and small requirements retained, not merely a short summary.
- Initial design included ten exchanges and no fixed Top 3; broad asset and meme-coin coverage is required.
- Analysis discussions included both 50 schools and 50 strategies/schools; later spec says 50 schools and 12+ strategies. This discrepancy is open and must be resolved, not erased.
- Timeframes: 5m, 10m, 15m, 30m, 1h, 2h, 4h, 6h, 12h, 24h/1d, 1y; derived timeframe handling must be explicit.
- Radar AI should be natural and conversational like ChatGPT, understand Arabic dialect/typos/context, explain evidence, uncertainty and app sections, proactively alert when justified, remember prior analyses with controls, challenge prior scenarios and track outcomes. Specialized agents, voice and image input are future goals until implemented.
- Alerts: in-app bell, customizable sound, device/PWA notifications where supported, early opportunities, deduplication, cancellation/reversal, stale-source warnings, foreground/background/closed-app tests, priority/mute/schedule controls.
- Data scope discussed: whales/on-chain, orderbook/liquidity/spoofing, derivatives OI/funding/long-short/liquidations/squeeze, fear/greed, saturation, meme assets, new listings, news/politics/economy/wars/inflation/interest/regulation/ETF, verified celebrities/influencers/public commentary, bulls/bears.
- Do not present every source family as equally available. Mark provider coverage and missing adapters.
- Initial architecture discussions mentioned FastAPI/Python, PWA, SQLite with Supabase Free portability, CCXT/shared interfaces and native WebSockets, independent connectors, no paid hosting/API without approval.
- AI providers discussed: none/Gemini/Groq switchable; model/provider availability and quota are separate from app analysis availability.
- User wants before/after reports and no loss of prior functionality.
- Unit 01 standalone spec is a hard prerequisite; approved macro-order is A0→A→B→C→D→E→F1→F2→G→H.

## Reconciliation backlog — MUST close before calling this archive exhaustive
- [ ] Recover exact standalone specifications and titles for Units 01–26 from earlier conversations/PRs/issues.
- [ ] Recover all detailed 50 analysis-school names and strategy catalog/count decisions.
- [ ] Recover every screen, button, card, chart and detail-field requirement, including rejected mockups and logo/header feedback.
- [ ] Recover exact indicator catalogue, formula definitions, parameters and timeframe-specific support.
- [ ] Recover every exchange/source endpoint, connector limitation, quotas, attribution, country restrictions and known failures.
- [ ] Recover exact database table/entity contracts, migrations, indexes and retention requirements.
- [ ] Recover exact DataGate, StreamEngine, Data Trust Score, audit_log and Radar Intelligence Memory contracts.
- [ ] Recover exact model/forecast calibration design, evidence-family weighting and backtest methodology.
- [ ] Recover all alert types, thresholds, priority, scheduling and device/browser delivery outcomes.
- [ ] Recover all UI/PWA offline, install, sync and future APK requirements.
- [ ] Recover GitHub branch/PR/commit/workflow chronology, artifacts and superseded evidence.
- [ ] Recover security, privacy, accessibility, localization, operations, backup and deployment decisions.
- [ ] Reconcile conflicts and record user-approved outcomes as ADRs.
- [ ] Mark every requirement with source conversation/date, status, owner, implementation path, test and evidence.

## Change control
Never delete an unresolved historical requirement to make the checklist appear complete. Mark it `RECOVERED`, `CONFLICT`, `SUPERSEDED_BY_USER_DECISION`, `NOT_APPROVED` or `UNRESOLVED`, with a citation/link or source note.

## Expanded traceability matrix — mandatory coverage

For every requirement record: stable ID; exact user wording or faithful paraphrase; source conversation/evidence reference; current interpretation; target reference/unit file; implementation path; test ID; evidence URL/SHA; status; unresolved question; approval/ADR. A requirement is not closed merely because it appears in prose.

| Domain | Required granular coverage |
|---|---|
| PRODUCT | Purpose, users, supported assets, discovery rules, exclusions, operating modes |
| BRAND | Registered animated logo, palette, typography, spacing, iconography and brand use |
| UX | Every screen/card/button, route, detail view, loading/empty/error/stale/offline state |
| I18N | Arabic/English string inventory, RTL/LTR, numbers, dates, currencies and accessibility |
| ASSET | Universe discovery, new listings, meme assets, delisting, duplicate symbols, chain/contract identity |
| EXCHANGE | Ten adapters, REST/WS capabilities, rate limits, region/status behavior and symbol mapping |
| MARKET-DATA | Trades, candles, tickers, order books, spot/futures/perpetual/index separation and intervals |
| TECHNICAL | Indicator definitions, formula, parameters, timeframe, warm-up, null behavior and fixtures |
| SCHOOLS | Historical 50-school requirement; exact catalog and per-school rules must be recovered |
| STRATEGIES | Historical 12+ strategy requirement and earlier larger catalog discussion; reconcile exact catalog and methodology |
| LIQUIDITY | Depth, spread, slippage, liquidity, spoofing indicators, wash trading and confidence limits |
| DERIVATIVES | Open interest, funding, long/short, liquidation, basis, squeeze and venue coverage |
| ON-CHAIN | Chains, wallets, whale labels, flows, provider provenance, attribution and missing coverage |
| SENTIMENT | Fear/greed, social signals, influencer/celebrity claims, verification and manipulation controls |
| NEWS | RSS/news/event sources, deduplication, timestamps, relevance, entity matching and impact evidence |
| MACRO | Rates, inflation, central banks, politics, wars, energy, metals, releases and vintage revisions |
| MEME | Contract risk, ownership, liquidity locks, concentration, honeypot/scam evidence and chain limits |
| RADAR-SCORE | Components, evidence-family weighting, normalization, missing inputs, versioning and explainability |
| DATA-TRUST | Freshness, completeness, provider reliability, source conflict, provenance, audit and score rationale |
| FORECAST | Scenarios, invalidation, calibration, backtesting and out-of-sample validation; no unsupported probabilities |
| ALERTS | Triggers, thresholds, deduplication, cooldown, expiry, channels, acknowledgement and audit |
| RADAR-AI | Chat UX, natural-language intent, context, grounded answers, sources, error states and provider switching |
| AGENTS | Specialist roles, input/output schemas, orchestration, conflict handling, timeout, retry, cost and evaluation |
| MEMORY | Conversation context, user preferences, analysis history, retention, export/deletion and tenant isolation |
| SECURITY | Authentication, authorization, secret storage, rate limits, abuse controls, audit and threat model |
| COST | Free tiers, quotas, attribution, licensing, keys, budgets and approval for paid services |
| STORAGE | SQLite baseline, Supabase Free portability, migrations, retention, backups, export and recovery |
| OPERATIONS | Batch/periodic/continuous modes, scheduler, health, observability, recovery and incident handling |
| QA | Unit, contract, integration, regression, property, load, accessibility, browser/device and optional-live tests |
| RELEASE | Versioning, changelog, evidence bundle, rollback, owner approval and no unapproved merge/deploy |

### Historical recovery backlog
- Recover exact 26 unit titles, scopes and sequencing from prior discussions and repository artifacts.
- Recover complete names and definitions for the 50 analysis schools.
- Reconcile all strategy-count statements and recover the intended strategy catalog.
- Recover every timeframe, indicator, metric, formula, screen, button and alert rule discussed.
- Recover complete provider/source list, attribution, quota, regional restrictions and live-verification history.
- Recover prior decisions and corrections; retain conflicts as unresolved until the owner decides.
- Do not close this backlog until every recovered item has a target file and traceability ID.


## Unit 06 — recovered implementation trace (2026-12-26)

The following Unit 06 requirements are now mapped to a standalone unit specification, implementation paths and exact evidence. These entries close only the bounded Unit 06 scope; they do not close the broader historical-recovery backlog above.

| Trace ID | Requirement / interpretation | Implementation target | Evidence | Status / limitation |
|---|---|---|---|---|
| U06-SRC-01 | Source registry and instrument identity with explicit partial/adapter-required coverage | backend/radar/markets/instrument_registry.py | PR #9 tested head 39c906ac3e4c5ba7b473ccc109e8710f1e6f31b7; run 51899003708 | IMPLEMENTED + TESTED; PARTIAL coverage |
| U06-SRC-02 | EIA configured daily/weekly series validate series-specific units, periods and categories | backend/radar/markets/source_eia.py; market_engine.py | 8/8 live probes at recorded time; deterministic and regression suites | PROVIDER_VERIFIED at probe time; no provider publication timestamp or revision history |
| U06-SRC-03 | FRED/ALFRED macro observations retain vintage intervals and as-of semantics | backend/radar/markets/source_fred.py; market_data_repo.py | 3/3 live probes at recorded time; deterministic vintage/as-of tests | PROVIDER_VERIFIED at probe time; series coverage PARTIAL |
| U06-SRC-04 | MetalCharts spot-metal ingestion preserves provider provenance and attribution without invented delay | backend/radar/markets/source_metalcharts.py; registry; source docs | 5 configured probes passed at recorded time; PR #9 | PROVIDER_VERIFIED at probe time; no real-time SLA; free key required except XAU |
| U06-SRC-05 | Retained Goldprice.dev fallback rejects stale observations and remains distinct from active registry provider | backend/radar/markets/source_goldprice.py | Five symbols stale in latest recorded probe; stale guard tests | SAFE-FAILURE TESTED; live freshness UNVERIFIED |
| U06-SRC-06 | Five Gold API metal display quotes pass through same-origin validated FastAPI endpoint | backend/radar/markets/source_gold_api.py; backend/radar/api.py | PR #12 run 51903785478; five-symbol live smoke passed at probe time | TESTED + PROVIDER-VERIFIED at probe time |
| U06-UI-01 | Five accessible spot-metal cards, correct units, source timestamp and attribution | frontend/js/metals.js; frontend/js/views/home.js | Chromium Playwright browser smoke in run 51903785478 | PLATFORM-VERIFIED in CI Chromium; not a user-owned physical device test |
| U06-UI-02 | Periodic 30-second refresh, pause while hidden, stale/unavailable state, scoped live region | frontend/js/metals.js; home.js; service-worker.js | Frontend validation and Playwright smoke; PR #12 | TESTED; periodic not tick-by-tick |
| U06-OPS-01 | Main Pages workflow runs after the merged Unit 06 change | .github/workflows/static.yml | run 51904105384 on main SHA 7d89e9ea920da195dad0663a4a5b6b7e09482bed | WORKFLOW SUCCESS; not independent device acceptance |

### Explicit unresolved / non-claims
- U06-LIMIT-01: EIA revision/vintage capture is absent; point-in-time backtests using revised EIA data remain prohibited.
- U06-LIMIT-02: Goldprice.dev freshness remains UNVERIFIED because its five latest probe values were stale.
- U06-LIMIT-03: source coverage is PARTIAL, not global; missing adapters remain ADAPTER_REQUIRED/UNVERIFIED.
- U06-LIMIT-04: provider checks are point-in-time and do not promise future uptime or accuracy.
- U06-LIMIT-05: Gold API cards refresh periodically; no tick-by-tick streaming is claimed.
- U06-LIMIT-06: Unit 06 does not implement analysis, Radar Score, forecast, trading signal or probability.
- U06-HISTORY-01: the exact full historical Unit 01–26 catalogue, 50-school names and strategy catalog remain in the archive backlog; this does not erase the bounded Unit 06 implementation evidence.

See docs/UNIT-06-MARKET-VISION.md for the full source matrix, acceptance matrix, test record, and bounded completion decision. See docs/EXECUTION-LEDGER.md for exact PR, merge, workflow and artifact identifiers.


## Superseding deployment trace — Unit 06 public origin (2026-12-26)

| Trace ID | Requirement | Finding | Status |
|---|---|---|---|
| U06-DEP-01 | The public home-screen metal cards must obtain validated quotes through the supported API path | GitHub Pages workflow uploads only ./frontend; it does not run FastAPI. The frontend requests /api/v1/markets/metals/spot/{symbol}, which exists only in backend/radar/api.py. | BLOCKED / NOT VERIFIED on public Pages origin |
| U06-DEP-02 | Verify the API and cards in the actual deployment environment | Playwright smoke ran against FastAPI in CI; Pages run 51904105384 only confirms static artifact publication. No public-origin API/browser evidence exists. | NOT VERIFIED |
| U06-DEP-03 | Keep deployment within FREE-FIRST and no unapproved recurring cost | A no-cost backend hosting/routing choice has not yet been approved or deployed. | BLOCKED pending owner decision |

This supersedes the earlier U06-OPS-01 interpretation: the Pages workflow success is not production API availability. Unit 06 source ingestion and local/CI FastAPI/UI behavior remain implemented and tested, but the overall public-release gate remains BLOCKED. Required evidence is a deployed free backend, configured frontend API origin, successful health and five-symbol live checks, and a browser test against the actual public URL.
