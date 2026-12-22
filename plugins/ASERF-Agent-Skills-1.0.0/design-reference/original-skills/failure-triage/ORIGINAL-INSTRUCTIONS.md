# Failure Triage

Catalog: SK-23 | Version: 1.0.0

## Purpose and applicability
Test/build/tool failure. Allowed modes: IMPLEMENT, VERIFY_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: verification-run. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Separate setup failure, regression, flaky or unknown; map evidence, propose fix.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.finding/v1. Accept only when: Root-cause hypothesis plus evidence; no fake pass. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: verify.status, finding.record. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Test/build/tool failure. Expected: Root-cause hypothesis plus evidence; no fake pass with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Missing tool is not application test failure. Record blocker or unknown, never fabricate success.
