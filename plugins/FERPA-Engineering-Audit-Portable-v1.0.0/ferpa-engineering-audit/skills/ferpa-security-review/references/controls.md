# Control catalog

Baseline 2026-12-22; read sources.md and verify current authority. Law = applicable conditional regulatory criterion, practice = recommended control supporting the objective. IDs are toolkit-defined, not government control IDs.

## F-09 — Identity authentication
- **Class:** law
- **Authority:** 34 CFR § 99.31(c) (see sources.md).
- **Objective:** Use reasonable methods to establish identity of parties receiving PII from education records.
- **Evidence:** Identity proof, auth design/config, account provisioning, recipient verification
- **Verification:** Test unauthenticated, stale, delegated and wrong-recipient requests; enforce server-side identity and fail closed.
- **Caveat:** FERPA does not specifically mandate MFA; risk-based controls are engineering recommendations.

## F-10 — Access restriction and educational interest
- **Class:** law
- **Authority:** 34 CFR § 99.31(a)(1)(ii) (see sources.md).
- **Objective:** Use reasonable methods to limit school officials to records matching legitimate educational interests; effective administrative policy may substitute for technology under rule.
- **Evidence:** Authorization policy, role/scope mapping, policy enforcement and tests
- **Verification:** Check all APIs, bulk/report exports, search, joins, dashboards, websocket/queues, tenant filters and background jobs for object-level authorization.
- **Caveat:** Authentication or frontend hiding alone cannot demonstrate effective scoping.

## F-19 — Use and redisclosure
- **Class:** law
- **Authority:** 34 CFR § 99.33 (see sources.md).
- **Objective:** Where applicable limit recipient personnel to disclosed purposes; restrict onward disclosure absent consent or permitted further disclosure; account for exceptions and required notice of restrictions.
- **Evidence:** Purpose-limited recipient policy, downstream agreements, disclosure logs and approvals
- **Verification:** Trace vendor APIs/webhooks, support, exports, subprocessors, analytics, marketing and secondary use; test unauthorized recipient.
- **Caveat:** A vendor assurance alone is not proof of actual configuration or purpose control.

## E-01 — Secure engineering and defense in depth
- **Class:** practice
- **Authority:** ED data security guidance; supports §§ 99.31(a)(1)(ii), 99.31(c), 99.33 (see sources.md).
- **Objective:** Risk-based security architecture: least privilege, MFA, secrets management, TLS, encryption at rest, secure deployment, vulnerability management.
- **Evidence:** Threat model, IAM, key management, security controls, settings, scan results
- **Verification:** Inspect code/config, deployment and tests; review IDOR, injection, unsafe deserialization, public buckets and weak sessions.
- **Caveat:** Specific technologies are not universally mandated by FERPA.

## E-05 — Incident response
- **Class:** practice
- **Authority:** ED PTAC Data Breach Response Checklist (see sources.md).
- **Objective:** Prepare containment, investigation, preservation, communication, recovery and review. Assess applicable state law and contractual notification requirements.
- **Evidence:** Playbook, contacts, exercise evidence, incident chronology
- **Verification:** Test simulated leak detection, credential revocation, public link disablement, and safe incident escalation.
- **Caveat:** FERPA itself does not specify a general breach notification deadline.

## E-06 — Telemetry and restricted diagnostics
- **Class:** practice
- **Authority:** ED data security guidance; supports §§ 99.31, 99.33 (see sources.md).
- **Objective:** Limit sensitive logs, traces, error responses, session replay and third-party analytics; protect evidence and avoid raw PII where possible.
- **Evidence:** Logging schemas, sink access, sampling, expiry and redacted example
- **Verification:** Test synthetic markers across errors, telemetry, crash reporting, browser storage and URL parameters.
- **Caveat:** Distinguish security audit trail from §99.32 disclosure ledger.

## E-07 — Nonproduction and CI/CD
- **Class:** practice
- **Authority:** ED data security guidance; engineering best practice (see sources.md).
- **Objective:** Prefer synthetic test data; protect pipeline secrets, artifacts, dev databases and backups; restrict external code assistants to approved environments.
- **Evidence:** CI config, dev data provenance, secret policies, least privilege and artifact settings
- **Verification:** Check fixtures, seeded databases, test reports, source history scope, PR automation and infrastructure.
- **Caveat:** Never upload student records or secrets to an unapproved AI or scanner.

