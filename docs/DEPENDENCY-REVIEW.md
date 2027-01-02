# Dependency and Cost Review

This file is the machine-readable D6-02 review record for dependency-manifest changes.
A review authorizes a change to enter CI; it does not override failing tests or security gates.

## Review: backend/requirements.txt

- Decision: APPROVED
- Cost impact: ZERO
- Owner authorization: Project-wide implementation delegation
- Change type: Upgrade existing pinned dependencies only; no new runtime package names and no paid services.
- Security evidence: Unit 25 pip-audit run 53301504055 identified 18 advisory instances across python-dotenv 1.0.1 (PYSEC-2026-2270), pytest 8.3.3 (PYSEC-2026-1845), and transitive Starlette 0.38.6. The required fixed versions reported by the audit were python-dotenv 1.2.2, pytest 9.0.3, and Starlette >=1.6.0. FastAPI 0.170.9 declares the patched Starlette dependency floor; pytest-asyncio 1.5.0 supports pytest 9.
- Version changes: fastapi 0.115.0 -> 0.170.9; python-dotenv 1.0.1 -> 1.2.2; pytest 8.3.3 -> 9.0.3; pytest-asyncio 0.24.0 -> 1.5.0.
- Compatibility evidence: Exact-head Unit 10/11 and B04 tests passed before the dependency upgrade. Full post-upgrade B02, A0a/A0b/A0c, Unit04/06 and B04 CI is required before merge; pending at review creation.
- External service / subscription impact: None. pip-audit and CodeQL execute in GitHub Actions; no external API key or paid scanner is used.
- Rollback: Do not merge if compatibility or security gates fail. Select patched compatible versions and rerun the full regression; do not restore vulnerable pins as an accepted end state.
- Review scope: This approval is limited to the four version changes listed above in backend/requirements.txt. Any additional dependency or manifest change requires a new review section.
