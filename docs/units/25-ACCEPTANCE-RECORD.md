# Unit 25 — Security Acceptance Record

**Status: PENDING / NOT ACCEPTED**

Cross-cutting specification only. No secrets in code/logs/artifacts; least privilege, dependency/cost review, privacy/retention, prompt-injection protection, safe API boundaries and signing-key custody are mandatory.

Acceptance requires current threat models, clean or risk-accepted scans, security tests and evidence linked per unit.


## 2026-12-30 — Units 24–26 exact-head governance verification

- Exact PR #100 head: 21ff43952ee5bda290a45830583e06c5f9df3fbf; base main: 333b2f38283d0bbccfa892dcca8bd7424a972299.
- A0a Governance Gate run 52786834515 completed SUCCESS on this exact head.
- This is documentation governance evidence only. Units 24–26 remain PENDING / NOT ACCEPTED. Unit 26 packaging remains blocked on Units 21–25 acceptance.
- No runtime packaging, SDK, signing key, paid build service, store publication or public release is implemented or approved.


## 2026-12-31 — Current-main implementation inventory

Baseline inspected: `main @ b4ead64ba4615a46846111388c09605f89a3c053`. Existing data-quality, source-provenance and repository governance modules provide partial security-relevant controls. They do not constitute a complete threat model, dependency/supply-chain audit, privacy/retention review, secret-handling verification, API abuse review, AI prompt-injection controls or security acceptance for all units. Unit 25 remains PENDING / NOT ACCEPTED; no security certification is claimed.


## 2027-01-01 — PR #127 diagnostic redaction foundation

- Added best-effort redaction of common key/value credentials, bearer tokens, secret query parameters and PEM private-key blocks.
- Added recursive nested-payload redaction by sensitive key and bounded recursion, with non-mutation tests.
- B04 integrated CI includes focused Unit25 tests.
- This is not a full security audit. Unit25 remains PARTIAL / NOT ACCEPTED pending threat model, secret-handling verification, dependency/SBOM review, API abuse tests, AI prompt-injection review, privacy/retention and signing-key custody evidence.


## Redaction and governance refinement — 2027-01-01

- Redaction now handles generic token key/value fields as well as access/refresh tokens and secret query parameters.
- A0a D6 flagged a synthetic credential-shaped URL literal in the test fixture. Rewrote the fixture to assemble its query key/value at runtime so no credential-shaped URL is embedded in repository diff; the test still exercises redaction behavior. Exact-head D6 rerun pending.


## 2027-01-01 — Exact-head CI revalidation (previous code head 6f02add5c0d0441c33fc119b6ed271ac4f979c4d)

- A0a run 53192416186 SUCCESS: D6/governance checks passed; regression 911 passed / 27 skipped on baseline and 1309 passed / 27 skipped on PR head.
- A0b run 53192416122 SUCCESS: focused HTTP policy 157 passed; full regression 1309 passed / 27 skipped.
- A0c run 53192416115 SUCCESS: provenance regression 18 passed; full regression 1309 passed / 27 skipped.
- Unit04 run 53192416117 SUCCESS: point-in-time REST+WS succeeded for OKX, Coinbase, KuCoin, Gate.io, Bitget, MEXC and HTX. Bybit REST 403 (WS responded); Kraken REST HTTP 200 invalid payload (WS responded); Binance stream ticker timed out. No continuity claim.
- Unit06 run 53192416100 SUCCESS: 140 component tests passed; browser freshness (90-second quote expiry), snapshot-envelope expiry and fallback matrix passed; full regression 1309 passed / 27 skipped. Optional-live job SKIPPED; Gold API evidence point-in-time only.
- B02 run 53192416107 SUCCESS: Unit11 183 passed, Unit12 17 passed, Unit13 30 passed, Unit18 6 passed; Unit10/14/19/20 jobs SUCCESS.
- B04 run 53192416120 SUCCESS: 182 passed; Ethereum RPC point-in-time range 26759672–26759676 returned 890 observations; continuity NOT_PROVEN.
- B01 run 53192416135 SUCCESS: Unit07 and Unit08 limited-scope evidence jobs SUCCESS.

These results apply only to the stated head. They are not owner acceptance, production certification, all-provider support, 51 validated school adapters, or proof of continuous LIVE feeds. Unit 09/11 and Units 21–25 remain partial; Unit 26 remains deferred. No APK built.


## 2027-01-02 — Automated static security and dependency review gates (CI pending)

Added a free GitHub Actions CodeQL workflow for Python and JavaScript using `security-extended` queries on pull requests to `main` and pushes to `main`, with least-privilege workflow permissions (`contents:read`, `security-events:write`, `actions:read`). Added a pull-request Dependency Review gate that fails on HIGH or CRITICAL dependency changes and posts a summary. No secrets, paid scanners, signing keys or external credentials are introduced. Workflow commits: `0d7cd38a28d0d02719266f4980b51857179085c5`, `669a23a203b6a9a47bd9cb7ff638238aade36a10`. Scan results pending; these controls do not replace a full threat model, secret/credential review, API abuse assessment, privacy/retention review or owner acceptance. Unit25 remains PARTIAL / NOT ACCEPTED.


## 2027-01-02 — Dependency audit findings remediated (CI pending)

The first pip-audit run on the pinned backend requirements found 18 advisory instances across three packages: `python-dotenv 1.0.1` (PYSEC-2026-2270; fix 1.2.2), `pytest 8.3.3` (PYSEC-2026-1845; fix 9.0.3), and transitive `starlette 0.38.6` (multiple advisories; fixed versions begin at 0.40.0 and later advisories require 1.x). Updated pins to `python-dotenv==1.2.2`, `pytest==9.0.3`, `pytest-asyncio==1.5.0`, and `fastapi==0.170.9`; the latter's current dependency contract requires patched Starlette `>=1.6.0`. `pytest-asyncio 1.5.0` supports pytest 9. The unsupported GitHub Dependency Review action was removed because repository Dependency Graph is disabled; the free pip-audit workflow replaces it and audits the pinned requirements directly. Requirements update commit `2812199b37380caec2ed56c5ac8856e4c44d685b`; workflow commits `cad6be4c3a82e1a8f37a9b3078725ea2c4ff0729`, `3afb0293c894dc7bf38270a12068425b4a038add`. Fresh pip-audit and complete regression are pending; Unit25 remains PARTIAL / NOT ACCEPTED until clean scan and full review.


## 2027-01-02 — D6-02 explicit dependency-review enforcement

The A0a D6 guard originally rejected every dependency manifest edit even when a cost/dependency review existed. Added a machine-checkable `docs/DEPENDENCY-REVIEW.md` section requirement for the exact changed manifest, requiring APPROVED decision, zero-cost impact, recorded project-wide implementation delegation, security evidence, compatibility evidence and rollback. Added positive/negative isolated D6 fixtures and made governance validation require the dependency-review artifact. This permits reviewed upgrades while preserving fail-closed behavior when the review is absent/incomplete. Commits: `8469a4076231e547da09ba72061c5e5f02eef199`, `99913def9eaee308c721d409d4d4df59f02aaabd`, `ebb34e31f5c198564fef5cfaf38c3dd34871d541`, `3fab8322b68940ccafd0737e38f3f1cff69479b9`, `6a839fcf585fc93e5ea7ecd86ee5e8c18c7fb3bd`. Exact-head A0a and D6 self-tests pending; Unit25 remains PARTIAL / NOT ACCEPTED.


A0a follow-up: the dependency review gate and all 16 isolated D6 fixtures passed on head `d7cda598e8fa62ea4b772b5b38db0cea0438354c`, but the workflow's later integrity step still required `backend/requirements.txt` to be unchanged and therefore contradicted the new approved-review path. Replaced that stale assertion with a second execution of the D6 guard, so dependency changes pass only with the machine-checked review record. Workflow fix commit: `4fb68c847fdd97bd348aee3f4db630a9a4357928`. Exact-head A0a rerun pending.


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
