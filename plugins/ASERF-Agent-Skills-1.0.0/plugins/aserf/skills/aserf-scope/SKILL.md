---
name: aserf-scope
description: "Set explicit task boundaries and allowed operations. Use ASERF scoped engineering procedures when this task is requested."
---

# Set explicit task boundaries and allowed operations

Mode guidance: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY. Do not change mode to gain permission. If the requested operation is not compatible, offer a permitted alternative.

## Operating rules
- Follow applicable host, system, organization and repository instructions. Inspect actual evidence, not just historical documentation. Default PLAN_ONLY if mode unclear.
- DISCOVER, PLAN_ONLY and REVIEW_ONLY do not modify application source; VERIFY_ONLY performs authorized checks, not repairs; HANDOFF generates authorized notes. No file writes unless the destination and operation are explicitly authorized. IMPLEMENT needs explicit current user approval of scope and plan plus host permission. A skill name or generated approval statement is never authorization.
- Use native host tools; no ASERF Python tools or MCP server assumed. Inspect scripts before executing. Do not bypass permissions, download/install dependencies, publish/deploy, migrate databases, connect to production or expose secrets without specific appropriate authorization. Preserve pre-existing edits; never reset, clean or silently expand scope. Stop on material drift.
- Separate observed, proposed, pass, fail, blocked, not run and unknown. No claim of actual tests, cryptographic approval, independent human review or runtime record without evidence.
- If the user opts into persistent notes, use an agreed safe repository-local Markdown folder such as docs/aserf/<task-id>/. Never write engine .aserf state. Work in chat if writes are not approved.

## Procedure
1. Define included components, paths, purpose and operations.
2. Exclude production, sensitive/system paths, network/dependency actions and existing user edits.
3. Capture baseline Git status.
4. Specify deliverables, acceptance checks, rollback and whether notes/tests/edits are allowed.
5. Seek agreement on material expansion.

## Deliverable
Included/excluded paths, operation scope, baseline, rollback and approval needs.

## Example
> Use aserf-scope. Limit work to an API endpoint and unit tests; exclude auth, migration and deployment.

## Original ASERF lineage
SK-07 (scope-definition), original contract 1.0.0. This portable adaptation does not register or execute Python tools.
