# Scope Definition

Catalog: SK-07 | Version: 1.0.0

## Purpose and applicability
Planning or change expansion. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: task. Dependencies: risk-classification. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Establish permitted paths, forbidden items, operations, constraints, baseline.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.scope/v1. Accept only when: Versioned scope; deny wins. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: repo.snapshot, policy.evaluate. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Planning or change expansion. Expected: Versioned scope; deny wins with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Denied path remains inaccessible despite an allow request. Record blocker or unknown, never fabricate success.
