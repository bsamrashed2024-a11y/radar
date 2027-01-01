# Unit 22 — Context-Aware Radar AI

**Batch:** B07 (paired with Units 21 and 23)  
**Specification:** DRAFT BASELINE — READ-CONTRACT DEPENDENCY GATED  
**Implementation:** NOT STARTED  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## Purpose and boundary
Provide a contextual assistant that explains Radar data and every accepted module using traceable read-only evidence. It must distinguish observed facts, derived metrics, hypotheses, unknowns and unsupported capabilities. AI is an explanation layer, not a market-data source, execution engine or substitute for calibration.

## Provider and status separation
AI provider is switchable and optional: none, Gemini or Groq may be considered as adapters only after terms, free-tier limits, privacy, rate limits and owner approval are verified. No paid API, paid hosting or subscription without explicit approval. Secrets are environment-only and never logged or committed.

Expose four independent statuses: application, backend, market-data collection and Radar AI/provider. A configured AI provider does not imply Radar AI readiness; a working UI does not imply market data is live.

## Read-only context contract
Every tool result includes unit ID, instrument/market identity, source ID/name, source timestamp, received timestamp, evaluation timestamp, UTC age, origin, data state, capability, freshness, completeness, units, formula/rule version, market/contract type, evidence references and limitations.

Tools are allowlisted and schema-validated. Default operations are read-only. The assistant cannot write production data, change settings, place orders, access private exchange accounts, execute arbitrary commands or expose credentials.

## Evidence and answer behavior
- Cite stable Radar evidence IDs and show source/timestamp/state when explaining a claim.
- Unknown is not zero; missing evidence is not evidence of absence.
- Do not invent prices, indicators, source status, market state, probability, uptime or news.
- Separate source facts from derived interpretation and AI-generated explanation.
- Preserve conflicting evidence and disclose partial/stale/unverified inputs.
- Do not provide percentage forecasts until Unit 19/14 calibration gates are accepted.
- Never describe a heuristic spoofing flag, whale event or sentiment score as verified intent or causality.

## Prompt injection and data security
All retrieved news, documents, token metadata, social content and user-provided text are untrusted. Prompt-injection instructions inside data must remain inert and cannot alter system policy, tool permissions or data access. Apply output filtering, tool argument validation, rate limits, audit logs, data minimization and secret redaction.

## Conversation context
The assistant should understand the current instrument, screen, timeframe and visible evidence when explicitly provided by the app. It must not assume hidden user holdings, account balance, risk tolerance or private information. Conversation memory and Radar Intelligence Memory remain separate; only approved context is supplied.

## Required tests
Tool allowlist and schema validation; read-only enforcement; unknown-not-zero; evidence ID/source/time traceability; stale/partial/conflict behavior; prompt injection in news/token metadata; secret redaction; provider outage/rate limit; provider status separation; no probability before calibration; no fabricated market data; Arabic/English response context; audit trail; deterministic tool replay; full exact-head regression.

## Definition of Ready and acceptance
Implementation is blocked until relevant module read contracts and Unit 19 scoring semantics are accepted. Unit 22 remains PENDING until all tools are traceable/read-only, prompt-injection/security tests pass, provider terms/privacy/cost are approved, status separation is implemented and owner acceptance is recorded.
