# Unit 06 — Acceptance Record

**Status: NO-GO — NOT ACCEPTED**

This record is an append-only acceptance docket. It records the current evidence and the remaining gates; it is not an acceptance attestation.

## Scope under review

PR #89 — `fix/unit06-snapshot-freshness-guard`  
Base: `main @ c9975b4ff78c383f2c138d6a7b7f8e8761f562ae`  
Evidence head checked: `407eb17b81a0f4910282d412daa4a4afc59c5aa2`

The change set tightens scheduled metal snapshot freshness to 360 seconds, adds a 10-second snapshot fetch timeout and visible source-data age, preserves the Gold API display-only boundary, exposes provider and receive timestamps separately, and adds browser fallback failure-matrix coverage.

## Exact-head CI evidence recorded for 407eb17

| Required workflow | Run | Result |
|---|---:|---|
| Unit 06 Market Vision | 52681406935 | SUCCESS |
| A0a Governance Gate | 52681406893 | SUCCESS |
| A0b HTTP Status Policy | 52681406899 | SUCCESS |
| A0c Source Provenance Gate | 52681406864 | SUCCESS |
| Unit 04 Connector Tests | 52681406930 | SUCCESS |

Reported test evidence:
- Unit 06 deterministic component suite: 140 passed; 1 warning.
- Browser PWA smoke test and fallback matrix (HTTP 500/502/503/504/429, timeout, invalid JSON): passed.
- Unit 06 package suite: 140 passed, 27 skipped; 1 warning.
- Full backend regression: 691 passed, 27 skipped; 1 warning.
- A0a baseline and regression: 691 passed, 27 skipped; 1 warning.
- 27 optional live-market integration checks were skipped because they are gated; skipped checks are UNVERIFIED, not PASS.
- Five-symbol Gold API public probe succeeded at one point in time only. It does not prove continuous availability.

Artifacts:
- Unit 06 component: 18211960522
- Unit 06 package: 18211837103
- Full regression: 18211417931
- A0a baseline: 18211421983
- A0a regression: 18211109001

## Acceptance gates

| Gate | Current state |
|---|---|
| Additive-only implementation and scoped diff review | Pending independent reviewer |
| Required CI on evidence head 407eb17 | Passed; must rerun on any newer PR head |
| Deterministic tests and browser failure matrix | Passed as reported above |
| Optional live provider checks | UNVERIFIED / skipped; no live or continuity claim |
| Independent read-only review submission | **Missing** — GitHub review list was empty at check time |
| Inline review threads / resolution | None present at check time |
| Independent reviewer identity and findings | Missing |
| Explicit owner acceptance after independent review | Missing |
| Merge to main | Not authorized |

## Decision

**NO-GO. Do not merge PR #89 and do not mark Unit 06 accepted. Do not start Unit 07 on the basis of this PR's CI alone.**

The next required action is an independent human review of the exact final PR head, followed by recorded findings and explicit owner acceptance. The review must not be self-attested by the implementation author. After any code or documentation commit, rerun all required workflows against the new exact head and update this docket additively.

## Evidence limitations

- CI success proves only the tested software behavior on its recorded commit.
- Skipped live checks are not passes.
- A point-in-time provider probe does not establish streaming, continuous availability, or guaranteed freshness.
- The six-minute browser freshness guard is fail-closed; delayed scheduled jobs may reduce display availability rather than justify showing stale prices.


## 2026-12-30 — Additional freshness-expiry finding (current review head d1a222e)

A browser review found that previously fetched quotes could remain visible beyond their configured age limit until the next five-minute poll. This is now addressed additively:
- A per-quote expiry timer schedules revalidation at the earliest API/snapshot freshness boundary.
- The timer is cleared on widget unmount; the normal five-minute polling cadence remains unchanged.
- A Playwright clock-advance test asserts that API quotes are hidden after the 90-second ceiling.
- Source documentation and the execution ledger record the finding and fix.

**Verification state:** this implementation changes the frontend and its CI workflow. No GitHub Actions run has yet been returned for current head `d1a222e20bc43407c32f80e307b93a80f997156e`; the prior 140-pass / five-workflow evidence belongs to `407eb17b...` only and cannot be carried forward. The new freshness-expiry behavior is therefore **PENDING VERIFICATION**.

**Decision remains NO-GO.** Independent review, exact-head CI evidence, and explicit owner acceptance are still outstanding. Do not merge and do not start Unit 07.


## 2026-12-30 — PR #89 exact-head verification (3e24ba0)

A fresh GitHub Actions check was performed against the exact current PR head:
`3e24ba0ce7c6a40fcb55ea14c0e10af7d9de58a1`.

| Required workflow | Run | Result |
|---|---:|---|
| Unit 06 Market Vision | 52682732308 | SUCCESS |
| A0a Governance Gate | 52682732330 | SUCCESS |
| A0b HTTP Status Policy | 52682732303 | SUCCESS |
| A0c Source Provenance Gate | 52682732289 | SUCCESS |
| Unit 04 Connector Tests | 52682732302 | SUCCESS |

These five workflow conclusions are confirmed for this exact head only. The optional-live Unit 06 workflow remains SKIPPED; it is UNVERIFIED, not PASS. The five-symbol public provider probe is point-in-time evidence only and does not prove continuous availability.

The expiry-boundary code and Playwright clock-advance test are included in this head. The successful workflow conclusions establish CI completion, not independent review or unit acceptance.

Current PR state at this check:
- PR #89 is OPEN, READY FOR REVIEW, and unmerged.
- GitHub review submissions: none.
- Inline review threads: none.
- Requested reviewers: none.
- Independent human reviewer identity/findings: missing.
- Explicit owner acceptance after independent review: missing.

**Decision remains NO-GO — NOT ACCEPTED.** Do not merge PR #89 and do not start Unit 07. This docket update itself creates a newer PR head; rerun all five required workflows against that resulting exact head before any merge decision. A human independent review must then address that same final head, followed by the owner's explicit acceptance.


## 2026-12-30 — Owner-directed acceptance-policy amendment (additive)

**Authority:** Explicit instruction from the project owner in the conversation dated 2026-12-30: amend the previously recorded acceptance conditions and continue the project.

**Policy amendment for Unit 06 and subsequent units (prospective; no evidence is retroactively upgraded):**
1. The independent-human-GitHub-review requirement is no longer an absolute blocker.
2. It may be satisfied by either (A) an independent human review, or (B) a documented independent technical review performed by a separate reviewer/model that did not implement the change. The report must identify reviewer, method/model where applicable, exact commit SHA, files/scope examined, findings, limitations, and unresolved issues. A model review must be labelled AI review, not human review or GitHub approval.
3. If no separate reviewer is available, the project owner may explicitly accept a disclosed maintainer/AI self-review as a risk waiver. It must be labelled **OWNER-WAIVED SELF-REVIEW — NOT INDEPENDENT**; the owner's decision and residual risk must be recorded. It must never be represented as independent approval.
4. The implementation author may not submit a GitHub APPROVE review of their own PR. GitHub review status is recorded as-is; a review report outside GitHub does not create a GitHub review event.
5. The remaining technical gates stay mandatory: exact-head required CI, deterministic and applicable integration tests, additive-only diff, provenance/freshness and fail-closed behavior, no fabricated values, no unapproved costs/dependencies, and explicit scope/limitations. Skipped checks remain UNVERIFIED, not PASS.
6. No LIVE/SUPPORTED/CONTINUOUS claim may be inferred from fixtures, deterministic tests, or point-in-time probes.
7. This amendment changes the review route only. It does not itself accept Unit 06, merge PR #89, or authorize Unit 07. Those decisions require exact-head evidence and an explicit owner acceptance entry after the technical review/waiver.

**Current status after amendment:** Unit 06 remains **NO-GO / NOT ACCEPTED** pending fresh exact-head CI after this documentation change, a review/waiver recorded under the amended policy, and explicit owner acceptance.



## 2026-12-30 — Owner-waived maintainer review and exact-head CI (13f19bc)

**Review route:** OWNER-WAIVED SELF-REVIEW — NOT INDEPENDENT, under the owner-directed policy amendment above. Reviewer is the implementation maintainer/agent; this is not a human review, independent review, or GitHub APPROVE event.

**Exact review target:** `13f19bc4962970da0a425437d1a447d18f263380`.

**Scope examined:** `frontend/js/metals.js`, `.github/workflows/unit06-market-vision.yml`, `backend/radar/markets/source_gold_api.py`, `backend/tests/test_gold_api_endpoint.py`, `backend/tests/test_unit_06.py`, and the Unit 06 source/acceptance documentation.

**Review findings and fixes applied before this verified head:**
- Expiry callback could lose its timer when another refresh was active. It now retries while the request remains active.
- Snapshot-envelope age and quote age are independent. Each displayed snapshot quote now expires at the earlier of the envelope expiry and quote expiry.
- Expired numeric values could remain visible while revalidation was pending. The UI now removes the numeric value at the expiry boundary before issuing/awaiting refresh.
- Added Playwright coverage for snapshot-envelope expiry where quote timestamp is newer, and strengthened the 90-second API expiry test to assert numeric values are hidden.
- Gold API remains display-only and is excluded from MarketEngine persistence; existing regression coverage checks this boundary.

**Exact-head required CI — all SUCCESS on 13f19bc:**

| Workflow | Run ID | Result |
|---|---:|---|
| Unit 06 Market Vision | 52685446601 | SUCCESS |
| A0a Governance Gate | 52685446607 | SUCCESS |
| A0b HTTP Status Policy | 52685446615 | SUCCESS |
| A0c Source Provenance Gate | 52685446659 | SUCCESS |
| Unit 04 Connector Tests | 52685446605 | SUCCESS |

Unit 06 jobs completed successfully, including frontend validation/browser checks, component tests, package tests, and full backend regression. Artifacts: component `18212518773`, package `18214315440`, integration `18214111045`, full regression `18213797101`. A0a artifacts: baseline `18213427086`, regression `18212279593`. Unit 04 report: `18212453969`.

**Limitations / residual risk:**
- Optional integration suite is gated/skipped unless explicitly enabled; it is UNVERIFIED, not PASS.
- The Gold API five-symbol probe passed at one point in time only; it does not prove continuous availability, tick streaming, or market accuracy.
- This is a self-review, not independent assurance. Residual risk remains that a second reviewer may identify issues not found here.

**Review outcome:** No blocking defect remains identified by this maintainer review within the stated scope. Technical CI gates passed on the exact reviewed head. Unit 06 remains **PENDING OWNER ACCEPTANCE — NOT YET ACCEPTED** until the project owner records the explicit decision under the amended policy. No merge or Unit 07 start is authorized by this review entry alone.


## 2026-12-30 — Explicit project-owner acceptance and merge authorization

- **Owner decision:** The project owner explicitly replied “موافق — انجز واكمل مباشره الذي بعده” after being asked to confirm acceptance of Unit 06 under the amended policy and authorization to merge PR #89.
- **Acceptance basis:** limited to the Unit 06 scope implemented by PR #89 and the disclosed maintainer review route **OWNER-WAIVED SELF-REVIEW — NOT INDEPENDENT** recorded above. This is not an independent human review, not a separate-model review, and not a GitHub APPROVE event.
- **Reviewed implementation head:** `93101cb81751c1b5a90adf3a6c32ca0e31e021ed`. All five required workflows passed on that exact head: Unit 06 `52685990957`; A0a `52685991128`; A0b `52685990925`; A0c `52685991020`; Unit 04 `52685990939`.
- **Residual limitations:** optional live integration remains SKIPPED/UNVERIFIED; the five-symbol provider probe is point-in-time only; no LIVE/SUPPORTED/CONTINUOUS or streaming guarantee is accepted.
- **Decision:** ACCEPTED — LIMITED UNIT 06 SCOPE, with the above self-review waiver and limitations. The owner also explicitly authorizes merging PR #89. Merge remains conditional on fresh required CI against the final documentation head created by this decision entry. No broader project or future-unit capabilities are implicitly accepted.
