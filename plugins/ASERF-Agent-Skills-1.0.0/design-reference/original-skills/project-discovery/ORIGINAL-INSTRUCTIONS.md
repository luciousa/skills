# Project Discovery

Catalog: SK-02 | Version: 1.0.0

## Purpose and applicability
New task or stale snapshot. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: task. Dependencies: none. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Map bounded files, entrypoints, dependencies, tests, instructions, Git status.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.snapshot/v1. Accept only when: Discovery ledger with unknowns and evidence. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: repo.inventory, repo.snapshot. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: New task or stale snapshot. Expected: Discovery ledger with unknowns and evidence with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: An untracked secret fixture is omitted; no complete-Git claim. Record blocker or unknown, never fabricate success.
