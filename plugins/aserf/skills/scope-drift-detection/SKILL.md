# Scope Drift Detection

Catalog: SK-16 | Version: 1.0.0

## Purpose and applicability
Baseline/actual change set. Allowed modes: IMPLEMENT, VERIFY_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: scope, snapshot. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Compare planned vs actual paths/operations, detect user edits, pause if needed.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.changeset/v1. Accept only when: Drift report, no auto-clean. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: repo.diff, change.assess. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Baseline/actual change set. Expected: Drift report, no auto-clean with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Unexpected edits must not be auto-cleaned. Record blocker or unknown, never fabricate success.
