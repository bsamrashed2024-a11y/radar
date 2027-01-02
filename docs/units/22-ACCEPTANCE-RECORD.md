# Unit 22 — AI Assistant Acceptance Record

## Current disposition
**PARTIAL / NOT ACCEPTED** — deterministic read-only boundaries pass, but the complete AI product is not implemented or accepted.

## Implemented read-only handlers
- `market.snapshot.read`: explicit B01 read-service injection; fixed projection; order-book levels withheld unless integrity is verified; freshness and production eligibility remain unassessed.
- `source.status.read`: bounded source telemetry projection; raw provider error text withheld; legacy operational status is not mapped to LIVE or SUPPORTED.
- `alert.history.read`: reads persisted Unit23 decisions as-of a timezone-aware timestamp; no delivery, retry, or mutation; delivery remains `NOT_ATTEMPTED`.

## Security and evidence boundaries
- The tool registry only invokes registered read-only handlers from the allowlist.
- Unknown/unregistered handlers fail closed; unsafe arguments and SQL-like inputs are rejected.
- Persisted point-in-time evidence does not establish continuous feed health, freshness, production eligibility, or execution authority.
- No model/provider integration, user-facing conversational orchestration, authentication/authorization composition, or complete UI workflow is claimed.

## Verified CI evidence
Exact PR head: `b5a56359924430eaaa506686f1a3af9a522c63c2`.
- B04 Integrated Scanner run `53193568361`: **182 passed** across Units 09/12/15–17/18/22/23/25 and integrated pipeline tests. Ethereum public RPC probe: chain 1, blocks 26759719–26759723, 642 observations; point-in-time only, continuity `NOT_PROVEN`.
- B02 Analytics run `53193568255`: Unit11 suite **183 passed**; Unit10/12/13/14/18/19/20 jobs all SUCCESS.
- Unit06 run `53193568336`: frontend/browser, component, package, integration and full regression jobs SUCCESS; full regression **1309 passed, 27 skipped, 1 warning**. Optional-live job SKIPPED.
- A0a/A0b/A0c, Unit04 and B01 workflows completed SUCCESS on the same exact head. Live connector probes remain point-in-time and provider-specific.

## Remaining acceptance requirements
1. Add real, persisted indicator and school read services before exposing `indicator.snapshot.read` and `school.findings.read`; the allowlist alone is not an implementation.
2. Define production composition and authenticated, least-privilege invocation.
3. Implement and test the conversational AI interface, provider/model policy, context assembly, prompt-injection isolation, and clear evidence/source/timestamp display.
4. Validate complete Arabic/English UX and end-to-end behavior.
5. Obtain owner review and acceptance.

No APK was built. No merge or production-readiness claim is made.


## 2027-01-02 — Persisted Unit10/11 evidence readers added (CI pending)

Added additive SQLite migration `017_unit22_ai_evidence_snapshots.sql`: append-only Unit10 indicator snapshots, append-only Unit11 school findings, explicit indicator-snapshot evidence links, lookup/as-of indexes, and UPDATE/DELETE rejection triggers. Legacy `indicator_values` is untouched and is never read as verified evidence. Added `AIEvidenceReadService` and persistence/read functions that preserve formula ID/version, normalized parameters, market/source/timeframe/candle identity, timestamps, values/units, input candle IDs, full provenance, origin/data/capability state, and evidence links. School finding writes require matching persisted indicator snapshots for the same market/source/timeframe/candle and are atomic via SAVEPOINT. Added `indicator.snapshot.read` and `school.findings.read` as bounded, timezone-aware, allowlisted read-only handlers; both return point-in-time evidence only, freshness `AS_OF_QUERY_ONLY`/`UNASSESSED` and `production_eligible=false`. Added tests for idempotency, append-only enforcement, as-of filtering, provenance, evidence identity, handler argument safety and read-only behavior. Relevant commits: `639ce514988ae3ed62b274db3fbf701cc51c26bd`, `276826bb30e7f403a79776ef4db3405b35121761`, `2b2f8e8a4bf626115322e8af2e3139214d4623bc`, `96496f7661f1a11b6c0e288877b6ff03ca4d28a8`, `ce2bbab3dc8991b7be51e2b15df46066408f1ff6`, `6e8641b66426924c9d6738b1389fd8fbd375649d`, `239fcd201b6dae3eae8bfabb72d3cf4e0ca306e2`, `1e367aa4bd9564056a9145450156be857bd07880`, `579a4c251ba3e03a479e597f21c47b7466b7c7a1`, `d7e76545be15028acfa2c9d0c075957c76b8e137`. Exact-head CI pending. Unit22 remains PARTIAL / NOT ACCEPTED pending authenticated least-privilege composition, model/provider and conversational UX, Arabic/English workflow, security review and owner acceptance.


## 2027-01-02 — First persisted-evidence CI result and migration expectation alignment

B04 run `53298364450` on exact head `f1d27fdd4e88915ee9994345137610d52da9508b` completed SUCCESS: **190 passed**, including the new Unit22 persisted-evidence tests. The bounded Ethereum probe returned 559 observations at blocks 26764589–26764593; continuity remains `NOT_PROVEN`. The same head exposed only stale test expectations in A0b/B01 that assumed the migration chain ended at 016; migration 017 is additive and creates three tables. Updated those assertions to expect migration 017 and 83 application tables, without modifying migrations 001–016. Corrective test commits: `31035b2df478a961bd3ba2027a0296977baa2a12`, `6d3bde2cba985669bdffdeb0c647f81c20f1a431`, `9fca40fee2eff389ae2d564065a9aa9fa7f2b647`, `f8f27dcb420212d6d4c343dfd53f0fb8e3698e5a`. A0b/B01 rerun evidence is pending. Unit22 remains PARTIAL / NOT ACCEPTED.


## 2027-01-02 — Evidence-safe context assembly and recursive tool-boundary hardening (CI pending)

Added `assemble_read_only_context` to produce a bounded `radar.ai.read-only.v1` package with the user question separated from persisted evidence and retrieved material. Evidence is projected through `EvidenceEnvelope.as_context(as_of=...)`, future and duplicate evidence are rejected, retrieval is explicitly `UNTRUSTED_DATA`, and context policy forbids retrieval-driven authority, writes, unsupported LIVE/confidence claims, and policy override. User message, evidence count, retrieval count and retrieval text are bounded. Hardened generic read-tool argument validation recursively so nested SQL/command/path/write/tool-authority keys and excessive nesting are rejected; registry passes a deep-copied argument tree to handlers. Added tests for injection isolation, evidence chronology, duplicate IDs, bounds, nested unsafe arguments and copy isolation. Commits: `4239c9b832f1065126382b6b6f1333bed42dace7`, `ee1e7615bc2f9d7b49cef66456b14900f2318f35`, `fe1ea1799f0eec8d0cedecb7bd8fb3b06cea415f`, `63a7cabeca023291524875c42b077553950cc631`. This is deterministic context assembly only; it does not invoke a model or establish authentication/authorization. Exact-head CI pending; Unit22 remains PARTIAL / NOT ACCEPTED.


## 2027-01-02 — Exact-head validation after dependency remediation and Unit22 hardening

Exact PR #127 head: `606902ab8663fdd1ff61a864c4bcb0153faffa56`.
- A0a run `53301979624` SUCCESS: D6 PASS; 16 isolated D6 cases PASS including reviewed dependency-manifest allow/deny; governance validation PASS; baseline regression 911 passed / 27 skipped; PR regression **1401 passed / 27 skipped / 1 warning**; final repository status clean.
- A0b run `53301979531` SUCCESS: focused HTTP policy 157 passed; full regression **1401 passed / 27 skipped / 1 warning**.
- A0c run `53301979596` SUCCESS: focused provenance 18 passed; full regression **1401 passed / 27 skipped / 1 warning**.
- Unit04 run `53301979577` SUCCESS: deterministic Unit04 and live-connectivity jobs SUCCESS; point-in-time/provider-specific evidence only, no continuity claim.
- B01 run `53301979602` SUCCESS: Unit07 and Unit08 limited-scope evidence jobs SUCCESS.
- B02 run `53301979567` SUCCESS: Unit10 **187 passed**, Unit11 **211 passed**, Unit12 17 passed, Unit13 30 passed, Unit14 4 passed, Unit18 6 passed, Unit19 6 passed, Unit20 6 passed.
- Unit06 run `53301979524` SUCCESS: component, frontend, integration and package jobs SUCCESS; full regression **1401 passed / 27 skipped / 1 warning**; optional-live SKIPPED; Gold API evidence remains point-in-time.
- Unit25 pip-audit run `53301979664` SUCCESS: **No known vulnerabilities found** in pinned backend requirements after the four existing dependency pins were upgraded.
- Unit25 CodeQL run `53301979510` SUCCESS: Python/JavaScript security-extended analysis completed and SARIF uploaded. Workflow success is not interpreted as zero alerts; findings require review in GitHub Security.
- B04 run `53301979563` was still pending/no job at inspection. The immediately prior head `a7ef5d59046c786fe37da6249ef48ad87cd8fe34` had B04 run `53301653661` SUCCESS with **197 passed**; Ethereum point-in-time probe returned 616 observations, continuity NOT_PROVEN. Await current-head B04 rerun.

This evidence does not grant owner acceptance, production eligibility, continuous LIVE coverage, complete Unit22 conversational/authenticated product, or Unit26 delivery acceptance. No merge or APK build.


## 2027-01-02 — Exact-head full CI confirmation (all configured workflows successful)

Exact PR #127 head: a0d517c811ebb9db3ff4e45ed8e3083b658ab79d.
- A0a 53302484816 SUCCESS: D6 PASS; 16 isolated D6 fixtures PASS; governance validation PASS; baseline regression 911 passed / 27 skipped; PR full backend regression 1401 passed / 27 skipped / 1 warning; final repository integrity PASS.
- A0b 53302484784 SUCCESS: HTTP policy focused suite 157 passed; full regression 1401 passed / 27 skipped / 1 warning.
- A0c 53302484885 SUCCESS: provenance focused suite 18 passed; full regression 1401 passed / 27 skipped / 1 warning.
- Unit04 53302484855 SUCCESS: deterministic backend and live-connectivity jobs both SUCCESS; this is point-in-time/provider-specific evidence only.
- B01 53302484815 SUCCESS: Unit07 and Unit08 limited-scope evidence jobs SUCCESS.
- B02 53302484889 SUCCESS: Unit10 187 passed; Unit11 211 passed; Unit12 17; Unit13 30; Unit14 4; Unit18 6; Unit19 6; Unit20 6.
- B04 53302484838 SUCCESS: cross-unit suite 197 passed; Ethereum point-in-time RPC probe blocks 26764777–26764781 returned 651 observations; continuity NOT_PROVEN.
- Unit06 53302484834 SUCCESS: frontend, component, integration, package and full regression jobs SUCCESS; full regression 1401 passed / 27 skipped / 1 warning; optional-live SKIPPED.
- Unit25 pip-audit 53302484809 SUCCESS: No known vulnerabilities found in backend pinned requirements.
- Unit25 CodeQL 53302484946 SUCCESS: Python/JavaScript security-extended analysis completed and SARIF uploaded; this does not imply zero findings.

All configured CI workflows for this exact head completed SUCCESS. Skips remain skips; point-in-time provider probes do not prove continuous operation. Units 09/11/22/24/25 remain PARTIAL / NOT ACCEPTED where their broader criteria remain open; Unit26 delivery remains deferred. No APK built and PR remains unmerged.


## 2027-01-02 — Unit22 explicit read-only registry composition

Added `radar.ai.registry.build_read_only_registry` as a composition root for the five allowlisted read handlers. It creates no database/provider/model and registers only services explicitly injected by the application; absent services remain unregistered and fail closed. Concrete registration functions validate supplied service types. Added tests for empty-by-default behavior, unregistered invocation, and invalid injected services. Commits: `94df9afbadaf8682ef012560e47d32047f072452`, `b5cc69f7da05ded8efe4d6671c04fdbf296c26ae`, `ce19b6308af6ef8b964c86dba3d8addb0e9e0d9d`. This is not authentication, model/provider integration, or conversational UX; Unit22 remains PARTIAL / NOT ACCEPTED.


## 2027-01-02 — Unit22 registry composition exact-head verification

Exact PR #127 head `bd79ab32c1e18121451baac12652690a25347fe2`: B04 run `53303424692` SUCCESS, **199 passed**, including the new fail-closed registry composition tests. Ethereum point-in-time probe blocks 26764819–26764823 returned 724 observations; continuity NOT_PROVEN. A0a run `53303424595` SUCCESS with D6 PASS, 16 isolated D6 fixtures, governance validation PASS, baseline 911 passed / 27 skipped and PR full regression **1403 passed / 27 skipped / 1 warning**. Unit06 run `53303424629` SUCCESS: component/frontend/integration/package and full regression **1403 passed / 27 skipped / 1 warning**; optional-live SKIPPED. A0b, A0c, Unit04, B01, CodeQL and pip-audit also SUCCESS on this head. B02 run remained pending without jobs at inspection; prior head `4402f85839c164c75535ceb84a3d463f7e3543b4` B02 SUCCESS (Unit10 187 passed, Unit11 211 passed) with no intervening changes to Units10–20. Unit22 remains PARTIAL / NOT ACCEPTED pending authenticated API composition, model/provider adapter, conversational UX and owner acceptance.


## 2027-01-02 — Exact-head verification after Unit22 registry composition

Exact PR #127 head `2b3bc19b72c4ac11e7d1bbad6264b76bdbc464fe`; all configured workflows SUCCESS:
- A0a `53303864593`: D6 PASS; 16 isolated D6 cases PASS; governance validation PASS; baseline regression 911 passed / 27 skipped; PR full regression 1403 passed / 27 skipped / 1 warning; final repository integrity PASS.
- A0b `53303864625`: focused HTTP policy and full deterministic regression SUCCESS.
- A0c `53303864425`: focused provenance and full deterministic regression SUCCESS.
- Unit04 `53303864503`: backend and point-in-time connectivity jobs SUCCESS.
- B01 `53303864450`: Unit07/08 limited-scope evidence SUCCESS.
- B02 `53303864410`: Unit10 187 passed; Unit11 211 passed; Unit12 17; Unit13 30; Unit14 4; Unit18 6; Unit19 6; Unit20 6.
- B04 `53303864442`: cross-unit suite 199 passed; bounded Ethereum probe returned 530 observations over blocks 26764840–26764844; continuity NOT_PROVEN.
- Unit06 `53303864661`: frontend, component, integration, package and full regression SUCCESS; 1403 passed / 27 skipped / 1 warning; optional-live SKIPPED.
- Unit25 pip-audit `53303864463`: SUCCESS; no known vulnerabilities found. CodeQL `53303864525`: SUCCESS; Python/JavaScript security-extended analysis completed and SARIF uploaded; findings still require review.

Unit22 remains PARTIAL / NOT ACCEPTED pending authenticated API composition, model/provider adapter, conversational Arabic/English UX and owner acceptance. Other units retain their previously recorded limited scopes; this CI does not establish continuous LIVE coverage or production eligibility. No APK built; PR remains open/unmerged.
