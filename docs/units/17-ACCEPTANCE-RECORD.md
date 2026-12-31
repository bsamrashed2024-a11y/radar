# Unit 17 — Acceptance Record

**Status:** NOT ACCEPTED — IMPLEMENTATION IN PROGRESS  
**Implementation branch:** `feat/b03-news-macro-events`  
**Scope delivered in this increment:** evidence-family-based event state derivation, legal state transitions, separate factual and hypothetical fields, SQLite event projection and append-only revision history.

## Evidence required before acceptance
- Verified event taxonomy and complete source-family/primary-source registry for official/public sources.
- Ingestion and normalization adapters for news, regulator releases, economic releases and event calendars.
- Independent-source deduplication and entity/geography resolution.
- Integration tests for disputes, retractions, rescheduling, conflicting sources, timezone errors and append-only revisions.
- Full regression and exact-head CI evidence.
- Independent or explicitly disclosed maintainer review and owner decision.

## Limitations
Primary-source state requires explicit primary-source evidence; corroboration requires distinct source families. Rumors remain unverified. Facts and impact hypotheses are stored separately. Numeric impact scores, causal claims and probabilities are not implemented or claimed. No geopolitical operational detail, alert, UI/API or continuous feed is implied.


## Exact-head verification — 2026-12-30

- PR #97 exact code head: `683e3be0639bd25db9f4be61b4c691ae3e46fe54`.
- A0a governance regression: 691 passed / 27 skipped / 1 warning; D6 PASS.
- A0b and A0c deterministic regressions: 725 passed / 27 skipped / 1 warning.
- Unit 04, Unit 06 (component/frontend/integration/package/full regression) and B01 evidence gates completed successfully; optional-live checks remain unverified.
- This evidence confirms the current implemented scope only. Outstanding unit-specific gates listed above remain; status is **NOT ACCEPTED** pending independent review and owner decision.


## Exact-head limited-scope evidence reconciliation — PR #97 (2026-12-30)

- Verified PR head: `7b0089b08d36531792d0b616c2ac09621f612ba9` (this evidence is aggregate CI evidence for the B03 foundation, not unit acceptance).
- A0a Governance Gate run `52788970694`: SUCCESS; governance/regression job completed successfully.
- A0b HTTP Status Policy run `52788970734`: SUCCESS; deterministic regression completed successfully.
- A0c Source Provenance Gate run `52788970692`: SUCCESS; deterministic regression completed successfully.
- Unit 04 Connector Tests run `52788970857`: SUCCESS; its connectivity probe is point-in-time only and is not continuity evidence.
- Unit 06 Market Vision run `52788970935`: component suite 140 passed; integration suite 140 passed / 27 skipped; package suite 140 passed / 27 skipped; full repository regression 725 passed / 27 skipped. The 27 optional Unit 06 live checks are SKIPPED / UNVERIFIED, not passes.
- B01 Acceptance Evidence run `52788970666`: SUCCESS.
- B03 deterministic tests are included in the full repository regression; the file `backend/tests/test_unit_15_17.py` contains 31 test functions, but this run did not publish a separate per-unit executed-test count. No separate B03 live/provider-ingestion suite exists in this increment.
- Scope remains limited to the code already described in this docket. Outstanding source terms/scheduling, complete entity relevance and coverage, full macro series/calendar integration, event/news ingestion integrations and product API/UI integration remain open. Status remains **NOT ACCEPTED**. No live/continuous coverage, truth verification, causal impact, probability or complete source coverage is claimed.

This entry supersedes the earlier exact-head reference to `683e3be0639bd25db9f4be61b4c691ae3e46fe54` for this CI reconciliation only. It does not change any unit's acceptance state.


## 2026-12-30 — Owner-approved limited-scope acceptance after PR #97 merge

- Decision: **ACCEPTED — LIMITED SCOPE** for Unit 17; owner approval was posted in PR #97 comment `8230496354` before merge.
- Accepted implementation head: `e01592e15beb41cc05c817b78047107132a53740`; merged into `main` by squash commit `816c4eef86f4cf3bda7ce3e75a5c2df7a5f76428`.
- Exact-head PR workflows: A0a `52807529655`, A0b `52807529741`, A0c `52807529791`, Unit 04 `52807529763`, Unit 06 `52807529745`, B01 Acceptance Evidence `52807529883` — all completed SUCCESS.
- Aggregate PR regression reported for the exact head: **895 passed / 27 skipped / 1 warning**. The 27 optional-live tests remain **UNVERIFIED**, not passes.
- Accepted scope is limited to deterministic domain foundations, SQLite persistence/revision structures, migration 009, and associated deterministic tests. No provider scheduling, full live news/macro/event ingestion, complete source terms review, complete entity relevance, API/UI integration, continuity, LIVE status, forecast, probability, or causal-impact claim is accepted.
- This acceptance does not close outstanding integration and source-governance requirements. Earlier pending entries are retained as history and superseded only for the limited scope above.


## 2026-12-30 — PR #107 database migration record (scope unchanged)

- PR #107 merged as squash commit 366e4e27cea41dfe4f9b903a8c8a30a8deaad1fc (tested head 870e218b66da45a20bc26416eda635da6360a51d).
- Migration 010 adds B01 composite observation indexes and a liquidation-event provider identity index. It does not alter migration 009 or expand Unit 17 acceptance.
- Exact-head required PR workflows succeeded; aggregate regression 895 passed / 27 skipped / 1 warning. Optional-live remains SKIPPED / UNVERIFIED.
- Unit 17 remains ACCEPTED — LIMITED SCOPE for its previously documented deterministic event evidence/state/revision foundation only. Full source ingestion, entity resolution, API/UI integration and continuity remain outside acceptance.

## 2026-12-31 — Versioned event/news evidence-link increment

- Added migration 013 with `event_news_links`, a versioned relation between an existing event and a persisted news item.
- Link state is explicit: `CANDIDATE`, `REVIEWED`, or `REJECTED`. REVIEWED/REJECTED require a reviewer; a candidate is never promoted automatically.
- Match method and rationale are mandatory. Source ID and source-family snapshot are resolved from the registered news source, not trusted from caller-supplied labels.
- Link revisions are append-only; the latest-link reader does not delete or rewrite history. Duplicate identical deliveries return UNCHANGED.
- Added deterministic tests for source-family resolution, candidate/review transitions, reviewer requirements, missing references and migration idempotence.
- This does not implement automated entity resolution, complete event source ingestion, geopolitical safety classification, API/UI or alert integration. Unit 17 remains partial pending those gates and exact-head CI.

- Added a conservative deterministic public-event-context redaction layer: structured operational fields are removed, marked free-text is replaced, and casualty fields are suppressed for multi-event rollups. The function labels its filter version and redaction paths; it explicitly is not a semantic safety classifier and still requires downstream integration and review.

## Exact-head CI reconciliation — PR #116 (2026-12-31)

- Exact PR head tested: `e86a221a5a19cf69c27ac4473601a4b2efc09993`; GitHub pull-request test merge ref: `a27fd61811783a24cab8d439d784bbc58ee4afe9` (base `cdba80f8af3ec95cb8bc89370abd29262406d087`).
- A0a Governance Gate run `52902988227`: SUCCESS; D6 PASS; exact-main baseline 906 passed / 27 skipped / 1 warning; PR regression 911 passed / 27 skipped / 1 warning.
- A0b HTTP Status Policy run `52902988219`: SUCCESS; 911 passed / 27 skipped / 1 warning.
- A0c Source Provenance Gate run `52902988251`: SUCCESS; 911 passed / 27 skipped / 1 warning.
- Unit 04 Connector Tests run `52902988215`: SUCCESS; full backend test job passed; point-in-time connectivity probe passed, not continuity.
- Unit 06 Market Vision run `52902988252`: SUCCESS; component, frontend, integration, package and full-regression jobs passed; full regression 911 passed / 27 skipped / 1 warning; optional-live SKIPPED.
- B01 Acceptance Evidence run `52902988255`: SUCCESS; Unit 07 167 passed; Unit 08 157 passed.
- All six required workflow families completed SUCCESS for this exact PR head. The 27 optional-live checks remain SKIPPED / UNVERIFIED. No continuous LIVE status is established.
- Unit 17 remains NOT ACCEPTED / partial. This CI confirms the implementation candidate only; it does not satisfy complete source ingestion, automated entity resolution, semantic safety classification, downstream API/AI/alert/export integration, independent review or owner acceptance.
