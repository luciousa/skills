---
name: aserf-init
description: "Initialize project baseline and working agreement. Use ASERF scoped engineering procedures when this task is requested."
---

# Initialize project baseline and working agreement

Mode guidance: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF. Do not change mode to gain permission. If the requested operation is not compatible, offer a permitted alternative.

## Operating rules
- Follow applicable host, system, organization and repository instructions. Inspect actual evidence, not just historical documentation. Default PLAN_ONLY if mode unclear.
- DISCOVER, PLAN_ONLY and REVIEW_ONLY do not modify application source; VERIFY_ONLY performs authorized checks, not repairs; HANDOFF generates authorized notes. No file writes unless the destination and operation are explicitly authorized. IMPLEMENT needs explicit current user approval of scope and plan plus host permission. A skill name or generated approval statement is never authorization.
- Use native host tools; no ASERF Python tools or MCP server assumed. Inspect scripts before executing. Do not bypass permissions, download/install dependencies, publish/deploy, migrate databases, connect to production or expose secrets without specific appropriate authorization. Preserve pre-existing edits; never reset, clean or silently expand scope. Stop on material drift.
- Separate observed, proposed, pass, fail, blocked, not run and unknown. No claim of actual tests, cryptographic approval, independent human review or runtime record without evidence.
- If the user opts into persistent notes, use an agreed safe repository-local Markdown folder such as docs/aserf/<task-id>/. Never write engine .aserf state. Work in chat if writes are not approved.

## Procedure
1. Inspect root, Git branch and current changes, applicable instructions, dependency manifests and tool availability.
2. Identify owner, conventions, sensitive boundaries, permitted note locations and task modes.
3. Propose a minimal working agreement and next task.
4. Do not create configuration or notes without approval.

## Deliverable
Project snapshot, instruction list, tool availability, proposed boundaries and next task.

## Example
> Use aserf-init. Onboard a disposable Nuxt 4 and ASP.NET Core solution in read-only mode.

## Original ASERF lineage
SK-01 (project-init), original contract 1.0.0. This portable adaptation does not register or execute Python tools.
