# Change Impact Analysis

Catalog: SK-15 | Version: 1.0.0

## Purpose and applicability
Before/after material edits. Allowed modes: IMPLEMENT, REVIEW_ONLY, VERIFY_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: scope, changeset. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Examine dependencies, API/DB/contracts, security and related tests.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.changeset/v1. Accept only when: Impact assessment with uncertainty. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: change.assess. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Before/after material edits. Expected: Impact assessment with uncertainty with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Unknown dependency is a gap, not no impact. Record blocker or unknown, never fabricate success.
