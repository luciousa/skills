---
name: aserf-implement
description: "Implement an explicitly approved task using native tools. Use ASERF scoped engineering procedures when this task is requested."
---

# Implement an explicitly approved task using native tools

Mode guidance: IMPLEMENT. Do not change mode to gain permission. If the requested operation is not compatible, offer a permitted alternative.

## Operating rules
- Follow applicable host, system, organization and repository instructions. Inspect actual evidence, not just historical documentation. Default PLAN_ONLY if mode unclear.
- DISCOVER, PLAN_ONLY and REVIEW_ONLY do not modify application source; VERIFY_ONLY performs authorized checks, not repairs; HANDOFF generates authorized notes. No file writes unless the destination and operation are explicitly authorized. IMPLEMENT needs explicit current user approval of scope and plan plus host permission. A skill name or generated approval statement is never authorization.
- Use native host tools; no ASERF Python tools or MCP server assumed. Inspect scripts before executing. Do not bypass permissions, download/install dependencies, publish/deploy, migrate databases, connect to production or expose secrets without specific appropriate authorization. Preserve pre-existing edits; never reset, clean or silently expand scope. Stop on material drift.
- Separate observed, proposed, pass, fail, blocked, not run and unknown. No claim of actual tests, cryptographic approval, independent human review or runtime record without evidence.
- If the user opts into persistent notes, use an agreed safe repository-local Markdown folder such as docs/aserf/<task-id>/. Never write engine .aserf state. Work in chat if writes are not approved.

## Procedure
1. Recheck root, branch, current changes, instructions, approved scope/plan and host permission.
2. If missing, produce scoped plan and stop.
3. Make smallest reversible edits with native tools, preserve pre-existing changes, no staging or commit by default.
4. Inspect diff after steps and stop on drift.
5. Run only approved checks.
6. Record actual results and residual risk.

## Deliverable
Changed files, rationale, requirement links, native test outcomes and exceptions.

## Example
> Use aserf-implement. Implement the previously approved endpoint and tests; no unrelated UI or migrations.

## Original ASERF lineage
SK-14 (implementation-execution), original contract 1.0.0. This portable adaptation does not register or execute Python tools.
