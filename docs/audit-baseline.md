# A0a — Measured Audit Baseline

**Recorded / current reconciliation:** 2026-12-26  
**Repository:** `bsamrashed2024-a11y/radar`  
**Current verified main HEAD:** `cec9d30cea2819a94770e13ebf415f46e1c237ee`  
**Current commit timestamp (UTC):** `2026-12-26T05:57:26Z`  
**Historical initial audit HEAD:** `c8f2a713516c9b987d29a58334aaa54f14a5a22f`  
**Current commit subject:** `Add account-free five-minute metals price snapshots to Pages (#13)`  
**Historical initial audit subject:** `ci: expose Unit 06 manual workflow dispatch from default branch`

## 1. Historical initial evidence inspected (baseline `c8f2a71`)

The original audit below is intentionally preserved as historical evidence; its test outcomes are not attributed to the current `main` SHA.



GitHub Actions run `51688265729` was inspected through its job summaries and runner logs.

| Job | Result | Evidence |
|---|---|---|
| full-regression | PASS | `pytest tests -ra --tb=short --html=unit06-regression-report.html --self-contained-html` → **338 passed in 65.71s** |
| component-tests | FAIL / NO TESTS | `tests/test_unit_06.py` not found; pytest exit 4 |
| integration-tests | FAIL / NO TESTS | `tests/test_integration_06.py` not found; pytest exit 4 |
| package-tests | FAIL / NO TESTS | `tests/test_unit_06.py` not found; pytest exit 4 |
| optional-live | FAIL / UNVERIFIED | `tests/test_integration_06.py` not found; no live-provider conclusion possible |

**Important:** 338 passing tests establish only the observed full-regression result for the workflow checkout. The workflow job endpoint did not expose the run's head SHA in the retrieved job payload, so the exact tested SHA is **not independently confirmed here**. The current main HEAD was separately verified as shown above. Do not describe this as a fresh local pytest run or as proof of live connectivity.

## 2. Workflow observations

The workflow `.github/workflows/unit06-market-vision.yml`:
- Runs component, integration, package, and full-regression jobs.
- Uses Python 3.11 and installs `backend/requirements.txt`.
- Has `workflow_dispatch` with optional `run_live`.
- Live checks require `FRED_API_KEY` and `EIA_API_KEY`.
- Its push trigger is limited to `feature/unit-06-market-vision` and backend/workflow paths; a docs-only commit on this A0a branch will not trigger it.

No manual dispatch API action was available in the connected GitHub tools during this execution. No CI run has been falsely marked as newly executed.

## 3. Historical baseline constraints and known gaps — `c8f2a71` only

**Historical-snapshot warning:** The observations in this section describe the initial audit checkout `c8f2a713516c9b987d29a58334aaa54f14a5a22f` and its workflow context only. In particular, the statement that dedicated Unit 06 test files were absent must not be attributed to current `main @ cec9d30`. Section 7 is the current reconciliation.

1. The dedicated Unit 06 test files referenced by CI are absent at the observed checkout.
2. Full regression passing does not validate external-provider access or continuous WebSocket delivery.
3. 403 must remain distinct from 451: 403 = access denied / restriction unknown; 451 = geo-blocked only when the response/evidence explicitly establishes that condition.
4. External-market writes require their own provenance, freshness, identity, and TTL gate; crypto DataGate alone is insufficient.
5. Existing source-status ownership and LIVE defaults require correction in the later approved implementation batches, not in A0a.
6. No new production code, migration, dependency, API key, or paid service is introduced in A0a.

## 4. A0a measured scope

- Main HEAD recorded.
- Existing CI logs and outcomes inspected.
- Working branch created from verified main.
- Governance artifacts and acceptance template added only.
- Production files intentionally untouched.
- Local working-tree status and local pytest were not accessible through this GitHub-only execution environment.

## 5. Recheck triggers

Re-measure the baseline if:
- main advances before A0a closes;
- PR #3 changes the Unit 06 base or conflict state;
- test paths or workflow triggers change;
- Python/dependency versions change;
- any baseline failure is fixed or the full regression is rerun.

## 6. Historical evidence references — initial audit `c8f2a71`

**Historical-only:** These links support the initial audit snapshot and are not current-main evidence. The `338` test count belongs only to the historical run context described in sections 1 and 6; it is not a test count for `cec9d30`.

- Main commit: https://github.com/bsamrashed2024-a11y/radar/commit/c8f2a713516c9b987d29a58334aaa54f14a5a22f
- Actions run: https://github.com/bsamrashed2024-a11y/radar/actions/runs/51688265729
- Workflow source: https://github.com/bsamrashed2024-a11y/radar/blob/main/.github/workflows/unit06-market-vision.yml


## 7. Current main reconciliation — 2026-12-26

- Exact current `main` commit: [`cec9d30cea2819a94770e13ebf415f46e1c237ee`](https://github.com/bsamrashed2024-a11y/radar/commit/cec9d30cea2819a94770e13ebf415f46e1c237ee), created at `2026-12-26T05:57:26Z`.
- Unit 06 PRs #9, #12, and #13 are merged into this baseline. PR #13 head CI run [51905632161](https://github.com/bsamrashed2024-a11y/radar/actions/runs/51905632161) reports its core jobs successful. This is workflow-level evidence for that exact PR head, not proof of all-market coverage or continuous/tick-by-tick data.
- PR #14 (C-01) is separate and unmerged at this measurement; none of its files are included in this baseline or in H-01.
- The baseline A0b and A0c workflows were scoped to `push` events on their respective repair branches. A0a was not present on `main`. Therefore these files did not constitute general pull-request gates for `main`.
- H-01 adds A0b/A0c pull-request triggers with `backend/**` and their own workflow-file path filters. These checks are intentionally path-limited and may not emit a check-run for docs-only or unrelated PRs. **Do not configure A0b/A0c `deterministic-regression` as Required Status Checks while these filters remain.** Before making them required, remove the PR `paths` filters (or add an always-running stable job and require that job instead). A0a has no PR path filter and is the only proposed general-purpose gate among these three.
- GitHub branch protection and required-status-check settings were not verified through the available repository API and are not changed by H-01.
- H-01 branch `fix/h01-main-pull-request-governance` is based directly on the exact current `main` SHA above. All changes remain outside `main` until owner review and approval.
