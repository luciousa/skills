# Control catalog

Baseline 2026-12-22; read sources.md and verify current authority. Law = applicable conditional regulatory criterion, practice = recommended control supporting the objective. IDs are toolkit-defined, not government control IDs.

## F-03 — Rights holder and guardianship
- **Class:** law
- **Authority:** 34 CFR §§ 99.3–99.5 (see sources.md).
- **Objective:** Rights generally transfer at age 18 or postsecondary attendance at any age; respect parent rights absent evidence of a legal instrument limiting them and applicable exceptions.
- **Evidence:** Rights-holder decision, enrolled status, custody restrictions, identity proof procedures
- **Verification:** Test parent/eligible student transitions and separate consent/exception pathways; use verified relationships.
- **Caveat:** Never infer access solely from surname or parental status.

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

## F-15 — Health or safety emergencies
- **Class:** law
- **Authority:** 34 CFR §§ 99.31(a)(10), 99.32(a)(5), 99.36 (see sources.md).
- **Objective:** Case-specific necessary disclosure to appropriate parties based on articulable significant threat; record threat and recipients.
- **Evidence:** Emergency determination, reason, recipients and record
- **Verification:** Test break-glass controls, necessary recipient and reason capture, expiration under policy and review.
- **Caveat:** Not a routine indefinite exception.

## E-01 — Secure engineering and defense in depth
- **Class:** practice
- **Authority:** ED data security guidance; supports §§ 99.31(a)(1)(ii), 99.31(c), 99.33 (see sources.md).
- **Objective:** Risk-based security architecture: least privilege, MFA, secrets management, TLS, encryption at rest, secure deployment, vulnerability management.
- **Evidence:** Threat model, IAM, key management, security controls, settings, scan results
- **Verification:** Inspect code/config, deployment and tests; review IDOR, injection, unsafe deserialization, public buckets and weak sessions.
- **Caveat:** Specific technologies are not universally mandated by FERPA.

