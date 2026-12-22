# Implementation Execution

Catalog: SK-14 | Version: 1.0.0

## Purpose and applicability
Approved implementation task. Allowed modes: IMPLEMENT. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: scope, plan, approval. Dependencies: approval-gate. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Follow plan, minimize edits, respect paths, checkpoint, track deviations.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.changeset/v1. Accept only when: Change set; no out-of-scope changes. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: change.apply, change.assess. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Approved implementation task. Expected: Change set; no out-of-scope changes with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Approved marker cannot launch application mutations in Phase 3. Record blocker or unknown, never fabricate success.
