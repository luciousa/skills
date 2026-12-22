# Memory Curation

Catalog: SK-28 | Version: 1.0.0

## Purpose and applicability
Verified fact or approved decision. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: task. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Classify, de-duplicate, write scoped provenance and expiration.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.memory-item/v1. Accept only when: Durable memory item; no raw chat dump. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: memory.put, memory.query. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Verified fact or approved decision. Expected: Durable memory item; no raw chat dump with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: A proposed decision stays proposed. Record blocker or unknown, never fabricate success.
