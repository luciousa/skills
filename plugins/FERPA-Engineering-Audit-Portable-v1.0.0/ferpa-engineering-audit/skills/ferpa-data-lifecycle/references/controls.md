# Control catalog

Baseline 2026-12-22; read sources.md and verify current authority. Law = applicable conditional regulatory criterion, practice = recommended control supporting the objective. IDs are toolkit-defined, not government control IDs.

## F-05 — Access and inspection
- **Class:** law
- **Authority:** 34 CFR §§ 99.10–99.12 (see sources.md).
- **Objective:** Support reasonable access within 45 days of receipt at most; reasonable explanations; copies/alternatives if access otherwise prevented; no destruction during pending request; restrict multi-student records to requester student's information; fee restrictions.
- **Evidence:** Request records, dates, reviewer workflow, redaction and no-deletion hold
- **Verification:** Test deadline clocks, representative validation, multi-student filtering, explanations, holds and accessible delivery.
- **Caveat:** Not a blanket right to downloadable copies or deletion.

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

## E-02 — Data lifecycle and minimization
- **Class:** practice
- **Authority:** ED online services guidance; supports §§ 99.10(e), 99.31(a)(6), 99.35, 99.33 (see sources.md).
- **Objective:** Inventory collection, access, retention, backup, archive and destruction; impose purpose- and agreement-specific schedules; preserve mandatory holds.
- **Evidence:** Classification, schedules, backup restore/deletion evidence and holds
- **Verification:** Trace storage, caches, exports, logs, queues, search indexes, replicas and test environments; test deletion and hold conflict.
- **Caveat:** FERPA has targeted destruction/retention rules, not a universal retention duration or deletion right.

## E-07 — Nonproduction and CI/CD
- **Class:** practice
- **Authority:** ED data security guidance; engineering best practice (see sources.md).
- **Objective:** Prefer synthetic test data; protect pipeline secrets, artifacts, dev databases and backups; restrict external code assistants to approved environments.
- **Evidence:** CI config, dev data provenance, secret policies, least privilege and artifact settings
- **Verification:** Check fixtures, seeded databases, test reports, source history scope, PR automation and infrastructure.
- **Caveat:** Never upload student records or secrets to an unapproved AI or scanner.

