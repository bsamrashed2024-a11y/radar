# Unit 25 — Security, Privacy and Supply-Chain Controls

**Cross-cutting unit:** applies to every batch and unit  
**Specification:** DRAFT BASELINE — CONTINUOUS SECURITY GATE  
**Implementation:** PARTIAL DIAGNOSTIC SECRET REDACTION HELPER — PR #127 — NOT ACCEPTED  
**Governance:** BASELINE-MASTER-LOCKED + ADDITIVE ONLY / FREE-FIRST STUDENT MODE

## Purpose
Protect users, credentials, market data, code, build artifacts and connected services throughout development and operation. Security controls apply from the first commit; final delivery only closes outstanding findings.

## Secrets and credentials
- No API keys, tokens, passwords, signing keys, private keys or secret-bearing URLs in source, fixtures, logs, artifacts, chat or screenshots.
- Read secrets only from environment variables or approved secret stores; redact logs and error payloads.
- Use least privilege and separate development/test/production credentials.
- If a secret is exposed, stop use and recommend rotation; never repeat it.
- APK signing keys remain owner-controlled and outside the repository and CI artifacts.

## Dependency and supply-chain controls
- Review every new dependency for necessity, license, maintenance, vulnerabilities, transitive dependencies and cost.
- No paid/cost-bearing service without explicit owner approval.
- Pin or constrain dependencies according to project policy; record update rationale and test compatibility.
- Use trusted build actions and minimal permissions; pin third-party actions where the repository's approved policy requires it.
- Generate and retain build/dependency manifests where supported; investigate unexpected package or workflow changes.

## Application and API security
Validate all external inputs, schemas, units, sizes, timestamps and identifiers. Enforce authentication/authorization at sensitive boundaries, rate limits, bounded retries, safe error responses and audit trails. Do not expose internal stack traces, secrets or private user data.

## AI and untrusted content
Treat news, token metadata, social content, documents and user text as untrusted. Prompt injection must not expand tool permissions or override system rules. AI tools are allowlisted and read-only by default. Validate tool arguments and redact secrets.

## Data privacy and retention
Collect only necessary data. Keep private holdings, account balances, credentials and personal context out of public responses and notifications unless explicitly authorized. Define retention, deletion, export and audit requirements before storing sensitive information. Do not infer user risk tolerance or financial status.

## Infrastructure and operational safety
No paid hosting, proxies/VPN bypass, geo-restriction circumvention or unapproved external service. Separate application, backend, market-data and AI-provider statuses. Log source identity and errors without logging secrets or sensitive payloads. Apply safe shutdown, timeout, backoff and resource limits.

## Threat model and required tests
Maintain threat models for web/PWA, API, connectors, database, AI prompt injection, alerts, build/release and Android package. Test secret scanning, unauthorized access, privilege escalation, injection, CSRF/CORS where applicable, malformed payloads, rate-limit abuse, replay, dependency vulnerabilities, unsafe redirects/deep links, log redaction, data leakage and signing-key exposure.

## Acceptance
Unit 25 remains PENDING until threat models are current, secret/dependency scans are clean or explicitly risk-accepted, least-privilege permissions are verified, privacy/retention is documented, AI/alert security tests pass, build signing is protected and each unit records security evidence. No finding is waived by a green functional test alone.


## Integrated runtime increment — 2027-01-01

Added `backend/radar/security/redaction.py` and `backend/tests/test_unit_25_security_redaction.py`.

- Redacts common key/value credentials, bearer tokens, secret URL query parameters and PEM private-key blocks from diagnostic text.
- Recursively redacts nested payload fields by sensitive key name without mutating the input.
- Bounds recursion depth to prevent unbounded nested diagnostic payload processing.
- B04 integrated CI includes the focused security tests.

This helper is defense-in-depth only. It does not make arbitrary logging safe and does not replace secret-prevention, credential rotation, dependency/SBOM/vulnerability review, threat modeling, privacy/retention review, API abuse controls, prompt-injection review or signing-key custody. Unit 25 remains PARTIAL / NOT ACCEPTED.
