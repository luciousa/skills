# Requirements Analysis

Catalog: SK-05 | Version: 1.0.0

## Purpose and applicability
Intent stated. Allowed modes: DISCOVER, PLAN_ONLY, IMPLEMENT, REVIEW_ONLY. Declarative guidance, not an autonomous agent or authority.

## Minimum inputs
Registered project, explicit task except initial registration, mode and policy. Required context: task. Dependencies: context-assembly. Verify versions and context freshness.

## Procedure
1. Resolve manifest and dependency closure; report missing inputs, never invent them.
2. Elicit goals, constraints, in/out scope, edge cases, measurable criteria.
3. Apply actual operation, mode, scope, classification and policy constraints. Separate authoritative approval is required where applicable; selection cannot grant it.
4. Validate aserf.requirement/v1. Accept only when: Numbered requirements and uncertainty. Distinguish proposed, observed, blocked and unavailable outcomes.

## Tools and limits
Catalog references: requirement.upsert. Some are planned only. No direct shell, external network, raw secret, application mutation, live production or bypass. Phase 3 resolves metadata only.

## Synthetic example
Input: Synthetic engineering task: Intent stated. Expected: Numbered requirements and uncertainty with evidence/gaps. See examples/synthetic.json for illustrative data.

Failure case: A requirement lacks measurable criteria; request clarification. Record blocker or unknown, never fabricate success.
