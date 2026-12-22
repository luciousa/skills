# Control catalog

Baseline 2026-12-22; read sources.md and verify current authority. Law = applicable conditional regulatory criterion, practice = recommended control supporting the objective. IDs are toolkit-defined, not government control IDs.

## F-03 — Rights holder and guardianship
- **Class:** law
- **Authority:** 34 CFR §§ 99.3–99.5 (see sources.md).
- **Objective:** Rights generally transfer at age 18 or postsecondary attendance at any age; respect parent rights absent evidence of a legal instrument limiting them and applicable exceptions.
- **Evidence:** Rights-holder decision, enrolled status, custody restrictions, identity proof procedures
- **Verification:** Test parent/eligible student transitions and separate consent/exception pathways; use verified relationships.
- **Caveat:** Never infer access solely from surname or parental status.

## F-04 — Annual FERPA notice
- **Class:** law
- **Authority:** 34 CFR § 99.7 (see sources.md).
- **Objective:** Institution provides annual notice of rights, procedures for inspection/amendment, consent and complaint rights; defines school official and legitimate educational interest for that exception, with accessible notification.
- **Evidence:** Current annual notice, delivery records, accessibility process
- **Verification:** Verify configured roles/purposes match actual notice; check dated institution artifact.
- **Caveat:** A privacy policy alone is not the annual notice.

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

## F-11 — School transfer
- **Class:** law
- **Authority:** 34 CFR §§ 99.31(a)(2), 99.34 (see sources.md).
- **Objective:** Disclosures to qualifying schools for enrollment/transfer purposes only; notice unless applicable exception; copy and hearing rights as required.
- **Evidence:** Enrollment intent, recipient institution, purpose, notice/exception log
- **Verification:** Test transfer workflow and verified recipient; distinguish generic sharing links.
- **Caveat:** Do not treat all inter-school access as a transfer.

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

## F-14 — Other limited exceptions
- **Class:** law
- **Authority:** 34 CFR §§ 99.31(a)(4)–(5), (7)–(9), (12)–(16), 99.38, 99.39 (see sources.md).
- **Objective:** Review exact conditions for financial aid, juvenile justice, accrediting, tax-dependent student parent, court order/subpoena, parent/eligible student, disciplinary disclosures, alcohol/drug violations and sex offender information; enforce applicable restrictions including notice exceptions.
- **Evidence:** Specific approved legal basis, authority and facts; counsel review as needed
- **Verification:** Map dedicated routes to exact conditions; test missing prerequisites and data scope.
- **Caveat:** Never use an omnibus exception flag; legal/factual review required.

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

