# Implementation Planning

Catalog: SK-10 | Version: 1.0.0

## Purpose and applicability
Ready for sequencing. Allowed modes: PLAN_ONLY, IMPLEMENT. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: scope, requirement. Dependencies: solution-design. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Decompose tasks, dependencies, tests, rollback, checkpoints.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.plan/v1. Accept only when: Versioned plan digest and steps. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: plan.draft. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Ready for sequencing. Expected: Versioned plan digest and steps with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Cyclic step dependencies block plan. Record blocker or unknown, never fabricate success.
