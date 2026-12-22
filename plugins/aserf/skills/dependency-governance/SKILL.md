# Dependency Governance

Catalog: SK-17 | Version: 1.0.0

## Purpose and applicability
Add/update/remove dependency proposed. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: scope. Dependencies: risk-classification. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Identify justification, compatibility, security/license and approval.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.decision/v1. Accept only when: Dependency decision and bounded change. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: decision.record, policy.evaluate. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Add/update/remove dependency proposed. Expected: Dependency decision and bounded change with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: No automatic package installation. Record blocker or unknown, never fabricate success.
