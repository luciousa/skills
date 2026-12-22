# Control catalog

Baseline 2026-12-22; read sources.md and verify current authority. Law = applicable conditional regulatory criterion, practice = recommended control supporting the objective. IDs are toolkit-defined, not government control IDs.

## F-01 — Applicability and roles
- **Class:** law
- **Authority:** 34 CFR §§ 99.1–99.3, 99.5 (see sources.md).
- **Objective:** Determine coverage of institution, student attendance, record maintenance and vendor role; direct-to-consumer data is not automatically an education record.
- **Evidence:** Funding/role/record-origin matrix, institution and vendor approvals
- **Verification:** Trace source, controller, processor, student status and downstream recipients; distinguish records maintained on behalf of school.
- **Caveat:** Uncertain coverage must be UNKNOWN, not exempt.

## F-02 — Record and PII classification
- **Class:** law
- **Authority:** 34 CFR §§ 99.3, 99.8 (see sources.md).
- **Objective:** Classify directly related maintained records and direct, indirect, biometric, linkable identifiers; assess narrow exclusions case by case.
- **Evidence:** Schema, data flow, record classification decision
- **Verification:** Trace columns, attachments, IDs, logs, messages, derived scores and free text; verify maintenance and linkage.
- **Caveat:** Removing names alone is insufficient.

## F-03 — Rights holder and guardianship
- **Class:** law
- **Authority:** 34 CFR §§ 99.3–99.5 (see sources.md).
- **Objective:** Rights generally transfer at age 18 or postsecondary attendance at any age; respect parent rights absent evidence of a legal instrument limiting them and applicable exceptions.
- **Evidence:** Rights-holder decision, enrolled status, custody restrictions, identity proof procedures
- **Verification:** Test parent/eligible student transitions and separate consent/exception pathways; use verified relationships.
- **Caveat:** Never infer access solely from surname or parental status.

## E-02 — Data lifecycle and minimization
- **Class:** practice
- **Authority:** ED online services guidance; supports §§ 99.10(e), 99.31(a)(6), 99.35, 99.33 (see sources.md).
- **Objective:** Inventory collection, access, retention, backup, archive and destruction; impose purpose- and agreement-specific schedules; preserve mandatory holds.
- **Evidence:** Classification, schedules, backup restore/deletion evidence and holds
- **Verification:** Trace storage, caches, exports, logs, queues, search indexes, replicas and test environments; test deletion and hold conflict.
- **Caveat:** FERPA has targeted destruction/retention rules, not a universal retention duration or deletion right.

