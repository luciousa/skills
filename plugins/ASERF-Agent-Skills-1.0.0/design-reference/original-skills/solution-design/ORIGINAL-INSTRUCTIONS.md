# Solution Design

Catalog: SK-09 | Version: 1.0.0

## Purpose and applicability
Requirements agreed. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: requirement. Dependencies: requirements-analysis. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Compare alternatives, compatibility, risks; specify contracts.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.decision/v1. Accept only when: Design proposal; no implicit approval. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: decision.record. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Requirements agreed. Expected: Design proposal; no implicit approval with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Compare alternatives; no implicit approval. Record blocker or unknown, never fabricate success.
