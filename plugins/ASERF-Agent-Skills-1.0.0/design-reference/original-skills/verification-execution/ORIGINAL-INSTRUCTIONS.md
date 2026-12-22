# Verification Execution

Catalog: SK-22 | Version: 1.0.0

## Purpose and applicability
VERIFYING state. Allowed modes: IMPLEMENT, VERIFY_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: plan, scope. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Resolve profile commands; run policy-approved checks, capture outcomes.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.verification-run/v1. Accept only when: Immutable execution receipts. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: verify.run, verify.status. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: VERIFYING state. Expected: Immutable execution receipts with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: No runner in Phase 3; report unavailable. Record blocker or unknown, never fabricate success.
