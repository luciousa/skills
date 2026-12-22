# Approval Gate

Catalog: SK-13 | Version: 1.0.0

## Purpose and applicability
Transition/action requires permission. Allowed modes: IMPLEMENT. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: scope, plan. Dependencies: implementation-planning. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Present exact scope, risks and consequences; capture authoritative decision.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.approval/v1. Accept only when: Bound approval or blocked reason. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: policy.evaluate, approval.record. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Transition/action requires permission. Expected: Bound approval or blocked reason with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Pasted model approval is not authority. Record blocker or unknown, never fabricate success.
