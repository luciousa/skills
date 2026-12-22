# Control catalog

Baseline 2026-12-22; read sources.md and verify current authority. Law = applicable conditional regulatory criterion, practice = recommended control supporting the objective. IDs are toolkit-defined, not government control IDs.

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

## E-08 — Governance and evidence assurance
- **Class:** practice
- **Authority:** Engineering best practice supporting Part 99 (see sources.md).
- **Objective:** Establish owners, evidence provenance, risk acceptance, review intervals, independent sign-off and drift monitoring.
- **Evidence:** Evidence register, commit SHA, configuration version, test run, policy approvals
- **Verification:** Require reproducible evidence and track unknowns; separate code/test/runtime/contract evidence; never conclude certification.
- **Caveat:** Absence of evidence is not conformance. No invented compliance percentages.

