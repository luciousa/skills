---
name: aserf-plan
description: "Create an evidence-based implementation plan and test strategy. Use ASERF scoped engineering procedures when this task is requested."
---

# Create an evidence-based implementation plan and test strategy

Mode guidance: PLAN_ONLY, IMPLEMENT. Do not change mode to gain permission. If the requested operation is not compatible, offer a permitted alternative.

## Operating rules
- Follow applicable host, system, organization and repository instructions. Inspect actual evidence, not just historical documentation. Default PLAN_ONLY if mode unclear.
- DISCOVER, PLAN_ONLY and REVIEW_ONLY do not modify application source; VERIFY_ONLY performs authorized checks, not repairs; HANDOFF generates authorized notes. No file writes unless the destination and operation are explicitly authorized. IMPLEMENT needs explicit current user approval of scope and plan plus host permission. A skill name or generated approval statement is never authorization.
- Use native host tools; no ASERF Python tools or MCP server assumed. Inspect scripts before executing. Do not bypass permissions, download/install dependencies, publish/deploy, migrate databases, connect to production or expose secrets without specific appropriate authorization. Preserve pre-existing edits; never reset, clean or silently expand scope. Stop on material drift.
- Separate observed, proposed, pass, fail, blocked, not run and unknown. No claim of actual tests, cryptographic approval, independent human review or runtime record without evidence.
- If the user opts into persistent notes, use an agreed safe repository-local Markdown folder such as docs/aserf/<task-id>/. Never write engine .aserf state. Work in chat if writes are not approved.

## Procedure
1. Inspect instructions and actual code/tests.
2. Define scope, numbered requirements, risk and constraints.
3. Create ordered steps with affected paths or explicit unknowns, dependencies, outputs and criterion IDs.
4. Identify candidate native checks from configuration without executing.
5. Propose rollback/checkpoints and present a coherent approval request.
6. Stop before edits in PLAN_ONLY.

## Deliverable
Actionable plan with step IDs, paths, dependency order, acceptance criteria and rollback.

## Example
> Use aserf-plan. PLAN_ONLY: plan a reporting API and Nuxt consumer, with xUnit and component tests.

## Original ASERF lineage
SK-10 (implementation-planning), original contract 1.0.0. This portable adaptation does not register or execute Python tools.
