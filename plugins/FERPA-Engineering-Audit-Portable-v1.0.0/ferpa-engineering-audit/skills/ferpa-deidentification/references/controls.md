# Control catalog

Baseline 2026-12-22; read sources.md and verify current authority. Law = applicable conditional regulatory criterion, practice = recommended control supporting the objective. IDs are toolkit-defined, not government control IDs.

## F-02 — Record and PII classification
- **Class:** law
- **Authority:** 34 CFR §§ 99.3, 99.8 (see sources.md).
- **Objective:** Classify directly related maintained records and direct, indirect, biometric, linkable identifiers; assess narrow exclusions case by case.
- **Evidence:** Schema, data flow, record classification decision
- **Verification:** Trace columns, attachments, IDs, logs, messages, derived scores and free text; verify maintenance and linkage.
- **Caveat:** Removing names alone is insufficient.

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

## E-02 — Data lifecycle and minimization
- **Class:** practice
- **Authority:** ED online services guidance; supports §§ 99.10(e), 99.31(a)(6), 99.35, 99.33 (see sources.md).
- **Objective:** Inventory collection, access, retention, backup, archive and destruction; impose purpose- and agreement-specific schedules; preserve mandatory holds.
- **Evidence:** Classification, schedules, backup restore/deletion evidence and holds
- **Verification:** Trace storage, caches, exports, logs, queues, search indexes, replicas and test environments; test deletion and hold conflict.
- **Caveat:** FERPA has targeted destruction/retention rules, not a universal retention duration or deletion right.

