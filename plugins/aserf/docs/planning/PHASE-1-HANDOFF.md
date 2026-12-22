# Phase 1 handoff — controlled implementation entry

**Target:** Core infrastructure only (E01 and foundation of E02). Phase 0 has produced architecture and design fixtures, not a working Python package.

## Entry prerequisites

- Owner authorizes Phase 1 with explicit scope in ASERF repo (not consumer projects).
- Confirm approved development environment, dependency availability/installation authority and selected package metadata. Do not install packages automatically if absent; request authorization separately.
- Use private local/new repository. Do not publish or choose distribution license unilaterally.
- Select a lock/atomicity design for local supported filesystems and record any new ADR before implementation.
- Preserve approved master and normative contract version. Any discrepancy becomes an ADR, not silently changed.

## Authorized scope proposal (requires Phase 1 approval)

Allow: src/aserf/{domain,ports,application,infrastructure,cli.py}, packaging metadata, tests for foundation, approved documentation updates and synthetic fixtures. Exclude consumer projects, host adapter installation, process execution service, databases, network/provider integrations, secrets, production, deploy scripts and unrelated repository files. No destructive Git commands. Project initialization/runtime state tested only in isolated temporary fixture repositories.

## First engineering sequence

1. Read approved master and ADR index plus invariant/contract guides; establish current actual files and Git baseline.
2. Implement package and typed stable contracts, verify local schema registry and golden digests.
3. Implement path/root/project isolation and project registration preview; test invalid paths before exposing write APIs.
4. Implement state port with atomic staging/commit marker, immutable revisions, idempotency and locks; inject failures to validate recovery.
5. Implement safe CLI bootstrap only; doctor inspects capabilities without arbitrary project scripts. No runner in Phase 1.
6. Run available offline tests, report actual OS/tool versions, record tests not run. Review against Phase 1 acceptance criteria and policy.
7. Halt for Phase 2 authorization; preserve checkpoint/handoff, known gaps and exact changed paths.

## Initial implementation prompt

Copy this into the approved coding assistant after placing the repository locally:

```text
Read AGENTS.md, README.md, docs/architecture/ASERF-Master-Architecture-and-Implementation-Specification-v1.0.md,
docs/planning/PHASE-1-HANDOFF.md, docs/planning/BACKLOG.md, docs/adr/INDEX.md,
docs/governance/INVARIANTS.md, docs/architecture/CONTRACTS.md and contracts/v1.

Operate in a design/repository inspection mode first. Verify the exact repository baseline and available
tools. Create a scoped Phase 1 implementation plan for items P1-001 through P1-012, identify
assumptions and request approval for consequential operations or dependency changes. Do not implement
until the approved scope and prerequisites are established. Keep state, requirements, decisions and
evidence in project-local artifacts; never claim tests passed if not actually executed.

Once explicitly authorized, implement only Phase 1 in the standalone ASERF repo. Use synthetic
fixtures. Do not modify UniAtlas, Lumina, DARTS or other repositories; do not add model inference,
MCP, vector DB, host hook installation, native process execution, live database or deployment.
Respect the versioned design contracts, security invariants and approval rules. If any material
contract conflict is found, stop for an ADR and owner review. Preserve preexisting work.

Complete each work item with actual acceptance evidence. Run offline validation/test suites on
available approved environments; mark unsupported environments and unrun checks clearly. Deliver
a Phase 1 status/traceability report, checkpoint and Phase 2 recommendation; stop before Phase 2.
```

## Phase 1 exit checklist (not yet assessed)

- [ ] Local install/packaging and contract registry tested.
- [ ] Project identity, root validation and config dry-run tested.
- [ ] Canonical digest golden fixtures and strict parsing tested.
- [ ] Transaction, locking, revision and idempotency tested incl. simulated crash.
- [ ] Local audit/diagnostics and CLI structured output tested.
- [ ] No runner, deployment, network integrations or unauthorized dependencies.
- [ ] Actual tests and OS support limitations recorded; Phase 1 scope accepted by owner.
