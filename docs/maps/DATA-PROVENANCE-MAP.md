# Data and Provenance Requirements Map

| Data domain | Units | Required evidence |
|---|---|---|
| Exchange market data | 04–05, 07–08, 10, 13 | Venue, instrument identity, source timestamp, ingestion timestamp, capability and freshness |
| On-chain and entity flows | 03, 09, 20 | Chain/network, contract or wallet identity, attribution limits, deduplication, provenance |
| News, macro and events | 06, 15–17 | Publisher/provider, publication and ingestion times, vintage/revision, source tier, uncertainty |
| Derived analytics | 10–14, 18–19 | Input lineage, deterministic calculation, evidence-family independence, calibration and risk |
| User-facing and AI outputs | 21–23 | Data freshness and source status exposed; no fabricated LIVE or uncalibrated probabilities |

Missing or inaccessible sources remain UNVERIFIED/ADAPTER_REQUIRED; a successful database write is not source-health evidence.
