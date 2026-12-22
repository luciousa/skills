# ASERF — Complete User and Architecture Handbook

**Agent Skills 1.0.0 | Optional Python Engine 0.6.0 private alpha | December 20, 2026**

## 1. What is ASERF and why did we build it?

ASERF stands for Agentic Software Engineering Reliability Framework. It is intended to improve the reliability of development sessions with an AI coding assistant: establish the actual code baseline, understand the requested outcome, constrain changes, plan, obtain approval when needed, implement and validate with real evidence, preserve knowledge, and hand work to another developer/agent without pretending incomplete work is done.

You do not need to learn Python or adopt a new development stack to use ASERF Agent Skills. Your existing coding assistant is the executor. Your .NET/C#/EF Core/SQL Server and Vue/Nuxt code stays as is. ASERF is a workflow layer, not a replacement IDE or an LLM, project tracker, database, compiler or deployment tool.

### The problem it solves
An agent can confidently edit the wrong files, misunderstand a requirement, overrun an approved scope, alter unrelated settings, skip checks, invent verification outcomes, forget decisions across sessions, or continue a stale plan after user edits. ASERF adds a reproducible engineering procedure so that important decisions, tests, evidence and boundaries are explicit. Use it proportionately: small routine edits do not require 34 skills or repeated approvals.

## 2. What was actually built in the earlier work?

The master specification defined a local-first provider-independent mediator with 50 functional and 26 non-functional requirements, 36 planned acceptance scenarios, canonical schemas, tool contracts, security rules and adapter architecture. This was a useful **design**, not proof the product already did all those things.

The earlier deliverable was a Python CLI private alpha called ASERF Engine. The skills were stored in an internal format with tool IDs and schema contracts. Those files were not directly installable as coding-assistant skills. The mistake was prioritizing the supporting runtime over the installable plugin itself. This new package corrects that and retains the previous work intact.

| Original work | Actual purpose and result in the engine |
|---|---|
| Architecture foundation | Master architecture, decisions, policies, 34 JSON schemas and 52 tool contracts; intended design and validation fixtures. |
| Core infrastructure | Project-local metadata, CLI, validated registry, revisioned journal and transaction/lock checks. |
| Workflow and governance | Defined task modes, status transitions, requirements, plan/scope, conditional approvals and policy assessment. Local confirmation is not organizational identity. |
| Skills, context and memory | 34 declarative skill definitions, context/observation and reference-based memory, not independent agents or an AI skill installer. |
| Verification and evidence | Bounded Git/filesystem observations, snapshots, drift detection, cataloged synthetic commands and evidence receipts. Not an arbitrary source runner. |
| Continuity and delivery | Checkpoint/resume/handoff metadata, review/finding/trace and planning completion, private backups and conservative recovery. |
| Pilot and validation | Exact, closed synthetic source correction with fixed native checks, separate ephemeral Ed25519 signing keys, signed synthetic review, trace and completion; same-head metadata repair and v1-to-v2 backup envelope conversion. Not a general real-repo writer or real reviewer proof. |

Engine evidence: 460 final source tests and the same 460 installed-wheel tests passed, including 28 new tests. A 39-call installed CLI delivery pilot completed the fixed synthetic program; a 12-call recovery pilot verified backup-format conversion and restored deliberately damaged disposable metadata. These tests are not plugin behavior tests or a claim that all 36 master acceptance scenarios work in an arbitrary real project. The exact prior source archive, wheel and readiness report are included separately without modification.

## 3. Two components, deliberately separate

| Component | When you use it | What it does not do |
|---|---|---|
| Agent Skills 1.0.0 (primary) | Install once, request individual skills or orchestrator in Claude Code, Codex or Copilot | Not a hard enforcement mechanism; no Python dependency, automatic execution, real-human authentication, remote credentials or MCP server |
| Python Engine 0.6.0 (optional companion) | Only when experimenting in a fresh disposable synthetic fixture with existing approved Python dependencies | No direct host adapter yet; no general repository writer or arbitrary native-command executor; no production, personal real-repo or CCPS use established |

**Version numbers are separate.** Skills 1.0.0 describes this instruction pack; it does not promote the engine to v1.0. The plugin does not call the engine. Markdown notes are readable working artifacts, not canonical engine records or digitally signed evidence.

Conceptually:

    YOU: objective and authority
       |
    YOUR CODING ASSISTANT (Claude Code / Codex / Copilot / other)
       |
    ASERF SKILLS (procedures, checklist, what to report)
       |
    HOST NATIVE TOOLS (repo inspection, approved edits and tests)
       |
    YOUR PROJECT + OPTIONAL MARKDOWN NOTES

The optional Python engine is off to the side: a separate CLI with its own local .aserf journal and strict synthetic contract. Future adapter work could integrate it with coding assistants. There is no such integration in this release, and a host edit outside that engine would not be prevented by it.

## 4. Install the plugin, not the engine

Unzip the universal distribution to a stable folder (for example C:/ASERF/ASERF-Agent-Skills-1.0.0). Keep the hidden .claude-plugin, .agents and .github directories. The marketplace root contains plugins/aserf, which is the actual installable plugin. Start in a disposable local test repository. Review your organization's policy before any work-related use; installation is private, no publication needed.

### Claude Code

From the root of your test project:

    claude --plugin-dir "C:\ASERF\ASERF-Agent-Skills-1.0.0\plugins\aserf"

The direct directory flag loads the plugin for that session. Try the namespaced command:

    /aserf:aserf PLAN_ONLY: inspect this repository and design a scoped plan. No source edits.

A specialist uses the same prefix, e.g. /aserf:aserf-plan or /aserf:aserf-review. If desired, in an interactive Claude session use the local marketplace equivalent:

    /plugin marketplace add C:\ASERF\ASERF-Agent-Skills-1.0.0
    /plugin install aserf@aserf-local

Check /plugin and restart/reload as appropriate for your version. Linux/macOS: replace path with an absolute native path. Do not load both plugin and the same standalone skills simultaneously.

### Codex CLI (recommended tested route)

In your terminal:

    codex plugin marketplace add "C:\ASERF\ASERF-Agent-Skills-1.0.0"
    codex plugin add aserf@aserf-local
    codex plugin list --marketplace aserf-local
    codex

The exact marketplace add, add and listing commands were tested with the installed Codex CLI 0.172.0-alpha.2 in a disposable configuration (no model calls). 35 definitions were copied into its installed cache. The human pilot and actual model behavior are still to be verified. If your version does not have plugin add, use the manual skill directories below or Codex's marketplace installation UI. In a session choose the skill from /skills or type $aserf (or select the actual namespaced label in your installed picker). Natural-language instruction "Use the aserf skill" is the most portable fallback.

### GitHub Copilot CLI

    copilot plugin marketplace add "C:\ASERF\ASERF-Agent-Skills-1.0.0"
    copilot plugin install aserf@aserf-local
    copilot plugin list
    copilot

In the interactive session, run /skills list and /skills get aserf (or actual displayed name). Prompt "Use the /aserf skill in PLAN_ONLY mode..." Copilot local plugin marketplace format is provided. No Copilot executable was available to test installation here. Do not bypass managed allowlists; if skills are prohibited or local marketplace blocked, consult the organization. Repository skill location below is a documented alternative only when permitted.

### Portable fallback for these or other compatible hosts

Use the contents of plugins/aserf/skills/ (each aserf-* directory and the aserf directory must contain its own SKILL.md). Copy the **whole skill directories**, not just a catalog. Keep subdirectories. If a destination already contains the same names, stop and compare versions rather than overwriting. Use only one method per host.

| Host | Project-local skill directory | User-local skill directory (if appropriate) |
|---|---|---|
| Claude Code | .claude/skills/ | ~/.claude/skills/ |
| Codex | .agents/skills/ | ~/.agents/skills/ |
| GitHub Copilot | .github/skills/ or .agents/skills/ | ~/.copilot/skills/ or ~/.agents/skills/ |
| Other Agent Skills compatible host | Host-specific documented location | Host-specific documented location |

For a scratch project on Windows PowerShell, select the intended location (example is shared project-local Codex/Copilot; use .claude/skills for Claude):

    $source = 'C:/ASERF/ASERF-Agent-Skills-1.0.0/plugins/aserf/skills'
    $dest = Join-Path (Get-Location) '.agents/skills'
    $dirs = @(Get-ChildItem -LiteralPath $source -Directory)
    if ($dirs.Count -ne 35) { throw 'Unexpected skill count' }
    foreach ($d in $dirs) {
        if (Test-Path (Join-Path $dest $d.Name)) { throw "Existing skill: $($d.Name); stop and compare" }
    }
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    foreach ($d in $dirs) { Copy-Item -LiteralPath $d.FullName -Destination $dest -Recurse -ErrorAction Stop }

This copies only after a collision preflight; use only in a user-authorized scratch location. This Windows command example was not run here. For the nonautomatic/manual UI route, simply copy all 35 named folders in Explorer after checking collisions. Start a fresh host session after copying; Copilot supports /skills reload. For other assistants that understand Markdown but not Agent Skills discovery, explicitly give access to the appropriate single SKILL.md or attach the relevant files and ask the assistant to follow them. That is instruction portability, not an assertion of plugin compatibility for every product.

### Uninstall or update

For tested Codex CLI use codex plugin remove aserf@aserf-local and, if desired, codex plugin marketplace remove aserf-local. For Copilot use copilot plugin uninstall aserf and remove the marketplace through its host commands if desired. For Claude stop the session started by --plugin-dir, or use /plugin controls for marketplace-installed plugin. For manual copies, remove only the exact ASERF directories you originally copied after preserving any local modifications. Never remove entire .agents, .github or .claude folders. Existing project notes and application code are separate and should be retained. Before upgrading review diffs and version; do not silently replace user-edited skills.

## 5. How you use it day to day

### Modes

| Mode | Use | Permitted intent |
|---|---|---|
| DISCOVER | Repository orientation | Read-only mapping and facts |
| PLAN_ONLY (default) | Requirements, design, planning | No source modification; only write requested notes to authorized location |
| IMPLEMENT | Execute approved scoped change | Native edits/checks inside current approval and actual host permission; stop if materially changed |
| VERIFY_ONLY | Validate code/tests | Run authorized checks, not bug repair or unauthorized network/scripts |
| REVIEW_ONLY | Review code/design/security | Read and report; changes require separate implementation permission |
| HANDOFF | Capture continuation | Provide summary or write only specifically approved note path |

ASERF skill output cannot grant a new permission. PLAN_ONLY does not run builds automatically; builds can write files, restore dependencies or run scripts. The host controls real operations. A plan may be completed without source changes. An implementation is not complete just because the assistant wrote "done".

### The normal workflow
1. Start with aserf (or aserf-plan for a well-scoped change): inspect actual repo, define goal and mode.
2. Inspect relevant instructions, code and tests. Identify functional/nonfunctional requirements, scope, risk, design, test strategy and rollback.
3. Deliver the plan. If PLAN_ONLY, stop. For implementation, obtain your approval once over clear scope and plan. Ask again only for a material change or separate consequential action.
4. Implement using the host's existing edit tools. Do not stage or commit unless asked. Preserve user changes, check drift, pause on surprise.
5. Run approved existing tests if safe; retain exact command, outcomes and not-run reasons. Review actual diff, map each criterion to evidence and assess completion.
6. Save a checkpoint/handoff only if useful and authorized.

### First safe prompt to paste
    Use ASERF in PLAN_ONLY mode.
    Review this disposable .NET 10 + EF Core and Nuxt 4 project.
    Create a plan for a read-only list endpoint and corresponding
    UI data service using the current architecture. Verify actual
    source and instructions. Include requirements, scope, affected
    paths, acceptance criteria, risk, test plan and rollback.
    Do not modify files, install dependencies, or run commands
    with side effects. Stop when the plan is ready.

After reviewing the plan:

    Use aserf-implement. I approve the specific plan we just reviewed,
    limited to the specified sample endpoint, frontend client, and
    tests. Use current instructions and verify the worktree before edits.
    Do not modify the database, authentication, dependencies, deployment,
    or other projects. Preserve existing edits. Run only the approved
    existing local tests; if they need network/restore, stop and report.
    Present actual changes, results and unresolved criteria.

For a final check:

    Use aserf-review, aserf-trace and aserf-complete in REVIEW_ONLY.
    Read the actual diff and recorded results. Do not fix code.
    List prioritized findings and whether required criteria are proven.
    Mark anything not run explicitly. Recommend complete or hold.

These examples describe workflow requests, not proof that an agent actually performed the steps.

### Optional project-local documentation

If useful, tell the assistant that it may create a Markdown task ledger at docs/aserf/report-list-task/ with:
- task.md — objective, scope, requirements, baseline, constraints;
- plan.md — ordered plan, acceptance criteria and human decision if actually given;
- evidence.md — actual command/result, observed diff/source refs, review, traceability;
- handoff.md — root/branch, incomplete steps, decisions, blockers and next safe action.

No file writes by default: explicitly authorize the specific path, and confirm it is permitted by repository policy. Do not put credentials, student/customer records or private logs in notes. A new model should read these notes, verify source/current scope, and re-establish missing authorization. This does not use the Python engine's .aserf journal.

## 6. Complete skill catalog

The main orchestrator aserf selects the smallest relevant subset. There are 34 specialist skills from the original SK-01..SK-34 catalog, with original IDs and dependency design preserved in inert reference metadata. Each standalone SKILL.md is self-contained; a prerequisite means obtain that context, not automatically invoke every prior skill. In Claude use /aserf:SKILL-NAME; in Codex select the installed skill or refer to it by name; in Copilot use /SKILL-NAME in a prompt with the actual installed name if namespaced. The prompts below work as natural language across hosts.

| Skill | What it does |
|---|---|
| aserf | Main orchestrator: task intake, scoped plan, approval, implementation, checks, review and completion |

| aserf-init (SK-01) | Initialize project baseline and working agreement |

| aserf-discover (SK-02) | Discover the actual repository architecture and implementation |

| aserf-instructions (SK-03) | Resolve applicable repository instructions and conflicts |

| aserf-context (SK-04) | Assemble minimal task-relevant context |

| aserf-requirements (SK-05) | Define functional, non-functional and constraint requirements |

| aserf-risk (SK-06) | Assess risk before engineering action |

| aserf-scope (SK-07) | Set explicit task boundaries and allowed operations |

| aserf-architecture (SK-08) | Analyze the current architecture from actual source |

| aserf-design (SK-09) | Design alternatives and recommend an implementable solution |

| aserf-plan (SK-10) | Create an evidence-based implementation plan and test strategy |

| aserf-decisions (SK-11) | Record engineering decisions and tradeoffs as ADRs |

| aserf-acceptance (SK-12) | Turn requirements into measurable acceptance criteria |

| aserf-approval (SK-13) | Request a clear human decision on specific plan and scope |

| aserf-implement (SK-14) | Implement an explicitly approved task using native tools |

| aserf-impact (SK-15) | Analyze blast radius and compatibility of a proposed or actual change |

| aserf-drift (SK-16) | Detect unexpected changes while preserving user work |

| aserf-dependencies (SK-17) | Assess dependency and upgrade choices safely |

| aserf-database (SK-18) | Review schemas, SQL, queries and EF Core migrations |

| aserf-api (SK-19) | Review API contracts, consumers and boundary behavior |

| aserf-security (SK-20) | Review authorized repository security with evidence |

| aserf-test (SK-21) | Design focused test coverage and verification strategy |

| aserf-verify (SK-22) | Run approved native checks and capture real evidence |

| aserf-triage (SK-23) | Diagnose build, test and runtime failures |

| aserf-evidence (SK-24) | Validate evidence freshness and relevance |

| aserf-trace (SK-25) | Map requirements through changes, tests, evidence and review |

| aserf-review (SK-26) | Review a proposed or actual diff with prioritized actionable findings |

| aserf-docs (SK-27) | Align documentation with verified implementation |

| aserf-memory (SK-28) | Maintain concise reusable project knowledge with sources |

| aserf-checkpoint (SK-29) | Capture task continuation state before interruption |

| aserf-resume (SK-30) | Resume a checkpoint after verifying current repository state |

| aserf-handoff (SK-31) | Prepare concise cross-agent or developer handoff |

| aserf-release (SK-32) | Assess release readiness without deploying |

| aserf-complete (SK-33) | Assess task completion without false claims |

| aserf-retro (SK-34) | Improve engineering workflow based on observed results |


### Detailed skill reference


#### aserf-init — Initialize project baseline and working agreement

- Original skill: SK-01 / project-init.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF.
- Context to establish: root and user intent.
- Output: Project snapshot, instruction list, tool availability, proposed boundaries and next task.
- Example: Use aserf-init. Onboard a disposable Nuxt 4 and ASP.NET Core solution in read-only mode.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-init/SKILL.md. Do not claim original engine tools are available.

#### aserf-discover — Discover the actual repository architecture and implementation

- Original skill: SK-02 / project-discovery.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF.
- Context to establish: task.
- Output: Repository map, source references, stack and discovered checks, gaps.
- Example: Use aserf-discover. Map the authentication and filtering logic of a synthetic .NET/Nuxt sample.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-discover/SKILL.md. Do not claim original engine tools are available.

#### aserf-instructions — Resolve applicable repository instructions and conflicts

- Original skill: SK-03 / instruction-resolution.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF.
- Context to establish: task.
- Output: Instruction map, effective constraints, conflicts and unknowns.
- Example: Use aserf-instructions. Identify AGENTS.md and CLAUDE.md rules affecting a reporting module.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-instructions/SKILL.md. Do not claim original engine tools are available.

#### aserf-context — Assemble minimal task-relevant context

- Original skill: SK-04 / context-assembly.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF.
- Context to establish: task.
- Output: Context packet with source refs, assumptions, exclusions and next action.
- Example: Use aserf-context. Gather only files and test evidence needed for a report export.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-context/SKILL.md. Do not claim original engine tools are available.

#### aserf-requirements — Define functional, non-functional and constraint requirements

- Original skill: SK-05 / requirements-analysis.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY.
- Context to establish: task.
- Output: FR/NFR/constraint register with priority, acceptance criteria and sources.
- Example: Use aserf-requirements. Define requirements for a paginated read-only API with role and data-scope restrictions.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-requirements/SKILL.md. Do not claim original engine tools are available.

#### aserf-risk — Assess risk before engineering action

- Original skill: SK-06 / risk-classification.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF.
- Context to establish: task.
- Output: Operation-specific risk register, mitigations, ownership, go/hold/deny.
- Example: Use aserf-risk. Assess a new EF Core query filter without changing a production database.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-risk/SKILL.md. Do not claim original engine tools are available.

#### aserf-scope — Set explicit task boundaries and allowed operations

- Original skill: SK-07 / scope-definition.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY.
- Context to establish: task.
- Output: Included/excluded paths, operation scope, baseline, rollback and approval needs.
- Example: Use aserf-scope. Limit work to an API endpoint and unit tests; exclude auth, migration and deployment.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-scope/SKILL.md. Do not claim original engine tools are available.

#### aserf-architecture — Analyze the current architecture from actual source

- Original skill: SK-08 / architecture-analysis.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY.
- Context to establish: scope.
- Output: Architecture map, structural findings, risk, options and priorities.
- Example: Use aserf-architecture. Review ASP.NET Core 10 and Nuxt 4 service boundaries and testability.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-architecture/SKILL.md. Do not claim original engine tools are available.

#### aserf-design — Design alternatives and recommend an implementable solution

- Original skill: SK-09 / solution-design.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY.
- Context to establish: requirement.
- Output: Recommended design, alternatives, ADR candidates, affected surfaces and open questions.
- Example: Use aserf-design. Design server-side filtering with pagination and a typed Nuxt contract.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-design/SKILL.md. Do not claim original engine tools are available.

#### aserf-plan — Create an evidence-based implementation plan and test strategy

- Original skill: SK-10 / implementation-planning.
- Relevant modes: PLAN_ONLY, IMPLEMENT.
- Context to establish: scope, requirement.
- Output: Actionable plan with step IDs, paths, dependency order, acceptance criteria and rollback.
- Example: Use aserf-plan. PLAN_ONLY: plan a reporting API and Nuxt consumer, with xUnit and component tests.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-plan/SKILL.md. Do not claim original engine tools are available.

#### aserf-decisions — Record engineering decisions and tradeoffs as ADRs

- Original skill: SK-11 / decision-recording.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY.
- Context to establish: task.
- Output: ADR draft with options, recommendation, rationale and evidence.
- Example: Use aserf-decisions. Record whether test administrations need an independent stable lookup dimension.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-decisions/SKILL.md. Do not claim original engine tools are available.

#### aserf-acceptance — Turn requirements into measurable acceptance criteria

- Original skill: SK-12 / acceptance-design.
- Relevant modes: PLAN_ONLY, IMPLEMENT, REVIEW_ONLY.
- Context to establish: requirement.
- Output: Acceptance matrix, expected outcomes, evidence method and coverage gaps.
- Example: Use aserf-acceptance. Define scenarios for unauthorized access, invalid page and empty results.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-acceptance/SKILL.md. Do not claim original engine tools are available.

#### aserf-approval — Request a clear human decision on specific plan and scope

- Original skill: SK-13 / approval-gate.
- Relevant modes: IMPLEMENT.
- Context to establish: scope, plan.
- Output: Approval-ready summary and actual user response if available (not a crypto receipt).
- Example: Use aserf-approval. Request approval for local API edits and tests, excluding production/config.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-approval/SKILL.md. Do not claim original engine tools are available.

#### aserf-implement — Implement an explicitly approved task using native tools

- Original skill: SK-14 / implementation-execution.
- Relevant modes: IMPLEMENT.
- Context to establish: scope, plan, approval.
- Output: Changed files, rationale, requirement links, native test outcomes and exceptions.
- Example: Use aserf-implement. Implement the previously approved endpoint and tests; no unrelated UI or migrations.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-implement/SKILL.md. Do not claim original engine tools are available.

#### aserf-impact — Analyze blast radius and compatibility of a proposed or actual change

- Original skill: SK-15 / change-impact-analysis.
- Relevant modes: IMPLEMENT, REVIEW_ONLY, VERIFY_ONLY.
- Context to establish: scope, changeset.
- Output: Impact matrix of component, source, effect, risk and needed checks.
- Example: Use aserf-impact. Identify callers affected by changing a DTO field from optional to required.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-impact/SKILL.md. Do not claim original engine tools are available.

#### aserf-drift — Detect unexpected changes while preserving user work

- Original skill: SK-16 / scope-drift-detection.
- Relevant modes: IMPLEMENT, VERIFY_ONLY.
- Context to establish: scope, snapshot.
- Output: Drift report by path, baseline/current status, classification and blockers.
- Example: Use aserf-drift. Check whether approved API work unexpectedly modified frontend configuration.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-drift/SKILL.md. Do not claim original engine tools are available.

#### aserf-dependencies — Assess dependency and upgrade choices safely

- Original skill: SK-17 / dependency-governance.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY.
- Context to establish: scope.
- Output: Dependency review, exact proposed changes, compatibility and verification plan.
- Example: Use aserf-dependencies. Evaluate an EF Core or AG Grid upgrade without changing package files.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-dependencies/SKILL.md. Do not claim original engine tools are available.

#### aserf-database — Review schemas, SQL, queries and EF Core migrations

- Original skill: SK-18 / database-change-review.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY.
- Context to establish: scope.
- Output: Prioritized findings, design, migration/rollback plan and test criteria.
- Example: Use aserf-database. Review a synthetic administration lookup, FK and index design.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-database/SKILL.md. Do not claim original engine tools are available.

#### aserf-api — Review API contracts, consumers and boundary behavior

- Original skill: SK-19 / api-contract-review.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY.
- Context to establish: scope.
- Output: Endpoint matrix, findings, compatibility risks and test plan.
- Example: Use aserf-api. Review a report search endpoint and its Nuxt TypeScript client.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-api/SKILL.md. Do not claim original engine tools are available.

#### aserf-security — Review authorized repository security with evidence

- Original skill: SK-20 / security-review.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY.
- Context to establish: scope.
- Output: Threat boundaries, prioritized findings, remediation and safe verification.
- Example: Use aserf-security. Review access checks on a synthetic API export without using real records.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-security/SKILL.md. Do not claim original engine tools are available.

#### aserf-test — Design focused test coverage and verification strategy

- Original skill: SK-21 / test-design.
- Relevant modes: PLAN_ONLY, IMPLEMENT, REVIEW_ONLY.
- Context to establish: requirement.
- Output: Test matrix, fixtures, test locations, discovered commands and gaps.
- Example: Use aserf-test. Design xUnit and Vitest cases for report filtering.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-test/SKILL.md. Do not claim original engine tools are available.

#### aserf-verify — Run approved native checks and capture real evidence

- Original skill: SK-22 / verification-execution.
- Relevant modes: IMPLEMENT, VERIFY_ONLY.
- Context to establish: plan, scope.
- Output: Per-check observed outcome, command, exit, environment, evidence-to-criteria links.
- Example: Use aserf-verify. Run existing authorized API unit tests without installing dependencies.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-verify/SKILL.md. Do not claim original engine tools are available.

#### aserf-triage — Diagnose build, test and runtime failures

- Original skill: SK-23 / failure-triage.
- Relevant modes: IMPLEMENT, VERIFY_ONLY.
- Context to establish: verification-run.
- Output: Reproduction, evidence, likely root cause, confidence, fix and verification.
- Example: Use aserf-triage. Diagnose a failing xUnit null-filter test without code changes.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-triage/SKILL.md. Do not claim original engine tools are available.

#### aserf-evidence — Validate evidence freshness and relevance

- Original skill: SK-24 / evidence-validation.
- Relevant modes: IMPLEMENT, REVIEW_ONLY, VERIFY_ONLY.
- Context to establish: evidence, snapshot.
- Output: Evidence register with provenance, status, freshness, criterion and gaps.
- Example: Use aserf-evidence. Check whether yesterday's tests still apply to today's API changes.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-evidence/SKILL.md. Do not claim original engine tools are available.

#### aserf-trace — Map requirements through changes, tests, evidence and review

- Original skill: SK-25 / traceability-audit.
- Relevant modes: IMPLEMENT, REVIEW_ONLY, VERIFY_ONLY.
- Context to establish: requirement, evidence.
- Output: Requirement-to-criterion-to-change-to-test-to-review matrix with gaps.
- Example: Use aserf-trace. Trace three export requirements through controller changes and executed tests.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-trace/SKILL.md. Do not claim original engine tools are available.

#### aserf-review — Review a proposed or actual diff with prioritized actionable findings

- Original skill: SK-26 / code-review.
- Relevant modes: IMPLEMENT, REVIEW_ONLY.
- Context to establish: changeset, evidence.
- Output: Findings sorted by severity, source references, proposed repairs and review recommendation.
- Example: Use aserf-review. Review an EF Core query diff for incorrect filtering and performance.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-review/SKILL.md. Do not claim original engine tools are available.

#### aserf-docs — Align documentation with verified implementation

- Original skill: SK-27 / documentation-sync.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY.
- Context to establish: requirement.
- Output: Docs drift list, authorized updates or proposal, refs and unknowns.
- Example: Use aserf-docs. Refresh a Nuxt/.NET local setup runbook after approved changes.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-docs/SKILL.md. Do not claim original engine tools are available.

#### aserf-memory — Maintain concise reusable project knowledge with sources

- Original skill: SK-28 / memory-curation.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF.
- Context to establish: task.
- Output: Memory notes with source, freshness trigger, scope and disposition.
- Example: Use aserf-memory. Record verified API conventions and test commands for another agent.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-memory/SKILL.md. Do not claim original engine tools are available.

#### aserf-checkpoint — Capture task continuation state before interruption

- Original skill: SK-29 / checkpoint-create.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF.
- Context to establish: task, snapshot.
- Output: Checkpoint note with exact next safe action and refs.
- Example: Use aserf-checkpoint. Checkpoint after service tests before working on the frontend.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-checkpoint/SKILL.md. Do not claim original engine tools are available.

#### aserf-resume — Resume a checkpoint after verifying current repository state

- Original skill: SK-30 / context-recovery.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF.
- Context to establish: checkpoint.
- Output: Recovery report, stale-check list, next action or hold.
- Example: Use aserf-resume. Resume in a new model and confirm recorded code and test evidence remain current.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-resume/SKILL.md. Do not claim original engine tools are available.

#### aserf-handoff — Prepare concise cross-agent or developer handoff

- Original skill: SK-31 / handoff-generate.
- Relevant modes: IMPLEMENT, HANDOFF, REVIEW_ONLY.
- Context to establish: task.
- Output: Portable handoff note with refs and explicit resume instruction.
- Example: Use aserf-handoff. Handoff from Claude Code to Copilot with pending API tests.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-handoff/SKILL.md. Do not claim original engine tools are available.

#### aserf-release — Assess release readiness without deploying

- Original skill: SK-32 / release-readiness.
- Relevant modes: IMPLEMENT, REVIEW_ONLY, HANDOFF.
- Context to establish: evidence, review.
- Output: Gate-by-gate release assessment, blockers and not-run limitations.
- Example: Use aserf-release. Assess a local sample release while marking Windows packaging untested.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-release/SKILL.md. Do not claim original engine tools are available.

#### aserf-complete — Assess task completion without false claims

- Original skill: SK-33 / completion-gate.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF.
- Context to establish: requirement, evidence.
- Output: Final status, deliverables, changed paths, criterion results, not-run checks and limitations.
- Example: Use aserf-complete. Assess endpoint completeness and block if required tests were not run.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-complete/SKILL.md. Do not claim original engine tools are available.

#### aserf-retro — Improve engineering workflow based on observed results

- Original skill: SK-34 / retrospective-improvement.
- Relevant modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF.
- Context to establish: task.
- Output: Retrospective and prioritized improvement actions with validation.
- Example: Use aserf-retro. Analyze why a task needed rework and propose one verification improvement.
- Follow the procedure and constraints in plugins/aserf/skills/aserf-retro/SKILL.md. Do not claim original engine tools are available.


## 7. Practical examples with multiple agents

### Architecture or modernization audit (no changes)
"Use aserf-discover, aserf-architecture, aserf-dependencies and aserf-risk in PLAN_ONLY. Review the actual sample solution's .NET and Nuxt versions, data-access layering, test coverage and upgrade risks. Provide evidence-linked priorities, effort assumptions, and a rollback plan. No application edits and no external network."

### Bug diagnosis
"Use aserf-triage in REVIEW_ONLY. Investigate the exception from this sanitized test output. Reproduce mentally or with separately authorized read-only checks; give ranked hypotheses and a minimal fix/test plan. Do not edit the code."

### Transfer from Claude to Copilot
"Use aserf-checkpoint and aserf-handoff. Write an explicitly authorized docs/aserf/report-list-task/handoff.md note with actual branch/HEAD, scope, approved changes, tests and blockers. Do not copy sensitive transcripts or credentials."

Then in Copilot: "Use aserf-resume. Read the handoff; independently verify current source, changed paths and test evidence. Report stale information or missing approvals, then propose the next safe action. No source edits yet."

### Existing enterprise constraints
Use only an organization's sanctioned hosts and repositories, and never transfer CCPS/student/employee/customer data outside authorized environments. For a work network that permits Copilot but not Claude/Codex, use the Copilot skills only if organizational custom skill/plugin policy permits. This pack does not route requests to other providers, authenticate third parties or provide a compliance guarantee.

## 8. Optional Python engine — what it really does, and how to try it

**You can ignore this section while learning the plugin.** The prior Python CLI is a local tool intended to mediate software-engineering operations and keep project-specific, validated metadata: task/mode, revisions, scope, approval, evidence, snapshots, checkpoint, review, trace and completion. It can reject invalid state and some unapproved effects within its own admitted narrow operations. It cannot enforce activity by another coding assistant outside the CLI. The portable skills use plain instructions, not this journal.

The engine wheel contains executable Python code and packaged normative resources; it is not a ChatGPT, Claude, Codex or Copilot plugin. The source ZIP contains source/tests/docs and synthetic pilot scripts. The release report documents actual results. The engine's supported implementation mutation path is exactly a closed disposable Python fixture, not arbitrary .NET/Nuxt applications. It observes separate signed synthetic keys, not real independent human identities. Same-head active metadata repair is not backup rollback, and backup-format conversion is not canonical schema migration.

### Safe optional lab, Linux/Python 3.12 (no real repos)

The previous release tested CPython 3.12.16 on Linux. Existing approved dependencies: jsonschema 4.26.0 and referencing 0.37.0; cryptography 50.0.0 is needed for the signed fixture. The following commands are the prior offline lab path, not a production configuration. Use an isolated environment; system-site-packages was used in the prior offline rehearsal specifically because dependencies were already present. If they are unavailable, stop; no automatic dependency downloads. Do not run unsigned arbitrary scripts or copy personal data into the fixture.

    python -m venv --system-site-packages /path/to/new/aserf-pilot-venv
    /path/to/new/aserf-pilot-venv/bin/python -m pip install --no-index --no-deps /path/to/aserf-0.6.0-py3-none-any.whl
    /path/to/new/aserf-pilot-venv/bin/aserf --version
    /path/to/new/aserf-pilot-venv/bin/aserf doctor --json

Unzip the companion source archive in another clean directory and from its aserf/ source root use the existing signed synthetic delivery driver:

    /path/to/new/aserf-pilot-venv/bin/python scripts/phase6_delivery_pilot.py --cli /path/to/new/aserf-pilot-venv/bin/aserf --output /path/to/brand-new/disposable-output

The driver creates its own fixed toy repository, uses ephemeral keys, simulates exact interactive confirmations for that test only, corrects one known file, verifies fixed native checks and archives the original. Its success is not approval for another project. Do not supply a real application path. Consult the source archive's docs/architecture/PHASE-6-USAGE.md for exact scope and recovery lab. For the companion's actual metadata workflow, consult docs/architecture/PHASE-2-USAGE.md and PHASE-5B-USAGE.md; type exact confirmed proposals yourself. Never spoof approval or use the fixture pilot as authorization.

Uninstall in that venv with its Python -m pip uninstall aserf. Preserve fixture evidence if useful. The prior test verified successful uninstall and unchanged 211 files in the two disposable project trees.

### Recommended future integration
Use the current plugin first and observe practical value: better requirements, fewer scope mistakes, real test results, and reliable handoff. Then evaluate an adapter that invokes the engine only through its supported contracts and native permission boundaries; it must not claim broad enforcement without tests. Real-world engine scope, reviewer authority, OS support and compatible native checks must be designed/validated before real repository mutation. No extra numbered phases, no assumption that a plugin install resolves those gaps.

## 9. Validation, decisions and limitations

This pack was constructed from the actual 34 original skills, using valid YAML frontmatter with matching lowercase folder names, self-contained operational instructions, an orchestrator, a shared catalog and platform-specific manifest/marketplace metadata. The original master and each skill's three reference files were copied into design-reference/ with the old instruction renamed ORIGINAL-INSTRUCTIONS.md. They are not auto-discovered by skill hosts.

Actual Codex CLI 0.172.0-alpha.2 local install smoke: local marketplace registration, availability list, plugin add, installed list succeeded. All 35 skill definitions were present and all 69 skill-directory files byte-identical to source. Test was in an isolated HOME and CODEX_HOME; no AI model calls, no real repository, no credentials used, no external publication. See validation/ evidence. This was an install/package test, not an AI behavior evaluation.

Claude Code and GitHub Copilot were not installed in the test environment. Layout and commands follow official documentation, but actual installation/invocation and model compliance in those clients remain untested. No Windows/macOS host execution was run. Use the first safe prompt on a disposable local repo; confirm host shows the requested skill and report failures/not-run checks. Do not rely on instruction-only guidance for security enforcement. Explicit permission, host isolation, identity and org policy remain separate. No public license/marketplace publication authorized.

The new pack's 1.0.0 label is separate from the older Python alpha. All old artifacts are unchanged. The mapping deliberately adapts original abstract skill contracts to usable host-native procedures without claiming the internal Python tools have been exposed to the model. No automated hook or MCP server was added. Packaging and practical usage are the deliverable, not further invented implementation subdivisions.

## 10. Official installation references (checked December 20, 2026)

- Claude Code plugin creation, local load and namespacing: https://code.claude.com/docs/en/plugins/create
- Claude Code manifest reference: https://code.claude.com/docs/en/plugins/manifest-reference
- OpenAI plugin packaging and marketplace layout: https://developers.openai.com/plugins/build/plugins
- Codex skills invocation and evaluation: https://developers.openai.com/blog/eval-skills
- OpenAI CLI skill manual install locations: https://developers.openai.com/api/reference/cli
- GitHub Copilot CLI plugin reference: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference
- GitHub Copilot marketplace install: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-finding-installing
- GitHub Copilot CLI skill directories and invocation: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills

Host versions, settings and permissions vary: consult current host help if the documented command differs. The tested Codex CLI syntax is captured in raw validation output. If the host is not allowed by organizational policy, do not try to bypass it.


Codex cleanup verification: plugin removal and local marketplace deregistration also succeeded in the isolated test configuration. The initial structural assertion was overly case-sensitive about the orchestrator's example heading; fixed the validator, repeated local install, and passed the complete static validation. No ignored failure.
