# Evidence Validation

Catalog: SK-24 | Version: 1.0.0

## Purpose and applicability
Before claim/review/completion. Allowed modes: IMPLEMENT, REVIEW_ONLY, VERIFY_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: evidence, snapshot. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Check provenance, snapshot, freshness, output, correctness and contradictory records.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.evidence/v1. Accept only when: Evidence validity report. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: evidence.validate. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Before claim/review/completion. Expected: Evidence validity report with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Stale evidence cannot advance completion. Record blocker or unknown, never fabricate success.
