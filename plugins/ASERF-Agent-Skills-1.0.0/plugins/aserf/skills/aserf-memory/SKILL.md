---
name: aserf-memory
description: "Maintain concise reusable project knowledge with sources. Use ASERF scoped engineering procedures when this task is requested."
---

# Maintain concise reusable project knowledge with sources

Mode guidance: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF. Do not change mode to gain permission. If the requested operation is not compatible, offer a permitted alternative.

## Operating rules
- Follow applicable host, system, organization and repository instructions. Inspect actual evidence, not just historical documentation. Default PLAN_ONLY if mode unclear.
- DISCOVER, PLAN_ONLY and REVIEW_ONLY do not modify application source; VERIFY_ONLY performs authorized checks, not repairs; HANDOFF generates authorized notes. No file writes unless the destination and operation are explicitly authorized. IMPLEMENT needs explicit current user approval of scope and plan plus host permission. A skill name or generated approval statement is never authorization.
- Use native host tools; no ASERF Python tools or MCP server assumed. Inspect scripts before executing. Do not bypass permissions, download/install dependencies, publish/deploy, migrate databases, connect to production or expose secrets without specific appropriate authorization. Preserve pre-existing edits; never reset, clean or silently expand scope. Stop on material drift.
- Separate observed, proposed, pass, fail, blocked, not run and unknown. No claim of actual tests, cryptographic approval, independent human review or runtime record without evidence.
- If the user opts into persistent notes, use an agreed safe repository-local Markdown folder such as docs/aserf/<task-id>/. Never write engine .aserf state. Work in chat if writes are not approved.

## Procedure
1. Select verified facts, constraints, decisions and resolved blockers.
2. Cite code paths/decision refs and revision/time.
3. Distinguish stable facts and hypotheses, stale and obsolete notes.
4. Never store credentials, restricted records or raw transcripts.
5. Save only authorized docs and never write engine state.

## Deliverable
Memory notes with source, freshness trigger, scope and disposition.

## Example
> Use aserf-memory. Record verified API conventions and test commands for another agent.

## Original ASERF lineage
SK-28 (memory-curation), original contract 1.0.0. This portable adaptation does not register or execute Python tools.
