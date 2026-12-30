# B01 Read-only API Contract

**Contract:** `b01-read-v1`
**Status:** limited-scope read surface; not production eligible by default.

## Routes

| Method | Route | Required query parameters |
|---|---|---|
| GET | `/api/v1/b01/liquidity/latest` | `market_id`, `source_id` |
| GET | `/api/v1/b01/liquidity/history` | `observation_id`, `market_id`, `source_id` |
| GET | `/api/v1/b01/derivatives/latest` | `metric`, `market_id`, `source_id` |
| GET | `/api/v1/b01/derivatives/history` | `metric`, `observation_id`, `market_id`, `source_id` |
| GET | `/api/v1/b01/liquidations/history` | `event_id`, `market_id`, `source_id` |

Derivative metric allowlist is owned by `B01ReadService`; unsupported values fail closed. Spot markets cannot be read through derivative routes. Market/source identity must match exactly.

## Response boundary

Responses include:
- `kind` and `contract_version`
- `source`, `market_id`, `observed_at`, `received_at`
- `data_state`, `integrity`, `freshness`
- `capability.origin_eligible`, `capability.continuity_verified`, `capability.production_eligible`
- The raw `observation` returned by the internal read service.

The API never invents a fallback value. Missing rows return 404, invalid identity/market/metric returns 400, and storage unavailability returns 503. Freshness remains `UNASSESSED`; `production_eligible` remains false. Historical REST metrics do not inherit continuity from mutable stream state.

## Health

- `GET /health` is liveness only.
- `GET /health/ready` requires an existing SQLite file and a readable applied `schema_version`; otherwise it returns 503.

## Deployment configuration

- The frontend reads the API prefix from the `radar-api-base` meta element. The current relative default is retained.
- Cross-origin requests are disabled unless `RADAR_CORS_ORIGINS` contains an explicit comma-separated origin allowlist. Credentials are disabled; only GET/HEAD/OPTIONS are allowed.
- This repository change does not deploy FastAPI. GitHub Pages remains static until the owner selects a host or explicitly chooses snapshot-only operation.

## Audit and privacy

Request logs include request ID, method, path, status and duration; query strings, request bodies, headers and exception messages are excluded. The response echoes a validated request ID or generates one. API keys must remain server-side.
