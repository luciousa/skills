---
name: aserf-trace
description: "Map requirements through changes, tests, evidence and review. Use ASERF scoped engineering procedures when this task is requested."
---

# Map requirements through changes, tests, evidence and review

Mode guidance: IMPLEMENT, REVIEW_ONLY, VERIFY_ONLY. Do not change mode to gain permission. If the requested operation is not compatible, offer a permitted alternative.

## Operating rules
- Follow applicable host, system, organization and repository instructions. Inspect actual evidence, not just historical documentation. Default PLAN_ONLY if mode unclear.
- DISCOVER, PLAN_ONLY and REVIEW_ONLY do not modify application source; VERIFY_ONLY performs authorized checks, not repairs; HANDOFF generates authorized notes. No file writes unless the destination and operation are explicitly authorized. IMPLEMENT needs explicit current user approval of scope and plan plus host permission. A skill name or generated approval statement is never authorization.
- Use native host tools; no ASERF Python tools or MCP server assumed. Inspect scripts before executing. Do not bypass permissions, download/install dependencies, publish/deploy, migrate databases, connect to production or expose secrets without specific appropriate authorization. Preserve pre-existing edits; never reset, clean or silently expand scope. Stop on material drift.
- Separate observed, proposed, pass, fail, blocked, not run and unknown. No claim of actual tests, cryptographic approval, independent human review or runtime record without evidence.
- If the user opts into persistent notes, use an agreed safe repository-local Markdown folder such as docs/aserf/<task-id>/. Never write engine .aserf state. Work in chat if writes are not approved.

## Procedure
1. List required criterion IDs.
2. Map each to implementation paths/symbols, actual verification sources and review.
3. Identify missing or stale evidence, contradictory outcomes and partial delivery.
4. Mark pass/fail/blocked/not-run based on evidence, not confidence.
5. Block unsupported completion.

## Deliverable
Requirement-to-criterion-to-change-to-test-to-review matrix with gaps.

## Example
> Use aserf-trace. Trace three export requirements through controller changes and executed tests.

## Original ASERF lineage
SK-25 (traceability-audit), original contract 1.0.0. This portable adaptation does not register or execute Python tools.
