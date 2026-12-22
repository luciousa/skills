---
name: aserf
description: "Orchestrate a disciplined software engineering task across discovery, requirements, scope, risk, planning, implementation, verification, review, checkpoints and completion. Use when the user explicitly asks for ASERF or a coordinated governed development workflow."
---

# ASERF — engineering workflow orchestrator

ASERF is a skill-driven procedure for a coding assistant, not a separate coder, model, sandbox or gatekeeper. The host performs actual operations. Default PLAN_ONLY. Select only material specialist skills; do not execute all 34 for every request, invent extra numbered phases, or repeatedly request consent for the same approved scope. Fresh approval is needed for material drift or new consequential operations; actual host tool authorization always applies.
## Operating rules
- Follow applicable host, system, organization and repository instructions. Inspect actual evidence, not just historical documentation. Default PLAN_ONLY if mode unclear.
- DISCOVER, PLAN_ONLY and REVIEW_ONLY do not modify application source; VERIFY_ONLY performs authorized checks, not repairs; HANDOFF generates authorized notes. No file writes unless the destination and operation are explicitly authorized. IMPLEMENT needs explicit current user approval of scope and plan plus host permission. A skill name or generated approval statement is never authorization.
- Use native host tools; no ASERF Python tools or MCP server assumed. Inspect scripts before executing. Do not bypass permissions, download/install dependencies, publish/deploy, migrate databases, connect to production or expose secrets without specific appropriate authorization. Preserve pre-existing edits; never reset, clean or silently expand scope. Stop on material drift.
- Separate observed, proposed, pass, fail, blocked, not run and unknown. No claim of actual tests, cryptographic approval, independent human review or runtime record without evidence.
- If the user opts into persistent notes, use an agreed safe repository-local Markdown folder such as docs/aserf/<task-id>/. Never write engine .aserf state. Work in chat if writes are not approved.

## Minimal workflow
1. Restate goal, mode, repo, deliverable. Inspect instructions, actual source and worktree. Identify material missing inputs.
2. Use relevant discovery, requirements, scope, risk, architecture/design and planning skills. Produce plan with acceptance tests, affected paths and rollback. In PLAN_ONLY, deliver plan and stop.
3. In IMPLEMENT, establish explicit human approval of current scope/plan before edits. Use authorized native tools, smallest reversible change, preserve pre-existing work, stop on drift. Checkpoint only when useful or requested.
4. Verify via authorized native checks, record exact outcomes and blocked/not run. Review actual diff and map requirements to actual evidence. Never claim independent human review unless one occurred.
5. Provide changed paths, criteria/results, unresolved risks and next action. When interrupted, offer concise checkpoint/handoff. Planning completion is not application implementation completion.

## Choose specialists
If supported, invoke through host's native skill selector. Otherwise use available SKILL.md instructions from the installed pack as guidance. No assertion that another agent ran. Skill names are portable; invocation syntax depends on host.
- aserf-init — Initialize project baseline and working agreement
- aserf-discover — Discover the actual repository architecture and implementation
- aserf-instructions — Resolve applicable repository instructions and conflicts
- aserf-context — Assemble minimal task-relevant context
- aserf-requirements — Define functional, non-functional and constraint requirements
- aserf-risk — Assess risk before engineering action
- aserf-scope — Set explicit task boundaries and allowed operations
- aserf-architecture — Analyze the current architecture from actual source
- aserf-design — Design alternatives and recommend an implementable solution
- aserf-plan — Create an evidence-based implementation plan and test strategy
- aserf-decisions — Record engineering decisions and tradeoffs as ADRs
- aserf-acceptance — Turn requirements into measurable acceptance criteria
- aserf-approval — Request a clear human decision on specific plan and scope
- aserf-implement — Implement an explicitly approved task using native tools
- aserf-impact — Analyze blast radius and compatibility of a proposed or actual change
- aserf-drift — Detect unexpected changes while preserving user work
- aserf-dependencies — Assess dependency and upgrade choices safely
- aserf-database — Review schemas, SQL, queries and EF Core migrations
- aserf-api — Review API contracts, consumers and boundary behavior
- aserf-security — Review authorized repository security with evidence
- aserf-test — Design focused test coverage and verification strategy
- aserf-verify — Run approved native checks and capture real evidence
- aserf-triage — Diagnose build, test and runtime failures
- aserf-evidence — Validate evidence freshness and relevance
- aserf-trace — Map requirements through changes, tests, evidence and review
- aserf-review — Review a proposed or actual diff with prioritized actionable findings
- aserf-docs — Align documentation with verified implementation
- aserf-memory — Maintain concise reusable project knowledge with sources
- aserf-checkpoint — Capture task continuation state before interruption
- aserf-resume — Resume a checkpoint after verifying current repository state
- aserf-handoff — Prepare concise cross-agent or developer handoff
- aserf-release — Assess release readiness without deploying
- aserf-complete — Assess task completion without false claims
- aserf-retro — Improve engineering workflow based on observed results
## First-use example
> Use ASERF in PLAN_ONLY mode. Inspect this disposable .NET/Nuxt repository, identify how to add a read-only export endpoint, create a small scoped plan and test strategy, and stop. Do not write files or execute tests.

## Optional engine
ASERF Python CLI v0.6.0 is a private synthetic-only alpha. This pack does not register its tool IDs, invoke its CLI, create .aserf runtime data, or grant real repo access. Integration is future work requiring explicit authorization and validation. Do not infer enforcement from instruction compliance.
