# Unit 22 — Radar AI read-only context and tool boundary

## Status
NOT ACCEPTED — contract/security foundation only. No conversational AI product or production data-reader integration is claimed.

## Implemented
- Immutable evidence envelope with source, timestamps, unit/formula version, origin, data state, capability, freshness, completeness and limitations.
- Point-in-time context conversion rejects evidence evaluated after the requested as-of instant.
- Retrieved text is explicitly marked UNTRUSTED_DATA and cannot become user instructions, grant tool authority or override system policy.
- Read-tool requests require an allowlisted name and a registered handler; unsafe generic SQL/command/path/URL/mutation arguments are rejected.
- Empty-by-default ReadOnlyToolRegistry requires an explicit read_only declaration, callable handler, allowlisted name and rejects duplicate registrations.
- Tests cover evidence validation, point-in-time boundaries, inert retrieval, missing handlers, unsafe requests and registry registration/invocation.

## Exact-head CI
Candidate SHA: `03485245451ea9ebd3e5b34c78d0c1b9d5d5bc86`.
- A0a run 53129910099: SUCCESS.
- A0b run 53129910080: SUCCESS.
- A0c run 53129910088: SUCCESS.
- Unit04 run 53129910123: SUCCESS (complete backend suite and point-in-time connectivity probes).

## Remaining acceptance requirements
- Implement and review actual read handlers for the supported Radar domains; each must have deterministic side-effect and authorization tests.
- Connect evidence retrieval and context assembly to real app data with provenance and as-of guarantees.
- Integrate conversational UI/provider only after owner-approved privacy, security, cost and free-first review.
- Add adversarial prompt-injection, data-exfiltration, authorization and tool-boundary tests.
- Verify Arabic/English UX and cross-unit evidence coverage.
- Owner acceptance required. No write/action tools, trading or notification dispatch are permitted under this unit.

## Limitations
The `read_only=True` registration flag is an owner declaration, not a technical proof that an implementation has no side effects. No production handlers are registered. No LLM/provider, retrieval pipeline, chat UI or persistent conversation store is included.
