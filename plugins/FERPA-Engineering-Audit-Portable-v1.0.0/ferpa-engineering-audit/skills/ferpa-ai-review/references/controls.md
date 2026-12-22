# Control catalog

Baseline 2026-12-22; read sources.md and verify current authority. Law = applicable conditional regulatory criterion, practice = recommended control supporting the objective. IDs are toolkit-defined, not government control IDs.

## F-02 — Record and PII classification
- **Class:** law
- **Authority:** 34 CFR §§ 99.3, 99.8 (see sources.md).
- **Objective:** Classify directly related maintained records and direct, indirect, biometric, linkable identifiers; assess narrow exclusions case by case.
- **Evidence:** Schema, data flow, record classification decision
- **Verification:** Trace columns, attachments, IDs, logs, messages, derived scores and free text; verify maintenance and linkage.
- **Caveat:** Removing names alone is insufficient.

## F-07 — Consent
- **Class:** law
- **Authority:** 34 CFR § 99.30 (see sources.md).
- **Objective:** Before covered disclosure obtain signed/dated consent from correct rights holder unless exception applies; specify records, purpose and recipient(s); electronic consent must identify/authenticate signer and indicate approval.
- **Evidence:** Versioned consent artifact, identity, purpose/recipient/records, time, approval and disclosure trace
- **Verification:** Negative tests for missing/mismatched consent and expired/revoked authorization under policy; scope exports; handle copies when requested.
- **Caveat:** Generic click-through or privacy notice is not automatically valid consent.

## F-08 — School official exception
- **Class:** law
- **Authority:** 34 CFR §§ 99.7(a)(3)(iii), 99.31(a)(1), 99.33 (see sources.md).
- **Objective:** Limit disclosure to school officials with legitimate educational interests; outsourced party performs function otherwise performed by employees, remains under institution's direct control, and is bound by applicable use/redisclosure limits.
- **Evidence:** Role and purpose criteria, outsourcing/direct-control evidence, authorized purpose, agreements if available
- **Verification:** Trace each service, district tenant, role, user and purpose; verify administrative or technical controls are effective.
- **Caveat:** Written contract is recommended here, not universally mandated by FERPA itself.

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

## F-17 — De-identification and disclosure avoidance
- **Class:** law
- **Authority:** 34 CFR §§ 99.3, 99.31(b) (see sources.md).
- **Objective:** Remove all PII and reasonably determine non-identifiability considering single and multiple releases and other available information; research record codes subject to special conditions.
- **Evidence:** Reidentification risk assessment, release history, suppression/linkage policy
- **Verification:** Test small groups, differencing, rare combinations, joins, token reversibility, code linkage, exported summaries and repeated queries.
- **Caveat:** No fixed universal safe cell size; hashing alone is not de-identification.

## F-19 — Use and redisclosure
- **Class:** law
- **Authority:** 34 CFR § 99.33 (see sources.md).
- **Objective:** Where applicable limit recipient personnel to disclosed purposes; restrict onward disclosure absent consent or permitted further disclosure; account for exceptions and required notice of restrictions.
- **Evidence:** Purpose-limited recipient policy, downstream agreements, disclosure logs and approvals
- **Verification:** Trace vendor APIs/webhooks, support, exports, subprocessors, analytics, marketing and secondary use; test unauthorized recipient.
- **Caveat:** A vendor assurance alone is not proof of actual configuration or purpose control.

## E-03 — AI and provider risk
- **Class:** practice
- **Authority:** Engineering safeguards derived from §§ 99.31, 99.33 and ED online services guidance (see sources.md).
- **Objective:** Treat AI requests, RAG, vectors, prompts, completions, telemetry, training/fine-tuning, agents and human review as potential disclosure/secondary use surfaces.
- **Evidence:** Data flow, provider terms, actual endpoint/settings, subcontractors, consent/exception basis, redacted tests
- **Verification:** Verify no unauthorized PII egress, purpose scope, retrieval isolation, tool permissions, training/retention config, output filtering and prompt injection boundaries.
- **Caveat:** No cloud brand/model or contractual label proves FERPA compliance; locally hosted AI also requires controls.

## E-04 — Vendor governance and contracts
- **Class:** practice
- **Authority:** ED school official contract FAQ and online services guidance (see sources.md).
- **Objective:** Review direct control, subprocessors, purpose restrictions, breach cooperation, access, retention, termination, return/destruction, changes and auditability; distinguish mandatory studies/audit agreements.
- **Evidence:** Signed current agreements, service inventory, versioned terms, configuration and oversight records
- **Verification:** Check SDK integrations, endpoints, telemetry and vendor routes against approved contract and purpose.
- **Caveat:** School official exception itself does not universally require a written contract; state/local requirements may.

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

