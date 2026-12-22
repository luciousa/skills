# Control catalog

Baseline 2026-12-22; read sources.md and verify current authority. Law = applicable conditional regulatory criterion, practice = recommended control supporting the objective. IDs are toolkit-defined, not government control IDs.

## F-01 — Applicability and roles
- **Class:** law
- **Authority:** 34 CFR §§ 99.1–99.3, 99.5 (see sources.md).
- **Objective:** Determine coverage of institution, student attendance, record maintenance and vendor role; direct-to-consumer data is not automatically an education record.
- **Evidence:** Funding/role/record-origin matrix, institution and vendor approvals
- **Verification:** Trace source, controller, processor, student status and downstream recipients; distinguish records maintained on behalf of school.
- **Caveat:** Uncertain coverage must be UNKNOWN, not exempt.

## F-04 — Annual FERPA notice
- **Class:** law
- **Authority:** 34 CFR § 99.7 (see sources.md).
- **Objective:** Institution provides annual notice of rights, procedures for inspection/amendment, consent and complaint rights; defines school official and legitimate educational interest for that exception, with accessible notification.
- **Evidence:** Current annual notice, delivery records, accessibility process
- **Verification:** Verify configured roles/purposes match actual notice; check dated institution artifact.
- **Caveat:** A privacy policy alone is not the annual notice.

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

## F-16 — Directory information
- **Class:** law
- **Authority:** 34 CFR §§ 99.3, 99.31(a)(11), 99.37 (see sources.md).
- **Objective:** Only institution-designated directory categories subject to public notice, opt-out and any recipient/purpose limits; respect continuing opt-outs, exceptions and identifier restrictions.
- **Evidence:** Directory notice, category/purpose/recipient rules, opt-out records
- **Verification:** Test disclosure before notice period, after opt-out, new category, multi-tenant variation and student IDs.
- **Caveat:** Do not assume names, emails or student IDs are always public.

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

## F-20 — State/local conflict and oversight
- **Class:** law
- **Authority:** 34 CFR §§ 99.60–99.67 (see sources.md).
- **Objective:** Escalate conflicts with state/local law, including required notice within 45 days of determining conflict under §99.61; support oversight, complaint and remedial evidence.
- **Evidence:** Counsel determination, notices, ownership, investigation evidence
- **Verification:** Document conflicts; preserve evidence with restricted access; avoid automated legal decisions.
- **Caveat:** Do not promise certification or enforcement outcome.

## E-04 — Vendor governance and contracts
- **Class:** practice
- **Authority:** ED school official contract FAQ and online services guidance (see sources.md).
- **Objective:** Review direct control, subprocessors, purpose restrictions, breach cooperation, access, retention, termination, return/destruction, changes and auditability; distinguish mandatory studies/audit agreements.
- **Evidence:** Signed current agreements, service inventory, versioned terms, configuration and oversight records
- **Verification:** Check SDK integrations, endpoints, telemetry and vendor routes against approved contract and purpose.
- **Caveat:** School official exception itself does not universally require a written contract; state/local requirements may.

## E-08 — Governance and evidence assurance
- **Class:** practice
- **Authority:** Engineering best practice supporting Part 99 (see sources.md).
- **Objective:** Establish owners, evidence provenance, risk acceptance, review intervals, independent sign-off and drift monitoring.
- **Evidence:** Evidence register, commit SHA, configuration version, test run, policy approvals
- **Verification:** Require reproducible evidence and track unknowns; separate code/test/runtime/contract evidence; never conclude certification.
- **Caveat:** Absence of evidence is not conformance. No invented compliance percentages.

