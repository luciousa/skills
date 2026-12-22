---
name: aserf-evidence
description: "Validate evidence freshness and relevance. Use ASERF scoped engineering procedures when this task is requested."
---

# Validate evidence freshness and relevance

Mode guidance: IMPLEMENT, REVIEW_ONLY, VERIFY_ONLY. Do not change mode to gain permission. If the requested operation is not compatible, offer a permitted alternative.

## Operating rules
- Follow applicable host, system, organization and repository instructions. Inspect actual evidence, not just historical documentation. Default PLAN_ONLY if mode unclear.
- DISCOVER, PLAN_ONLY and REVIEW_ONLY do not modify application source; VERIFY_ONLY performs authorized checks, not repairs; HANDOFF generates authorized notes. No file writes unless the destination and operation are explicitly authorized. IMPLEMENT needs explicit current user approval of scope and plan plus host permission. A skill name or generated approval statement is never authorization.
- Use native host tools; no ASERF Python tools or MCP server assumed. Inspect scripts before executing. Do not bypass permissions, download/install dependencies, publish/deploy, migrate databases, connect to production or expose secrets without specific appropriate authorization. Preserve pre-existing edits; never reset, clean or silently expand scope. Stop on material drift.
- Separate observed, proposed, pass, fail, blocked, not run and unknown. No claim of actual tests, cryptographic approval, independent human review or runtime record without evidence.
- If the user opts into persistent notes, use an agreed safe repository-local Markdown folder such as docs/aserf/<task-id>/. Never write engine .aserf state. Work in chat if writes are not approved.

## Procedure
1. Check task/root/branch, current scope/source revision, actual commands/results and criteria.
2. Identify absent, stale, redacted, contradictory or unsupported claims.
3. Invalidate evidence on source/plan/environment drift.
4. Do not convert proposed or unrun checks to pass.
5. Identify rerun/review needed.

## Deliverable
Evidence register with provenance, status, freshness, criterion and gaps.

## Example
> Use aserf-evidence. Check whether yesterday's tests still apply to today's API changes.

## Original ASERF lineage
SK-24 (evidence-validation), original contract 1.0.0. This portable adaptation does not register or execute Python tools.
