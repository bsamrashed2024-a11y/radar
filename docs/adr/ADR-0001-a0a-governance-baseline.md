# ADR-0001: A0a Governance and Measured Baseline

- **Status:** Accepted for A0a documentation scope
- **Date:** 2026-12-25
- **Decision owner:** Project owner
- **Baseline:** main `c8f2a713516c9b987d29a58334aaa54f14a5a22f`

## Context

The repository contains prior implementation across Units 01–06 and open PR work. Re-auditing or rebuilding those units wholesale wastes effort and risks breaking accepted behavior. Existing CI evidence also contains both a passing full regression and failing Unit 06-specific jobs caused by absent test files.

## Decisions

1. A0a is governance/evidence only. No production source, database schema, migration, dependency, or workflow behavior is changed.
2. All implementation work occurs on an independent branch. `main` and existing PR branches remain untouched.
3. Existing implementation is reused; future changes are additive and must preserve compatibility.
4. Unit acceptance requires exact-SHA evidence and separates Mock, deterministic Integration, and Live results.
5. 403 means access denied / restriction unknown; 451 may mean geo-blocked only with explicit evidence.
6. External-market data requires a gate independent of crypto DataGate.
7. Migration numbering and any forward-only schema extension must be resolved in a later ADR after PR #3 reconciliation. Existing migrations 001–004 are not edited.
8. D6 checks and numbered exceptions are required after every implementation batch.
9. No merge to main, force push, paid dependency, or paid hosting without the relevant explicit approval.

## Baseline evidence

See [audit-baseline.md](../audit-baseline.md). Observed full regression: 338 passed in 65.71s. Dedicated Unit 06 component/integration/package jobs did not run tests because the referenced test files were absent. Live result remains unverified.

## Consequences

- The measured baseline is useful but incomplete for Unit 06 and does not establish live provider connectivity.
- The next implementation gate is A0b (403/451 compatibility), only after A0a evidence and D6 review.
- This ADR does not authorize any schema migration or PR merge.
