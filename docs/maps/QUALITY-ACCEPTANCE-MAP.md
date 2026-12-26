# Quality and Acceptance Requirements Map

| Control family | Units | Required positive and negative evidence |
|---|---|---|
| Baseline and persistence | 01–02 | Exact-SHA regression, migration immutability, transaction and audit checks |
| Trust and connectors | 03–06 | Provenance, freshness, identity, capability, 403/451 and provider-failure behavior |
| Analytics correctness | 07–20 | Deterministic calculations, missing/stale input handling, no leakage or correlated double-counting |
| Client and operations | 21–23, 26 | Localization, navigation, offline behavior, notification lifecycle, reproducible packaging |
| Governance and security | 24–25 | Secret/dependency scans, exception registry, D6 positive/negative fixtures, audit evidence |

Acceptance is per unit and exact commit. Mock, deterministic Integration, and Live evidence are reported separately; skipped/unavailable tests are not PASS.
