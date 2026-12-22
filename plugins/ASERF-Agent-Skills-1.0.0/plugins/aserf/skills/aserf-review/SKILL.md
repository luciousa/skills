---
name: aserf-review
description: "Review a proposed or actual diff with prioritized actionable findings. Use ASERF scoped engineering procedures when this task is requested."
---

# Review a proposed or actual diff with prioritized actionable findings

Mode guidance: IMPLEMENT, REVIEW_ONLY. Do not change mode to gain permission. If the requested operation is not compatible, offer a permitted alternative.

## Operating rules
- Follow applicable host, system, organization and repository instructions. Inspect actual evidence, not just historical documentation. Default PLAN_ONLY if mode unclear.
- DISCOVER, PLAN_ONLY and REVIEW_ONLY do not modify application source; VERIFY_ONLY performs authorized checks, not repairs; HANDOFF generates authorized notes. No file writes unless the destination and operation are explicitly authorized. IMPLEMENT needs explicit current user approval of scope and plan plus host permission. A skill name or generated approval statement is never authorization.
- Use native host tools; no ASERF Python tools or MCP server assumed. Inspect scripts before executing. Do not bypass permissions, download/install dependencies, publish/deploy, migrate databases, connect to production or expose secrets without specific appropriate authorization. Preserve pre-existing edits; never reset, clean or silently expand scope. Stop on material drift.
- Separate observed, proposed, pass, fail, blocked, not run and unknown. No claim of actual tests, cryptographic approval, independent human review or runtime record without evidence.
- If the user opts into persistent notes, use an agreed safe repository-local Markdown folder such as docs/aserf/<task-id>/. Never write engine .aserf state. Work in chat if writes are not approved.

## Procedure
1. Read baseline, diff, relevant context and tests.
2. Assess correctness, security, data integrity, regressions, accessibility/performance when relevant, failures and maintainability.
3. Use file/symbol, impact, evidence, suggested fix and test.
4. Avoid unsupported or cosmetic noise.
5. Do not edit unless authorized.
6. Human independent review requires actual human.

## Deliverable
Findings sorted by severity, source references, proposed repairs and review recommendation.

## Example
> Use aserf-review. Review an EF Core query diff for incorrect filtering and performance.

## Original ASERF lineage
SK-26 (code-review), original contract 1.0.0. This portable adaptation does not register or execute Python tools.
