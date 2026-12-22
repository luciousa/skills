# Security Review

Catalog: SK-20 | Version: 1.0.0

## Purpose and applicability
Security tier/task checkpoint. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: scope. Dependencies: risk-classification. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Threat model, access control, secrets/data boundary, input and negative tests.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.finding/v1. Accept only when: Findings, severity and evidence. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: finding.record, policy.evaluate. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Security tier/task checkpoint. Expected: Findings, severity and evidence with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: A credential fixture is not copied into findings. Record blocker or unknown, never fabricate success.
