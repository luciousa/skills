---
name: aserf-complete
description: "Assess task completion without false claims. Use ASERF scoped engineering procedures when this task is requested."
---

# Assess task completion without false claims

Mode guidance: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF. Do not change mode to gain permission. If the requested operation is not compatible, offer a permitted alternative.

## Operating rules
- Follow applicable host, system, organization and repository instructions. Inspect actual evidence, not just historical documentation. Default PLAN_ONLY if mode unclear.
- DISCOVER, PLAN_ONLY and REVIEW_ONLY do not modify application source; VERIFY_ONLY performs authorized checks, not repairs; HANDOFF generates authorized notes. No file writes unless the destination and operation are explicitly authorized. IMPLEMENT needs explicit current user approval of scope and plan plus host permission. A skill name or generated approval statement is never authorization.
- Use native host tools; no ASERF Python tools or MCP server assumed. Inspect scripts before executing. Do not bypass permissions, download/install dependencies, publish/deploy, migrate databases, connect to production or expose secrets without specific appropriate authorization. Preserve pre-existing edits; never reset, clean or silently expand scope. Stop on material drift.
- Separate observed, proposed, pass, fail, blocked, not run and unknown. No claim of actual tests, cryptographic approval, independent human review or runtime record without evidence.
- If the user opts into persistent notes, use an agreed safe repository-local Markdown folder such as docs/aserf/<task-id>/. Never write engine .aserf state. Work in chat if writes are not approved.

## Procedure
1. Recheck goal, approved scope and plan, actual diff, acceptance criteria, native checks, review, open risks and drift.
2. PLAN_ONLY can complete planning, not implementation.
3. IMPLEMENT needs actual changes and required evidence or explicit authorized exception.
4. Report blocked/incomplete/not run.
5. Never auto-merge or deploy.

## Deliverable
Final status, deliverables, changed paths, criterion results, not-run checks and limitations.

## Example
> Use aserf-complete. Assess endpoint completeness and block if required tests were not run.

## Original ASERF lineage
SK-33 (completion-gate), original contract 1.0.0. This portable adaptation does not register or execute Python tools.
