# Checkpoint Create

Catalog: SK-29 | Version: 1.0.0

## Purpose and applicability
Material transition, before interruption. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: task, snapshot. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Record revision, snapshot, scope, approvals, evidence, pending actions.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.checkpoint/v1. Accept only when: Consistent checkpoint and manifest. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: checkpoint.create. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Material transition, before interruption. Expected: Consistent checkpoint and manifest with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Never fabricate a consistent checkpoint. Record blocker or unknown, never fabricate success.
