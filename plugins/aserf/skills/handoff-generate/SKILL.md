# Handoff Generate

Catalog: SK-31 | Version: 1.0.0

## Purpose and applicability
Session ends or ownership transfers. Allowed modes: IMPLEMENT, HANDOFF, REVIEW_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: task. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Package intent, current state, proofs, decisions, next safe action, limitations.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.handoff/v1. Accept only when: Redacted handoff; no fabricated completion. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: handoff.create. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Session ends or ownership transfers. Expected: Redacted handoff; no fabricated completion with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Pending work is not completion. Record blocker or unknown, never fabricate success.
