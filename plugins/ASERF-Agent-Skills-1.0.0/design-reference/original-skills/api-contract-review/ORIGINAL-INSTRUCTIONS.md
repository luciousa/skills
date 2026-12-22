# Api Contract Review

Catalog: SK-19 | Version: 1.0.0

## Purpose and applicability
API/event/interface change. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: scope. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Compare contract, types, consumers, errors, auth, versioning.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.finding/v1. Accept only when: Contract-impact and compatibility report. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: finding.record. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: API/event/interface change. Expected: Contract-impact and compatibility report with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Unknown consumer coverage must be reported. Record blocker or unknown, never fabricate success.
