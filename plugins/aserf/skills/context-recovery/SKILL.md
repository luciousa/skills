# Context Recovery

Catalog: SK-30 | Version: 1.0.0

## Purpose and applicability
Resume/model switch/compaction. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: checkpoint. Dependencies: checkpoint-create. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Validate checkpoint, compare live repo, reconstruct minimum context, re-evaluate gates.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.context-packet/v1. Accept only when: Resume assessment; stale items listed. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: checkpoint.validate, task.resume. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Resume/model switch/compaction. Expected: Resume assessment; stale items listed with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Checkpoint disagreeing with live state blocks resume. Record blocker or unknown, never fabricate success.
