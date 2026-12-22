# Database Change Review

Catalog: SK-18 | Version: 1.0.0

## Purpose and applicability
Schema/query/migration change. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: scope. Dependencies: risk-classification. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Assess data integrity, lock/transaction risk, compatibility, backup/rollback, isolated test.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.finding/v1. Accept only when: Migration assessment; no live mutation. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: finding.record, policy.evaluate. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Schema/query/migration change. Expected: Migration assessment; no live mutation with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Live migration is prohibited. Record blocker or unknown, never fabricate success.
