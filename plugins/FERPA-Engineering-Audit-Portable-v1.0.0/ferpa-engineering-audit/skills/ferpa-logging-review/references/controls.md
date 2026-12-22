# Control catalog

Baseline 2026-12-22; read sources.md and verify current authority. Law = applicable conditional regulatory criterion, practice = recommended control supporting the objective. IDs are toolkit-defined, not government control IDs.

## F-15 — Health or safety emergencies
- **Class:** law
- **Authority:** 34 CFR §§ 99.31(a)(10), 99.32(a)(5), 99.36 (see sources.md).
- **Objective:** Case-specific necessary disclosure to appropriate parties based on articulable significant threat; record threat and recipients.
- **Evidence:** Emergency determination, reason, recipients and record
- **Verification:** Test break-glass controls, necessary recipient and reason capture, expiration under policy and review.
- **Caveat:** Not a routine indefinite exception.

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

## E-06 — Telemetry and restricted diagnostics
- **Class:** practice
- **Authority:** ED data security guidance; supports §§ 99.31, 99.33 (see sources.md).
- **Objective:** Limit sensitive logs, traces, error responses, session replay and third-party analytics; protect evidence and avoid raw PII where possible.
- **Evidence:** Logging schemas, sink access, sampling, expiry and redacted example
- **Verification:** Test synthetic markers across errors, telemetry, crash reporting, browser storage and URL parameters.
- **Caveat:** Distinguish security audit trail from §99.32 disclosure ledger.

## E-08 — Governance and evidence assurance
- **Class:** practice
- **Authority:** Engineering best practice supporting Part 99 (see sources.md).
- **Objective:** Establish owners, evidence provenance, risk acceptance, review intervals, independent sign-off and drift monitoring.
- **Evidence:** Evidence register, commit SHA, configuration version, test run, policy approvals
- **Verification:** Require reproducible evidence and track unknowns; separate code/test/runtime/contract evidence; never conclude certification.
- **Caveat:** Absence of evidence is not conformance. No invented compliance percentages.

