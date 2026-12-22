# Documentation Sync

Catalog: SK-27 | Version: 1.0.0

## Purpose and applicability
Behavior/config/contracts changed. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: requirement. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Verify actual implementation; update authorized docs only, detect stale docs.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.decision/v1. Accept only when: Documentation diff and evidence. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: decision.record. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Behavior/config/contracts changed. Expected: Documentation diff and evidence with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: No source change in this phase. Record blocker or unknown, never fabricate success.
