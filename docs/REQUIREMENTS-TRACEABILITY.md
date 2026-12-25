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
