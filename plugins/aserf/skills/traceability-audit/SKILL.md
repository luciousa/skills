# Traceability Audit

Catalog: SK-25 | Version: 1.0.0

## Purpose and applicability
Before final review. Allowed modes: IMPLEMENT, REVIEW_ONLY, VERIFY_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: requirement, evidence. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Map requirements to changes, tests and dispositions; flag orphans.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.trace-link/v1. Accept only when: Traceability matrix and coverage gates. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: trace.generate. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Before final review. Expected: Traceability matrix and coverage gates with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Requirement without evidence remains uncovered. Record blocker or unknown, never fabricate success.
