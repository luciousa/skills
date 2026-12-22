# Project Init

Catalog: SK-01 | Version: 1.0.0

## Purpose and applicability
Explicit onboarding, root, owner, policy. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: none. Dependencies: none. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Inspect root, configure identity/profile, dry-run writes, validate.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.project/v1. Accept only when: Project registration; no silent overwrite. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: project.init, project.inspect. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Explicit onboarding, root, owner, policy. Expected: Project registration; no silent overwrite with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Existing mismatched registration; stop rather than overwrite. Record blocker or unknown, never fabricate success.
