# Acceptance Design

Catalog: SK-12 | Version: 1.0.0

## Purpose and applicability
Requirements/plan. Allowed modes: PLAN_ONLY, IMPLEMENT, REVIEW_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: requirement. Dependencies: requirements-analysis. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Define pass criteria and evidence, including negative cases.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.plan/v1. Accept only when: Verification matrix mapped to requirements. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: plan.draft. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Requirements/plan. Expected: Verification matrix mapped to requirements with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Planned check is not passing-test evidence. Record blocker or unknown, never fabricate success.
