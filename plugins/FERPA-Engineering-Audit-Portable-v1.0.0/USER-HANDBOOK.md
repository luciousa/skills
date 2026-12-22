# FERPA Engineering Audit — User handbook
Version 1.0.0 • Author: Lucio A. Da Silva • Research baseline December 22, 2026

## Purpose
An independent, stack- and provider-neutral toolkit for education agencies and institutions, educational service vendors, auditors and engineering teams. It works across architectures, programming languages, databases, cloud providers and AI platforms. It does not automatically establish whether FERPA applies to a system or certify its compliance. The institution/privacy and legal owners must approve applicability, basis, contracts and operational decisions.

The law is anchored in 20 U.S.C. § 1232g and 34 CFR Part 99. The Department's Student Privacy portal and PTAC guidance are used for explanatory guidance. Requirements, guidance and engineering recommendations remain distinct. No blanket assumption that all student-related data is covered; applicability depends on facts. A valid school-official exception requires conditions including direct control and legitimate educational interest. A written agreement is advised for this exception, while the qualifying studies and audit/evaluation routes have specific written-agreement requirements. FERPA does not prescribe any single platform, particular security method, universal breach deadline, universal deletion period, or fixed cohort threshold. Recheck the effective law and jurisdiction-specific rules; see primary sources.

## Getting started
Read START-HERE.md and PLATFORM-COMPATIBILITY.md. Use the shared open Agent Skills folders for supported coding agents, Claude Code plugin or individual skill ZIPs, and the chat instruction/knowledge adapter where native install is not available. Prefer coding agents for code inspection, with an approved repository. For chat-only products use sanitized snippets, architecture diagrams and non-sensitive policy summaries. No student record or secret is needed to install this package.

### Mode and workflow
1. Intake and scope: confirm organization, maintenance, source, access and purpose; identify unknowns and relevant legal authority.
2. Inventory and map flow: schema, API, identity, query, storage, downstream services, outputs, retention, controls and evidence.
3. Inspect existing code and deployment evidence: trace actual paths; use optional offline triage, but manually verify results.
4. Validate controls: assign status per applicable control. Preserve unknowns, policy evidence, tests not run, and production limitations.
5. Prepare prioritized remediation and acceptance tests. Implement only after scoped approval in a safe environment.
6. Verify tests and evidence before recommending release; require privacy/legal and security/data owner review. Re-audit on material changes.

## Skill directory and example prompts
The plain-text prompts below work regardless of slash-command support. For native skills use your host's skill selector or command.

### ferpa-audit – Full FERPA engineering audit
Audit an application, repository, architecture and operational evidence against applicable FERPA provisions and engineering recommendations.

**When to use:** Begin with applicability and source freshness. Inventory components and scope; enumerate data flows, rights, disclosure bases and receivers; inspect critical server boundaries first; invoke the focused workflows or perform them yourself; classify each applicable control using actual evidence. Run local triage only when approved and available. Reconcile source, tests, runtime, contract and policy evidence; report unexamined areas and triage by risk, not by an invented compliance score.

**Output:** Executive summary; scope and coverage matrix; findings ledger with path:line; legal/guidance distinction; prioritized plan; owner sign-offs and retest gates.

**Example:** “Use ferpa-audit on the approved sanitized source and supporting artifacts. Apply F-01, F-02, F-03, F-04, F-05, F-06, F-07, F-08, F-09, F-10, F-11, F-12, F-13, F-14, F-15, F-16, F-17, F-18, F-19, F-20, E-01, E-02, E-03, E-04, E-05, E-06, E-07, E-08 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-scope – Applicability and data inventory
Determine FERPA applicability, identify education records and linkable PII, map institutional and vendor roles.

**When to use:** Ask who maintains records and on whose behalf, source/attendance, funding and recipient roles; examine schema and ingestion without opening actual data; classify field combinations and generated artifacts; distinguish direct-to-consumer and institution-controlled flows; identify mixed data domains and counsel questions; map collection to storage, transformation, egress and destruction.

**Output:** Applicability memo, per-flow inventory, owner and legal-basis gaps.

**Example:** “Use ferpa-scope on the approved sanitized source and supporting artifacts. Apply F-01, F-02, F-03, E-02 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-code-review – Existing code and pull request review
Review existing source or proposed changes for potential disclosure, authorization, data lifecycle and privacy weaknesses.

**When to use:** Identify request entry points and sources; follow actual call graph through authorization and data access to sinks; trace tenant/record scope in ORM/SQL; check controllers, middleware, serializers, frontend routes, exports, background jobs, caching, storage and egress. Review diffs plus unchanged dependencies. Inspect tests and propose negative tests; distinguish reachable defect from heuristic suspicion.

**Output:** Per-finding path/line, data flow/reachability, rule mapping, risk, dependency and reproducible test.

**Example:** “Use ferpa-code-review on the approved sanitized source and supporting artifacts. Apply F-02, F-07, F-08, F-09, F-10, F-16, F-17, F-18, F-19, E-01, E-02, E-03, E-06, E-07 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-architecture – Privacy architecture review
Review proposed system design before implementation, including multi-tenant boundaries, trust zones and integrations.

**When to use:** Create a data-flow and trust-boundary map; identify identities and roles, institution-controlled purpose, shared infrastructure and support paths; design deny-by-default record scoping; analyze exports, jobs, API gateways, storage, backups, AI and telemetry. Identify legal agreement dependencies and architecture decision alternatives; require tests for crossing each boundary.

**Output:** Architecture risks, data flow, control plan, ADR suggestions, rollout and validation gate.

**Example:** “Use ferpa-architecture on the approved sanitized source and supporting artifacts. Apply F-01, F-02, F-08, F-09, F-10, F-19, E-01, E-02, E-03, E-04, E-06, E-07 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-access-control – Identity and access enforcement
Validate authentication, parent/eligible student access, role, school, tenant and record-level authorization.

**When to use:** Inspect authentication middleware and effective permission calculation; verify every endpoint and non-HTTP path; trace object ID ownership through all queries and stores; test cross-tenant/role/record reads and writes, stale roles, session revocation and impersonation; test break-glass separately.

**Output:** Authorization matrix, endpoint inventory, bypass findings, synthetic negative tests.

**Example:** “Use ferpa-access-control on the approved sanitized source and supporting artifacts. Apply F-03, F-08, F-09, F-10, F-15, E-01 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-consent-disclosure – Consent and disclosure exceptions
Review consent records, institutional disclosure decisions, exceptions, onward disclosure and approvals.

**When to use:** Inventory recipients and distinct purposes. For each covered flow identify valid consent or exact exception; check consent fields/signature, eligible rights holder, recipient and purpose, contractual evidence, notice and recordation. Examine exceptions individually; escalate uncertainty; test invalid requests and unintended vendor forwarding.

**Output:** Disclosure decision ledger, consent gap list, exception-specific evidence and decision owner.

**Example:** “Use ferpa-consent-disclosure on the approved sanitized source and supporting artifacts. Apply F-03, F-04, F-07, F-08, F-11, F-12, F-13, F-14, F-15, F-16, F-18, F-19 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-student-rights – Rights and record request workflows
Review parent and eligible student inspection, amendment, hearing, custody, and contested-record handling.

**When to use:** Validate right-holder decision rules; trace request handling across systems and vendor paths; verify 45-day outer limit, explanation and access accommodations, fee limits, multi-student redaction, preservation holds; inspect amendment/hearing decision and contested statement linkage. Ask for institutional handoff evidence where functionality is external.

**Output:** Rights workflow map, SLA tests, policy evidence requests, backlog.

**Example:** “Use ferpa-student-rights on the approved sanitized source and supporting artifacts. Apply F-03, F-04, F-05, F-06, F-18, E-02 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-data-lifecycle – Retention, holds and destruction
Audit data retention, purpose-based destruction, backup recovery, test data and outstanding-request preservation.

**When to use:** Inventory all persistent/temporary stores, snapshots, caches, logs, search/vector stores and downstream processors; map each to purpose, contract, exception-specific obligations, holds and owner; test lifecycle events and backup limitations without deleting actual records. Analyze restore reintroduction and disposition evidence.

**Output:** Retention/disposition matrix, hold precedence, synthetic tests, destruction evidence requests.

**Example:** “Use ferpa-data-lifecycle on the approved sanitized source and supporting artifacts. Apply F-05, F-12, F-13, F-18, F-19, E-02, E-07 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-deidentification – Disclosure avoidance and analytics
Evaluate de-identification, reporting, dashboards, small cohorts, extracts and linkage risk.

**When to use:** Classify direct and quasi-identifiers and contextual information; evaluate single and repeated releases, filter differencing and overlapping cohorts, exports, pseudonymization and research-code conditions; test synthetic rare subgroups; require documented risk determination and accountable release approval; avoid fixed universal thresholds.

**Output:** Release risk evaluation, suppression and query-control options, documented decision and regression tests.

**Example:** “Use ferpa-deidentification on the approved sanitized source and supporting artifacts. Apply F-02, F-16, F-17, E-02 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-ai-review – AI, agents and RAG privacy audit
Review AI models, copilots, API providers, RAG/vector databases, tool calls and training pipelines for student-data disclosure or unauthorized use.

**When to use:** Map prompt/response/tool/embedding/data flows, provider and endpoint, inference/training/retention/telemetry/human review, subprocessors and approved purpose; verify settings against actual deployment and agreements. Trace document-level retrieval ACLs, tool authorization, prompt-injection defenses, cross-user caches and outputs; test synthetic markers only. Avoid brand or hosting-based compliance claims.

**Output:** AI flow register, egress risk findings, provider evidence gap, synthetic adversarial tests and go/no-go recommendation.

**Example:** “Use ferpa-ai-review on the approved sanitized source and supporting artifacts. Apply F-02, F-07, F-08, F-09, F-10, F-17, F-19, E-03, E-04, E-06, E-07 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-vendor-review – Vendor and subprocessor governance
Review educational technology vendors, contracts, service terms, subprocessors, and configuration.

**When to use:** Compare authorized purpose and direct control to actual SDKs, requests and infrastructure; review written agreements when required by exception, recommended otherwise; examine retention, deletion, access, audit, changes, incident and onward disclosure terms; map contractual statements to runtime config and unresolved counsel decisions.

**Output:** Vendor register and clause/control gap matrix, prioritized questions, release conditions.

**Example:** “Use ferpa-vendor-review on the approved sanitized source and supporting artifacts. Apply F-08, F-12, F-13, F-19, E-03, E-04 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-security-review – Technical security controls
Review security architecture, vulnerabilities, secure deployment and protection of education-record data.

**When to use:** Use a threat model; inspect IAM, secrets, session handling, crypto configuration, databases/buckets, transport, dependencies, infrastructure, CI and resilience; review authorization bypass and unsafe input handling; recommend risk-based controls without inventing statutory technology requirements. No exploit execution against production without specific authorization.

**Output:** Threat/control matrix, confirmed vs suspected findings, mitigation and validation plan.

**Example:** “Use ferpa-security-review on the approved sanitized source and supporting artifacts. Apply F-09, F-10, F-19, E-01, E-05, E-06, E-07 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-logging-review – Disclosure ledger and telemetry
Review disclosure recordkeeping, audit trails, telemetry, logging and diagnostic egress.

**When to use:** Identify covered §99.32 cases and exclusions, emergency details and retention; distinguish ordinary security logging; inspect log schema and inspection access, sinks, SDKs, error responses, replay, URLs and trace storage; test synthetic markers and restricted review access.

**Output:** Disclosure ledger gap matrix, telemetry findings, logging tests, evidence owner.

**Example:** “Use ferpa-logging-review on the approved sanitized source and supporting artifacts. Apply F-15, F-18, F-19, E-06, E-08 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-incident-readiness – Incident response and evidence handling
Assess breach response, containment readiness, evidence preservation and notification decision workflow.

**When to use:** Review playbooks, ownership, escalation and exercises; model synthetic accidental export, public link, compromised service or AI egress; recommend authorized containment and evidence preservation without operating production; have privacy/legal owner determine applicable notice rules and deadlines.

**Output:** Tabletop scenario, readiness gaps, priority actions and decision log.

**Example:** “Use ferpa-incident-readiness on the approved sanitized source and supporting artifacts. Apply F-19, F-20, E-05, E-06, E-08 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-test-engineering – Compliance-related verification tests
Design and execute authorized synthetic control verification, negative tests and continuous checks.

**When to use:** Translate controls into realistic positive and negative test scenarios. Identify harness, fixtures, assertions and environment; use synthetic records only; check cross-tenant, role/rights changes, export and egress, retention holds, small cohorts, ledger and AI leakage; execute only approved local/test commands, preserve actual outputs, report skipped tests and regressions.

**Output:** Traceable test plan, test cases, results and blockers; no fabricated pass or legal guarantee.

**Example:** “Use ferpa-test-engineering on the approved sanitized source and supporting artifacts. Apply F-03, F-05, F-06, F-07, F-09, F-10, F-15, F-16, F-17, F-18, F-19, E-01, E-02, E-03, E-06, E-07 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-remediation – Prioritized remediation planning
Recommend remediation, migration and acceptance criteria after a privacy review; optionally implement approved changes.

**When to use:** Validate findings and severity; prioritize containment of verified exposure, then preventive boundaries, governance and evidence; propose small reversible increments, ownership, dependencies, tests, rollout/rollback and sign-off. Default plan-only; do not edit app, change config, deploy or delete without explicit approval for specific scope.

**Output:** Remediation backlog with acceptance tests, approval points and risk owners.

**Example:** “Use ferpa-remediation on the approved sanitized source and supporting artifacts. Apply F-07, F-09, F-10, F-17, F-18, F-19, E-01, E-02, E-03, E-04, E-05, E-08 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-policy-evidence – Policies, notices and assurance evidence
Review institutional notices, policies, privacy disclosures, contracts and audit evidence; support governance without legal certification.

**When to use:** Reconcile actual data flows with annual/ directory notices, privacy policy, rights procedures, vendor terms and agreements; review accessible communication; track dated approvals, unsupported claims, exact legal citation and requested evidence. Draft suggested corrections for human review only.

**Output:** Policy-to-control matrix, evidence register, claims corrections, open legal questions.

**Example:** “Use ferpa-policy-evidence on the approved sanitized source and supporting artifacts. Apply F-01, F-04, F-05, F-06, F-07, F-08, F-12, F-13, F-16, F-18, F-19, F-20, E-04, E-08 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

### ferpa-release-gate – Production readiness and regression review
Review changes for production readiness and control drift; create an auditable release recommendation.

**When to use:** Collect scoped commit/build/config versions, applicable controls, runtime and contractual evidence and actual test results; evaluate new egress, tenant isolation, policy changes and risk acceptance; block recommendation on confirmed critical/high exposures or unresolved material legal-basis/authorization uncertainty. Never deploy automatically.

**Output:** Release decision recommendation, blockers, residual risk, owner approvals and post-release verification checklist.

**Example:** “Use ferpa-release-gate on the approved sanitized source and supporting artifacts. Apply F-05, F-07, F-08, F-09, F-10, F-16, F-17, F-18, F-19, F-20, E-01, E-02, E-03, E-04, E-05, E-06, E-07, E-08 as relevant. Show actual evidence, uncertainty, and next actions. Read-only.”

## Status and evidence
| Status | Meaning |
|---|---|
| SATISFIED (scoped) | Sufficient evidence for the assessed criterion only |
| GAP | Evidence demonstrates a control failure |
| POTENTIAL GAP | Plausible issue requires corroboration |
| UNKNOWN | Essential evidence missing |
| NOT APPLICABLE | Documented factual and legal rationale |
| NOT ASSESSED | Outside scope |
Severity is engineering risk classification, not a legal verdict. A lack of findings is not proof of legal compliance. Each finding needs the control, exact authority, classification, evidence, likely data path/impact, confidence, recommendation, test and owner. Code alone cannot validate institutional notices, agreements, production settings or all disclosure decisions.

## Sample walkthrough (fictional)
In a fictional records API, a reviewer observes `findById(request.id)` without a tenant-scoped predicate. The review must trace middleware, record ownership and shared service access. If a synthetic cross-tenant test confirms unauthorized access, record a GAP for F-10, cite §99.31(a)(1)(ii) if the school official exception applies, add source lines and test output, prioritize high/critical based on exposure and recommend verified tenant + legitimate educational interest enforcement in the server query. If middleware cannot be inspected or the test is not run, mark POTENTIAL GAP or UNKNOWN. Do not paste real student identifiers or claim a FERPA violation without relevant facts. After approval, fix the scope, execute positive and negative regression tests and verify actual runtime deployment before closure.

## Optional scanner
Use `ferpa-engineering-audit/skills/ferpa-audit/scripts/ferpa_triage.py` with an explicit sanitized directory and `--acknowledge-sanitized`. It has 13 heuristic rules for possible PII fields, anonymous routes, record lookups, network egress, AI, logging, directory sharing, consent, de-identification, lifecycle, exports, and insecure settings. It outputs only path and line and a candidate label, not matched text. It does not follow symlinks in the discovered tree, scan actual records, upload, or write anything; root and report paths may be sensitive. It is not a semantic analyzer; skipped files and false negatives/positives are expected. Inspect omissions and corroborate manually. Limit file count/size with --max-files and --max-bytes. Treat generated report as restricted material; review locally before sharing.

To add CI automation, initially run only on approved sanitized source in a restricted environment. Do not fail a build solely on heuristic count. Create vetted language-specific rules and policy-approved gates for confirmed defects. Do not install dependencies or scan real records without separate authorization.

## Sources and controls
The full CSV/JSON/Markdown control catalog is in ferpa-engineering-audit/skills/ferpa-audit/references/. The same sources and relevant controls travel with each skill. See below.

# Primary sources and research baseline
Reviewed 2026-12-22. Refresh authoritative sources before giving a legal assessment; if browsing is unavailable, mark the date and verification gap.

## Binding law
- S1: 20 U.S.C. § 1232g (FERPA statutory authority); Department overview at https://studentprivacy.ed.gov/faq/what-ferpa; statutory link from 34 CFR Part 99 authority note.
- S2: Current 34 CFR Part 99: https://www.ecfr.gov/current/title-34/subtitle-A/part-99 (eCFR continuously updated, authoritative but unofficial). Official Department presentation: https://studentprivacy.ed.gov/ferpa . Cite the exact section/subsection rather than only this URL. If changed, prioritize applicable effective law and escalate ambiguities.
- Sections 99.1–99.8: scope, definitions, rights, notice and law enforcement records; 99.10–99.12: inspection; 99.20–99.22: amendment/hearing; 99.30–99.39: consent/disclosures; 99.60–99.67: enforcement. Check omitted/reserved sections and current amendments before applying.

## Official explanatory guidance (not equivalent to regulations)
- S3: https://studentprivacy.ed.gov/frequently-asked-questions (Department FAQ, exceptions, records, parent/eligible student rights).
- S4: https://studentprivacy.ed.gov/faq/i-want-use-online-tool-or-application-part-my-course-however-i-am-worried-it-violation-ferpa (school official conditions and administration/IT review).
- S5: https://studentprivacy.ed.gov/faq/must-school-have-written-agreement-or-contract-community-based-organization-which-it-non (written agreement best practice for school official exception; direct control remains required; possible state/local requirements).
- S6: https://studentprivacy.ed.gov/resources/protecting-student-privacy-while-using-online-educational-services-requirements-and-best (2014 online tools used by students/parents in school activities; scope explicitly narrower than all educational IT).
- S7: https://studentprivacy.ed.gov/data-security-k-12-and-higher-education (FERPA does not prescribe specific security technologies; safeguarding records is important).
- S8: https://studentprivacy.ed.gov/content/disclosure-avoidance (contextual de-identification strategies).
- S9: https://studentprivacy.ed.gov/sites/default/files/resource_document/file/checklist_data_breach_response_092012_0.pdf (PTAC breach checklist; guidance, not general FERPA notification mandate).

## Legal guardrails
This is federal FERPA-focused, not comprehensive state, international, HIPAA, COPPA, PPRA, IDEA, GLBA, accessibility or other compliance analysis. Refer those matters to qualified specialists and applicable institutional policies. Code and a provider’s marketing claims alone do not establish compliance. No specific model/cloud provider is presumed approved. Do not assert a Department certification, guarantee, arbitrary universal retention period, universal cell-size threshold, universal encryption/MFA mandate, universal breach notice deadline, or a general FERPA deletion right. Statutory and regulatory exceptions can permit rather than require disclosure; exact conditions matter. Do not quote legal text from memory. In uncertainty, cite section and request legal review.

# Recommended independent expansions
Prioritize based on actual clients, applicable jurisdiction and audit evidence. Not part of this version unless covered by existing focused skills.

| Priority | Proposed skill | Why / boundary |
|---|---|---|
| P1 | student-privacy-state-law | State-by-state contractual, notice and data handling requirements; qualified legal research, effective dates, jurisdiction conditions |
| P1 | privacy-contract-diff | Compare versioned vendor terms, DPAs and subprocessors against approved baseline; redacted contracts only |
| P1 | privacy-ci-sast-adapters | Language-aware integrations with vetted SAST, IaC and dependency tools; structured findings and false-positive controls |
| P1 | student-data-disclosure-ledger-validation | Validate institution-specific recordation workflows and evidence retention with synthetic fixtures |
| P2 | education-coppa-ppra-review | Separate applicability and obligations; not interchangeable with FERPA |
| P2 | idea-record-confidentiality | Separate IDEA Part B/C requirements and intersections with FERPA |
| P2 | education-glba-hipaa-triage | Identify higher-education financial aid/health data domains and route to specialist review |
| P2 | privacy-reidentification-lab | Statistical disclosure-risk evaluation using synthetic data, multiple releases and approved thresholds |
| P2 | ai-provider-evidence-monitor | Track approved model/endpoint settings, contract changes and egress drift with owner review; no student payloads |
| P3 | privacy-evidence-attestation | Signed evidence bundles, provenance, revision status and controlled review; no invented certification |
| P3 | student-privacy-accessibility | Verify accessible notices and request pathways, plus separately scoped accessibility rules |

## Verification performed and limitations
- Package manifest, YAML frontmatter, relative reference links, unique skill names, control IDs and ZIP integrity checked.
- Offline scanner: five synthetic unit tests executed successfully (candidate detection/no raw content, sensitive path exclusions, file count limit, large/binary exclusions, symlink exclusion).
- Installer: dry-run/copy/refusal tests performed against temporary repository, not existing production directories.
- OpenAI private plugin created; uploaded inventory contains all 18 SKILL.md files. Actual model execution in every platform is not tested. Verify discovery and behavior in your own installed version using the synthetic scenarios.
- External platforms' documented installation methods were researched; respective integrations are manual setup, not deployed to those accounts. No cross-platform installer can guarantee model compliance, tool access, licensing, admin permissions or privacy posture.
- All application/FERPA conformance remains unassessed until an actual system and institutional evidence are reviewed.
