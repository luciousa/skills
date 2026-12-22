# Control catalog

Baseline 2026-12-22; read sources.md and verify current authority. Law = applicable conditional regulatory criterion, practice = recommended control supporting the objective. IDs are toolkit-defined, not government control IDs.

## F-03 — Rights holder and guardianship
- **Class:** law
- **Authority:** 34 CFR §§ 99.3–99.5 (see sources.md).
- **Objective:** Rights generally transfer at age 18 or postsecondary attendance at any age; respect parent rights absent evidence of a legal instrument limiting them and applicable exceptions.
- **Evidence:** Rights-holder decision, enrolled status, custody restrictions, identity proof procedures
- **Verification:** Test parent/eligible student transitions and separate consent/exception pathways; use verified relationships.
- **Caveat:** Never infer access solely from surname or parental status.

## F-05 — Access and inspection
- **Class:** law
- **Authority:** 34 CFR §§ 99.10–99.12 (see sources.md).
- **Objective:** Support reasonable access within 45 days of receipt at most; reasonable explanations; copies/alternatives if access otherwise prevented; no destruction during pending request; restrict multi-student records to requester student's information; fee restrictions.
- **Evidence:** Request records, dates, reviewer workflow, redaction and no-deletion hold
- **Verification:** Test deadline clocks, representative validation, multi-student filtering, explanations, holds and accessible delivery.
- **Caveat:** Not a blanket right to downloadable copies or deletion.

## F-06 — Amendment and hearing
- **Class:** law
- **Authority:** 34 CFR §§ 99.20–99.22 (see sources.md).
- **Objective:** Support amendment requests for inaccurate, misleading or privacy-violating content, decision, hearing rights, written decision, and continuing association/disclosure of contested statement when applicable.
- **Evidence:** Institution handling policy, ticketing, historical amendments, hearing procedures
- **Verification:** Test workflow, retention and output of contested statements; no automatic substantive grade override.
- **Caveat:** Institutional process may be outside software; request evidence.

## F-07 — Consent
- **Class:** law
- **Authority:** 34 CFR § 99.30 (see sources.md).
- **Objective:** Before covered disclosure obtain signed/dated consent from correct rights holder unless exception applies; specify records, purpose and recipient(s); electronic consent must identify/authenticate signer and indicate approval.
- **Evidence:** Versioned consent artifact, identity, purpose/recipient/records, time, approval and disclosure trace
- **Verification:** Negative tests for missing/mismatched consent and expired/revoked authorization under policy; scope exports; handle copies when requested.
- **Caveat:** Generic click-through or privacy notice is not automatically valid consent.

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

## F-15 — Health or safety emergencies
- **Class:** law
- **Authority:** 34 CFR §§ 99.31(a)(10), 99.32(a)(5), 99.36 (see sources.md).
- **Objective:** Case-specific necessary disclosure to appropriate parties based on articulable significant threat; record threat and recipients.
- **Evidence:** Emergency determination, reason, recipients and record
- **Verification:** Test break-glass controls, necessary recipient and reason capture, expiration under policy and review.
- **Caveat:** Not a routine indefinite exception.

## F-16 — Directory information
- **Class:** law
- **Authority:** 34 CFR §§ 99.3, 99.31(a)(11), 99.37 (see sources.md).
- **Objective:** Only institution-designated directory categories subject to public notice, opt-out and any recipient/purpose limits; respect continuing opt-outs, exceptions and identifier restrictions.
- **Evidence:** Directory notice, category/purpose/recipient rules, opt-out records
- **Verification:** Test disclosure before notice period, after opt-out, new category, multi-tenant variation and student IDs.
- **Caveat:** Do not assume names, emails or student IDs are always public.

## F-17 — De-identification and disclosure avoidance
- **Class:** law
- **Authority:** 34 CFR §§ 99.3, 99.31(b) (see sources.md).
- **Objective:** Remove all PII and reasonably determine non-identifiability considering single and multiple releases and other available information; research record codes subject to special conditions.
- **Evidence:** Reidentification risk assessment, release history, suppression/linkage policy
- **Verification:** Test small groups, differencing, rare combinations, joins, token reversibility, code linkage, exported summaries and repeated queries.
- **Caveat:** No fixed universal safe cell size; hashing alone is not de-identification.

## F-18 — Disclosure recordkeeping
- **Class:** law
- **Authority:** 34 CFR § 99.32 (see sources.md).
- **Objective:** Record covered requests and disclosures with parties and legitimate interests; retain alongside education records for as long as records maintained; account for further disclosures and emergency details; apply subsection (d) exceptions.
- **Evidence:** Disclosure ledger, retention, inspection and exception records
- **Verification:** Test required cases, exception classifications, ledger access and reconstruction; verify retention and reporting.
- **Caveat:** Ordinary internal security logs are recommended separately; not every access must be recorded by FERPA.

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

## E-02 — Data lifecycle and minimization
- **Class:** practice
- **Authority:** ED online services guidance; supports §§ 99.10(e), 99.31(a)(6), 99.35, 99.33 (see sources.md).
- **Objective:** Inventory collection, access, retention, backup, archive and destruction; impose purpose- and agreement-specific schedules; preserve mandatory holds.
- **Evidence:** Classification, schedules, backup restore/deletion evidence and holds
- **Verification:** Trace storage, caches, exports, logs, queues, search indexes, replicas and test environments; test deletion and hold conflict.
- **Caveat:** FERPA has targeted destruction/retention rules, not a universal retention duration or deletion right.

## E-03 — AI and provider risk
- **Class:** practice
- **Authority:** Engineering safeguards derived from §§ 99.31, 99.33 and ED online services guidance (see sources.md).
- **Objective:** Treat AI requests, RAG, vectors, prompts, completions, telemetry, training/fine-tuning, agents and human review as potential disclosure/secondary use surfaces.
- **Evidence:** Data flow, provider terms, actual endpoint/settings, subcontractors, consent/exception basis, redacted tests
- **Verification:** Verify no unauthorized PII egress, purpose scope, retrieval isolation, tool permissions, training/retention config, output filtering and prompt injection boundaries.
- **Caveat:** No cloud brand/model or contractual label proves FERPA compliance; locally hosted AI also requires controls.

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

