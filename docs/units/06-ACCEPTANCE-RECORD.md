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
