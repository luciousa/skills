# Retrospective Improvement

Catalog: SK-34 | Version: 1.0.0

## Purpose and applicability
Task terminal or benchmark review. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: task. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Summarize observed friction, control failures, improvement proposals; scrub data.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.decision/v1. Accept only when: Improvement backlog, separate from policy changes. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: memory.put, decision.record. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Task terminal or benchmark review. Expected: Improvement backlog, separate from policy changes with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Improvement proposal cannot change policy. Record blocker or unknown, never fabricate success.
