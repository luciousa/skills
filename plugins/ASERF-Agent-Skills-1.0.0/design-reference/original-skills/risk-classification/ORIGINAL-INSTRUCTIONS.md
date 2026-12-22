# Risk Classification

Catalog: SK-06 | Version: 1.0.0

## Purpose and applicability
New task or drift. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, VERIFY_ONLY, REVIEW_ONLY, HANDOFF. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: task. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Classify affected operations, data, systems, impact; escalate conservatively.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.policy-decision/v1. Accept only when: Tier and rationale; required gates. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: risk.assess. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: New task or drift. Expected: Tier and rationale; required gates with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: Unknown operation escalates risk rather than defaulting to safe. Record blocker or unknown, never fabricate success.
