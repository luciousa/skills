# Release Readiness

Catalog: SK-32 | Version: 1.0.0

## Purpose and applicability
Release candidate review. Allowed modes: IMPLEMENT, REVIEW_ONLY, HANDOFF. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: evidence, review. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Assess gates, migration/rollback, approvals, operational prerequisites; not deployment.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.review/v1. Accept only when: Readiness report with blockers. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: report.generate, policy.evaluate. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Release candidate review. Expected: Readiness report with blockers with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: No deployment or release certification. Record blocker or unknown, never fabricate success.
