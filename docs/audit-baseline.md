# A0a — Measured Audit Baseline

**Recorded:** 2026-12-25  
**Repository:** `bsamrashed2024-a11y/radar`  
**Verified main HEAD:** `c8f2a713516c9b987d29a58334aaa54f14a5a22f`  
**Commit subject:** `ci: expose Unit 06 manual workflow dispatch from default branch`

## 1. Existing evidence inspected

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

## 3. Baseline constraints and known gaps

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

## 6. Evidence references

- Main commit: https://github.com/bsamrashed2024-a11y/radar/commit/c8f2a713516c9b987d29a58334aaa54f14a5a22f
- Actions run: https://github.com/bsamrashed2024-a11y/radar/actions/runs/51688265729
- Workflow source: https://github.com/bsamrashed2024-a11y/radar/blob/main/.github/workflows/unit06-market-vision.yml
