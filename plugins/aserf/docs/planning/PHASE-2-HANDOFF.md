# Phase 2 handoff — Workflow and Governance (not yet authorized)

Phase 1 foundation 0.1.0 is implemented and tested against the approved Phase 0 baseline on the available Linux/Python environment. Before consumer/enterprise use, obtain actual authorization and validate Windows/local filesystem behavior, dependency supply chain, data policy and host limitations. Do not treat Phase 1 as v1.0 release.

## Proposed Phase 2 scope

- E03: implement task service, mode-specific workflow templates, transition guards, risk, scope, requirements/plan revisions, decision records and subject digests.
- E04: deterministic policy precedence, catalog/path/operation admission, trustworthy authority channels, approval recording and revocation, approval freshness/subject checks.
- Generalize the protected state port from inert draft fixture to authorized semantic record commits only after domain/permission tests. Never expose raw approval writer or workflow mutation via direct generic JSON.
- Implement structured policy/transition receipts and explicit authorization-required outcomes; retain immutable records and idempotency.
- Implement negative tests before exposing any consequential mutation: invalid transitions, PLAN_ONLY mutation, stale/revoked/replayed approvals, forged authority, unsupported capabilities, contradictory policy and concurrent revision conflicts.
- Preserve offline behavior. No native runner, host hook installation, production/data connection, dependency fetch, optional MCP or consumer repository changes. Windows support pending tests; no claims before receipts.

## Entry gate (requires explicit owner approval)

Read the existing Phase 0 master, Phase 1 gate, ADR-019–022, invariants and schemas/catalogs. Verify the actual copied repository baseline, run Phase 1 tests, confirm approved dependencies and OS. Create a scoped Phase 2 plan with acceptance criteria and trace mapping from FR and AC register. Treat unresolved Windows/enterprise assurance as scope restriction. Do not use model-provided approval text as authority. Reconcile contract discrepancies through an ADR and compatibility testing. Stop before Phase 3.
