# Completion Gate

Catalog: SK-33 | Version: 1.0.0

## Purpose and applicability
Task requests completion. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: requirement, evidence. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Apply mode/risk gates, final drift check, evidence coverage, unresolved findings.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.completion/v1. Accept only when: Completion/blocked receipt. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: task.complete. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Task requests completion. Expected: Completion/blocked receipt with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Missing mandatory evidence blocks completion. Record blocker or unknown, never fabricate success.
