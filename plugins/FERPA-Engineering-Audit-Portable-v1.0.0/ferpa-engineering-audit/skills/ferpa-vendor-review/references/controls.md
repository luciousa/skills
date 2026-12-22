# Control catalog

Baseline 2026-12-22; read sources.md and verify current authority. Law = applicable conditional regulatory criterion, practice = recommended control supporting the objective. IDs are toolkit-defined, not government control IDs.

## F-08 — School official exception
- **Class:** law
- **Authority:** 34 CFR §§ 99.7(a)(3)(iii), 99.31(a)(1), 99.33 (see sources.md).
- **Objective:** Limit disclosure to school officials with legitimate educational interests; outsourced party performs function otherwise performed by employees, remains under institution's direct control, and is bound by applicable use/redisclosure limits.
- **Evidence:** Role and purpose criteria, outsourcing/direct-control evidence, authorized purpose, agreements if available
- **Verification:** Trace each service, district tenant, role, user and purpose; verify administrative or technical controls are effective.
- **Caveat:** Written contract is recommended here, not universally mandated by FERPA itself.

## F-12 — Audit/evaluation and authorized representatives
- **Class:** law
- **Authority:** 34 CFR §§ 99.31(a)(3), 99.35 (see sources.md).
- **Objective:** Validate qualifying authority, program purpose, designation, required written agreement for nonemployee authorized representative, protections and destruction subject to statutory exceptions.
- **Evidence:** Authority, written agreement, PII scope, duration, destruction and access restrictions
- **Verification:** Inspect scoped export/job permissions, end dates, downstream disclosure and deletion proof.
- **Caveat:** Not a blanket analytics exception.

## F-13 — Studies exception
- **Class:** law
- **Authority:** 34 CFR § 99.31(a)(6) (see sources.md).
- **Objective:** Qualifying study on behalf of institution for predictive tests, student aid or improving instruction; required agreement, legitimate-interest limits and destruction when no longer needed per agreed period.
- **Evidence:** Study purpose, scope, duration, records, authorized representatives, destruction schedule and verification
- **Verification:** Test study-specific datasets, deadline and revoke access; inspect onward transfer.
- **Caveat:** Generic product research or model training is not automatically a qualifying study.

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

