# ASERF Phase 2 package

- `domain/governance.py`: deterministic workflow, scope, requirements, plans, decisions, approval and policy semantics.
- `domain/path_rules.py`: shared pure lexical path admission.
- `infrastructure/governance_store.py`: bounded byte observations, confirmation binding, immutable semantic journal and deterministic replay.
- `application/service.py`: existing bootstrap operations plus read-only task/risk/policy queries.
- `cli.py`: local preview/apply requires exact interactive confirmation; raw JSON has no mutation authority.

No native runner, app mutation, host adapters, managed identity, full inventory, instruction resolver, external data or completion evidence. See the Phase 2 usage/gate documents.

## Phase 3 additions

- domain/skills.py: closed declarative skill registry, dependency and pin resolution.
- domain/context.py: data-only bounded payload and normative packet assembly, reference memory reducers and expiry/forgetting.
- infrastructure/instructions.py: bounded root/ancestor AGENTS.md diagnostics and restrictive deny union.
- application/context_service.py: read-only queries and local inspection.
- infrastructure/governance_store.py: bind observation, memory eligibility and skill revision into proposed commits and deterministic replay.

No model, native runner, host code execution or physical history purge. See Phase 3 gate.

## Phase 4 additions

- infrastructure/repository.py: no Git subprocess, bounded v2 SHA-1 index and HEAD, metadata-only name/type inventory, exact scoped file digests and omissions.
- domain/verification.py: closed synthetic command definition, scope-bound baseline and changeset logic, pending invocation and normalized receipt reducers.
- infrastructure/synthetic_runner.py: fixed integer equality worker, Linux namespace + empty chroot + capability-drop checks, sanitized environment and bounded pipes/time; no application code.
- application/verification_service.py: read-only repository/command/verification and criterion trace views.
- GovernanceStore: pending invocation binding and journaled receipt, no automatic relaunch.
- CLI: new-project opt-in, local verify preview/TTY apply, repo.capture, repo.diff, verification.abandon.

No general runner, application test evidence, host adapters or complete Git inventory.

## Phase 5 additions

- domain/continuity.py: deterministic checkpoint manifest, safe-state resume guard and reference-only handoff reducer.
- infrastructure/continuity_observation.py: bounded fresh observations and explicit unknowns.
- application/continuity_service.py: local verified checkpoint/handoff inspection and read-only eligibility query.
- infrastructure/recovery.py: local provenance, recovery guard, intent, quarantine, receipt and explicit reconciliation.
- infrastructure/backup.py: private bounded committed metadata copy, manifest verification and read-only semantic replay.
- CLI: explicit local proposal/confirmation for continuity, quarantine and backup; restore-preview only.

No automatic resume or retry, live restore, remote transfer, app mutation, raw transcript, managed identity or application completion authority.

## Phase 5B additions

- domain/delivery.py: closed plan-deliverable contract, deterministic advisory review and findings, freshness/trace predicates, two-step readiness/completion and blocked receipts.
- application/delivery_service.py: read-only evidence.validate, review/trace/gate/completion inspection.
- infrastructure/governance_store.py: replay delivery operations, bind time-dependent freshness into proposal and prepublication recheck.
- infrastructure/fixture_restore.py: verified physical inert same-identity copy and same-schema migration compatibility check.
- infrastructure/backup.py: reuse exact tree/semantic verifier and deny backup replay mutation entry points.

No independent human authentication, arbitrary acceptance outcomes, application completion, live activation or schema transformation.
