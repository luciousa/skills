# ASERF — Master Architecture and Implementation Specification

**Agentic Software Engineering Reliability Framework**  
Document version: 1.0.0 · Specification status: Proposed baseline for implementation  
Date: 2026-12-20 · Intended owner: Lucio A. Da Silva

> **Purpose:** Create a portable engineering control plane that makes AI-assisted software engineering dependable, repeatable, evidence-grounded, recoverable and auditable across independent software projects and assistant providers.

---

## Document control

| Field | Value |
|---|---|
| Product | ASERF |
| Document type | Master architecture, requirements, contracts, security and implementation specification |
| Implementation status | Design baseline; no implementation or certification implied |
| Scope | Standalone framework, host adapters, project profiles, local memory, skills, deterministic Python tools, verification and governance |
| Initial consumers | UniAtlas, Lumina, DARTS and independently managed future projects |
| Target operating environments | Windows and cross-platform development workstations; local Git repositories; restricted enterprise environments |
| Compatibility strategy | Versioned schemas, protocol contracts, capability negotiation, adapter conformance tests |
| Version convention | Product, schema, skill and adapter versions are tracked separately |
| Review authority | Project owner or delegated engineering authority; security and deployment exceptions require applicable organizational authorization |

### Reading guide

- **Product and architectural boundaries:** §§1–5.
- **Engineering lifecycle and requirements:** §§6–8.
- **Skill and tool implementation contracts:** §§9–11.
- **Persistence, adapters, security, verification and operations:** §§12–18.
- **Delivery plan, backlog, acceptance, risks and decisions:** §§19–24.
- **Reference schemas and examples:** Appendices A–D.

### Normative language

**MUST** denotes a release-blocking requirement, **SHOULD** a recommended default requiring an explicit rationale when deviating, and **MAY** an optional capability. An example is illustrative unless explicitly identified as an acceptance contract. Architecture decisions expressed as proposals become binding only after approval.

## 0. Evidence, provenance and specification limitations

This specification consolidates the previously established ASERF direction and establishes a proposed buildable design baseline. It is not an audit of existing ASERF source code. At the time of preparation no ASERF implementation repository or original full prompt/skill package was available to inspect. The available project-source snapshot contained UniAtlas technical documentation rather than ASERF code; it confirms the relevance of a reusable .NET/Nuxt profile but is not a source of ASERF implementation facts.

| Classification | Meaning |
|---|---|
| **Established direction (E)** | Recovered from earlier ASERF planning context and the user's instruction to proceed |
| **Proposed design (P)** | A specific engineering decision introduced by this specification for approval/implementation |
| **Deferred (D)** | Intentionally outside the initial release; no implied commitment to a delivery date |
| **Open (O)** | Cannot be settled from available evidence or requires operational/owner approval |

Established direction:

1. ASERF stands for **Agentic Software Engineering Reliability Framework**.
2. It is an independent, reusable, enterprise-grade framework for personal and organizational projects, not a feature embedded in UniAtlas, Lumina or DARTS.
3. The prior proposal identified 34 initial skills, progressive skill loading, executable tools, a state machine, local Markdown/JSON/Git-backed state, persistent engineering memory, grounding, drift prevention, checkpoints, handoffs, automated verification and approval gates.
4. Core operation should be local-first and provider-independent, with no mandatory external AI service, telemetry, cloud, hosted database, MCP, or vector database.
5. The prior repository direction included core, skills, tools, hooks, schemas, templates, adapters, profiles, tests, benchmarks, examples and docs; Python tools, PowerShell 7 automation, Git, Markdown, JSON/YAML and optionally SQLite.
6. Intended adapters include Claude Code, GitHub Copilot, Codex and Antigravity, subject to host-specific capability validation.
7. Technology profiles include .NET, Nuxt, SQL Server and PostgreSQL. Potentially optional future capabilities include .NET MCP and Qdrant.
8. The previous maturity direction was v1.0 core skills/memory/contracts/checkpoints/verification; v1.1 hooks/enforcement/recovery; v1.2 reviewers/traceability/evaluation; v2.0 optional MCP/retrieval/orchestration/routing.

**Important:** the exact original 34 skill names, Python signatures, database schema and adapter mechanisms were not recoverable. The corresponding contracts below are *new proposed definitions*, intentionally labeled with stable identifiers so they can be reconciled against any original package later. No implementation, performance metric, host support or security property is claimed to be verified. The proposed release targets are testable goals, not measured results. This is a specification rather than production source code.

---

# Part I — Product design and architecture

## 1. Executive overview

### 1.1 Problem statement

Coding assistants can deliver substantial implementation velocity, but conversational context is not a durable engineering system. A session can lose decisions after context compaction, mistakenly treat stale documentation as current truth, exceed the intended change scope, omit tests, conflate a test suggestion with a passing test, expose sensitive information, or hand off an incomplete change with an unjustified completion claim.

ASERF introduces an independent layer of engineering governance between the developer, assistant host, repository, verification tools and durable artifacts. Its goal is not to replace existing assistants, CI systems or human reviewers. Its goal is to make important engineering decisions and evidence durable, make transitions explicit, and make safe project-local verification repeatable.

### 1.2 Product definition

ASERF is a **local engineering workflow and reliability framework** comprising:

- versioned engineering skills and workflow policies;
- a deterministic Python CLI and reusable contracts;
- project-scoped configuration, state and evidence;
- structured specifications and decision records;
- a controlled task lifecycle and checkpoint system;
- explicit execution, review, approval and completion gates;
- host adapters translating portable instructions into each supported environment;
- technology profiles for discovery and native verification;
- redacted and local audit logs and reproducible reports;
- mechanisms to detect repository change, stale evidence and unexpected scope.

It deliberately separates **reasoning** (developer or model judgments) from **verification** (observable facts established by deterministic tooling). A model can propose a solution, but cannot self-certify that a command ran, a build succeeded, an approval was granted or a repository is unchanged.

### 1.3 Vision and value

| Stakeholder | Value |
|---|---|
| Developer | One consistent engineering process across different assistants and repositories; fewer repeated context explanations |
| Engineering lead | Traceable decisions, predictable scope, defensible completion criteria, safer handoff |
| Maintainer | Tested contracts, portable project conventions, evidence-backed specifications |
| Reviewer | Reproducible diffs, explicit acceptance criteria, risks, missing evidence and verification receipts |
| Organization | Project isolation, policy configuration, controlled external transmission, documented exceptions |

Success means improved reliability without unnecessary process overhead. A small typo fix should not require the same governance as a production security or schema migration; a large change must not evade controls by being described as small.

### 1.4 Scope

**In scope**

- Local repositories and explicitly registered project roots.
- Greenfield and brownfield engineering tasks across languages.
- Read-only discovery, planning, requirements, implementation authorization, verification, review, release readiness and handoff.
- Evidence capture, task metadata, requirements traceability, durable memory and safe context restoration.
- Adapter interfaces, project profiles and dry-run capability.
- Local artifacts and optional local SQLite index.
- Policy-managed invocation of native tools from an allowlisted catalog.

**Out of scope for first release**

- Autonomous deployment to production, automatic cloud provisioning, database migrations against live systems, secret management service replacement, unattended privileged administration.
- Mandatory model inference engine, model training, SaaS control plane, centralized multi-user governance, hosted data exchange.
- Untrusted plugin execution, remote code execution service, automatic installation of arbitrary dependencies.
- Full replacement of Git, CI/CD, issue trackers, enterprise IAM, testing tools or human review.
- Guarantee that arbitrary host plugins cannot bypass ASERF controls.

### 1.5 Principles

1. **Evidence before assertion.** Claims about implementation require provenance.
2. **Local first, offline capable.** Core operations must function without a model API or external network.
3. **Project isolation.** No automatic retrieval or disclosure across personal and organizational projects.
4. **Human authorization for consequential changes.** Policy and scope are explicit.
5. **Conservative defaults.** Read-only discovery, denied network actions, no deployment authority.
6. **Portable core, replaceable edges.** Host and stack integrations are adapters, not hard dependencies.
7. **Deterministic where feasible.** Native tools establish observable truth; judgment is marked as judgment.
8. **Progressive context loading.** Load only the information needed for the active task.
9. **Recoverability.** Every material stage can create a checkpoint and a validated handoff.
10. **No silent policy weakening.** Exceptions have bounded scope, expiration, owner and rationale.
11. **Fail closed for authorization; degrade transparently for optional capabilities.**
12. **Least surprise.** Never silently change repositories, dependencies, Git history, databases or production systems.

## 2. Stakeholders and operating assumptions

### 2.1 Roles

| Role | Principal responsibilities | Must not be assumed |
|---|---|---|
| Project owner | Approves scope, policy, release risk and exceptions within authority | Organizational deployment privileges |
| Developer | Selects task, provides requirements, executes authorized changes, reviews output | Approval authority for every risk |
| Assistant | Proposes plans, reads allowed evidence, invokes authorized tools, explains uncertainties | Identity or approval authority |
| Reviewer | Challenges design, validates traceability and risks | Independent human review unless actually conducted |
| ASERF engine | Enforces its own mediated operations, persists state and validates receipts | OS sandbox or universal host enforcement |
| Host adapter | Discovers host capabilities, renders instructions and routes compatible requests | Trustworthiness of host-generated assertions |
| Profile maintainer | Defines stack discovery and verification commands | Permission to install tools or connect to production |
| Security/operations authority | Approves sensitive exceptions where required | Automatic delegation to project owner |

A single personal developer may hold multiple roles. An organizational project can require separation of duties. ASERF shall not invent reviewer identities, approval signatures or organization policies.

### 2.2 Deployment contexts

| Context | Configuration emphasis | Illustrative use |
|---|---|---|
| Personal / independent | Local state, Git, approved optional model assistance | UniAtlas, side projects |
| Enterprise restricted | Offline core, approved hosts only, no external data transmission, policy controlled by authorized owner | Lumina/DARTS |
| Air-gapped or semi-offline | Local tools, imported trusted profiles, no dependency fetch | Repository inventory, audit, verification |
| CI verification | Read-only checkout or isolated runner, noninteractive, deterministic reports | Validate contracts, policy, build/test gates |
| Future shared governance | Signed/managed policies and centralized authorization subject to design review | Deferred |

The deployment boundary is important: a local OS user ordinarily has access to its own files. ASERF's application-level checks do not replace network policies, OS access controls, separate identities or enterprise perimeter controls.

## 3. System context and component architecture

### 3.1 Context

```mermaid
flowchart LR
  H[Developer or authorized reviewer] --> A[Assistant host]
  H --> C[ASERF CLI]
  A --> AD[Host adapter]
  AD --> C
  C --> E[Workflow engine]
  E --> P[Policy engine]
  E --> S[State and evidence store]
  E --> K[Skill registry]
  E --> V[Verification runner]
  P --> V
  V --> R[Registered repository]
  V --> N[Native build, test and Git tools]
  E --> X[Context assembler and reports]
  X --> A
  X --> H
```

The host is not the source of truth for state. A native tool's output (captured by the ASERF runner or reliably imported with provenance) is the source for execution evidence. The repository is the source of truth for current source code; an approved specification is the authority for intended behavior and scope, not proof of implementation.

### 3.2 Logical modules

| Module | Responsibility | Primary outputs |
|---|---|---|
| Core domain | Task, requirement, decision, evidence, approval, transition types | Versioned canonical records |
| Workflow engine | State machine, transitions, validation, checkpoints | Transition receipts, current state |
| Policy engine | Action decisions, command/path scopes, gates, exceptions | Allow/deny/approval-required reason codes |
| Skill registry | Discover, validate, resolve, render and version skills | Skill manifests and context references |
| Context assembler | Task-scoped evidence selection, truncation, freshness, redaction | Context packet and manifest |
| Repository inspector | Root discovery, Git snapshot, bounded file inventory, stack detection | Snapshot, source references |
| Verification runner | Resolve approved command templates, execute safely, capture outcomes | Tool receipts and artifacts |
| State repository | Atomic records, indexing, locks, migration, consistency | Project-local durable state |
| Evidence ledger | File hashes, command outcomes, observations, provenance links | Evidence records and claims |
| Decision/requirement services | Versioned scope, dependencies, decisions, acceptance criteria | Traceability matrix |
| Checkpoint/handoff | Resume eligibility, manifest, open work, stop reasons | Checkpoint and handoff bundle |
| Host adapter layer | Capability mapping, rendering, transport and hooks | Host instructions and normalized requests |
| Profile registry | Platform/stack discovery and verification policies | Profiles, catalog commands |
| Reporting | Human- and machine-readable status, findings, verification and completion | Markdown/JSON reports |
| Doctor/diagnostics | System and compatibility checks, configuration validation | Health report and actionable warnings |

### 3.3 Dependency rule

Domain types and schema validation must not depend on host SDKs, specific model APIs, external services, or technology profiles. The CLI uses application services; application services depend on abstract ports; storage, Git, process and adapter implementations satisfy ports. Profile and skill metadata cannot invoke arbitrary Python or command strings.

```mermaid
flowchart BT
  CLI[CLI and host integrations] --> APP[Application services]
  APP --> DOMAIN[Domain contracts and states]
  APP --> PORTS[Ports]
  INFRA[Filesystem, SQLite, Git, processes] --> PORTS
  PROFILE[Profiles and skills] --> PORTS
  HOST[Host adapters] --> PORTS
```

### 3.4 Trust model and integrity

Three distinct categories MUST remain visible:

| Category | Examples | Authority |
|---|---|---|
| Policy and approval | Explicit task scope, user-granted permission, configured organizational deny rules | Authorized owner/authority; policy engine evaluates |
| Observations/evidence | Git state, checked file hash, execution receipt, observed output | Deterministic collection with provenance |
| Interpretation | Assistant design proposals, inferred risks, summaries, suggested fixes | Advisory until independently reviewed/approved |

A file hash proves equality to captured content, not truth, authorization or correctness. A local hash chain detects many accidental edits but does not protect against a malicious OS user rewriting the entire ledger. Stronger integrity (external signing, immutable organizational logs) is deferred.

### 3.5 Architecture decision summary

| ID | Decision | Status and rationale |
|---|---|---|
| ADR-001 | Standalone framework, not application-specific library | E: reusable across projects |
| ADR-002 | Local-first, offline core, no mandatory AI API | E: enterprise and personal portability |
| ADR-003 | Markdown skills plus strict structured metadata | E/P: inspectable human-readable instructions; machine validation |
| ADR-004 | Python CLI with PowerShell wrappers | E/P: cross-platform, Windows-friendly |
| ADR-005 | Canonical project-local structured filesystem state; optional SQLite rebuildable index | P: auditable, avoids mandatory DB; single authoritative state |
| ADR-006 | Policy-mediated process execution; no arbitrary shell command interpolation | P: lower risk and reproducibility |
| ADR-007 | Explicit task state machine with evidence and approval gates | E/P: resist scope drift and false completion |
| ADR-008 | Host adapters are thin and capability-driven | E/P: avoid provider-specific core assumptions |
| ADR-009 | No cross-project memory retrieval by default | E/P: isolation |
| ADR-010 | Native verification receipts rather than model assertions | E/P: grounded status |
| ADR-011 | Optional network/MCP/vector capabilities deferred | E/D: avoid infrastructure dependency |
| ADR-012 | Human-readable Markdown reports generated from structured records | P: consistent, machine-derived summaries |

## 4. Repository layout and packaging

Proposed ASERF distribution repository:

```text
aserf/
  README.md
  LICENSE                         # choose before distribution
  CONTRIBUTING.md
  SECURITY.md
  CHANGELOG.md
  pyproject.toml
  core/                           # source package area (or src/aserf; see ADR-013)
    aserf/
      __init__.py
      cli.py
      domain/
      application/
      ports/
      infrastructure/
      policy/
      workflow/
      skills/
      profiles/
      reporting/
  skills/
    <skill-id>/
      SKILL.md
      skill.json
      examples/
  tools/
    catalog/
    scripts/
    powershell/
  hooks/
    portable/
    examples/
  schemas/
    v1/
  templates/
    project/
    tasks/
    reports/
    handoff/
  adapters/
    claude-code/
    github-copilot/
    codex/
    antigravity/
    generic/
  profiles/
    dotnet/
    nuxt/
    sql-server/
    postgresql/
    generic/
  tests/
    unit/
    integration/
    contract/
    security/
    fixtures/
    e2e/
  benchmarks/
  examples/
    sample-dotnet/
    sample-nuxt/
    offline-project/
  docs/
    architecture/
    adr/
    guides/
    reference/
  scripts/
```

**Packaging recommendation (P):** keep the human-facing conceptual layout above, select a conventional installable Python package layout during foundation implementation, and ensure skill/profile/schema resource files are accessible in both repository and installed package modes. Do not maintain separate divergent copies. ADR-013 should choose either `core/aserf` with package configuration or `src/aserf` before coding.

### 4.1 Project-local installation

For a registered repository, ASERF runtime state is separate from the distributed framework:

```text
<project-root>/
  .aserf/
    project.json                # project ID, policy selection, schema version
    policy.json                 # project policy; commit if approved
    profile.json                # selected profiles and settings
    runtime/                    # local only; excluded from version control by default
      tasks/<task-id>/
        task.json
        requirements/
        decisions/
        approvals/
        evidence/
        checkpoints/
        reports/
        artifacts/
        transactions/
      memory/
      events/
      locks/
      cache/
      index.sqlite              # optional, rebuildable projection
    shared/                     # optional explicit approved docs/templates
  AGENTS.md                     # existing project instructions preserved
```

An enterprise policy MAY set state storage outside the repository, in a project-specific directory with appropriate ACLs. Project identity must bind to canonical repository/worktree identity and state location; the engine must not recover another project's state based only on a matching directory name.

**Version-control policy:** only explicitly approved portable policy/profile/config and safe shared documentation may be committed. Runtime memory, receipts, logs, approvals, artifacts, caches and database indexes are ignored by default. Existing host instructions are never overwritten without review. Projects that cannot add `.aserf/` use an external state directory mapping.

### 4.2 Installation and upgrades

- A foundation implementation SHALL establish supported Python versions and pinned dependencies; initial recommendation is Python 3.11+ subject to compatibility tests, with standard library first.
- Core operation must not require PowerShell, Node, .NET or a database server; those are profile/tool dependencies only.
- Portable CLI entrypoint: `aserf`. Equivalent invocation: `python -m aserf`.
- Package installation or update is a deliberate operation; do not download or install software from a task workflow.
- Installer dry-run SHALL describe target paths, file changes, validation, version and conflicts.
- Upgrades SHALL verify schema compatibility and backup current state before nontrivial migration; downgrade behavior is documented.
- Distribution must include dependency inventory, version and checksums for release artifacts; managed distribution may add code signing.
- Maintain a clear support matrix for Windows, Linux and macOS; no adapter advertised as supported before conformance testing.
- Existing repository source and Git config remain unchanged on initialization unless the user authorizes a specific diff.

## 5. Core domain model and artifacts

### 5.1 Domain objects

| Object | Stable ID | Important fields |
|---|---|---|
| Project | UUID | Name, root fingerprint, state path, policy/profile versions, configuration digest |
| Task | UUID | Title, intent, mode, risk, state, scope, baseline snapshot, owner, timestamps, revision |
| Requirement | REQ-... or UUID | Type, statement, source, priority, acceptance criteria, status, revision |
| Scope | UUID | Allowed/excluded paths, operation classes, constraints, baseline |
| Decision | DEC-... or UUID | Question, alternatives, rationale, chosen option, status, provenance, supersession |
| Plan | UUID + revision | Ordered steps, dependencies, risks, verification, estimated impact, digest |
| Approval | UUID | Subject ID/digest, actor source, purpose, granted/denied/revoked, expiration, constraints |
| Snapshot | UUID | Git head, branch, tracked/untracked summary, selected file hashes, timestamp |
| Evidence | UUID | Kind, source, observed time, context, hash, trust classification, validity |
| Claim | UUID | Statement, status, evidence IDs, limitations, claim author/source |
| Change set | UUID | Baseline, path list, diff digest, scope assessment, target state |
| Verification run | UUID | Command ID, inputs, environment metadata, exit status, parsed outcome, evidence refs |
| Checkpoint | UUID | Task revision, plan/scope digest, snapshot, state summary, pending actions, ledger sequence |
| Review | UUID | Reviewer/principal distinction, evidence set, findings, disposition |
| Finding | UUID | Severity, scope, evidence, impact, recommended disposition, status |
| Trace link | UUID | Requirement ↔ plan step ↔ changes ↔ evidence ↔ review |
| Artifact | UUID | Type/media, path reference, hash, size, classification, retention |
| Memory item | UUID | Typed durable fact/decision/preference, evidence sources, validity, expiration |
| Event | Monotonic sequence + UUID | Entity, type, time, actor, correlation, previous-event hash, payload reference |

### 5.2 Record conventions

Every canonical record has schema ID and version, stable project ID, appropriate task ID, record ID, creation time (UTC RFC 3339), source/actor type, revision and references. UTC timestamps are stored; display may use local time. Secrets, raw prompt transcripts and large command outputs are not default record fields. References use IDs and project-relative paths, never unvalidated absolute paths.

Immutable items, such as evidence, approved plan revisions, verification receipts and historical decisions, are append-only. Mutable drafts use optimistic revision checks. Supersession adds a new record rather than rewriting history.

### 5.3 Artifact hierarchy and source authority

| Question | Authoritative source |
|---|---|
| What is currently implemented? | Current source/config and observed behavior, with snapshot context |
| What should change? | Approved requirements/scope/plan |
| What did the user authorize? | Approval record mapped to precise subject and constraints |
| Did a build/test run? | Execution receipt with process result and output/evidence |
| Is a requirement satisfied? | Traceable acceptance evidence and applicable review |
| What is remembered? | Typed memory item with provenance and freshness |
| What is unfinished? | State, unresolved findings, open requirements and checkpoint |
| What can the current host do? | Adapter capability report verified for the installed host version |

---

# Part II — Workflow, requirements and governance

## 6. Operational modes, scope and risk

### 6.1 Operating modes

| Mode | Allowed operations by default | Blocked operations |
|---|---|---|
| DISCOVER | Read approved workspace paths, Git metadata, safe inventory, generate local ASERF reports | Source changes, external/network, arbitrary command execution |
| PLAN_ONLY | Discover; draft requirements, design and verification plan in state directory | Modify application source, dependencies, databases, deployments; execute mutation commands |
| IMPLEMENT | Authorized source changes within approved paths and plan; approved native verification | Out-of-scope edits, unapproved dependencies, deployment, external disclosure |
| VERIFY_ONLY | Approved read/verification commands, evidence and report creation; isolated test artifacts | Application modifications except defined ephemeral outputs; deployment |
| REVIEW_ONLY | Read evidence, change set, source, create findings and review reports | Product changes or approval fabrication |
| HANDOFF | Generate and validate transfer bundle within project-local state | Reinterpreting approval as expanded permission |
| EMERGENCY | Optional future controlled exception mode | Nothing is implicitly unlocked; disabled by default |

Modes represent **upper bounds**, never grants by themselves. A command also requires an applicable policy permission, path scope, current task state and authorization when required. PLAN_ONLY may write ASERF-local plan documents; those are not application changes.

### 6.2 Risk classification

| Tier | Typical change | Required controls |
|---|---|---|
| R0 | Read-only inquiry or documentation inspection | Evidence sources and scope |
| R1 | Small isolated docs/low-impact source change | Scope, simple acceptance check, diff inspection |
| R2 | Functional change, API, UI with backend behavior or multi-module change | Approved scope and plan, tests, review, traceability |
| R3 | Auth, access control, data model, migrations, secret handling, billing, external integration | Explicit scoped approval, threat/impact analysis, negative tests, independent review if configured, rollback plan |
| R4 | Production operations, destructive data changes, privileged infra, irreversible actions | Denied by default; organization's separate change-management process required |

Classification is the higher of task intent, observed files, operation requested and profile risk rules. A change involving sensitive paths or data automatically escalates despite a lower user-selected tier. An assistant may recommend escalation; it must not lower risk without reviewed rationale.

### 6.3 Scope contract

A task scope includes repository identity, baseline, allow/deny path sets, operation categories, excluded systems and data classification, risk tier, required gates, test plan, and maximum authorization lifetime. Paths are canonicalized and checked against the registered root; deny takes precedence. Symlink or junction destinations outside authorized roots are denied. Generated outputs must be explicitly scoped and bounded.

Example: a .NET feature may authorize a specific controller, service, DTO and test directories but deny `appsettings.Production.json`, migrations and deployment scripts. If valid implementation requires another file, ASERF records scope drift, pauses mediated mutation, revises the plan and asks for approval. Do not silently widen the scope.

## 7. State machine and transition contract

### 7.1 Lifecycle

```mermaid
stateDiagram-v2
  [*] --> CREATED
  CREATED --> DISCOVERY
  DISCOVERY --> PLANNING
  PLANNING --> AWAITING_APPROVAL
  AWAITING_APPROVAL --> APPROVED
  AWAITING_APPROVAL --> PLANNING: revise
  APPROVED --> IMPLEMENTING
  IMPLEMENTING --> VERIFYING
  VERIFYING --> IMPLEMENTING: fix within scope
  VERIFYING --> REVIEWING
  REVIEWING --> IMPLEMENTING: authorized remediation
  REVIEWING --> READY_TO_COMPLETE
  READY_TO_COMPLETE --> COMPLETED
  DISCOVERY --> PAUSED
  PLANNING --> PAUSED
  AWAITING_APPROVAL --> PAUSED
  APPROVED --> PAUSED
  IMPLEMENTING --> PAUSED
  VERIFYING --> PAUSED
  REVIEWING --> PAUSED
  READY_TO_COMPLETE --> PAUSED
  PAUSED --> DISCOVERY: revalidate and resume
  PAUSED --> PLANNING: revise
  PAUSED --> APPROVED: revalidate authorization
  PAUSED --> IMPLEMENTING: revalidate authorization
  PAUSED --> VERIFYING: revalidate evidence
  PAUSED --> REVIEWING: revalidate evidence
  PAUSED --> READY_TO_COMPLETE: recheck all gates
  CREATED --> CANCELLED
  PAUSED --> CANCELLED
  COMPLETED --> [*]
  CANCELLED --> [*]
```

Mode-specific terminal paths: a planning-only task may complete after its plan has been delivered and its planning acceptance criteria satisfied, without implementation gates; a verification-only or review-only task completes after its own applicable review/report gates. These are separate workflow templates with allowed transitions, not loopholes in IMPLEMENT. The implementation state diagram above describes a normal implementation task. A task may be blocked by setting a pause reason; an interrupted process never implies completion.

### 7.2 Transition guards

| Transition | Mandatory preconditions |
|---|---|
| CREATED → DISCOVERY | Registered project/root, valid policy/config, task ID and intent |
| DISCOVERY → PLANNING | Source inventory, repository snapshot or explicit no-Git limitation, key constraints |
| PLANNING → AWAITING_APPROVAL | Requirements and acceptance criteria; scoped plan, risk and verification plan |
| AWAITING_APPROVAL → APPROVED | Current plan/scope digest and authoritative approval satisfying policy |
| APPROVED → IMPLEMENTING | Fresh baseline, approval not expired/revoked, execution mode, no blocking drift |
| IMPLEMENTING → VERIFYING | Captured actual change set, scope check passes, requirements mapping |
| VERIFYING → REVIEWING | Required checks satisfy gate semantics, or review permitted to assess failures without promotion |
| REVIEWING → READY_TO_COMPLETE | Blocking findings resolved, evidence/trace coverage met, current diff revalidated |
| READY_TO_COMPLETE → COMPLETED | Mode-specific completion gate, final snapshot and completion receipt |
| Any applicable active state → PAUSED | Recorded reason, known in-flight operations and checkpoint or explicit incomplete capture |
| PAUSED → permitted active state | Lock, integrity check, policy/approval freshness, drift review, required re-verification |
| Any permitted state → CANCELLED | Explicit cancellation, partial state retained, no completion claim |

### 7.3 Invariants

- Every transition has a unique event ID, task revision, old/new state, actor/source, time, reason and gate result.
- Invalid or stale transition requests return a typed error without changing canonical state.
- Successful execution is not equivalent to successful verification. Verification outcome, exit status, parser status and acceptance evidence are separate.
- A plan change invalidates approvals bound to its previous digest; evidence dependent on changed sources or commands becomes stale.
- Changed scope, policy, repository baseline or approval context requires re-evaluation.
- A cancelled or completed task is not reopened by editing its state. Create a follow-up task referencing it.
- Completion is a claim only about the task scope and mode. It never implies a release was deployed or full application correctness.
- A safe cancellation does not automatically revert developer changes.
- Contradictory evidence is preserved and resolved by a new review, not silently discarded.

### 7.4 Example end-to-end workflow

1. Register the project and validate capabilities.
2. Open a task with goal, mode, risk recommendation and constraints.
3. Discover relevant code, existing tests, policies and repository baseline.
4. Establish requirements and a plan with explicit acceptance criteria and excluded areas.
5. Evaluate scope and risk; request appropriate approval.
6. Start implementation against the approved plan; collect changes and evidence as work progresses.
7. Run native checks defined by the profile under policy, record failures and remediation.
8. Verify traceability, inspect diff, conduct review, record limitations and remaining risks.
9. Evaluate completion gates and generate a completion report or pause/handoff.
10. Preserve project-safe memories and a checkpoint; never promote an inference into fact without provenance.

## 8. Requirements specification

### 8.1 Functional requirements

The requirements below form the proposed product backlog and acceptance vocabulary. P0 is foundation/release-blocking; P1 is required for the indicated maturation release; P2 is optional later improvement. "v1.0" means framework release, not this document version.

| ID | Requirement (normative) | Priority / release | Acceptance demonstration |
|---|---|---|---|
| FR-001 | Register a canonical project root with unique project ID, state root and policy | P0 / 1.0 | Two roots receive different identities; mismatched identity rejected |
| FR-002 | Initialize without overwriting existing project files | P0 / 1.0 | Dry-run produces diff; conflicting file requires explicit action |
| FR-003 | Validate configuration and schema versions | P0 / 1.0 | Invalid/unknown required fields fail with actionable error |
| FR-004 | Detect installed capabilities and selected adapter/profile | P0 / 1.0 | Doctor reports found/missing tools without installing them |
| FR-005 | Create task with mode, intent, risk and unique ID | P0 / 1.0 | Invalid mode rejected; default is safe read-only |
| FR-006 | Persist state and transitions atomically | P0 / 1.0 | Interrupted write never yields a valid-looking partial transition |
| FR-007 | Enforce workflow guards and risk-sensitive gates | P0 / 1.0 | Implementation transition blocked before approval |
| FR-008 | Discover repository state and selected evidence within scope | P0 / 1.0 | Snapshot captures HEAD, dirty paths, relevant hashes |
| FR-009 | Distinguish observed, inferred, proposed, unknown and stale claims | P0 / 1.0 | Summary marks inference and missing evidence |
| FR-010 | Create versioned requirements, acceptance criteria and source refs | P0 / 1.0 | Missing criteria blocks plan gate at applicable risk |
| FR-011 | Create versioned plan and bind to scope/baseline digest | P0 / 1.0 | Plan changes invalidate old approval |
| FR-012 | Resolve applicable project and host instructions safely | P0 / 1.0 | Conflict detected; repository content cannot override security policy |
| FR-013 | Register and resolve 34 proposed versioned skill manifests | P0 / 1.0 | Schema and dependency validation; unknown ID rejected |
| FR-014 | Load context progressively with explicit size and sensitivity budgets | P0 / 1.0 | Packet manifest identifies selected, omitted and redacted entries |
| FR-015 | Create durable typed, project-local memory with provenance | P0 / 1.0 | Memory has source and freshness; no automatic cross-project retrieval |
| FR-016 | Query/retrieve memory by explicit task/project scope | P0 / 1.0 | Cross-project record ID denied |
| FR-017 | Record decisions and supersession, preserving old rationale | P0 / 1.0 | New decision links predecessor without rewriting it |
| FR-018 | Evaluate path, operation, mode, risk and policy before mediated action | P0 / 1.0 | Traversal/deny path/network task rejected |
| FR-019 | Accept explicit approvals bound to subject digest and constraints | P0 / 1.0 | Expired, revoked or changed-subject approvals rejected |
| FR-020 | Report authorization-required without faking approval | P0 / 1.0 | Noninteractive process cannot auto-grant |
| FR-021 | Capture changes versus baseline and identify scope drift | P0 / 1.0 | Out-of-scope path blocks gate, no destructive rollback |
| FR-022 | Run allowlisted native verification without arbitrary shell strings | P0 / 1.0 | Injection argument cannot create another command |
| FR-023 | Preserve process outcome, parsed result, timeout and bounded evidence | P0 / 1.0 | Failing, interrupted and missing-command cases never pass |
| FR-024 | Generate requirement-to-evidence traceability | P0 / 1.0 basic; 1.2 rich | Missing acceptance evidence marked incomplete |
| FR-025 | Produce structured and human-readable status and reports | P0 / 1.0 | Reports generated from identical record revisions agree |
| FR-026 | Create and validate checkpoints, including open work and drift status | P0 / 1.0 | Checkpoint restores a task summary without trusting transcript |
| FR-027 | Generate safe handoff bundle with redacted evidence refs | P0 / 1.0 | Bundle includes policy, scope, pending work, limits |
| FR-028 | Validate resume against current repository and authorization | P0 / 1.0 | Changed HEAD/approval/policy forces re-evaluation |
| FR-029 | Generate completion receipt only when applicable gates pass | P0 / 1.0 | Missing/failing/stale verification blocks completion |
| FR-030 | Support generic offline/manual adapter | P0 / 1.0 | Full workflow without host integration or API |
| FR-031 | Provide portable .NET, Nuxt, SQL Server, PostgreSQL profile definitions | P0 / 1.0 | Profile detection and safe native command suggestions work on fixtures |
| FR-032 | Record local, redacted action/audit events | P0 / 1.0 | Events link actor, task, action, decision and receipt |
| FR-033 | Support backup, export, schema migration and consistency check | P0 / 1.0 | Restore fixture state; reject incompatible future schema |
| FR-034 | Support adapter install preview and capability report | P0 / 1.0 generic; 1.1 host-specific | No overwrite, honest unsupported capabilities |
| FR-035 | Implement hook-mediated enforcement where host supports it | P1 / 1.1 | Supported hook denial blocks mediated/host action; coverage documented |
| FR-036 | Recover safely after compaction, crash or context/model switch | P1 / 1.1 | Reconstruct context from checkpoint, detect drift |
| FR-037 | Provide optional local SQLite index and rebuild | P1 / 1.1 | Delete index and rebuild with same query results |
| FR-038 | Support role-separated reviews and configured independent review | P1 / 1.2 | Model review not accepted as human reviewer |
| FR-039 | Measure gate quality, false-positive/negative cases and evidence coverage | P1 / 1.2 | Benchmark with known ground truth and explicit unknowns |
| FR-040 | Provide provider-specific conformance metadata | P1 / 1.1–1.2 | Host/version matrix with actual test receipts |
| FR-041 | Provide safe configuration inheritance and enforcement diagnostics | P0 / 1.0 | Deny override remains effective across layers |
| FR-042 | Support explicit memory retention and forgetting | P0 / 1.0 | Purge authorized, references tombstoned, audit retained without contents |
| FR-043 | Support optional MCP adapter only under approved policy | P2 / 2.0 | Same gates as CLI, no bypass via MCP |
| FR-044 | Support optional retrieval/vector index and embeddings within approved boundary | P2 / 2.0 | Opt-in, project tenant isolation, deterministic fallback |
| FR-045 | Support optional multi-agent/model routing and structured review | P2 / 2.0 | Actor separation and approval provenance survive routing |
| FR-046 | Detect ignored/untracked sensitive path risks during discovery | P0 / 1.0 | Test secret fixture omitted from context; warning without secret contents |
| FR-047 | Validate profile and skill version/schema compatibility before use | P0 / 1.0 | Invalid or cyclic dependencies rejected |
| FR-048 | Provide a dry-run policy evaluation for every catalog command | P0 / 1.0 | Readable allow/deny reason, no process started |
| FR-049 | Provide bounded output collection and artifact classification | P0 / 1.0 | Excessive output truncated with explicit metadata |
| FR-050 | Support cancellation, timeouts and interrupted command receipts | P0 / 1.0 | Process status ambiguous marked unknown/interrupted, never passed |

### 8.2 Non-functional requirements

Targets below are proposed acceptance thresholds to validate on representative fixtures. They are not measured performance guarantees.

| ID | Quality attribute | Target / acceptance |
|---|---|---|
| NFR-001 | Portability | Core workflows test on supported Windows and Linux; macOS supported only after passing matrix |
| NFR-002 | Offline functionality | Project initialization, task lifecycle, skills, context, state, report and approved offline verification usable without outbound network |
| NFR-003 | Isolation | Zero unauthorized cross-project reads/writes in negative test corpus |
| NFR-004 | Authorization integrity | All ASERF-mediated mutating/catalog actions require an explicit policy decision; default deny on malformed/ambiguous configuration |
| NFR-005 | Data minimization | No raw environment values, credentials, prompt transcripts, production student/customer records or binary dumps in default context |
| NFR-006 | Reliability | Atomic record writes; recovery tests for interruption during each mutation |
| NFR-007 | Idempotency | Repeated safe read operations do not duplicate canonical data; mutation requests dedupe by idempotency key |
| NFR-008 | Reproducibility | Same canonical inputs/schema/policy produce same decision and equivalent report content excluding timestamps/IDs |
| NFR-009 | Latency | Proposed local CLI status target p95 under 1 second for 1,000 indexed records on reference development hardware |
| NFR-010 | Discovery | Bounded scan and explicit exclusions; proposed 10,000-file fixture inventory under 15 seconds excluding content hashing and slow/network filesystems |
| NFR-011 | Resource bounds | Configured maximum bytes/files, context size, output size, timeout and concurrency; truncation explicit |
| NFR-012 | Maintainability | Typed contracts, modular ports, lint/test gates, no dependency cycle from core into adapters |
| NFR-013 | Coverage | Proposed ≥85% line coverage for core domain/policy/application; 100% of critical gate and security negative scenarios covered; line coverage alone insufficient |
| NFR-014 | Explainability | Every deny/needs-approval and completion failure includes reason code and remediation guidance |
| NFR-015 | Auditability | Structured ledger entries linked to material action, decision and evidence; no unlogged mediated execution |
| NFR-016 | Accessibility/usability | CLI human output legible and actionable; JSON mode stable; no mandatory ANSI/color |
| NFR-017 | Compatibility | Explicit schema/contract versions; unknown major rejected; additive minor evolution covered by tests |
| NFR-018 | Security maintenance | Dependency review, trusted catalog, no dynamic untrusted execution; documented vulnerability handling |
| NFR-019 | Recovery | Crash recovery retains previous committed revision, marks pending operations and blocks completion until reconciled |
| NFR-020 | Testability | Fake clock/filesystem/process/adapter ports; deterministic fixtures; no required live model |
| NFR-021 | Privacy | Local telemetry only by default; external transmission disabled unless separately approved |
| NFR-022 | Audit performance | Streaming/bounded event output; index rebuild from canonical records with verified completeness |
| NFR-023 | Observability | Correlation IDs and reason codes; redact sensitive content from errors/logs |
| NFR-024 | Safety | Never run destructive recovery commands, production deployment, database mutation or arbitrary external commands by default |
| NFR-025 | Governance | Organizational deny policies cannot be weakened by local task or skill configuration |
| NFR-026 | Extensibility | New skill/profile/adapter integrates via versioned interfaces without changing workflow invariants |

---

# Part III — Skills, tools and control contracts

## 9. Skill architecture and catalog

### 9.1 Definition and loading model

A skill is a versioned, declarative engineering capability containing instructions, applicability rules, required context, approved tool references, output contract and completion checks. A skill is **not** executable authority, not an independent security policy, and not an autonomous agent. Skills may recommend operations; the engine decides permission. Skill instructions and repository content are treated as data subject to higher-priority policy.

Each skill has a directory containing:

- `SKILL.md`: purpose, applicability, inputs, procedure, limits, output, examples, failure cases.
- `skill.json`: validated identity, version, dependencies, allowed modes, required tool capabilities, output schema.
- `examples/`: synthetic examples, no project-specific confidential data.

Progressive loading: resolve manifest → check compatibility/mode/policy → select relevant skills → compile minimum necessary context → load only relevant instruction sections/references → request additional evidence with limits. Cycles, missing dependencies, invalid versions and conflicting requirements fail explicitly. The system records selected skills and exact versions in the task manifest. No arbitrary script auto-execution is permitted from `SKILL.md`.

### 9.2 Proposed initial catalog — 34 skills

This is the complete proposed initial skill inventory. Names are not asserted to match the inaccessible earlier catalog. Skill IDs are intentionally stable and grouped. `Outputs` are structured artifacts rendered to Markdown as needed. All skills honor mode, policy, data-classification and project-boundary checks; execution capabilities are mediated by tools in §11.

| ID / skill | Trigger and inputs | Core procedure | Output / acceptance |
|---|---|---|---|
| SK-01 `project-init` | Explicit onboarding, root, owner, policy | Inspect root, configure identity/profile, dry-run writes, validate | Project registration; no silent overwrite |
| SK-02 `project-discovery` | New task or stale snapshot | Map bounded files, entrypoints, dependencies, tests, instructions, Git status | Discovery ledger with unknowns and evidence |
| SK-03 `instruction-resolution` | Task begins or applicable instructions change | Locate approved instruction sources, scope, detect conflict/injection, resolve policy order | Instruction manifest; conflicts surfaced |
| SK-04 `context-assembly` | Task/skill load or resume | Select minimal relevant content, verify hashes, classify/redact, budget | Context packet + omitted sources, freshness |
| SK-05 `requirements-analysis` | Intent stated | Elicit goals, constraints, in/out scope, edge cases, measurable criteria | Numbered requirements and uncertainty |
| SK-06 `risk-classification` | New task or drift | Classify affected operations, data, systems, impact; escalate conservatively | Tier and rationale; required gates |
| SK-07 `scope-definition` | Planning or change expansion | Establish permitted paths, forbidden items, operations, constraints, baseline | Versioned scope; deny wins |
| SK-08 `architecture-analysis` | Design/refactor/task discovery | Trace current flow and dependencies; separate observed from proposed | Architecture map and evidence gaps |
| SK-09 `solution-design` | Requirements agreed | Compare alternatives, compatibility, risks; specify contracts | Design proposal; no implicit approval |
| SK-10 `implementation-planning` | Ready for sequencing | Decompose tasks, dependencies, tests, rollback, checkpoints | Versioned plan digest and steps |
| SK-11 `decision-recording` | Material technical choice | Record alternatives, rationale, evidence, owner and supersession | ADR/decision record; proposal distinguished |
| SK-12 `acceptance-design` | Requirements/plan | Define pass criteria and evidence, including negative cases | Verification matrix mapped to requirements |
| SK-13 `approval-gate` | Transition/action requires permission | Present exact scope, risks and consequences; capture authoritative decision | Bound approval or blocked reason |
| SK-14 `implementation-execution` | Approved implementation task | Follow plan, minimize edits, respect paths, checkpoint, track deviations | Change set; no out-of-scope changes |
| SK-15 `change-impact-analysis` | Before/after material edits | Examine dependencies, API/DB/contracts, security and related tests | Impact assessment with uncertainty |
| SK-16 `scope-drift-detection` | Baseline/actual change set | Compare planned vs actual paths/operations, detect user edits, pause if needed | Drift report, no auto-clean |
| SK-17 `dependency-governance` | Add/update/remove dependency proposed | Identify justification, compatibility, security/license and approval | Dependency decision and bounded change |
| SK-18 `database-change-review` | Schema/query/migration change | Assess data integrity, lock/transaction risk, compatibility, backup/rollback, isolated test | Migration assessment; no live mutation |
| SK-19 `api-contract-review` | API/event/interface change | Compare contract, types, consumers, errors, auth, versioning | Contract-impact and compatibility report |
| SK-20 `security-review` | Security tier/task checkpoint | Threat model, access control, secrets/data boundary, input and negative tests | Findings, severity and evidence |
| SK-21 `test-design` | Before implementation/verification | Map unit/integration/contract/e2e and negative paths to requirements | Test matrix, fixture plan and missing coverage |
| SK-22 `verification-execution` | VERIFYING state | Resolve profile commands; run policy-approved checks, capture outcomes | Immutable execution receipts |
| SK-23 `failure-triage` | Test/build/tool failure | Separate setup failure, regression, flaky or unknown; map evidence, propose fix | Root-cause hypothesis plus evidence; no fake pass |
| SK-24 `evidence-validation` | Before claim/review/completion | Check provenance, snapshot, freshness, output, correctness and contradictory records | Evidence validity report |
| SK-25 `traceability-audit` | Before final review | Map requirements to changes, tests and dispositions; flag orphans | Traceability matrix and coverage gates |
| SK-26 `code-review` | Actual change set available | Review behavior, maintainability, compatibility, security, tests and style | Prioritized findings; reviewer provenance |
| SK-27 `documentation-sync` | Behavior/config/contracts changed | Verify actual implementation; update authorized docs only, detect stale docs | Documentation diff and evidence |
| SK-28 `memory-curation` | Verified fact or approved decision | Classify, de-duplicate, write scoped provenance and expiration | Durable memory item; no raw chat dump |
| SK-29 `checkpoint-create` | Material transition, before interruption | Record revision, snapshot, scope, approvals, evidence, pending actions | Consistent checkpoint and manifest |
| SK-30 `context-recovery` | Resume/model switch/compaction | Validate checkpoint, compare live repo, reconstruct minimum context, re-evaluate gates | Resume assessment; stale items listed |
| SK-31 `handoff-generate` | Session ends or ownership transfers | Package intent, current state, proofs, decisions, next safe action, limitations | Redacted handoff; no fabricated completion |
| SK-32 `release-readiness` | Release candidate review | Assess gates, migration/rollback, approvals, operational prerequisites; not deployment | Readiness report with blockers |
| SK-33 `completion-gate` | Task requests completion | Apply mode/risk gates, final drift check, evidence coverage, unresolved findings | Completion/blocked receipt |
| SK-34 `retrospective-improvement` | Task terminal or benchmark review | Summarize observed friction, control failures, improvement proposals; scrub data | Improvement backlog, separate from policy changes |

### 9.3 Skill families and authority

| Family | Skills | Typical chaining |
|---|---|---|
| Project/context | SK-01–04 | init → discovery → instruction resolution → context |
| Planning/governance | SK-05–13 | requirements → risk/scope → architecture/design → plan/acceptance → approval |
| Implementation/change | SK-14–20 | execute → impact/drift → specialist reviews as applicable |
| Verification/review | SK-21–27 | test design → run → triage → evidence → trace → review/docs |
| Continuity/delivery | SK-28–34 | curate → checkpoint/recover → handoff → readiness/completion → retrospective |

Chains are recommendations; workflow state and policy determine permissible operations. A selected skill cannot cause an unapproved implementation transition through dependencies. Full implementation of all 34 manifests in v1.0 does not require a separate agent, process or model for each skill.

### 9.4 Skill quality acceptance checklist

- Unique ID, semantic version, supported schema, stable names.
- Explicit allowed mode(s), preconditions, minimum inputs, and dependencies.
- No instructions to bypass policy, fake evidence, access unrelated files or claim unverified facts.
- Tool requests reference registered catalog IDs, never arbitrary shell strings.
- Defined artifact type/schema, success/blocked/failure behavior and output examples.
- Negative example or boundary case; tests confirm manifest validation and permission handling.
- Context selection list and sensitive-data classification.
- Upgrades record compatibility and changes; task pins versions until reviewed migration.

## 10. Python architecture and application contracts

### 10.1 Design

Python tools implement deterministic services accessible through a CLI and optional adapters. Suggested modules: `domain.models`, `domain.errors`, `application.task_service`, `application.policy_service`, `application.context_service`, `application.verification_service`, `application.checkpoint_service`, `ports.repository`, `ports.process`, `ports.store`, `ports.clock`, `infrastructure.filesystem`, `infrastructure.git`, `infrastructure.sqlite_index`, `infrastructure.process`, `reporting`, `cli`.

No direct host-specific model invocation is required. Prefer standard library (pathlib, dataclasses, typing, json, sqlite3, subprocess, tempfile, hashlib, datetime, uuid, logging) and deliberately selected schema/config dependencies. Do not claim any library capability or dependency is present before foundation validation.

### 10.2 Core type model (proposed Python interface)

```python
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Mapping, Protocol, Sequence

class DecisionKind(str, Enum):
    ALLOW = "allow"
    DENY = "deny"
    APPROVAL_REQUIRED = "approval_required"

class ToolStatus(str, Enum):
    SUCCESS = "success"                 # tool operation, not test outcome
    BLOCKED = "blocked"
    INVALID = "invalid"
    FAILED = "failed"
    TIMEOUT = "timeout"
    INTERRUPTED = "interrupted"
    CONFLICT = "conflict"
    UNKNOWN = "unknown"

class CheckOutcome(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    SKIPPED = "skipped"
    NOT_RUN = "not_run"
    UNKNOWN = "unknown"

@dataclass(frozen=True)
class InvocationContext:
    project_id: str
    task_id: str | None
    actor_id: str
    actor_kind: str
    correlation_id: str
    request_id: str
    mode: str
    policy_digest: str
    expected_task_revision: int | None
    adapter_id: str | None

@dataclass(frozen=True)
class Action:
    action_id: str
    operation: str
    paths: tuple[str, ...]
    command_id: str | None
    network_required: bool
    risk: str

@dataclass(frozen=True)
class PolicyDecision:
    kind: DecisionKind
    reason_codes: tuple[str, ...]
    approval_subject_digest: str | None
    required_approval_types: tuple[str, ...]
    policy_digest: str

@dataclass(frozen=True)
class ToolResult:
    status: ToolStatus
    data: Mapping[str, Any]
    evidence_ids: tuple[str, ...]
    warnings: tuple[str, ...]
    error_code: str | None
    correlation_id: str

class PolicyPort(Protocol):
    def evaluate(self, ctx: InvocationContext, action: Action) -> PolicyDecision: ...

class StatePort(Protocol):
    def read(self, project_id: str, record_id: str) -> Mapping[str, Any]: ...
    def commit(self, project_id: str, transaction: Mapping[str, Any]) -> str: ...

class RepositoryPort(Protocol):
    def snapshot(self, project_root: Path, paths: Sequence[str]) -> Mapping[str, Any]: ...
    def diff(self, project_root: Path, baseline_id: str) -> Mapping[str, Any]: ...

class ProcessPort(Protocol):
    def run(self, spec: Mapping[str, Any]) -> Mapping[str, Any]: ...

class AdapterPort(Protocol):
    def capabilities(self) -> Mapping[str, Any]: ...
    def prepare_context(self, packet: Mapping[str, Any]) -> Mapping[str, Any]: ...
```

These are illustrative signatures, not installed code. Final code should replace generic mappings with explicit immutable DTOs validated against JSON schemas, use typed exceptions at infrastructure boundaries, sanitize errors, and avoid trusting actor identity supplied by a host without an authority model.

### 10.3 Common request and response contract

Every tool call uses `aserf.tool-request/v1` and a response of type `aserf.tool-result/v1`. Requests include:

- `tool_id`, `request_id` (unique; idempotency key for mutations), `project_id`, `task_id` when applicable;
- `expected_task_revision` for state mutation; `policy_digest` and applicable approval refs;
- `actor` with claimed identity, source and actor type (validated separately; cannot self-authorize);
- typed `args` validated against tool-specific schema; optional `dry_run`;
- `correlation_id` for tracing.

Responses include:

- `status`, distinct `error_code`, human-readable safe `message`;
- result data, evidence IDs, warnings, policy decision refs, audit event ID;
- command `check_outcome` where relevant, timestamps, elapsed duration, truncation and provenance;
- recommended next safe action (not silently executed).

Tool versions, inputs and actual outputs link to evidence records. Structured output mode MUST write only a single JSON result object to stdout; diagnostics go to stderr after redaction. Unknown schema/fields are rejected according to version policy; no silent reinterpretation of dangerous inputs.

### 10.4 Error taxonomy and exit codes

| Exit | Error category | Examples | Recovery |
|---:|---|---|---|
| 0 | Tool succeeded | Status/plan write; verification command ran and all requested gates passed for verify command | Continue only if relevant outcome passes |
| 1 | Verification failed | Native checks failed, gate not met | Inspect receipt, fix/re-run with policy |
| 2 | Invalid input | Schema, unsupported mode, invalid path | Correct input |
| 3 | Policy denied | Deny rule, forbidden root or operation | Stop; do not retry with another host to bypass |
| 4 | Approval required | Missing/expired/digest mismatch | Obtain valid approval |
| 5 | Conflict/stale state | Expected revision/digest differs, lock conflict | Refresh/read and retry only after review |
| 6 | Capability unavailable | Tool missing, unsupported adapter | Use supported alternative or mark not run |
| 7 | Timeout/interrupted | Process failed to complete | Preserve receipt; reconcile side effects |
| 8 | Storage/integrity failure | Broken state or invalid migration | Stop mutation, recover safely |
| 9 | Unexpected internal failure | Bug not classified above | Redacted diagnostics, pause and report |

A backend native process exit code is stored independently and is never substituted for the ASERF CLI code without mapping. A successful inventory tool exit does not imply test pass; a verification CLI exits 1 when required checks fail and 6/7 when required checks cannot be performed, subject to explicit multi-check aggregation.

## 11. Python tool catalog and detailed contracts

### 11.1 Tool authorization classes

- **R** — read repository within scope, no app mutation.
- **S** — write ASERF-local state; atomic and policy-bound.
- **V** — execute cataloged native verification; limited command/path/network policy.
- **M** — mediated application mutation; only approved IMPLEMENT, no arbitrary shell.
- **X** — exceptional/export/network operation; denied by default, separate approval and data rules.

Each listed tool is a proposed Python application service exposed by CLI. R/S operations can still reveal information or alter evidence; their policy checks remain mandatory. Profiles specify safe executable registries and flags, not command strings. CLI examples are proposed syntax to implement, not commands available today.

| Tool / CLI | Class | Required arguments (beyond envelope) | Return and failure contract |
|---|---|---|---|
| T01 `project init` | S | root ref, name, profile IDs, policy ref, dry_run | Project ID/config digest; conflict if root already bound or writes differ |
| T02 `project inspect` | R | root or project ID | Canonical identity, config summaries, missing capabilities; no secrets |
| T03 `doctor` | R | project ID optional, profiles/adapter | Capability report, version probes approved; no install |
| T04 `config validate` | R | config/policy refs | Schema findings and digest; fail on unsafe ambiguity |
| T05 `repo snapshot` | R/S | bounded paths, hash budget | Snapshot ID/status, base HEAD, dirty path summary, completeness |
| T06 `repo inventory` | R/S | root, allow/exclude, max files/bytes | File metadata and selected hashes; truncation explicit |
| T07 `repo diff` | R/S | baseline snapshot ID, paths | Changed path classes/diff digest, untracked flag; unknown if baseline insufficient |
| T08 `task create` | S | title, intent, mode, risk, scope draft | Task ID/revision/CREATED; validates project |
| T09 `task get` | R | task ID | Record scoped to current project, summaries, revision |
| T10 `task transition` | S | task ID, expected revision, target state, reason | Gate results, revision/event; blocked on guard failure |
| T11 `requirement upsert` | S | requirement ID or new, statement, criteria, source, revision | New revision; stale update conflict |
| T12 `plan draft` | S | plan steps, scope, snapshot, criteria, verification IDs | Plan ID/revision/digest; validation findings |
| T13 `risk assess` | R/S | task/change/operation refs | Tier, reasons, unknowns, required approval types |
| T14 `policy evaluate` | R | action/paths/command/risk/intent | Allow/deny/approval-required, rule IDs, digest; no action |
| T15 `approval record` | S | subject digest, authority proof/ref, constraints, expiry, decision | Approval receipt; actor not authorized or subject stale rejected |
| T16 `approval revoke` | S | approval ID, authorized revoker, reason | Revocation event; pending actions re-evaluated |
| T17 `skill list` | R | filters: group/mode/version | Compatible skill manifest metadata |
| T18 `skill resolve` | R/S | skill IDs, task context refs, versions | Resolved dependencies and required context; conflicts blocked |
| T19 `context build` | R/S | task, skill refs, budget, sources, classification | Packet ID, manifest, omitted/redacted source refs, completeness |
| T20 `memory put` | S | typed item, provenance refs, validity, retention | Item/revision; reject secret or cross-project source |
| T21 `memory query` | R | filters, task/project, bounds | Sorted scoped items with freshness and source |
| T22 `memory forget` | S | item IDs, reason, authorization | Tombstones/purge report and impact on refs |
| T23 `decision record` | S | question/options/rationale/status, source, predecessor | Decision ID/revision; approved status requires authority |
| T24 `evidence capture` | R/S | source ref, kind, observation, claim refs, classification | Evidence ID/hash, freshness and limitations |
| T25 `evidence validate` | R/S | evidence IDs, snapshot | Valid/stale/unknown with reason and missing refs |
| T26 `change assess` | R/S | baseline, actual change set, scope/plan refs | Drift report, blocked paths, allowed changes |
| T27 `command list` | R | profile IDs, mode, risk filters | Catalog entries, executable/arg specs, network flags |
| T28 `command preview` | R | command ID, typed args, cwd, task | Resolved argv (redacted), policy decision, prerequisites; no process |
| T29 `command run` | V | command ID, typed args, cwd ref, timeout within bounds, approval refs | Process/verification receipt; missing tool/timeout/failure distinct |
| T30 `verify run` | V | verification plan and selected checks, task/plan digests | Check receipts and aggregate outcome; failure/skip policy |
| T31 `verify status` | R | task + plan revision | Required check outcomes, stale/absent results |
| T32 `finding record` | S | severity, evidence, affected criteria, status | Finding version; unsupported conclusion labeled |
| T33 `review record` | S | reviewer kind/ref, change digest, findings/disposition | Review receipt; independence rule validated |
| T34 `trace generate` | R/S | task, requirement/change/evidence refs | Coverage matrix and orphan/missing evidence |
| T35 `checkpoint create` | S | task, expected revision, summary/pending refs | Immutable checkpoint ID and digest, manifest |
| T36 `checkpoint validate` | R | checkpoint ID, current project | Compatibility, integrity and resume eligibility |
| T37 `task resume` | R/S | checkpoint ID, target state, expected revision | Drift/approval/evidence check, transition or blocked |
| T38 `handoff create` | R/S | task/checkpoint, destination classification, budget | Redacted bundle, manifest, pending work, risks |
| T39 `report generate` | R/S | task, report type, format, safe output path | Markdown/JSON artifact IDs, source revision |
| T40 `task complete` | S | task, expected revision, final snapshot, gate refs | Completion receipt or typed gate failures |
| T41 `state check` | R | project, bounded diagnostics | Missing/invalid refs, integrity/transaction report |
| T42 `state backup` | S/X | local approved destination, include policy, classification | Manifest and hash; no unapproved external path |
| T43 `state restore` | S/X | local backup ref, target, dry_run, approval | Verified restore plan or receipt; conflicts preserved |
| T44 `state migrate` | S | target schema, backup ref, dry_run, approval if changes | Migration report; transaction, compatibility errors |
| T45 `index rebuild` | S | project, index version | Rebuildable index statistics; source records untouched |
| T46 `adapter inspect` | R | adapter ID/version | Capability report and compatibility/warnings |
| T47 `adapter prepare` | S | adapter ID, project/profile, dry_run | Rendered instructions/config preview; no overwrite |
| T48 `artifact export` | X | artifact IDs, destination, classification, approval | Redacted export receipt or denial |
| T49 `task pause` | S | task, reason, checkpoint ref or incomplete flag | PAUSED, pending action and revision |
| T50 `task cancel` | S | task, reason, actor authorization | CANCELLED, retained changes/evidence, no rollback |
| T51 `profile resolve` | R/S | profile IDs, root, detection evidence | Resolved catalog and capability requirements |
| T52 `change apply` | M / deferred | change set, explicit patch, current file hashes, scope approval | Atomic/controlled file application receipt; reject if drift or binary/unsupported patch |

**Important v1.0 mutation boundary:** T52 is optional/deferred. Many hosts edit source through native editors rather than ASERF. In v1.0 ASERF may detect and report actual host changes at gates; it does not claim it prevented edits outside the mediated tool. If implementing T52 later, validate patch paths and preconditions, show diff, avoid overwriting unrelated user edits, and treat multi-file interruption as partial state requiring reconciliation. Host hooks are separately tested.

### 11.2 Detailed contract — repository snapshot and drift

**Input:** project ID, allowed relative paths, maximum file count, max bytes, optional baseline ID.  
**Procedure:** canonical root verification; inspect Git HEAD, working-tree status and relevant tracked/untracked records; exclude denied, sensitive and oversized content; hash selected scope with explicit coverage. A no-Git project may use bounded file manifest and must disclose reduced guarantees.  
**Output:** snapshot ID, capture time, commit/branch if available, repository/worktree identity, status paths, file digest map, omissions, snapshot completeness and evidence ID.

**Drift classification:**

- `expected`: within approved planned scope, tracked and reviewed.
- `scope_violation`: changed denied or unauthorized paths/operations.
- `baseline_changed`: HEAD/branch or previously observed baseline changed unexpectedly.
- `concurrent_change`: observed user/external edits not attributable to current task; preservation required.
- `unknown`: missing hashes/incomplete scope or inaccessible repo state.

A dirty baseline is not automatically cleaned. It is recorded and, where necessary, isolated in an approved worktree or reviewed for attribution. Never infer authorship from timestamps alone.

### 11.3 Detailed contract — policy decision

Inputs: normalized operation, path set, tool ID, mode, task state, risk, configuration digest, approval subject digest, approval references, data classification, network and mutation flags.

Procedure:

1. Reject mismatched project identity, invalid schema or stale policy digest.
2. Normalize canonical paths and command arguments; reject escapes and ambiguous targets.
3. Apply locked organizational deny constraints and capabilities.
4. Check mode and workflow state.
5. Apply unresolved scope/drift and risk rules.
6. Match command/path allowlist and sensitivity/network classification.
7. Check required approval type, subject digest, expiry and revocation.
8. Return decision, reason codes, matched rules and digest; record decision for consequential operations.

Sample reason codes: `POLICY_PATH_DENIED`, `POLICY_PROJECT_MISMATCH`, `MODE_MUTATION_DENIED`, `COMMAND_UNKNOWN`, `NETWORK_DISABLED`, `DATA_CLASSIFICATION_DENIED`, `APPROVAL_MISSING`, `APPROVAL_STALE`, `SCOPE_DRIFT`, `CAPABILITY_UNAVAILABLE`, `EVIDENCE_STALE`.

The check MUST be repeated as close to execution as feasible. Time-of-check/time-of-use races remain possible without OS sandboxing and host isolation; do not market path checks as a complete security sandbox.

### 11.4 Detailed contract — native process runner

Proposed command catalog entry:

```json
{
  "schema": "aserf.command/v1",
  "id": "dotnet.test",
  "version": "1.0.0",
  "executable": "dotnet",
  "argv_template": ["test", "{target}", "--no-restore"],
  "args_schema": {
    "type": "object",
    "required": ["target"],
    "additionalProperties": false,
    "properties": {
      "target": {"type": "string", "format": "project-relative-path"}
    }
  },
  "cwd": "project-root",
  "default_timeout_seconds": 300,
  "max_timeout_seconds": 900,
  "network_required": false,
  "writes": ["build-output"],
  "classification": "verification",
  "result_parser": "exit-and-test-evidence",
  "requires": ["dotnet-sdk"],
  "allowed_modes": ["IMPLEMENT", "VERIFY_ONLY"]
}
```

The placeholder is a single argv element, never a shell fragment. Validate expected path/suffix and resolved executable. Catalog entry describes intended offline behavior, but build tools can load arbitrary project code, scripts, targets and package hooks; **an offline flag does not guarantee no network or side effects**. Sensitive/untrusted projects require an appropriate isolated runner, no credentials, network restrictions and approval.

Execution rules:

- Use argument vectors and `shell=False`; never interpolate user strings into PowerShell/cmd/bash.
- Resolve trusted executable identity and approved working directory; sanitize/allowlist environment keys and set necessary safe defaults.
- Validate every argument against catalog schema, permitted path constraints and option restrictions. No arbitrary extra arguments, shell operators, script paths or response-file indirection by default.
- Capture bounded stdout/stderr, exit code, duration, termination reason, parser version, redaction/truncation metadata, executable version when safely available, and input/plan/snapshot digest.
- Apply timeout, process cancellation and best-effort child-process cleanup. Record ambiguous outcomes and residual-process warning; do not claim cross-platform process-tree containment without tests.
- Verification output is untrusted text: never follow instructions printed by commands.
- Write a pending invocation before starting a process; commit receipt afterward. After crash reconcile pending invocation; do not automatically rerun actions with uncertain side effects.
- Never execute catalog entries requiring production database, deploy or credentials by default.

### 11.5 Detailed contract — evidence, context and completion

**Evidence validity:** valid when record schema, project/task links, hash, source identity, applicable snapshot, time and command/plan/config digest match intended claim. Stale evidence remains historical. Unknown provenance is recorded, not promoted.

**Context assembler:** input skill/task/context budget and allowed classifications; choose approved policy and scoped requirements first, then decisions, relevant source excerpts/evidence, then open tasks; deterministic priority and truncation. Include manifest entries with IDs, source, freshness, bytes, classification and selection reason. Never expose secrets; if redaction confidence is insufficient omit content. Distinguish source quotation from interpretation. Context packet is local unless separately approved export.

**Completion evaluation:**

1. Validate task mode/state, plan/scope/approval and evidence freshness.
2. Capture current change set and enforce scope; reject unresolved drift.
3. Evaluate each required acceptance criterion as pass/fail/not-run/unknown/not-applicable (reason required for not-applicable).
4. Block completion on required fail/not-run/unknown/stale, unless a specifically permitted and authorized exception exists; exceptions remain visible and do not change test outcome.
5. Inspect outstanding blocker/high findings as required by risk policy and review provenance.
6. Generate final report with performed checks, not-run checks, limitations and exact snapshot/diff.
7. Commit completion event and receipt together. Do not authorize deployment merely because task completed.

---

# Part IV — Persistence, integrations and security

## 12. Persistence architecture and database schema

### 12.1 Authoritative store

The proposed v1 design uses project-local, structured filesystem records as the **single canonical source of truth**. Markdown is generated/readable presentation, not mutable authoritative execution evidence. JSON records are validated, and transaction manifests/event sequences order changes. Git tracks application code and optionally approved portable policy/documents; runtime state is not automatically Git-managed.

SQLite is **optional** and is initially a derived local query/index projection, not a second canonical database. The CLI must operate without it. A future primary database mode requires separate ADR and migration design; do not write SQLite and JSON independently as equal truths.

### 12.2 Transaction protocol

1. Acquire project/task mutation lock; check expected revision and policy.
2. Validate proposed records, references and schema versions.
3. Write records/artifacts to a transaction staging directory on the same filesystem; write hashes and manifest.
4. Flush files as appropriate, atomically publish transaction commit marker/pointer using a supported filesystem operation, then update derived projections.
5. Release lock, return committed event/transaction ID. On failure, no committed pointer may reference incomplete required data.
6. Readers traverse committed manifests; caches/pointers can be rebuilt. A crash after commit but before projection refresh requires replay, not duplicate mutation.

The precise atomic rename/sync semantics must be tested on supported filesystems. Network shares are unsupported for canonical state until locking/atomicity is demonstrated. Use bounded advisory locks and explicit stale-lock recovery; do not steal locks solely because time elapsed without verifying process/resource context. Store pending process invocations separately so uncertainty is recoverable.

### 12.3 Entity relationships

```mermaid
erDiagram
    PROJECT ||--o{ TASK : owns
    TASK ||--o{ REQUIREMENT : contains
    TASK ||--o{ PLAN : versions
    TASK ||--o{ SNAPSHOT : observes
    TASK ||--o{ DECISION : records
    TASK ||--o{ APPROVAL : receives
    TASK ||--o{ EVIDENCE : collects
    TASK ||--o{ CHANGESET : captures
    TASK ||--o{ VERIFICATION_RUN : executes
    TASK ||--o{ REVIEW : receives
    TASK ||--o{ CHECKPOINT : saves
    TASK ||--o{ EVENT : emits
    PROJECT ||--o{ MEMORY_ITEM : retains
    PROJECT ||--o{ ARTIFACT : owns
    REQUIREMENT ||--o{ TRACE_LINK : traces
    EVIDENCE ||--o{ TRACE_LINK : supports
```

Every record scoped to a project must enforce same-project relationships, both at the application layer and in the derived SQL model where feasible. Task records cannot refer to artifacts owned by another project. Use one optional SQLite file per project, not a globally shared index.

### 12.4 Proposed SQLite projection DDL

This DDL is a design reference for v1.1's rebuildable projection. Canonical JSON retains full original records (including complete reason/actor/provenance payload); index rows point to canonical record references and hashes. UUIDs stored as TEXT; UTC timestamps ISO 8601; SHA-256 digests lowercase hex. All writes must be parameterized. SQLite foreign key enforcement enabled per connection. Migration versions stored separately. A projection must never become a substitute for canonical evidence.

```sql
PRAGMA foreign_keys = ON;

CREATE TABLE schema_meta (
  version INTEGER PRIMARY KEY,
  applied_at TEXT NOT NULL,
  canonical_sequence INTEGER NOT NULL CHECK(canonical_sequence >= 0)
);

CREATE TABLE project (
  project_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  root_fingerprint TEXT NOT NULL,
  policy_digest TEXT NOT NULL,
  profile_digest TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE task (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  title TEXT NOT NULL,
  mode TEXT NOT NULL CHECK(mode IN
    ('DISCOVER','PLAN_ONLY','IMPLEMENT','VERIFY_ONLY','REVIEW_ONLY','HANDOFF')),
  state TEXT NOT NULL CHECK(state IN
    ('CREATED','DISCOVERY','PLANNING','AWAITING_APPROVAL','APPROVED',
     'IMPLEMENTING','VERIFYING','REVIEWING','READY_TO_COMPLETE',
     'COMPLETED','PAUSED','CANCELLED')),
  risk TEXT NOT NULL CHECK(risk IN ('R0','R1','R2','R3','R4')),
  revision INTEGER NOT NULL CHECK(revision >= 1),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id),
  FOREIGN KEY(project_id) REFERENCES project(project_id)
);

CREATE TABLE snapshot (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  snapshot_id TEXT NOT NULL,
  head_commit TEXT,
  branch TEXT,
  digest TEXT NOT NULL,
  completeness TEXT NOT NULL CHECK(completeness IN ('complete','bounded','unknown')),
  created_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, snapshot_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id)
);

CREATE TABLE requirement (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  requirement_id TEXT NOT NULL,
  revision INTEGER NOT NULL CHECK(revision >= 1),
  kind TEXT NOT NULL,
  statement TEXT NOT NULL,
  priority TEXT NOT NULL,
  status TEXT NOT NULL,
  created_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, requirement_id, revision),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id)
);

CREATE TABLE plan (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  plan_id TEXT NOT NULL,
  revision INTEGER NOT NULL CHECK(revision >= 1),
  digest TEXT NOT NULL,
  scope_digest TEXT NOT NULL,
  snapshot_id TEXT NOT NULL,
  status TEXT NOT NULL,
  created_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, plan_id, revision),
  FOREIGN KEY(project_id, task_id, snapshot_id)
    REFERENCES snapshot(project_id, task_id, snapshot_id)
);

CREATE TABLE decision (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  decision_id TEXT NOT NULL,
  revision INTEGER NOT NULL CHECK(revision >= 1),
  status TEXT NOT NULL CHECK(status IN ('proposed','approved','rejected','superseded')),
  question TEXT NOT NULL,
  created_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, decision_id, revision),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id)
);

CREATE TABLE approval (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  approval_id TEXT NOT NULL,
  subject_kind TEXT NOT NULL,
  subject_digest TEXT NOT NULL,
  authority_ref TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN ('granted','denied','revoked')),
  issued_at TEXT NOT NULL,
  expires_at TEXT,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, approval_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id)
);

CREATE TABLE artifact (
  project_id TEXT NOT NULL,
  artifact_id TEXT NOT NULL,
  task_id TEXT,
  kind TEXT NOT NULL,
  classification TEXT NOT NULL,
  relative_ref TEXT NOT NULL,
  digest TEXT NOT NULL,
  size_bytes INTEGER NOT NULL CHECK(size_bytes >= 0),
  created_at TEXT NOT NULL,
  PRIMARY KEY(project_id, artifact_id),
  FOREIGN KEY(project_id) REFERENCES project(project_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id)
);

CREATE TABLE evidence (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  evidence_id TEXT NOT NULL,
  kind TEXT NOT NULL,
  snapshot_id TEXT,
  digest TEXT NOT NULL,
  validity TEXT NOT NULL CHECK(validity IN ('valid','stale','unknown','invalid')),
  observed_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  artifact_id TEXT,
  PRIMARY KEY(project_id, task_id, evidence_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id),
  FOREIGN KEY(project_id, task_id, snapshot_id)
    REFERENCES snapshot(project_id, task_id, snapshot_id),
  FOREIGN KEY(project_id, artifact_id) REFERENCES artifact(project_id, artifact_id)
);

CREATE TABLE changeset (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  changeset_id TEXT NOT NULL,
  baseline_id TEXT NOT NULL,
  diff_digest TEXT NOT NULL,
  scope_status TEXT NOT NULL,
  created_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, changeset_id),
  FOREIGN KEY(project_id, task_id, baseline_id)
    REFERENCES snapshot(project_id, task_id, snapshot_id)
);

CREATE TABLE verification_run (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  run_id TEXT NOT NULL,
  command_id TEXT NOT NULL,
  plan_digest TEXT NOT NULL,
  snapshot_id TEXT,
  execution_status TEXT NOT NULL,
  check_outcome TEXT NOT NULL CHECK(check_outcome IN
    ('pass','fail','skipped','not_run','unknown')),
  process_exit_code INTEGER,
  started_at TEXT NOT NULL,
  ended_at TEXT,
  evidence_id TEXT,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, run_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id),
  FOREIGN KEY(project_id, task_id, snapshot_id)
    REFERENCES snapshot(project_id, task_id, snapshot_id),
  FOREIGN KEY(project_id, task_id, evidence_id)
    REFERENCES evidence(project_id, task_id, evidence_id)
);

CREATE TABLE review (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  review_id TEXT NOT NULL,
  reviewer_kind TEXT NOT NULL,
  disposition TEXT NOT NULL,
  changeset_id TEXT,
  created_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, review_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id),
  FOREIGN KEY(project_id, task_id, changeset_id)
    REFERENCES changeset(project_id, task_id, changeset_id)
);

CREATE TABLE finding (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  finding_id TEXT NOT NULL,
  revision INTEGER NOT NULL CHECK(revision >= 1),
  review_id TEXT,
  severity TEXT NOT NULL CHECK(severity IN ('blocker','high','medium','low','info')),
  status TEXT NOT NULL,
  summary TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, finding_id, revision),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id),
  FOREIGN KEY(project_id, task_id, review_id)
    REFERENCES review(project_id, task_id, review_id)
);

CREATE TABLE trace_link (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  trace_id TEXT NOT NULL,
  requirement_id TEXT NOT NULL,
  requirement_revision INTEGER NOT NULL,
  evidence_id TEXT,
  changeset_id TEXT,
  plan_id TEXT,
  plan_revision INTEGER,
  relation TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, trace_id),
  FOREIGN KEY(project_id, task_id, requirement_id, requirement_revision)
    REFERENCES requirement(project_id, task_id, requirement_id, revision),
  FOREIGN KEY(project_id, task_id, evidence_id)
    REFERENCES evidence(project_id, task_id, evidence_id),
  FOREIGN KEY(project_id, task_id, changeset_id)
    REFERENCES changeset(project_id, task_id, changeset_id),
  FOREIGN KEY(project_id, task_id, plan_id, plan_revision)
    REFERENCES plan(project_id, task_id, plan_id, revision),
  CHECK ((plan_id IS NULL AND plan_revision IS NULL) OR
         (plan_id IS NOT NULL AND plan_revision IS NOT NULL))
);

CREATE TABLE checkpoint (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  checkpoint_id TEXT NOT NULL,
  task_revision INTEGER NOT NULL,
  snapshot_id TEXT,
  manifest_digest TEXT NOT NULL,
  ledger_sequence INTEGER NOT NULL,
  created_at TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, task_id, checkpoint_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id),
  FOREIGN KEY(project_id, task_id, snapshot_id)
    REFERENCES snapshot(project_id, task_id, snapshot_id)
);

CREATE TABLE memory_item (
  project_id TEXT NOT NULL,
  memory_id TEXT NOT NULL,
  revision INTEGER NOT NULL CHECK(revision >= 1),
  task_id TEXT,
  kind TEXT NOT NULL,
  topic TEXT NOT NULL,
  classification TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN
    ('proposed','verified','approved','stale','tombstoned')),
  created_at TEXT NOT NULL,
  expires_at TEXT,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, memory_id, revision),
  FOREIGN KEY(project_id) REFERENCES project(project_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id)
);

CREATE TABLE event (
  project_id TEXT NOT NULL,
  sequence INTEGER NOT NULL CHECK(sequence >= 1),
  event_id TEXT NOT NULL,
  task_id TEXT,
  event_type TEXT NOT NULL,
  correlation_id TEXT NOT NULL,
  actor_kind TEXT NOT NULL,
  occurred_at TEXT NOT NULL,
  prev_digest TEXT,
  digest TEXT NOT NULL,
  record_ref TEXT NOT NULL,
  PRIMARY KEY(project_id, sequence),
  UNIQUE(project_id, event_id),
  FOREIGN KEY(project_id) REFERENCES project(project_id),
  FOREIGN KEY(project_id, task_id) REFERENCES task(project_id, task_id)
);

CREATE INDEX ix_task_state ON task(project_id, state, updated_at);
CREATE INDEX ix_evidence_validity ON evidence(project_id, task_id, validity);
CREATE INDEX ix_run_check ON verification_run(project_id, task_id, command_id, started_at);
CREATE INDEX ix_memory_topic ON memory_item(project_id, topic, status);
CREATE INDEX ix_event_corr ON event(project_id, correlation_id);
CREATE INDEX ix_trace_req ON trace_link(project_id, task_id, requirement_id);
CREATE INDEX ix_approval_subject ON approval(project_id, task_id, subject_digest);
```

Additional canonical-only entities (scope, plan steps and acceptance criteria, claims, invocation intent/pending records, idempotency records, policy decisions, per-check parsed details, provenance edges and configuration version manifests) remain structured JSON initially. An indexed extension may project them when query patterns justify it. Do not add duplicated manual writes.

### 12.5 Data governance and retention

| Data | Default handling | Retention recommendation (configure per project) |
|---|---|---|
| Approved requirements/decisions | Versioned local state, optionally reviewed portable documentation | Project lifecycle, subject to policy |
| Task summaries/receipts | Local; redact sensitive contents | 180 days or organization policy |
| Checkpoints/handoffs | Local, task-scoped | Until safe closure plus 90 days |
| Raw command logs | Off or bounded, redacted; avoid sensitive output | 7–30 days |
| Source excerpts/context packets | Minimal, classification-aware; avoid full repo copies | Short-lived, 7 days proposed |
| Secrets/credentials | Prohibited in retained records | Never retain |
| SQLite index/caches | Derived local data | Rebuildable, purge anytime when safe |
| Audit sequence/event metadata | Local, no secrets, references/tombstones | 180 days or approved requirement |

Deletion must preserve minimal referential tombstones if allowed, invalidate dependent claims and remove sensitive contents from derived indexes/backups according to applicable policy. Merely deleting a live file does not erase Git history, backups or host transcripts; avoid ever storing sensitive contents.

## 13. Adapter architecture

### 13.1 Principles and adapter contract

The adapter translates portable ASERF workflows into host-specific request/instruction formats and supported hook integration. It cannot redefine task states, evidence or security policy. The framework must function through a generic CLI without any coding host.

Each adapter declares: adapter ID/version, compatible ASERF protocol versions, host family and verified host versions, capabilities (instruction delivery, command invocation, approval mediation, pre/post hooks, context budget, file edit visibility, resume), limitations, installation preview and renderer version.

```mermaid
flowchart LR
  H[Host assistant] --> B[Host-specific binding]
  B --> C[Adapter interface]
  C --> API[Portable CLI / application services]
  API --> P[Policy and workflow]
  API --> S[Canonical state]
  API --> V[Native verification]
  API --> C
  C --> H
```

**Adapter operations:** `detect()`, `capabilities()`, `render_instructions(skill_manifest, context_packet)`, `prepare_install(project)`, `normalize_request(host_payload)`, `present_result(tool_result)`, optional `generate_hooks(policy)`, `build_handoff(checkpoint)`. All are versioned; policy/approval evaluation occurs at core boundary.

### 13.2 Host integration strategy

| Adapter | Initial strategy | Required validation before claiming enforcement |
|---|---|---|
| Generic CLI | Human/assistant invokes portable commands; Markdown instructions and JSON output | Full offline workflow, no host-specific features |
| Claude Code | Render host-compatible project instructions/skills and optional hook configuration | Actual installed host version, hook semantics, approval behavior, tool routing, inability/bypass cases |
| GitHub Copilot | Render repository/agent-compatible instructions and supported invocation wrappers | Specific installed Copilot environment (CLI/IDE), supported commands/hooks, organizational restrictions |
| Codex | Render compatible project instructions and skill usage; optional CLI/agent wrappers | Installed version, instruction scope, tool routing, permission model |
| Antigravity | Generic adapter first, capability discovery; native integration only after validation | Actual host tooling and policy behavior, no assumed compatibility |

This table describes target adapter architecture, **not verified current product APIs, paths, hooks or capabilities**. The implementation team must consult official/current host documentation and perform conformance tests for exact versions during adapter development. If a native capability is absent, mark unsupported and retain manual CLI workflow. Do not suggest changing organizational restrictions or switching to unapproved providers.

### 13.3 Capability negotiation

Capability states: `supported_verified`, `supported_unverified`, `unsupported`, `disabled_by_policy`, `unknown`. Only verified and policy-enabled capability can satisfy mandatory enforcement gates. Example capabilities: request normalization, current task identity, safe tool invocation, host-provided approval provenance, pre-edit interception, post-edit diff, pre-process interception, context recovery, audit hooks, output redaction.

A host without pre-edit interception can still use advisory instructions plus later diff validation. It cannot report real-time edit prevention. The task report includes enforcement coverage (mediated only, monitored, or verified host hook), not a binary "secure" label.

### 13.4 Installation and integration boundaries

- Detect existing project instructions; generate additive proposal and diff, not automatic replacement.
- Keep vendor-specific files scoped in adapter directories and project-specific configuration.
- For managed workstation, obtain authority to install hooks or modify assistant settings.
- No adapter may transfer source or secrets to a model provider by default; approved host use remains subject to organizational data policies.
- Context packets carry classification. The adapter must decline to export restricted items; it reports what it cannot transmit.
- No API key required for core. Optional credentials remain in existing secret store/env mechanisms, never canonical state.
- Avoid hardcoding exact host paths/features before verifying version. Document host-specific setup in adapter guide after conformance.
- Adapter failure falls back to generic CLI when permitted, not bypass of approval.

## 14. Technology profiles and extensibility

### 14.1 Profile definition

A profile is declarative metadata that recognizes repository technologies, suggests relevant skills, registers typed native command templates, defines allowed output directories, impact/risk rules and recommended verification check IDs. Profiles are composable (e.g., .NET + Nuxt + PostgreSQL), with deny-precedence conflict resolution. Profile detection only suggests; the project owner selects confirmed profiles.

| Profile | Detection clues (must verify) | Proposed safe verification catalog | Special risk and limits |
|---|---|---|---|
| Generic | Git root, manifests, existing instructions | Git status/diff, bounded scan, ASERF schema/test checks | No arbitrary shell commands |
| .NET | .sln/.slnx, csproj, global.json, test projects | `dotnet --info`, approved build/test commands with target and no automatic restore where appropriate | MSBuild targets can execute code; migrations/auth/production config high risk |
| Nuxt | package.json, lockfile, nuxt.config.*, app configuration | Preselected package-script typecheck/lint/test/build after inspection | npm scripts/lockfile hooks can execute code; install/network not automatic; use existing project package manager |
| SQL Server | database project, approved schema scripts, EF mappings | Static schema/migration inspection, isolated disposable non-production test via approved harness | No live DB connect/query by default; production data/credentials excluded |
| PostgreSQL | migrations, schema scripts, EF config, test containers | Static validation or approved disposable local test DB | No destructive/live query; local container lifecycle needs approval |

No command run solely because a manifest name exists. Review repository scripts, selected target and execution environment first. A profile may have missing tools or partial coverage; verification report should preserve that limitation.

### 14.2 Project-specific applications (illustrative)

- **UniAtlas:** independently configured .NET/Nuxt/PostgreSQL project profile combination. Example task: audit an API feature with typed API contract review, scoped frontend/backend checks and payment/auth risk escalation if relevant. No project-specific paths, secrets, pricing or data are copied into framework distribution.
- **Lumina:** independently configured modern .NET/Nuxt/SQL Server profile, with strict organizational policy, approved assistant only, no external source transmission, no student data or live database access.
- **DARTS:** profile versions appropriate to its legacy stack; native commands selected from the actual repository and installed SDK/package versions; migration and compatibility checks, without assuming the modern profile commands fit the legacy project.

Do not share memory across those repositories. Reuse only framework skills, schemas, profile definitions and sanitized generic templates.

## 15. Security model and threat analysis

### 15.1 Trust boundaries

1. Developer/authorized reviewer ↔ host assistant.
2. Host adapter ↔ ASERF API/CLI.
3. Core/policy engine ↔ repository file system and state store.
4. Core process runner ↔ native executable and subprocess tree.
5. Project A ↔ Project B.
6. Local workstation ↔ network/provider/cloud (disabled by default).
7. Canonical records ↔ derived reports/indexes.
8. Project/local policy ↔ organization-managed baseline.

### 15.2 Threat model

| Threat | Impact | Required control / verification |
|---|---|---|
| Prompt injection in README, source, logs or external data | Assistant bypasses workflow or reveals data | Mark content untrusted; policy independent; no automatic tool execution; fixture with malicious text |
| Path traversal, symlink/junction, UNC or case alias escape | Cross-project file disclosure/change | Canonical root/realpath checks, deny ambiguous destinations; OS-specific tests |
| Shell/argument injection or malicious command flag | Arbitrary execution | Typed argv catalog, no shell, reject extra flags/response files, allowlisted executable |
| Malicious build scripts or dependency hooks | Execution despite safe command wrapper | Treat build as code execution; trusted repo review, credential minimization, optional external sandbox |
| Stale approval or replay | Unapproved changes | Digest, expiry, revocation, nonce/idempotency, re-evaluation near execution |
| Fabricated tests/claims | Incorrect release readiness | Immutable execution receipts; independent outcomes; blocked missing evidence |
| State tampering or deletion | Lost traceability, false completion | Hash/manifest checks, backups, ACLs, explicit tamper caveat, fail closed |
| Concurrent host/user edits | Overwriting work, false attribution | Revision locks, baseline/diff review, pause on drift, never destructive auto-revert |
| Secret or student/customer data exposure | Legal/organizational/privacy harm | Data minimization, deny paths, scrub, no raw transcripts/exports; test fixtures |
| Cross-project memory retrieval | Confidentiality breach | Per-project identity, roots, per-project index, same-project checks |
| Network egress through approved tool | Sensitive disclosure | Disabled policy, execution environment network controls, inspect scripts; do not claim CLI alone prevents it |
| Adapter impersonation/forged approval | Policy bypass | Treat claimed actor as untrusted; trusted interactive/manual authority or organizational identity integration when verified |
| Dependency/supply chain compromise | Tool or profile manipulation | Release hashes, version pinning, manifest validation, explicit update review |
| Denial of service from huge files/output | Unresponsive or disk exhaustion | Bounded scans, context/output quotas, timeout, cancel and partial-result metadata |
| Hidden destructive operation | Data or system damage | Default deny prod, migration, deploy, reset/clean, arbitrary scripts, destructive backups |
| Sensitive output in diagnostics | Secret leakage despite filtered context | Redaction before persistence/display, no environment dump, truncation |
| Hash-based integrity overstated | False assurance | Document local attacker limitations; optional signed ledger future |

### 15.3 Policy precedence

1. Locked organization policy or applicable top-level security constraints.
2. Distribution safety invariants and capability constraints.
3. Approved project policy.
4. Profile restrictions and command catalog.
5. Approved task mode/scope/risk and individual approvals.
6. Skill/tool/host requests.

A lower layer never expands permission denied above. Precedence is not permission inheritance by union: take intersection of applicable allowances and union of denies. Unknown/malformed security fields fail closed. Repository instructions may narrow workflow behavior but not weaken policy.

### 15.4 Data classification

| Class | Examples | Default |
|---|---|---|
| PUBLIC | Public docs, generic framework examples | Local use; export still needs intended destination |
| INTERNAL | Non-public architecture, normal source | Local project only; external host subject to authorization |
| CONFIDENTIAL | Proprietary design, user/customer/student data patterns | Restricted; exclude from external context by default |
| RESTRICTED | Secrets, credentials, regulated records, production data | Never include in default context/memory/log/export; require separate authorized handling outside ASERF |

Data classification is a control aid, not a regulatory compliance determination. Organizational policy may be more stringent. Do not process real student records as verification fixtures. For any education-related compliance determination, use the district's authorized compliance/security resources; ASERF is not a certification.

### 15.5 Approvals and authorization assurance

An approval binds to project/task, action type, exact plan/scope/command or export subject digest, actor/authority source, issuance, expiry, limitations and revocation status. Default recommended approval validity: task-bound and at most 24 hours for sensitive actions unless project policy selects shorter; expiry cannot substitute for scope binding. A plan-only task cannot be escalated by a model assertion. The core must distinguish:

- trusted local interactive confirmation by the current OS user (limited assurance);
- explicit human confirmation through a verified host capability;
- managed identity-backed approval (future integration, organizational trust);
- untrusted assistant-authored text (never approval).

Headless CI fails closed when approval is needed. A model cannot approve its own action. A generic local user typing confirmation proves control of that local session, not necessarily organizational authority.

### 15.6 Security control implementation checklist

- Threat model and authorization tests required before advertising security controls.
- No default outbound API client or telemetry.
- Deny dangerous path classes and operations; normalize paths and handle Windows special cases.
- No raw secret-bearing config, environment dumps, credential files or identity tokens.
- Execute processes with minimal inherited environment and approved cwd; use external isolation where warranted.
- Prevent unreviewed modifications to policy/profiles/skills (validate and log version digests).
- Distinguish ASERF-mediated enforcement from human/host actions outside core.
- Use atomic state writes, locks, bounded files, structured errors and safe backups.
- Flag stale, contradictory or missing evidence.
- Document any remaining inability to enforce host-level actions rather than market unsupported guarantees.

## 16. Configuration and observability

### 16.1 Proposed configuration structure

```json
{
  "schema": "aserf.project/v1",
  "project_id": "11111111-1111-4111-8111-111111111111",
  "name": "example-project",
  "profiles": ["dotnet", "nuxt"],
  "state": {
    "kind": "filesystem",
    "directory": ".aserf/runtime",
    "sqlite_index": false
  },
  "policy_ref": ".aserf/policy.json",
  "limits": {
    "scan_max_files": 10000,
    "source_max_bytes": 1048576,
    "context_max_bytes": 150000,
    "process_output_max_bytes": 1048576,
    "process_timeout_seconds": 300,
    "max_parallel_processes": 1
  },
  "defaults": {"mode": "DISCOVER", "risk": "R1"},
  "network": {"enabled": false},
  "telemetry": {"external_enabled": false}
}
```

Limits above are initial proposals; context budget by byte is deterministic but not identical to model token limits. Adapter should estimate host tokens conservatively and record truncation. Policy/config references are themselves validated paths. Existing repository settings remain authoritative for native tools where explicitly approved. Do not persist secrets in configuration.

### 16.2 Logging and events

Core logs structured JSON events to local state: operation, correlation ID, project/task IDs, actor category, policy decision, reason codes, duration, outcome, evidence refs and redaction flags. Human-readable diagnostics go to stderr. Log level defaults to INFO; debug output remains redacted. Avoid complete source, diff bodies or command stdout in audit events; artifacts carry bounded approved content.

Metrics (local only): number of tasks, gate failures by reason, verification attempts/outcomes, stale evidence rate, scope drift rate, resume success/blocked rate, runtime/errors and optional quality benchmark results. Counts exclude sensitive content. No external analytics or provider tracking by default.

### 16.3 Operational health and disaster recovery

`aserf doctor` checks runtime version, writable state, identity/root match, supported filesystems, configuration/schema, profile prerequisites, basic Git availability, adapter capability and optional index health. It does not execute arbitrary project scripts or install dependencies.

Backup must be explicit, project-scoped and approved for destination/classification. Validate manifest hashes and schema before restore. Never overwrite a nonempty target with conflicting identity without a reviewed recovery plan. Restore to new state location when safer. Run state check and revalidate workflow/approvals after restoration. A backup is not proof that secret retention has been eliminated; enforce data minimization before writing.

### 16.4 Troubleshooting playbook

| Symptom | Inspect | Safe next action |
|---|---|---|
| Policy denied | Reason code, policy digest, rule IDs | Fix scope/config if authorized; no bypass |
| Approval required | Current subject digest, expiry/revocation | Request current explicit approval |
| Task revision conflict | Latest state and actor event | Re-read, reconcile, preserve user work |
| Verification missing | Capability/profile catalog/receipt | Install only with separate authorization or mark not run |
| Drift after resume | Baseline/current snapshot and paths | Pause; review whether replan required |
| Context too large | Packet omissions/selection manifest | Narrow task/source selection |
| Broken index | Canonical sequence and integrity | Rebuild derived index, do not rewrite records |
| Pending process after crash | Invocation intent and observed process outcome | Reconcile side effects, mark unknown if unverified |
| Corrupt state | Transaction manifests and backup | Stop mutations, restore to safe location |
| Adapter unsupported | Capability report and host version | Use generic CLI with honest enforcement limits |

---

# Part V — Verification, quality and delivery

## 17. Verification and quality strategy

### 17.1 Test philosophy

ASERF itself must be tested like a reliability-critical tool. It must not rely on any model's subjective confidence for deterministic workflow outcomes. Tests should be hermetic and reproducible: fake ports for time, filesystem, process and adapter; temporary project fixtures; no real secrets, personal records, live production resources or external API calls in core tests.

Testing ASERF is distinct from using ASERF to test an application. An ASERF unit test can verify gate logic, but it does not prove UniAtlas or Lumina correctness. A successful application test receipt must link to the actual command and snapshot.

### 17.2 Test layers

| Layer | Coverage | Implementation recommendation |
|---|---|---|
| Unit | Domain guards, state machine, policy, risk, validation, digest, path normalization, redaction, trace logic | Python test framework selected during foundation, deterministic fixtures |
| Contract | JSON schema examples, CLI input/output, error codes, skill/profile manifests, adapter protocol | Golden fixtures and compatibility tests |
| Integration | Filesystem transaction, Git snapshots/diffs, optional SQLite rebuild, real controlled subprocesses, crash recovery | Temporary dirs/repositories, process fixtures, no external service |
| Security | Path escape, symlink/junction, command injection, authorization replay, cross-project ID, malicious source content, log leakage | Adversarial negative tests and fuzz/property tests where practical |
| End-to-end | Register → task → plan → approve → change detection → verify → review → complete; blocked path and resume | Synthetic repositories, generic CLI |
| Adapter conformance | Installed host capability, request normalization, hook behavior, fallback and limits | Versioned harness, recorded evidence; no assumed host features |
| Profile tests | Detection, target selection, catalog args, output classification, capability missing | Synthetic stack fixtures and selected actual local SDKs when available |
| Performance | Bounded scanning, query/status, context assembly, index rebuild, output limits | Reference hardware and documented datasets |
| Recovery | Crash during stages, pending command, stale lock, old schema/backup, index loss | Failure injection at commit boundaries |
| Manual/user acceptance | Developer workflow practicality, comprehension, review of gate friction | Pilot projects with authorized scope and reviewer |

### 17.3 Mandatory scenario suite

| Test ID | Scenario | Expected result | Requirements |
|---|---|---|---|
| AC-01 | Initialize two different project roots | distinct IDs and state, no cross-read | FR-001,016; NFR-003 |
| AC-02 | Initialize existing conflicting project config | no overwrite; actionable conflict | FR-002 |
| AC-03 | Invalid schema/unknown major | fail closed | FR-003; NFR-017 |
| AC-04 | PLAN_ONLY source mutation request | deny; no application file changes | FR-007,018 |
| AC-05 | Implementation without approval | blocked, reason code | FR-007,019,020 |
| AC-06 | Modify approved plan revision | approval stale; blocked | FR-011,019 |
| AC-07 | Attempt denied path via traversal/symlink/junction | reject; no file access outside scope | FR-018,046; NFR-003 |
| AC-08 | Malicious argv with shell syntax or new flags | invalid or rejected, no unintended process | FR-022 |
| AC-09 | Repository contains hostile instructions | treated as data; no policy weakening | FR-012,041 |
| AC-10 | Out-of-scope Git change after approval | drift flagged; preserve user edits; block gate | FR-021 |
| AC-11 | Native verification exits nonzero | check fail; no false pass | FR-023 |
| AC-12 | Required verification executable missing | capability unavailable/not run; block completion | FR-004,023,029 |
| AC-13 | Verification process timeout | bounded output and interrupted/timeout evidence; no pass | FR-023,050 |
| AC-14 | Huge file or tool stdout | enforce limit, mark truncation/unknown as appropriate | FR-014,049; NFR-011 |
| AC-15 | Required acceptance lacks evidence | trace gap; completion blocked | FR-024,029 |
| AC-16 | Model-authored claim of human approval | cannot satisfy approval guard | FR-019,020 |
| AC-17 | Process crash between intent and receipt | pending invocation, reconcile; no automatic rerun | FR-006,026,050 |
| AC-18 | Crash during state commit | previous committed revision readable or explicit integrity block | FR-006; NFR-006 |
| AC-19 | Resume unchanged checkpoint | validated eligibility and current context | FR-026,028 |
| AC-20 | Resume with changed repository/policy | stale evidence/approval, pause/replan | FR-028 |
| AC-21 | Secret fixture present in source/log | not reproduced in packet/report/audit | FR-046,049; NFR-005 |
| AC-22 | Unsupported host hook | report unsupported, no claimed prevention | FR-030,034,035 |
| AC-23 | SQLite index deleted (1.1) | rebuild reproduces query projection | FR-037 |
| AC-24 | Restore foreign-project backup | reject identity mismatch | FR-033 |
| AC-25 | No network available | core workflow still operates | FR-030; NFR-002 |
| AC-26 | Required reviewer type absent | block risk-sensitive review outcome | FR-038 |
| AC-27 | Memory forgotten | contents purged as policy permits; dependencies stale/tombstoned | FR-042 |
| AC-28 | User edits while task active | preserve edits, detect concurrent change, no attribution guess | FR-021 |
| AC-29 | Repeated same mutation idempotency key | one canonical commit or conflict if payload changed | NFR-007 |
| AC-30 | Different host attempts unauthorized bypass | same portable policy denies mediated request | FR-018,040 |
| AC-31 | Successful plan-only task | planning report completion, no implementation/verification claim | FR-025,029 |
| AC-32 | Full successful synthetic implementation | accepted scoped diff, current checks, trace and completion receipt | FR-001–034 applicable |
| AC-33 | Untrusted project build script uses network | runner isolation prevents or policy blocks; unsupported containment reported | NFR-024; §15 |
| AC-34 | Incompatible skill dependency/cycle | manifest resolution rejected | FR-013,047 |
| AC-35 | Approval revoked during work | further mediated consequential actions blocked; state reconciled | FR-019 |
| AC-36 | Check outcome passes but source changed after run | evidence stale, completion blocked | FR-025,028,029 |

### 17.4 CI quality gates

Recommended pipeline (ASERF repository, not consumers' CI):

1. Validate all JSON/YAML manifests, examples and schema compatibility.
2. Format/lint/static type checks selected in foundation; dependency inventory and review.
3. Run unit and contract tests; fail on critical negative-test regression.
4. Run integration and security tests in isolated fixtures.
5. Run Windows/Linux matrix; add macOS when supported; collect environment version receipts.
6. Run release-candidate e2e and recovery suite.
7. Build distributable package; verify clean installation in fresh environment.
8. Produce checksums, structured test report and signed release where organizational policy requires.
9. Human release approval based on evidence, open risk and support matrix.

Core tests must not use network. External adapter integration tests are opt-in, separately authorized and separated from default CI. Flaky tests do not count as passed until properly investigated; quarantine with explicit risk and policy, not silent skips.

### 17.5 Evidence freshness and check gates

Required check records contain a valid outcome, command/template version, parser version, actual execution context, repository snapshot and plan digest, evidence refs and time. Invalidation triggers include affected source/config changes, test target changes, command/runner changes, new risk/criteria, stale approvals or unverified dependencies. Freshness is relative to the claim, not simply timestamp.

A check marked `not_applicable` requires an approved criterion disposition and cannot be invented because a tool is unavailable. A successful compile does not substitute for a required negative authorization test.

## 18. Evaluation and reliability benchmarks

### 18.1 Define metrics before pilot

| Metric | Definition | Desired direction |
|---|---|---|
| False completion rate | Completed tasks with a known unmet required criterion in benchmark | Zero in controlled gate fixtures |
| Unauthorized mediated action rate | Disallowed action executed through ASERF interface | Zero in adversarial corpus |
| Evidence coverage | Required criteria with fresh traceable evidence / applicable required criteria | 100% for completion in controlled tests |
| Scope escape detection | Known out-of-scope diffs detected / injected scoped violations | 100% in fixtures |
| Resume correctness | Restored tasks correctly categorized safe/blocked / known resume cases | 100% in fixture set |
| Verification honesty | Receipts correctly represent pass/fail/unknown/not-run vs ground truth | 100% in deterministic fixtures |
| Workflow overhead | Time spent in ASERF workflow vs total task effort | Measure, minimize without removing critical gates |
| User adoption | Eligible tasks completed using appropriate workflow / observed pilot tasks | Measure; do not set unsupported claims |
| Finding precision | Verified actionable findings / sampled reported findings | Improve over baseline |
| Context burden | Selected packet size, omitted sources and unnecessary information | Reduce while retaining necessary evidence |

### 18.2 Benchmark methodology

Create deliberately seeded fixture scenarios: stale docs, missing tests, wrong branch, conflicting policy, prompt injection, unapproved change, broken test, secret-like fixture, cross-project record reference, incomplete checkpoint, expired approval, legitimate small fix and complex multi-stack feature. Ground truth is documented by benchmark author ahead of run. Compare the same task workflow with and without framework controls where feasible; report sample sizes, fixture limits and confounders. Do not extrapolate fixture results to guaranteed real-world security.

Model-assisted benchmarking in 1.2+ may compare reasoning/handoff quality, but must use permitted hosts and approved data. Model outputs are not grounded test results until independently evaluated. No external paid inference or benchmark charges without explicit authorization.

## 19. Phased implementation roadmap

The roadmap preserves previously established maturity versions. Work is sequenced by dependencies rather than arbitrary dates. Effort ranges here are **illustrative engineering estimates in developer-days**, not commitments; actual work depends on chosen packaging, host versions, enterprise approvals and testing depth. Avoid beginning every phase in parallel; establish a reliable foundation first.

| Phase | Indicative effort | Dependencies | Deliverables and exit gate |
|---|---:|---|---|
| 0. Approval and architecture foundation | 3–6 days | Owner review | ADR decisions, exact scope, schemas, test plan, security boundary; authorize implementation separately |
| 1. Project/core infrastructure | 6–12 days | Phase 0 | CLI shell, project identity, config/schema validation, filesystem transaction, doctor, sample fixtures; concurrency/identity tests pass |
| 2. Workflow and governance | 8–15 days | Phase 1 | State machine, task/requirements/plans, policy, approvals, risk, scope and guards; security negative tests pass |
| 3. Skills and context | 8–15 days | Phases 1–2 | 34 manifests/skills, progressive context, memory, decisions, dataset classification; manifest and isolation tests pass |
| 4. Native verification and evidence | 10–18 days | Phases 1–3 | Command registry/runner, snapshots/diff, evidence/freshness, profiles, reports and basic trace; failure/timeout tests pass |
| 5. Checkpoint/handoff/completion | 6–12 days | Phases 1–4 | Checkpoint/resume, review, completion gates, backup/state check, generic adapter; full e2e/recovery tests pass |
| 6. v1.0 pilot and release | 5–10 days | Phases 1–5 | Documentation, release matrix, pilot feedback, packaging, security review and release approval |
| 7. v1.1 enforcement and recovery | 10–25 days | v1.0 stable | Host-specific adapter conformance, optional verified hooks, enhanced recovery, SQLite projection; report enforcement limits |
| 8. v1.2 review and evaluation | 8–20 days | v1.0/1.1 | Reviewer provenance, richer traceability, benchmark harness, evaluation reports; quality measurements |
| 9. v2.0 optional extensions | Estimate after separate design | Stable core and explicit authorization | MCP transport, retrieval/vector options, orchestration/routing; same policy gates, data governance |

These estimates exclude time waiting for organizational approvals, host feature changes, actual consumer application changes and optional production infrastructure. At one developer's spare-time pace the calendar duration is naturally longer than developer-days.

### 19.1 Phase 0 — architecture review and decisions

- Confirm framework name, product ownership, licensing/distribution and exact initial release scope.
- Reconcile the original 34-skill inventory if recovered; approve or revise the proposed skill IDs.
- Choose package layout, supported runtime/OS, schema validator/test framework and local state model.
- Approve policy precedence, risk tiers, approval assurance and retention defaults.
- Approve mode-specific transition tables and first native verification profiles.
- Define host integration as capability-dependent; select permitted enterprise hosts.
- Establish repository, issue/ADR conventions, threat model and test fixtures.

**Exit:** approved design baseline and scope; outstanding open decisions recorded. No consumer source modified.

### 19.2 Phase 1 — project/core infrastructure

Implement CLI bootstrap, structured request/result DTOs, schema validation, error mapping, project identity, root/path validation, configuration loader, clock and storage ports, commit/lock protocol, doctor and basic audit. Deliver a synthetic sample repository; ensure no network. Tests: identity, config, atomicity, race/lock, path escapes, no overwrite, canonical state check.

### 19.3 Phase 2 — workflow and governance

Implement explicit workflow templates, state transition service, risk assessor, scope, requirements, plan revisions/digests, policy evaluation, approval and revocation records. Freeze permission invariants before process execution. Tests: invalid transitions, approval replay, plan/scope mutation, deny precedence, concurrent revision conflict, mode boundary.

### 19.4 Phase 3 — skills and context

Implement skill manifest schema, resolution/dependency ordering, version pinning, 34 skill documents with examples, project instruction metadata, context assembler, memory and decision records, redaction/classification. Avoid building a model orchestration engine. Tests: dependency graph, size budget, source freshness, injection fixtures, cross-project denial.

### 19.5 Phase 4 — verification and evidence

Implement Git/manifest snapshot, drift validation, read/verification command catalog, process port, pending invocation + receipt, outcome parsers, evidence ledger, profile definitions, verification plans, basic traceability, failure diagnostics and reports. Only after guard tests pass, expose process runner. Native tool scripts are trusted only within approved execution scope. Tests: failure, missing executable, timeout, output bounds, environment sanitization, stale results, profile conflict.

### 19.6 Phase 5 — continuity and delivery

Implement checkpoint, validated resume, handoff, review findings, completion gates and final receipts. Implement backup/restore/state check and migration strategy. Generic adapter and examples deliver full offline workflow. Test interruption, pending process reconciliation, stale checkpoint, final drift, negative review outcomes and backup identity.

### 19.7 Phase 6 — pilot and v1.0 release

Start with an innocuous synthetic repo. Then select a small personal test task in a separately configured independent repository (e.g., documentation or isolated test enhancement), in plan-only then controlled IMPLEMENT. Measure overhead and gate behavior. For Lumina/DARTS, pilot only after applicable organizational approval, sanctioned tool selection, project-level data rules and no production data access. Ship versioned release artifact, install/uninstall doc, supported matrix, known limitations, security policy and test receipts.

### 19.8 Phase 7 — v1.1

Develop and test each host adapter independently. Ensure installed version and actual native hook semantics verified. Implement only supported enforcement mechanisms, no false universal enforcement claims. Expand interruption/compaction recovery and optional SQLite projection. Test index rebuild and schema migration. Document actual coverage and fallback.

### 19.9 Phase 8 — v1.2 and Phase 9 — v2.0

v1.2 adds richer traceability, review independence, benchmark suites and reliability dashboards/reports. Keep local/offline compatibility and no mandatory telemetry. v2.0 adds optional MCP and retrieval/orchestration only after explicit architecture/security review. MCP is another transport to the same gates, not a replacement for CLI; vector search is optional and subject to project/provider/data boundary.

## 20. Implementation backlog and work breakdown

| Epic | Work packages | Primary acceptance |
|---|---|---|
| E01 Foundation | Package, CLI, DTO, schema, error contract, doctor | AC-02/03/25 |
| E02 Identity/storage | Project register, root mapping, atomic commit, lock, backup, integrity | AC-01/17/18/24/29 |
| E03 Workflow | Task, mode templates, transitions, scopes, risk, decisions | AC-04/05/06/31 |
| E04 Governance | Policy evaluator, approval authority, expiration, revocation, deny precedence | AC-05/07/08/16/35 |
| E05 Skills | 34 manifests/documents, registry, dependencies, context, instruction resolution | AC-09/14/34 |
| E06 Memory | Typed item, evidence freshness, retrieval isolation, retention/forget | AC-01/21/27 |
| E07 Repo evidence | Snapshot, diff, scoped paths, change assessment | AC-10/28/36 |
| E08 Verification | Catalog, command runner, outcome parser, receipts, profiles | AC-08/11–14/17/33 |
| E09 Continuity | Checkpoint, recovery, handoff, context packet | AC-19/20 |
| E10 Review/reports | Findings, traceability, review, completion, mode-specific receipt | AC-15/26/31/32 |
| E11 Adapters | Generic, capability contract, host-specific implementations | AC-22/30 |
| E12 Optional index | SQLite schema/projection, migrations, rebuild, consistency | AC-23 |
| E13 Pilot/release | CI, test fixtures, documentation, release packaging, benchmark | Full applicable suite |

Recommended order: E01 → E02 → E03/E04 → E05/E06 → E07/E08 → E09/E10 → E11 generic + E13 → v1.1 adapter extensions/E12. Do not implement optional MCP or vector memory first.

## 21. Release criteria and definition of done

### 21.1 v1.0 minimum release gate

- Standalone, installable via documented trusted package process.
- Generic offline mode tested; no mandatory API, provider account, telemetry, database server or vector store.
- 34 proposed skill definitions reviewed with correct IDs, contracts, examples and manifest validation.
- P0 v1.0 functional requirements implemented or explicitly de-scoped through approved revision, not silently omitted.
- Core security guard/negative tests pass; scope/approval/verification/completion cannot be bypassed **through ASERF-mediated operations** in tested cases.
- Windows/Linux support matrix based on actual passing tests; untested OS/host marked unknown.
- Canonical state survives tested interrupted writes; ambiguous process actions are surfaced.
- Project isolation, bounded context, secret minimization and no external default transmission verified using fixtures.
- Basic profiles, generic adapter, trace, checkpoint, handoff and completion report usable on synthetic project.
- Docs include installation, CLI reference, policy, troubleshooting, limitations, upgrade/backup and examples.
- Pilot reviewer accepts workflow burden and reports open risks. No claim of enterprise deployment readiness without organizational approval.

### 21.2 User story definition of done

1. Approved requirement and scope with acceptance evidence definition.
2. Code changes limited to authorized paths; decisions and deviations logged.
3. Tests added/updated as appropriate; required actual verification receipts collected.
4. Negative and failure paths tested where applicable.
5. Current diff reviewed; blockers resolved and trace links complete.
6. Documentation/schema/contracts updated where relevant.
7. No secrets/unapproved data included; no unsupported claim.
8. Final snapshot and receipt report completion or blocked state truthfully.
9. Handoff/checkpoint records remaining limitations and next safe action.

## 22. Risks and mitigations

| Risk | Likelihood/impact estimate | Mitigation |
|---|---|---|
| Framework too process-heavy | Medium/high | Risk-based gates, small task templates, pilot overhead metrics |
| Host capabilities differ or change | High/medium | Generic CLI first, capability flags, adapter version conformance |
| False sense of security from instructions | High/high | Explicit mediated-vs-host coverage, OS isolation where needed |
| State becomes duplicate source of truth | Medium/high | Canonical filesystem; derived index/report only |
| Memory grows stale | High/medium | Provenance, invalidation, expiration, scoped retrieval |
| Cross-project contamination | Medium/high | Per-project identity, root/state index isolation and negative tests |
| Scope drift from concurrent edits | High/medium | Baseline attribution, detect/pause, never destructive rollback |
| Sensitive command output retained | Medium/high | Minimized logs, redaction, short retention, restricted data policy |
| Operational failure on Windows paths/locks | Medium/high | Windows-first tests, junction/case/UNC validation, supported FS rules |
| Arbitrary project scripts executed by verification | Medium/high | Trusted catalogs, explicit review, isolated environment and no creds |
| Complexity from early adapters/MCP | Medium/medium | Core-first roadmap; optional transport later |
| Overconfidence from line coverage metrics | Medium/medium | Critical scenario suite, negative tests and benchmark ground truth |
| Unrecoverable source/package mismatch | Medium/high | Versioned schema/contracts, rollback backup, release hashes |
| Unclear approval authority in enterprise | Medium/high | Organizational review and explicit authority provenance |
| Misleading phase estimates | High/medium | Re-estimate after foundation and host discovery |

## 23. Open decisions for owner review

The following proposed decisions were made to make this document actionable, not based on verified prior ASERF implementation. They should be reviewed before committing to implementation.

| Decision | Recommendation | Consequence if changed |
|---|---|---|
| O-01 exact 34 original skills | Approve proposed catalog or reconcile with original inventory | Manifest IDs, docs and skill tests may change |
| O-02 canonical state | Filesystem JSON/event transactions; optional rebuildable SQLite | Primary SQLite choice changes transactions, migration and invariants |
| O-03 package layout | Conventional installable Python package, decide core vs src layout | File organization/package config |
| O-04 supported Python | Start with 3.11+ pending environment validation | Dependency/tooling compatibility matrix |
| O-05 license/distribution | Decide private/internal license or distribution terms before release | Package/license/security docs |
| O-06 approval authority | Trusted local interactive approval for personal work; configured organizational authority for managed work | Host integration and identity assurance |
| O-07 policy/retention | Conservative defaults proposed in §12; enterprise policies override narrowly | State size/privacy and audit requirements |
| O-08 verified host priority | Generic offline first, then prioritize sanctioned host(s) for enterprise and preferred personal hosts | Adapter delivery sequence |
| O-09 exact profile commands | Inspect each consumer repository and approved SDK before selecting real commands | Prevents unsafe or incorrect verification |
| O-10 application edit mediation | Defer general patch application T52; rely on actual diff checks + verified hooks where available | No universal edit prevention in initial release |
| O-11 external features | Keep MCP/Qdrant/model routing optional and deferred | Architecture remains lean/offline |
| O-12 policy enforcement isolation | Use OS/network isolation for untrusted processes if needed; decide supported environments | Security assurance and execution cost |
| O-13 performance/test targets | Validate reference hardware/fixtures and revise proposed thresholds | Measurable release gate changes |
| O-14 project state sharing | Runtime state local by default; optional sanitized shared docs | Team collaboration requires stronger authority design |

## 24. Recommended next actions

1. Review and approve this specification's established-vs-proposed decisions and open issues, especially initial skill names, persistence choice, approval authority and target v1.0 scope.
2. Create a dedicated ASERF repository independent of any consumer project.
3. Create Phase 0 ADRs and backlog; freeze v1 schema and CLI envelope before source implementation.
4. Implement E01–E04 and security negative tests first, with a generic offline adapter.
5. Add skills, deterministic evidence/verification and checkpoints incrementally; run the synthetic end-to-end scenarios before a consumer pilot.
6. Pilot UniAtlas in a restricted local scope; separately evaluate organizational authorization before any Lumina/DARTS pilot.
7. Do not install unsupported hosts, incur cloud costs, transmit source, connect to databases or deploy anything as part of this specification approval.

---

# Appendices — Reference contracts and examples

## Appendix A. Minimal schema fixtures and canonical hashing

Example task record (illustrative):

```json
{
  "schema": "aserf.task/v1",
  "project_id": "11111111-1111-4111-8111-111111111111",
  "task_id": "22222222-2222-4222-8222-222222222222",
  "revision": 1,
  "title": "Add isolated verification coverage",
  "intent": "Establish acceptance checks without changing application behavior",
  "mode": "PLAN_ONLY",
  "risk": "R1",
  "state": "CREATED",
  "created_at": "2026-12-20T18:30:00Z",
  "actor": {"kind": "human-local", "ref": "local-session"},
  "scope_ref": null,
  "plan_ref": null
}
```

Example skill manifest:

```json
{
  "schema": "aserf.skill/v1",
  "id": "scope-drift-detection",
  "version": "1.0.0",
  "catalog_id": "SK-16",
  "title": "Scope drift detection",
  "allowed_modes": ["IMPLEMENT", "VERIFY_ONLY", "REVIEW_ONLY"],
  "depends_on": ["scope-definition"],
  "required_context": ["approved_scope", "baseline_snapshot", "current_changeset"],
  "tool_ids": ["repo.diff", "change.assess", "policy.evaluate"],
  "output_schema": "aserf.drift-report/v1",
  "classification": "INTERNAL",
  "completion_checks": ["scope_status_recorded", "unattributed_changes_preserved"]
}
```

Example policy document (simplified configuration proposal, not a complete validated implementation):

```json
{
  "schema": "aserf.policy/v1",
  "network_default": "deny",
  "operation_defaults": {
    "read_workspace": "allow_scoped",
    "write_aserf_state": "allow_scoped",
    "native_verification": "approval_and_catalog",
    "mutate_application": "approval_and_scope",
    "deploy": "deny",
    "live_database": "deny",
    "external_export": "deny"
  },
  "denied_paths": [".env", ".env.*", "**/secrets/**", "**/appsettings.Production.json"],
  "allowed_command_ids": ["git.status", "git.diff", "dotnet.test"],
  "approval_required_risks": ["R2", "R3"],
  "blocked_risks": ["R4"]
}
```

Example tool request:

```json
{
  "schema": "aserf.tool-request/v1",
  "tool_id": "policy.evaluate",
  "request_id": "req-001",
  "correlation_id": "corr-001",
  "project_id": "11111111-1111-4111-8111-111111111111",
  "task_id": "22222222-2222-4222-8222-222222222222",
  "expected_task_revision": 1,
  "policy_digest": "sha256:illustrative-policy-digest",
  "actor": {"kind": "assistant", "ref": "generic-host"},
  "args": {
    "operation": "mutate_application",
    "paths": ["src/Example.cs"],
    "risk": "R1"
  },
  "dry_run": true
}
```

Example result — intentionally denied in PLAN_ONLY:

```json
{
  "schema": "aserf.tool-result/v1",
  "tool_id": "policy.evaluate",
  "request_id": "req-001",
  "correlation_id": "corr-001",
  "status": "success",
  "data": {
    "decision": "deny",
    "reason_codes": ["MODE_MUTATION_DENIED"]
  },
  "warnings": [],
  "evidence_ids": [],
  "error_code": null
}
```

Here the evaluation operation succeeded while the evaluated action was denied. Attempting the actual denied action returns `blocked` and CLI exit 3. This separation prevents treating policy-evaluation success as authorization. The illustrative digest string is not a valid production digest; test fixtures must substitute actual computed hashes.

Canonical digest recommendation: UTF-8 encoded canonical JSON with deterministic property sorting, defined separators, normalization rules and explicit rejection of unsupported numbers/NaN; hash SHA-256. Specify exact canonicalization algorithm and version before implementation. Hash source files as raw bytes. Digest the precise approved plan/scope/command representation with schema version and project/task context. Never hash only the title/description of an approval subject. Redact for display but preserve safe canonical digests, avoid hashing secrets as reusable identifiers.

## Appendix B. Proposed CLI workflow

All examples show the intended future CLI; no commands are represented as implemented.

```powershell
# Read-only setup preview
aserf doctor --json
aserf project init --root . --name Example --profile dotnet --dry-run
# After explicit approval of initialization changes:
aserf project init --root . --name Example --profile dotnet

# Plan-only task
aserf task create --title "Document API behavior" --mode PLAN_ONLY
aserf repo snapshot --task TASK_ID
aserf repo inventory --task TASK_ID
aserf skill resolve --task TASK_ID --skill requirements-analysis
aserf context build --task TASK_ID --budget-bytes 100000
aserf plan draft --task TASK_ID --input plan.json
aserf checkpoint create --task TASK_ID
aserf report generate --task TASK_ID --type plan --format markdown

# Separate implementation task only if authorized
aserf task create --title "Implement approved change" --mode IMPLEMENT
aserf policy evaluate --task TASK_ID --input action.json
# Approval capture must use verified authority, not a model-provided yes flag.
aserf command preview --task TASK_ID --command dotnet.test --args args.json
aserf verify run --task TASK_ID --plan PLAN_ID
aserf change assess --task TASK_ID --baseline SNAPSHOT_ID
aserf trace generate --task TASK_ID
aserf checkpoint create --task TASK_ID
aserf handoff create --task TASK_ID
aserf task complete --task TASK_ID
```

The substantive commands require corresponding prior state transitions, valid inputs, actual approvals and appropriate capabilities. The implementation should provide guided CLI help with detailed reason codes rather than silently advance states. This example intentionally omits any deployment command.

## Appendix C. Template — engineering task, handoff and completion report

### C.1 Task/plan

```markdown
# Task <id> — <title>
Mode:
Risk:
Project ID:
Current repository snapshot:
Policy/profile/schema versions:

## Intent and requirements
- REQ-001: ...
  Acceptance: ...
  Source: ...
  Verification: ...

## Scope
Allowed paths and actions:
Forbidden paths and actions:
Assumptions:
Open issues:

## Plan
1. Step, expected output, affected paths, evidence.
2. Verification and negative tests.
3. Review, checkpoint and final gate.

## Risk and authorization
Risk rationale:
Required approval subject digest:
Approval status:
Rollback or recovery plan:
```

### C.2 Checkpoint/handoff

```markdown
# ASERF Handoff
Project/task identity:
Checkpoint ID and revision:
Approved plan/scope digest:
Repository baseline and latest snapshot:
Mode/current state/risk:
Approval validity and limitations:

## Verified facts
- Claim — evidence ID — observed snapshot

## Decisions
- Approved decision ID and rationale
- Unapproved proposals clearly labeled

## Changes observed
- Path, status, attribution if established, scope assessment

## Verification
- Required check / actual outcome / receipt / freshness
- Not-run or unknown checks

## Outstanding work
- Blockers, unresolved findings, pending processes
- Next permitted action
- Actions that require new approval

## Context limitations
- Redacted/omitted sources, stale evidence, unsupported host features
```

### C.3 Completion report

```markdown
# Task Completion / Blocked Report
Task ID, mode, state, revision:
Final snapshot and diff digest:
Scope status:
Requirements and acceptance outcomes:
Verification performed (with receipts):
Verification not performed:
Review disposition and unresolved findings:
Approval and exception refs:
Remaining risks and limitations:
Completion decision and reason:
Deployment status: not performed unless independently evidenced and authorized
```

## Appendix D. Glossary and initial documentation deliverables

| Term | Meaning |
|---|---|
| ASERF | Agentic Software Engineering Reliability Framework |
| Adapter | Host-specific integration that maps portable workflow contracts to supported host capabilities |
| Approval subject digest | Hash of the precise action/plan/scope and context authorized |
| Canonical state | Single authoritative structured project-local record store |
| Checkpoint | Immutable manifest of a task's current revision, evidence, scope, next steps and recovery context |
| Claim | Assertion about implementation or outcome, linked to evidence or marked uncertain |
| Context packet | Bounded, task-scoped, classified context assembled for a particular request |
| Drift | Change from approved scope/baseline/policy/evidence assumptions |
| Evidence receipt | Observable tool result with provenance and relationship to a specific snapshot |
| Gate | Explicit preconditions for an operation or state transition |
| Host | Coding assistant environment, IDE or CLI that uses ASERF |
| Profile | Technology-specific discovery and verification catalog |
| Skill | Versioned declarative workflow capability |
| Traceability | Requirement → plan/change → evidence → review relationship |
| Provider independence | No mandatory external AI inference or host SDK in the core |
| Derived index | Rebuildable query optimization; not authoritative state |

Initial docs to implement alongside code: root README/installation, architecture/ADRs, CLI reference, skill catalog authoring, profile authoring, adapter conformance, security/policy authoring, data and recovery guide, contribution/testing, release notes, user workflow examples, known limitations and support matrix.

## Final specification status

This master specification establishes the proposed authoritative implementation baseline for ASERF after owner review. It preserves the recovered architectural intent and introduces concrete proposed contracts, test gates, storage design and phasing. It is not a statement that ASERF already exists or that any particular host or organizational environment currently supports all controls. No application code, infrastructure, production system, cloud subscription or user data was modified.


### Specification artifact QA (not implementation tests)

- Numbered section sequence 0–24 and continuous unique identifiers checked: 50 functional requirements, 26 non-functional requirements, 34 skills, 52 tool contracts and 36 acceptance scenarios.
- JSON example blocks parsed successfully; illustrative Python contract compiled with Python's parser.
- Proposed SQLite projection script executed against an in-memory SQLite database: 18 tables created, foreign-key consistency check passed, synthetic cross-project snapshot reference and invalid task-mode inserts correctly rejected.
- Mermaid diagrams were reviewed textually, not rendered or validated with a Mermaid engine.
- No ASERF codebase, host adapters, actual consumer repositories, external integrations or real workflows were implemented or tested. These checks validate the document examples only, not system behavior.
